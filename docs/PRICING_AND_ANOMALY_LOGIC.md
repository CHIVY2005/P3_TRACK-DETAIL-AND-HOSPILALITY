# Pricing, CPI & Anomaly Logic — Guardian Pricing OS (`AABW26-RHP3`)

## 1. Competitive Price Index (CPI)
- Computed in `backend/app/services/cpi_calculator.py` across valid (non-suspicious) competitor observations.
- **Thresholds** (centralized in `configs/pricing_rules.yaml` and `backend/app/config.py`):
  - `ALERT_UNDERPRICE_THRESHOLD = 0.10` (`±10%` CPI deviation alert)
  - `ALERT_OVERPRICE_THRESHOLD = 0.10`
  - **Severe Undercut:** `>20%` below Guardian's retail price triggers high-priority alert & margin-protection review.
  - **Freshness SLA:** `24h` (`PRICING_FRESHNESS_HOURS = 24`).

## 2. Statistical Anomaly Filter (`data_quality.py`)
- Incoming scraped prices exhibiting a `>50%` price jump or drop relative to baseline are flagged `is_suspicious = True` and excluded from automated CPI and repricing triggers.

## 3. Deterministic Margin Guardrails (`MarginGuardianAgent`)
- Enforces `min_margin` (`0.15` / `15%` default in `backend/data/config.json`) against `cost_price`.
- No agent recommendation can set a price below the configured gross-margin floor without explicit human override.

