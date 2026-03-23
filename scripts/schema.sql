-- BC Health Analytics — SQLite Schema
-- Run via: sqlite3 data/health_analytics.db < scripts/schema.sql

PRAGMA foreign_keys = ON;

-- ── Dimension: health authorities ─────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS health_authorities (
    id     INTEGER PRIMARY KEY,
    name   TEXT    NOT NULL,
    region TEXT    NOT NULL
);

-- ── Fact: annual statistics per health authority ───────────────────────────────
-- metric_name values:
--   nursing_fte          → registered nursing FTE (full-time equivalents)
--   physician_fte        → physician FTE
--   allied_health_fte    → allied health professional FTE
--   patient_days         → inpatient patient-days (thousands)
--   beds                 → staffed & funded acute-care beds
--   population           → population served (thousands)
--   cost_per_patient_day → fully-loaded cost per acute inpatient day ($)
CREATE TABLE IF NOT EXISTS annual_stats (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    ha_id       INTEGER NOT NULL REFERENCES health_authorities(id),
    year        INTEGER NOT NULL CHECK (year BETWEEN 2010 AND 2030),
    metric_name TEXT    NOT NULL,
    value       REAL    NOT NULL,
    UNIQUE (ha_id, year, metric_name)
);

-- ── Fact: provincial labour market by NOC occupation ──────────────────────────
CREATE TABLE IF NOT EXISTS labour_market (
    id                INTEGER PRIMARY KEY AUTOINCREMENT,
    noc_code          TEXT    NOT NULL,
    year              INTEGER NOT NULL CHECK (year BETWEEN 2010 AND 2030),
    occupation_title  TEXT    NOT NULL,
    employment_count  INTEGER NOT NULL,
    median_wage       INTEGER NOT NULL,   -- median annual earnings ($)
    UNIQUE (noc_code, year)
);

-- ── Useful indexes ────────────────────────────────────────────────────────────
CREATE INDEX IF NOT EXISTS idx_annual_stats_ha_year    ON annual_stats  (ha_id, year);
CREATE INDEX IF NOT EXISTS idx_annual_stats_metric     ON annual_stats  (metric_name);
CREATE INDEX IF NOT EXISTS idx_labour_market_noc_year  ON labour_market (noc_code, year);
