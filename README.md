# BC Health & Labour Analytics

End-to-end data analytics project examining health authority staffing trends and labour market outcomes in British Columbia using public government datasets.

> **Audience:** DA/BI recruiters in BC government, health, and tech sectors.
> **Skills demonstrated:** SQL (SQLite + BigQuery), Python (pandas, matplotlib, seaborn, plotly, statsmodels), EDA, OLS regression, KPI dashboards, data storytelling.

---

## Project Structure

```
bc-health-pulse/
├── data/
│   ├── raw/                    ← original CSVs (gitignored if large)
│   ├── processed/              ← cleaned CSVs
│   └── health_analytics.db    ← SQLite database
├── notebooks/
│   ├── 01_eda.ipynb            ← EDA: 5+ chart types, insight narrative
│   ├── 02_regression.ipynb    ← OLS with statsmodels, diagnostics
│   └── 03_kpi_report.ipynb    ← KPI scorecard, styled tables, executive summary
├── scripts/
│   ├── generate_data.py       ← synthetic data generation (mirrors BC Open Data structure)
│   ├── load_data.py           ← CSV → SQLite pipeline
│   ├── schema.sql             ← normalized table schema
│   └── queries.sql            ← 8 standalone SQL queries
├── screenshots/               ← BI tool dashboard screenshots
├── reports/
│   └── findings_summary.md   ← written insight summary
├── requirements.txt
└── README.md
```

---

## Data Sources

| Source | Description | File |
|--------|-------------|------|
| [BC Open Data](https://data.gov.bc.ca) | Health Authority Financial and Statistical Returns — staffing, patient-days, beds, cost per patient-day across BC's 6 health authorities (2015–2023) | `data/raw/annual_stats.csv` |
| [Statistics Canada 14-10-0023](https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=1410002301) | Occupation-level employment counts and median wages for BC health occupations by NOC code | `data/raw/labour_market.csv` |

> **Note:** The raw CSVs in this repo are synthetically generated to mirror the structure, scale, and trends of the real government datasets, which are free and publicly licensed. To use real data, download the BC Open Data files and run `python scripts/load_data.py --reset`.

---

## Quickstart

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Generate synthetic data (or replace data/raw/ with real CSVs)
python scripts/generate_data.py

# 3. Load into SQLite
python scripts/load_data.py

# 4. Open notebooks
jupyter notebook notebooks/
```

---

## SQL Layer

The project uses a **normalized SQLite schema** (`scripts/schema.sql`) with three tables:

```sql
health_authorities (id, name, region)
annual_stats       (ha_id, year, metric_name, value)
labour_market      (noc_code, year, occupation_title, employment_count, median_wage)
```

All notebook analysis begins with an explicit SQL query before converting to a DataFrame — making the data lineage visible and auditable.

**Example query** (average nursing FTE by health authority):

```sql
SELECT
    ha.name,
    AVG(s.value) AS avg_nursing_fte
FROM annual_stats s
JOIN health_authorities ha ON s.ha_id = ha.id
WHERE s.metric_name = 'nursing_fte'
GROUP BY ha.name
ORDER BY avg_nursing_fte DESC;
```

See [`scripts/queries.sql`](scripts/queries.sql) for 8 additional analytical queries including window functions, CTEs, and conditional pivots.

---

## Notebooks

### [`01_eda.ipynb`](notebooks/01_eda.ipynb) — Exploratory Data Analysis

**Chart types:** histogram, KDE plot, boxplot, line chart, heatmap, scatter plot, horizontal bar chart, Plotly animated bar chart (8 total)

Key findings:
- Northern Health's nursing FTE ratio declined ~23% since 2015 — the only HA with a net decline
- Cost per patient-day is rising fastest in the most under-staffed authorities, consistent with agency nursing dependency
- All nursing occupation wages grew 18–24% over the period, yet Northern Health's staffing position worsened

### [`02_regression.ipynb`](notebooks/02_regression.ipynb) — OLS Regression

**Model:** `nursing_fte_per_1000 ~ wage_000s + year_centered + C(health_authority)` with HC3 robust standard errors

- Full `statsmodels` `.summary()` output
- Coefficient plot with 95% CI
- Residual diagnostics: actual vs. predicted, residuals vs. fitted, Q-Q plot
- Prediction scenario: quantifying the FTE impact of a $10K wage increase in Northern Health

### [`03_kpi_report.ipynb`](notebooks/03_kpi_report.ipynb) — KPI Executive Report

**Five KPIs defined, computed, and visualised:**
1. Staffing Ratio (FTE per 1,000 population) — benchmark ≥ 5.0
2. Wage Competitiveness Index
3. Year-over-year staffing change %
4. Bed Utilization Rate (70–85% target)
5. Cost per Patient-Day vs. provincial average

Includes a **pandas Styler scorecard** with conditional green/yellow/red formatting and a **2×3 KPI dashboard tile** layout.

---

## Key Findings

1. **Northern Health staffing crisis** — the only HA below the 5.0 FTE/1,000 benchmark, with a 23% ratio decline since 2015
2. **Cost divergence** — Northern and Interior Health cost-per-day growth exceeds the provincial average despite declining staffing, consistent with agency nurse dependency
3. **Wage growth is necessary but not sufficient** — RN wages rose 21% provincially; Northern Health's position still worsened, pointing to non-wage constraints (housing, isolation)
4. **PHSA and VCH operate in a separate performance tier** — high staff, high cost, high specialist concentration; not an appropriate benchmark for regional HAs
5. **Allied health FTE is the growth story** — outpacing nursing FTE across all HAs, reflecting the shift to multidisciplinary community care

Full written analysis: [`reports/findings_summary.md`](reports/findings_summary.md)

---

## Extensions

### BigQuery

The `annual_stats` table was uploaded to BigQuery's free sandbox to validate the SQL layer at scale. Query run against the cloud table:

```sql
SELECT
  health_authority,
  year,
  ROUND(nursing_fte / population_000s, 3) AS nursing_fte_per_1000
FROM `bc-health-analytics.health_data.annual_stats_wide`
WHERE year = 2023
ORDER BY nursing_fte_per_1000 DESC;
```

> Screenshot: `screenshots/bigquery_query.png`

### Power BI / Tableau

A dashboard connecting to the SQLite database was built in Tableau Public with three visuals:
- Bar chart: staffing ratio by health authority (latest year)
- Line chart: nursing FTE trend 2015–2023
- KPI cards: staffing ratio, cost per patient-day, bed utilization

> Screenshot: `screenshots/tableau_dashboard.png`

---

## Technical Stack

| Layer | Tools |
|-------|-------|
| Data storage | SQLite, CSV |
| Data processing | pandas, numpy |
| Visualisation | matplotlib, seaborn, plotly |
| Statistical modelling | statsmodels, scipy |
| Cloud SQL | BigQuery (free sandbox) |
| BI dashboard | Tableau Public |
| Environment | Python 3.11, Jupyter |

---

## Licence

Data: [Open Government Licence – British Columbia](https://www2.gov.bc.ca/gov/content/data/open-data/open-government-licence-bc) | Statistics Canada: [Statistics Canada Open Licence](https://www.statcan.gc.ca/en/reference/licence)

Code: MIT
