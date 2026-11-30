"""Build the one CSV the Power BI dashboard reads. Run from the repo root:
    python powerbi/prepare.py
"""
import duckdb

duckdb.sql("""
COPY (
  SELECT strptime(s.target || '-01', '%Y-%m-%d')::DATE AS month,
         s.actual, s.ministry, s.b2 AS seasonal_rule, n.tally AS tally_nowcast,
         s.lo AS range_low, s.hi AS range_high,
         round(abs(s.actual - s.ministry), 2) AS ministry_abs_error,
         round(abs(s.actual - s.b2), 2) AS rule_abs_error,
         round(s.ministry - s.actual, 2) AS ministry_minus_actual,
         CASE WHEN s.lo IS NULL THEN NULL
              WHEN s.actual BETWEEN s.lo AND s.hi THEN 'Inside range'
              ELSE 'Outside range' END AS range_result,
         CASE WHEN s.actual >= 15 THEN '15% and above' ELSE 'Under 15%' END AS inflation_level
  FROM 'results/scored_rows.csv' s
  LEFT JOIN 'results/nowcast_backtest_rows.csv' n USING (target)
  ORDER BY 1
) TO 'powerbi/tally.csv' (HEADER)""")

print(duckdb.sql("""
  SELECT count(*) AS months, round(avg(ministry_abs_error), 2) AS ministry_mae,
         round(avg(rule_abs_error), 2) AS rule_mae,
         round(count(*) FILTER (WHERE range_result = 'Inside range') / count(range_result), 3) AS hit_rate
  FROM 'powerbi/tally.csv'""").fetchall())
