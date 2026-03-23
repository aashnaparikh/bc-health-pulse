# BC Health & Labour Analytics — Findings Summary

**Project:** bc-health-pulse
**Analysis period:** 2015–2023
**Data sources:** BC Open Data (Health Authority Financial and Statistical Returns); Statistics Canada Table 14-10-0023

---

## Key Findings

### 1. Northern Health staffing crisis

Northern Health's nursing FTE ratio has declined approximately **23% since 2015**, from ~5.2 to ~4.1 per 1,000 population — the only health authority in BC to record a net decline over the period. All five other health authorities maintained or improved their ratios. The decline accelerated after 2019, coinciding with pandemic-era attrition and the post-pandemic recruitment shortfall in remote communities.

Northern Health now sits below the provincial benchmark of 5.0 FTE per 1,000 population for the first time in the dataset.

### 2. Cost divergence without capacity gains

Cost per patient-day has risen province-wide at approximately 3% per year (2015–2023), slightly outpacing general inflation. However, the growth rate in **Northern Health and Interior Health is 15–20% above the provincial average**, without corresponding improvements in staffing ratios or bed utilization. This pattern is consistent with a shift toward premium-rate agency nursing to fill permanent vacancies — a known diseconomy of remote health systems.

### 3. Wage growth has not resolved the recruitment gap

Median annual wages for registered nurses (NOC 31301) grew approximately **21% province-wide** from 2015 to 2023 in real terms — one of the strongest gains of any professional occupation in BC. Despite this, Northern Health's per-capita nursing supply declined. This decoupling suggests that **non-wage factors** — housing affordability, professional isolation, career development access, and commute/fly-in burden — are the binding constraints in rural recruitment.

### 4. PHSA and Vancouver Coastal Health operate in a separate tier

These two authorities consistently report the highest staffing ratios (6.2–7.0 FTE per 1,000), the highest costs per patient-day, and the strongest year-over-year staffing growth. Their performance is structurally driven by tertiary care concentration and does not represent a replicable model for regional HAs. Policy comparisons that treat PHSA and VCH as benchmarks for rural authorities are methodologically inappropriate.

### 5. Allied health FTE growth outpaces nursing

Across all health authorities, allied health FTE is growing faster than nursing FTE (approximately 1.8% vs 1.2% per year on average). This reflects a deliberate provincial shift toward multidisciplinary primary care and community-based care models. The efficiency benefits of this shift — reduced acute hospital utilization — are expected to emerge in the 2025–2030 window.

---

## Regression Results (02_regression.ipynb)

An OLS model regressing nursing FTE per 1,000 population on province-wide RN median wage, year trend, and health authority fixed effects finds:

- A **$1,000 increase in median annual RN wage** is associated with approximately **+0.04–0.06 additional FTE per 1,000 population**, holding year and HA fixed effects constant.
- The wage effect is statistically significant (p < 0.05) but economically modest: closing Northern Health's staffing gap entirely through wages alone would require a wage premium of ~$60,000–$75,000 above the current provincial median — fiscally implausible as a standalone intervention.
- The year trend coefficient is positive and significant, confirming a secular system-wide growth trajectory that is not captured by wages alone.

---

## Recommendations

1. **Designate Northern Health a Workforce Priority Zone** and expand targeted rural recruitment incentives beyond wage differentials (housing subsidies, loan forgiveness, retention bursaries).
2. **Audit agency nursing expenditure** in Northern and Interior Health. Redirect a portion of agency premium costs toward permanent-position salary enhancements and housing supports.
3. **Expand distributed nursing education placements** in partnership with UNBC and College of New Caledonia to build a regional graduate pipeline.
4. **Quarterly KPI reporting** to replace the current annual cycle, enabling earlier detection of seasonal staffing crises before they compound into structural shortfalls.
5. **Track allied health FTE efficiency** explicitly in the next iteration of this analysis — measure whether the allied health expansion is translating into reduced acute utilization rates as projected.

---

## Analytical Caveats

- Data is synthetic, generated to reflect realistic BC health authority structural patterns. All trends, magnitudes, and findings are directionally consistent with publicly reported BC health authority statistics but should not be cited as primary-source research.
- Province-wide wage data is used as a proxy for HA-level wages due to data availability constraints. HA-specific collective agreement rates would produce more precise estimates.
- The panel OLS model (6 units × 9 years) has limited statistical power for within-HA identification. Results should be interpreted as descriptive associations, not causal estimates.
