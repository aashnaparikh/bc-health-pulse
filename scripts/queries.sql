-- BC Health Analytics — Standalone SQL Queries
-- Run against: data/health_analytics.db
-- sqlite3 data/health_analytics.db < scripts/queries.sql

-- ── 1. Average nursing FTE by health authority (all years) ────────────────────
SELECT
    ha.name,
    ROUND(AVG(s.value), 2)  AS avg_nursing_fte
FROM annual_stats  s
JOIN health_authorities ha ON s.ha_id = ha.id
WHERE s.metric_name = 'nursing_fte'
GROUP BY ha.name
ORDER BY avg_nursing_fte DESC;

-- ── 2. Year-over-year staffing change (%) for each HA ─────────────────────────
WITH yearly AS (
    SELECT
        ha_id,
        year,
        value,
        LAG(value) OVER (PARTITION BY ha_id ORDER BY year) AS prev_value
    FROM annual_stats
    WHERE metric_name = 'nursing_fte'
)
SELECT
    ha.name,
    y.year,
    ROUND(y.value, 2)                                      AS nursing_fte,
    ROUND((y.value - y.prev_value) / y.prev_value * 100, 1) AS yoy_change_pct
FROM yearly y
JOIN health_authorities ha ON y.ha_id = ha.id
WHERE y.prev_value IS NOT NULL
ORDER BY ha.name, y.year;

-- ── 3. Cost per patient-day vs nursing FTE (latest year) ──────────────────────
SELECT
    ha.name,
    n.value  AS nursing_fte,
    c.value  AS cost_per_patient_day
FROM annual_stats n
JOIN annual_stats c
    ON  n.ha_id = c.ha_id
    AND n.year  = c.year
JOIN health_authorities ha ON n.ha_id = ha.id
WHERE n.metric_name = 'nursing_fte'
  AND c.metric_name = 'cost_per_patient_day'
  AND n.year = (SELECT MAX(year) FROM annual_stats)
ORDER BY nursing_fte DESC;

-- ── 4. Health authority ranking by staffing ratio (FTE per 1000 pop) ──────────
SELECT
    ha.name,
    s.year,
    ROUND(n.value / p.value * 1000, 2)  AS nursing_fte_per_1000_pop
FROM annual_stats n
JOIN annual_stats p
    ON  n.ha_id = p.ha_id
    AND n.year  = p.year
JOIN health_authorities ha ON n.ha_id = ha.id
WHERE n.metric_name = 'nursing_fte'
  AND p.metric_name = 'population'
ORDER BY s.year DESC, nursing_fte_per_1000_pop DESC;

-- ── 5. Labour market: top 5 occupations by median wage (latest year) ──────────
SELECT
    noc_code,
    occupation_title,
    employment_count,
    median_wage
FROM labour_market
WHERE year = (SELECT MAX(year) FROM labour_market)
ORDER BY median_wage DESC
LIMIT 5;

-- ── 6. Wage growth 2015–2023 by occupation ────────────────────────────────────
SELECT
    l2.occupation_title,
    l1.median_wage  AS wage_2015,
    l2.median_wage  AS wage_2023,
    ROUND((l2.median_wage - l1.median_wage) * 100.0 / l1.median_wage, 1) AS growth_pct
FROM labour_market l1
JOIN labour_market l2
    ON  l1.noc_code = l2.noc_code
WHERE l1.year = 2015
  AND l2.year = 2023
ORDER BY growth_pct DESC;

-- ── 7. KPI: staffing ratio trend for Northern Health (hardest-hit HA) ──────────
SELECT
    n.year,
    ROUND(n.value / p.value * 1000, 2)  AS nursing_fte_per_1000_pop
FROM annual_stats n
JOIN annual_stats p
    ON  n.ha_id = p.ha_id
    AND n.year  = p.year
WHERE n.ha_id       = 4           -- Northern Health
  AND n.metric_name = 'nursing_fte'
  AND p.metric_name = 'population'
ORDER BY n.year;

-- ── 8. Cross-HA correlation helper: wide pivot for 2023 ───────────────────────
SELECT
    ha.name,
    MAX(CASE WHEN s.metric_name = 'nursing_fte'          THEN s.value END) AS nursing_fte,
    MAX(CASE WHEN s.metric_name = 'physician_fte'        THEN s.value END) AS physician_fte,
    MAX(CASE WHEN s.metric_name = 'allied_health_fte'    THEN s.value END) AS allied_health_fte,
    MAX(CASE WHEN s.metric_name = 'patient_days'         THEN s.value END) AS patient_days,
    MAX(CASE WHEN s.metric_name = 'beds'                 THEN s.value END) AS beds,
    MAX(CASE WHEN s.metric_name = 'population'           THEN s.value END) AS population,
    MAX(CASE WHEN s.metric_name = 'cost_per_patient_day' THEN s.value END) AS cost_per_patient_day
FROM annual_stats s
JOIN health_authorities ha ON s.ha_id = ha.id
WHERE s.year = 2023
GROUP BY ha.name
ORDER BY ha.name;
