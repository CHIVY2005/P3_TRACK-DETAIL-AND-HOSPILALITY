# API & Codebase Guide — Guardian Pricing OS (`AABW26-RHP3`)

## 1. Backend Entrypoint & Routers (`backend/app/main.py`)
FastAPI mounts 5 core routers under `/api/v1` and `sync` under `/api`:
- `products` (`routes/products.py`) — Catalog CRUD, `POST /api/v1/products/import-dataset` (CSV/JSON dynamic ingestion)
- `pricing` (`routes/pricing.py`) — CPI indices, channel comparisons, business KPIs
- `alerts` (`routes/alerts.py`) — Underprice/overprice/severe-undercut alerts
- `scraper` (`routes/scraper.py`) — On-demand hybrid scraping triggers
- `agent` (`routes/agent.py`) — `POST /api/v1/agent/run`, `GET /api/v1/agent/runtime-status`, `AgentTask` & `AgentAction` HITL approval/rejection
- `sync` (`routes/sync.py`) — Single-SKU live price synchronization (`POST /api/sync-price/{barcode}`); demo catalog seeding is exposed at `POST /api/v1/products/seed-demo` in `routes/products.py`

## 2. Database Schema (`backend/app/db/models.py`)
- `Product` — Master SKU catalog (`barcode` stored as string to preserve EAN-13 leading zeros, `guardian_price`, `cost_price`)
- `CompetitorLink` — Monitored URLs per SKU and channel
- `CompetitorPrice` — Scraped price history (`raw_price`, `discount`, `net_price`, `is_suspicious`, `scraped_at`)
- `PricingIndex` — Calculated CPI metrics per SKU
- `Alert` — Deviation & severe-undercut alerts
- `AgentTask` & `AgentAction` — Multi-agent run logs and HITL approval queue

## 3. Frontend (`frontend/src/`)
- `pages/Overview.jsx` — Mission Control KPIs & CPI overview
- `pages/ProductInsights.jsx` — SKU-level omnichannel price comparison
- `pages/AgentWorkspace.jsx` — HITL approval queue & agent execution logs
- `pages/Visualization.jsx` — Visual analytics
- `pages/Configuration.jsx` — Margin floor & alert threshold settings

