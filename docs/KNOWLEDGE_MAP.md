# Knowledge Map — Guardian Pricing OS (`AABW26-RHP3`)

Master index mapping every directory, core module, configuration, and document in `guardian-pricing-os`.

## 1. Top-Level Directory Map

| Directory / File | Purpose |
|---|---|
| `.agent/` | AI governance: Architecture Decision Records (`architecture/`), coding standards (`coding_standards/`), and system spec (`spec/`) |
| `assets/` | Visual portfolio assets (`mission_control_overview.png`) |
| `backend/` | FastAPI runtime (`app/`), SQLite/PostgreSQL models, multi-agent workflow, and `tests/{unit,integration}/` |
| `configs/` | Centralized YAML rules (`pricing_rules.yaml`, `channels.yaml`) |
| `data/` | Tiered data lifecycle: `raw/` (scraper dumps), `processed/` (CSV/JSON catalogs), `metadata/` (`channel_inventory.csv`) |
| `docs/` | Official architecture, pricing, governance, API, and deployment docs + `archive/`, `dev-logs/`, `reports/`, `bug-fixes/` |
| `frontend/` | React + Vite Mission Control UI (`src/pages/`) |
| `powerbi/` | Power BI Star Schema & DAX KPI documentation (`README.md`) |
| `scripts/` | Utility scripts (`generate_mock_data.py`, `test_backend.py`, `test_matching_agent.py`, `verify_langfuse_tracing.py`) |
| `AGENTS.md` | Root AI agent workspace rules, directory boundaries, and commit conventions |

## 2. Backend Module Index (`backend/app/`)

- **Entry & Config:** `main.py`, `config.py`, `schemas.py`
- **Database (`db/`):** `session.py`, `models.py` (`Product`, `CompetitorLink`, `CompetitorPrice`, `PricingIndex`, `Alert`, `AgentTask`, `AgentAction`)
- **Agents (`agents/`):**
  - `orchestrator/agent_orchestrator.py` — `Perceive -> Reason -> Act -> Verify` workflow
  - `market_observer/` — `market_observer_agent.py`, `market_observer_tools.py`
  - `margin_guardian/` — `margin_guardian_agent.py`
  - `supplier_negotiator/` — `supplier_negotiator_agent.py`
  - `shared/runtime_support.py`
- **Services (`services/`):** `demo_seed.py`, `startup_bootstrap.py`, `cpi_calculator.py`, `business_kpis.py`, `data_quality.py`, `channel_intelligence.py`, `link_discovery.py`, `agent_runtime.py`, `response_cache.py`, `db_keepalive.py`
- **Scraper (`scraper/`):** `scraper_engine.py`, `platform_mappers.py`
- **Routes (`routes/`):** `products.py`, `pricing.py`, `alerts.py`, `scraper.py`, `agent.py`, `sync.py`

## 3. Documentation Index (`docs/`)

- [ARCHITECTURE.md](ARCHITECTURE.md) — System architecture & multi-agent orchestration
- [PRICING_AND_ANOMALY_LOGIC.md](PRICING_AND_ANOMALY_LOGIC.md) — CPI calculation, margin guardrails, and `>50%` anomaly filter
- [GOVERNANCE_AND_OBSERVABILITY.md](GOVERNANCE_AND_OBSERVABILITY.md) — HITL workflow, Langfuse tracing, and `.agent/` ADRs
- [END_TO_END_WORKFLOW.md](END_TO_END_WORKFLOW.md) — Ingestion → Scrape → CPI → Agent → HITL flow
- [API_AND_CODEBASE_GUIDE.md](API_AND_CODEBASE_GUIDE.md) — FastAPI routes, DB schema, and module ownership
- [DEPLOYMENT_AND_QA.md](DEPLOYMENT_AND_QA.md) — Local startup, Render/Vercel deployment, and Pytest QA guide

