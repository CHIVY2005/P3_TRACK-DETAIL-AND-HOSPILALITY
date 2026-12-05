# Phase 2 P1 Hardening Execution Log (`T0604` – `T0605`)

- **Date:** 2026-12-05
- **Branch:** `refactor/AABW26-RHP3_guardian-pricing-os`
- **Project:** `guardian-pricing-os` (`AABW26-RHP3`)

## Summary of Changes
1. **`T0604` — `data/raw/` Sample Loader & `supplier_policies.txt` Knowledge Base (`P1-01`, `P1-02`):**
   - `backend/app/services/scraped_samples.py`: Updated raw Shopee dataset paths to `os.path.join(project_root, "data", "raw", ...)`.
   - `backend/app/agents/supplier_negotiator/supplier_negotiator_tools.py`: Added `load_supplier_policies()`, `match_brand_from_text()`, and `_find_policy_for_brand()` to dynamically parse `backend/data/knowledge/supplier_policies.txt` (covering all 4 brands: `La Roche-Posay`, `Bioderma`, `Anessa`, `Durex`) and extract each brand's real KAM contact email instead of hardcoding `partner@beautybrands.com`.
   - `backend/app/agents/margin_guardian/margin_guardian_agent.py`: Replaced `product.name.split()[0:3]` truncation with `match_brand_from_text(product.name)` so Vietnamese product names retain their true supplier brand.
2. **`T0605` — HITL UI Hardening, Cloud Parity & E2E Integration Tests (`P1-03`, `P1-04`, `P1-07`):**
   - `frontend/src/dataCache.js`: Added `clearCache(key = null)`.
   - `frontend/src/pages/AgentWorkspace.jsx`: Switched `fetchHistory` to `Promise.allSettled`, enabled `Approve` and `Reject` actions for `SUPPLIER_EMAIL_DRAFT` as well as `AUTO_PRICE_MATCH`, wired the email modal button to `handleApproveAction()`, and cleared cache on mutations.
   - `frontend/src/pages/ProductInsights.jsx`: Added `<Line dataKey="Pharmacity" />`, filtered out `is_suspicious` / `OUT_OF_STOCK` rows from `getChartData()`, and preserved direct product URLs in `buildSourceUrl()`.
   - `frontend/src/pages/Configuration.jsx` & `frontend/src/pages/Overview.jsx`: Invoked `clearCache()` on config save, dataset import, and demo seed.
   - `backend/requirements.render.txt` & `backend/requirements.txt`: Added `psycopg2-binary`, `langgraph`, `langfuse>=3.0.0`, and `nest-asyncio` to `requirements.render.txt`; bumped `langfuse>=3.0.0` in `requirements.txt`.
   - `backend/app/services/demo_seed.py`: Added PostgreSQL `products_id_seq` `setval(...)` reset after explicit-ID seeding.
   - `backend/app/config.py`: Honored `SQLITE_DB_PATH` in `sqlalchemy_database_uri`.
   - `backend/app/scraper/scraper_engine.py`: Set `scrape_cost=0.0` when falling back to `simulate_competitor_price`.
   - `backend/app/routes/pricing.py`: Read `underprice_threshold` and `overprice_threshold` dynamically from `get_agent_config()`.
   - `backend/tests/integration/test_full_app_endpoints.py`: Added full-app `TestClient(app.main:app)` integration tests covering `/`, `/pricing/overview`, `/agent/run`, `/agent/briefing`, `/agent/kpis`, HITL approve/reject for both `AUTO_PRICE_MATCH` and `SUPPLIER_EMAIL_DRAFT` (verifying `Durex` -> `david.pham@reckitt.com`), `/scraper/trigger`, and `/scraper/branch-samples`.

## Verification Results
- **Backend `python -m pytest -v --tb=short`:** `19 passed, 5 warnings in 3.22s` (`0` failed).
- **Frontend `npm.cmd run build`:** `✓ built in 7.25s` (`0` errors).

