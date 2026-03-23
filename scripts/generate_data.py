"""
Generate synthetic but realistic BC health authority data
mirroring the structure of BC Open Data Health Authority Financial and
Statistical Returns, and Statistics Canada Table 14-10-0023.

Run once: python scripts/generate_data.py
"""

import csv
import os
import random

random.seed(42)

RAW = os.path.join(os.path.dirname(__file__), "..", "data", "raw")
os.makedirs(RAW, exist_ok=True)

# ── Health Authorities ────────────────────────────────────────────────────────
HEALTH_AUTHORITIES = [
    (1, "Fraser Health",             "Fraser Valley / Metro Vancouver East"),
    (2, "Interior Health",           "BC Interior"),
    (3, "Island Health",             "Vancouver Island"),
    (4, "Northern Health",           "Northern BC"),
    (5, "Vancouver Coastal Health",  "Metro Vancouver / Sea-to-Sky / Central Coast"),
    (6, "PHSA",                      "Provincial (cross-HA)"),
]

with open(os.path.join(RAW, "health_authorities.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["id", "name", "region"])
    w.writerows(HEALTH_AUTHORITIES)

print("health_authorities.csv written")

# ── Annual Stats ──────────────────────────────────────────────────────────────
# Base values per HA (nursing FTE per 1000 pop, physician FTE/1000, allied FTE/1000,
# patient days (000s), occupied beds, population served (000s), cost per patient day $)
BASE = {
    1: dict(nursing_fte=4.8,  physician_fte=1.1, allied_health_fte=2.3, patient_days=2100, beds=2800, population=1900, cost_per_patient_day=1050),
    2: dict(nursing_fte=5.1,  physician_fte=1.2, allied_health_fte=2.5, patient_days=1400, beds=1800, population=820,  cost_per_patient_day=1080),
    3: dict(nursing_fte=5.3,  physician_fte=1.3, allied_health_fte=2.6, patient_days=1100, beds=1400, population=860,  cost_per_patient_day=1020),
    4: dict(nursing_fte=4.1,  physician_fte=0.9, allied_health_fte=1.9, patient_days=380,  beds=620,  population=310,  cost_per_patient_day=1210),
    5: dict(nursing_fte=5.6,  physician_fte=1.4, allied_health_fte=2.9, patient_days=1600, beds=2100, population=1250, cost_per_patient_day=1140),
    6: dict(nursing_fte=6.2,  physician_fte=2.1, allied_health_fte=3.8, patient_days=950,  beds=1100, population=550,  cost_per_patient_day=1350),
}

# Trend adjustments per HA (annual %)
TREND = {
    1: dict(nursing_fte=+0.015, physician_fte=+0.010, allied_health_fte=+0.018, patient_days=+0.020, beds=+0.005, population=+0.022, cost_per_patient_day=+0.028),
    2: dict(nursing_fte=+0.008, physician_fte=+0.009, allied_health_fte=+0.010, patient_days=+0.012, beds=+0.003, population=+0.014, cost_per_patient_day=+0.030),
    3: dict(nursing_fte=+0.007, physician_fte=+0.008, allied_health_fte=+0.009, patient_days=+0.011, beds=+0.002, population=+0.016, cost_per_patient_day=+0.027),
    4: dict(nursing_fte=-0.023, physician_fte=-0.015, allied_health_fte=-0.018, patient_days=-0.010, beds=-0.008, population=+0.008, cost_per_patient_day=+0.035),
    5: dict(nursing_fte=+0.012, physician_fte=+0.011, allied_health_fte=+0.014, patient_days=+0.018, beds=+0.004, population=+0.020, cost_per_patient_day=+0.029),
    6: dict(nursing_fte=+0.020, physician_fte=+0.018, allied_health_fte=+0.022, patient_days=+0.015, beds=+0.010, population=+0.012, cost_per_patient_day=+0.032),
}

METRICS = ["nursing_fte", "physician_fte", "allied_health_fte",
           "patient_days", "beds", "population", "cost_per_patient_day"]
YEARS = range(2015, 2024)

rows = []
for ha_id, _ in enumerate(HEALTH_AUTHORITIES, start=1):
    for year in YEARS:
        t = year - 2015
        # Compute population first so FTE rates can be converted to absolute counts
        pop_base  = BASE[ha_id]["population"]
        pop_trend = TREND[ha_id]["population"]
        pop_noise = random.gauss(0, 0.015)
        population_000s = pop_base * (1 + pop_trend + pop_noise) ** t

        for metric in METRICS:
            base  = BASE[ha_id][metric]
            trend = TREND[ha_id][metric]
            noise = random.gauss(0, 0.015)
            raw   = base * (1 + trend + noise) ** t

            # nursing_fte, physician_fte, allied_health_fte are stored as rates
            # (FTE per 1,000 pop) in BASE — convert to absolute counts here so
            # the notebooks can divide by population_000s to recover the rate.
            if metric in ("nursing_fte", "physician_fte", "allied_health_fte"):
                value = round(raw * population_000s, 1)   # absolute FTE count
            else:
                value = round(raw, 2)

            rows.append([ha_id, year, metric, value])

with open(os.path.join(RAW, "annual_stats.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["ha_id", "year", "metric_name", "value"])
    w.writerows(rows)

print(f"annual_stats.csv written ({len(rows)} rows)")

# ── Labour Market (Statistics Canada 14-10-0023 style) ───────────────────────
NOC_OCCUPATIONS = [
    ("31301", "Registered nurses and registered psychiatric nurses"),
    ("31302", "Nurse practitioners"),
    ("31100", "Specialist physicians"),
    ("31102", "General practitioners and family physicians"),
    ("32101", "Licensed practical nurses"),
    ("32121", "Medical laboratory technologists"),
    ("32123", "Diagnostic medical sonographers"),
    ("32124", "Radiological technologists"),
    ("31111", "Dentists"),
    ("32111", "Dental hygienists"),
    ("31200", "Pharmacists"),
    ("32209", "Other medical technologists and technicians"),
    ("33102", "Nurse aides, orderlies and patient service associates"),
    ("33109", "Other assisting occupations in support of health services"),
    ("31301", "Midwives and allied health professionals"),
]

# Remove duplicate NOC code (quick fix)
seen = set()
unique_noc = []
for row in NOC_OCCUPATIONS:
    if row[0] not in seen:
        unique_noc.append(row)
        seen.add(row[0])

# Base employment (BC province-wide) and median annual wage ($)
BASE_LM = {
    "31301": (42000,  85000),
    "31302": (3200,   130000),
    "31100": (9500,   310000),
    "31102": (11000,  275000),
    "32101": (22000,  62000),
    "32121": (8500,   75000),
    "32123": (3200,   84000),
    "32124": (5800,   80000),
    "31111": (4500,   178000),
    "32111": (10200,  78000),
    "31200": (8900,   110000),
    "32209": (12000,  68000),
    "33102": (55000,  46000),
    "33109": (18000,  52000),
}

lm_rows = []
for noc_code, title in unique_noc:
    if noc_code not in BASE_LM:
        continue
    base_emp, base_wage = BASE_LM[noc_code]
    for year in YEARS:
        t = year - 2015
        emp  = int(base_emp  * (1 + 0.018 + random.gauss(0, 0.01)) ** t)
        wage = int(base_wage * (1 + 0.022 + random.gauss(0, 0.008)) ** t)
        lm_rows.append([noc_code, year, title, emp, wage])

with open(os.path.join(RAW, "labour_market.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["noc_code", "year", "occupation_title", "employment_count", "median_wage"])
    w.writerows(lm_rows)

print(f"labour_market.csv written ({len(lm_rows)} rows)")
print("\nAll raw data files generated successfully.")
