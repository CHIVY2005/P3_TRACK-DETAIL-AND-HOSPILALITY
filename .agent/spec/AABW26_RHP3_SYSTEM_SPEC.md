# System Spec Capsule — Guardian Pricing OS (`AABW26-RHP3`)

- **Product:** Omnichannel Retail Pricing Intelligence & Margin Protection OS
- **Target Catalog:** 200 SKUs × 6 Channels (`Shopee`, `Lazada`, `TikTok Shop`, `GrabMart`, `Hasaki`, `Pharmacity`) = 1,200 monitored links
- **Core Stack:**
  - Backend: FastAPI, SQLAlchemy (SQLite local / PostgreSQL production), Pydantic v2, LangGraph / Langfuse
  - Frontend: React + Vite (`frontend/src/`)
  - Data Lifecycle: `data/raw/` (scraper dumps), `data/processed/` (`sku_master.csv`, `competitor_mock.csv`, `five_sku_dataset.json`), `data/metadata/` (`channel_inventory.csv`)
  - Configs: `configs/pricing_rules.yaml`, `configs/channels.yaml`, `backend/data/config.json`
- **Key Guardrails:**
  - CPI deviation alert: `±10%` (`ALERT_UNDERPRICE_THRESHOLD = 0.10`, `ALERT_OVERPRICE_THRESHOLD = 0.10`)
  - Severe undercut: `>20%` below Guardian price
  - Anomaly filter: `>50%` price jump quarantined (`is_suspicious = True`)
  - Freshness SLA: `24h` (`PRICING_FRESHNESS_HOURS = 24`)
  - Minimum gross margin floor: `15%` (`min_margin = 0.15` default in `backend/data/config.json`)
  - HITL gate: `PENDING` -> `APPROVE` / `REJECT`

