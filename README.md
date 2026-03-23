# BC Health & Labour Analytics

An end-to-end data analytics project examining health authority staffing trends and labour market outcomes in British Columbia.

---

## What this project covers

- Staffing levels across BC's 6 health authorities from 2015–2023
- Nursing wages and employment trends by occupation (Statistics Canada)
- OLS regression modelling nursing FTE against wages and region
- KPI scorecard tracking 5 operational metrics over time

---

## Tools used

Python, SQL (SQLite), pandas, matplotlib, seaborn, plotly, statsmodels, Jupyter

---

## How to run

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python scripts/generate_data.py
python scripts/load_data.py

jupyter notebook
```

Open the notebooks in order: `01_eda → 02_regression → 03_kpi_report`

---

## Notebooks

| Notebook | What it does |
|----------|-------------|
| `01_eda.ipynb` | Exploratory analysis — distributions, trends, correlations, interactive chart |
| `02_regression.ipynb` | OLS regression of nursing staffing on wages, with residual diagnostics |
| `03_kpi_report.ipynb` | KPI scorecard with conditional formatting and executive summary |

---

## Dashboard

[View live on Tableau Public](https://public.tableau.com/app/profile/aashna.parikh/viz/BCHealthAuthorityAnalytics/Dashboard1)

Includes: staffing trend by health authority (2015–2023), average staffing ratio by HA, and cost per patient-day KPI table.

---

## Key finding

Northern Health is the only health authority in BC with a declining nursing FTE ratio — down ~23% since 2015 — while its cost per patient-day continues to rise faster than the provincial average.
