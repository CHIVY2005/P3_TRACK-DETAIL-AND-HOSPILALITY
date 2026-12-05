# GUARDIAN Pricing OS (`AABW26-RHP3`)

### Multi-Agent Omnichannel Pricing Intelligence & Margin Protection Operating System

> **Value Proposition:** Transform fragmented, manual retail price monitoring into an auditable commercial decision operating system—combining defensive omnichannel scraping, statistical anomaly cleansing, and a Hybrid Multi-Agent workflow (`Perceive → Reason → Act → Verify`) protected by deterministic gross-margin guardrails and mandatory Human-in-the-Loop (HITL) approval.
>
> **Interactive Architecture & Onboarding:** Explore the **[Living Knowledge Map (`docs/KNOWLEDGE_MAP.md`)](docs/KNOWLEDGE_MAP.md)** for a clickable Mermaid neural graph, a 15-minute onboarding path, and a 3-level collapsible breakdown of every module and formula.

[▶️[AABW26-RHP3] Guardian_Pricing_OS_Management_and_Logs](https://docs.google.com/spreadsheets/d/1t0bYSl4Ur_Bil334UOpe1OXsJ6x4Iiu5qyVBdOaH_j4/edit?usp=sharing)

[![Project Code](https://img.shields.io/badge/Project%20Code-AABW26--RHP3-0A66C2?style=flat-square)](https://github.com/CHIVY2005/P3_TRACK-DETAIL-AND-HOSPILALITY)
[![Event](https://img.shields.io/badge/Agentic%20AI%20Build%20Week-2026%20%28Problem%203%29-6366F1?style=flat-square)](docs/PROJECT_SPECIFICATION.md)
[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=flat-square&logo=python&logoColor=white)](backend/requirements.txt)
[![FastAPI](https://img.shields.io/badge/FastAPI-Backend%20%3A8001-009688?style=flat-square&logo=fastapi&logoColor=white)](backend/app/main.py)
[![React + Vite](https://img.shields.io/badge/React%2018%20%2B%20Vite-Frontend%20%3A3000-61DAFB?style=flat-square&logo=react&logoColor=black)](frontend/package.json)
[![Langfuse](https://img.shields.io/badge/Langfuse-100%25%20Traceable-000000?style=flat-square)](docs/GOVERNANCE_AND_OBSERVABILITY.md)
[![Power BI](https://img.shields.io/badge/Power%20BI-Star%20Schema%20Ready-F2C811?style=flat-square&logo=powerbi&logoColor=black)](powerbi/README.md)

![GUARDIAN Mission Control Overview](assets/mission_control_overview.png)
![GUARDIAN C4 & Multi-Agent Architecture](assets/architecture_multi_agent.png)
![GUARDIAN HITL Agent Workspace](assets/hitl_agent_workspace.png)
![GUARDIAN Langfuse Trace Audit](assets/langfuse_trace_audit.png)
![GUARDIAN Power BI Executive Dashboard](assets/powerbi_executive_dashboard.png)

---

## C1 — System Context (Business Problem & Omnichannel Scope)

### The Business Challenge
Omnichannel health & beauty retail (such as **Guardian**) faces continuous **margin erosion** and **promotional noise** across marketplaces and specialty chains:
- Competitors run hidden platform vouchers, flash sales, and bundle deals that distort headline list prices.
- Out-of-stock listings and scraper outliers (`>50%` price spikes/drops) corrupt naive Competitive Price Index (CPI) alerts.
- Unconstrained LLM repricing risks setting retail prices below cost floors, violating supplier Minimum Advertised Price (MAP) / margin agreements.

### 4 Core Engineering Pillars
1. **Omnichannel Scale:** Monitors **200 SKUs** (preserving EAN-13 barcodes as strings) across **6 e-commerce channels** (`Shopee`, `Lazada`, `TikTok Shop`, `GrabMart`, `Hasaki`, `Pharmacity`) with **1,200 monitored links** and **8,400+ historical price records** across **7 snapshots** (`data/processed/competitor_mock.csv`).
2. **Effective Net Price & Anomaly Cleansing:** Extracts post-voucher `net_price`, filters `OUT_OF_STOCK` listings, quarantines statistical price jumps **`> 50%`** (`is_suspicious = True`), and enforces a **24-hour freshness SLA** (`PRICING_FRESHNESS_HOURS = 24`).
3. **Hybrid Multi-Agent + Margin Safety Gate:** Combines orchestrated AI agents with deterministic financial checks (`margin_if_matched_pct >= min_margin`, default `15%`) so no LLM can autonomously overwrite retail prices below floor.
4. **Explainable Governance (HITL + Langfuse):** Every proposed action enters `agent_actions` in `Pending` state for operator `APPROVE` / `REJECT` review, with 100% execution tracing via Langfuse.

```mermaid
flowchart TB
    Operator["Commercial Operator / Category Manager<br/>(Reviews CPI Alerts & Approves HITL Actions)"]
    Channels["6 E-Commerce Channels<br/>(Shopee, Lazada, TikTok Shop, GrabMart, Hasaki, Pharmacity)"]
    System["GUARDIAN Pricing OS (AABW26-RHP3)<br/>Omnichannel Price Intelligence & Margin Protection"]
    Langfuse["Langfuse Observability Platform<br/>(Agent Spans, Tool Latency & Trace URLs)"]
    PowerBI["Power BI Executive Analytics<br/>(Star Schema: CPI & Margin Protection KPIs)"]

    Operator -- "Uploads catalogs, configures min_margin,<br/>approves/rejects AgentActions" --> System
    System -- "Surfaces KPIs, CPI alerts,<br/>& decision rationale" --> Operator
    Channels -- "Public JSON APIs, Apify/Playwright,<br/>& fallback market prices" --> System
    System -- "Emits root spans & tool events" --> Langfuse
    System -- "Exports processed CSVs & DB tables" --> PowerBI
```

---

## C2 — Containers (Infrastructure & Architectural Decisions)

### Key Architecture Decision Records (`.agent/architecture/`)
- **[ADR-001: Hybrid Agentic Pricing & HITL Safety Gate](.agent/architecture/ADR-001-hybrid-agentic-pricing.md):** Uses a structured `Perceive → Reason → Act → Verify` loop where `MarginGuardianAgent` evaluates deterministic margin floors (`min_margin`) and queues `AgentAction` records (`Pending` → `Approved` / `Rejected`) instead of allowing autonomous price overwrites.
- **[ADR-002: Defensive Hybrid Scraping](.agent/architecture/ADR-002-defensive-scraping.md):** Routes `Hasaki` and `Pharmacity` to zero-cost public JSON APIs, `Shopee` / `Lazada` / `TikTok Shop` / `GrabMart` to Apify/Playwright/Crawl4AI, and falls back deterministically to `simulate_competitor_price` in `backend/app/scraper/scraper_engine.py` so the platform remains 100% operational even under anti-bot blocks.

```mermaid
flowchart LR
    UI["Mission Control UI<br/>React 18 + Vite 4<br/>(:3000)"]
    API["FastAPI Backend & Multi-Agent Runtime<br/>Uvicorn + SQLAlchemy + Langfuse SDK<br/>(:8001)"]
    DB["Persistence Layer<br/>SQLite (backend/guardian.db, WAL)<br/>or PostgreSQL 15 (:5432)"]
    Cache["Redis Cache (Optional)<br/>redis:7-alpine (:6379)"]
    Ext["External Integrations<br/>6-Channel Scrapers | Langfuse | Power BI"]

    UI -- "REST /api/v1/* (Axios + GZip)" --> API
    API -- "SQLAlchemy ORM" --> DB
    API -. "Optional caching" .-> Cache
    API -- "Scrape & Trace" --> Ext
```

### Container & Deployment Matrix

| Container / Service | Technology | Port | Configuration / Entrypoint |
|---|---|---|---|
| **Mission Control Frontend** | React 18, Vite 4, Recharts, Axios | `:3000` | `frontend/vite.config.js`, `netlify.toml`, `frontend/vercel.json` |
| **Backend API & Agent Runtime** | Python 3.11+, FastAPI, Uvicorn, Pydantic v2 | `:8001` | `backend/app/main.py`, `start.sh`, `render.yaml` |
| **Primary Database** | SQLite (WAL mode default) / PostgreSQL 15 | `:5432` (PG) | `backend/app/db/session.py`, `docker-compose.yml` |
| **Cache / Admin (Optional)** | Redis 7 (`redis:7-alpine`) / pgAdmin 4 | `:6379` / `:8080` | `docker-compose.yml` |

---

## C3 — Components (Multi-Agent Pipeline & Data Quality SLAs)

### Component Responsibilities (`backend/app/`)

| Pipeline Stage | Core Modules | Key Logic, Thresholds & SLAs |
|---|---|---|
| **Data Ingestion & Link Discovery** | `services/data_ingestion.py`, `services/platform_mappers.py`, `services/link_discovery.py` | Preserves EAN-13 `barcode` as `str`; maps `FIELD_ALIASES` & `PLATFORM_URL_FIELDS` across 6 channels (1,200 links); extracts voucher amounts via regex (`30k` → `30,000 VND`) and computes `net_price`. |
| **Hybrid Scraper & Anomaly Filter** | `scraper/scraper_engine.py`, `services/data_quality.py`, `services/cpi_calculator.py` | Executes Public API / Apify / Playwright + deterministic `simulate_competitor_price` fallback; excludes `OUT_OF_STOCK`; flags **`> 50%`** price jumps as `is_suspicious` (`check_price_anomaly`); scores `data_quality_pct` against **`24h`** freshness SLA (`PRICING_FRESHNESS_HOURS = 24`). |
| **Net Price & CPI Engine** | `services/channel_intelligence.py`, `services/cpi_calculator.py`, `services/business_kpis.py` | Computes `CPI = (guardian_price / avg_competitor_net_price) * 100`; triggers `Overpriced` / `Underpriced` alerts at **`±10%`** (`0.10`); flags `Competitor Undercutting` as `High` severity when undercut **`> 20%`**. |
| **Hybrid 4-Agent Orchestration** | `agents/orchestrator/agent_orchestrator.py`, `agents/market_observer/`, `agents/margin_guardian/`, `agents/supplier_negotiator/` | `Perceive → Reason → Act`: `MarketObserver` selects clean reference price; `MarginGuardian` checks `margin_if_matched_pct >= min_margin` (`15%` default) → branches to **`AUTO_PRICE_MATCH`** or hands off to `SupplierNegotiator` (queries `backend/data/knowledge/supplier_policies.txt`) → **`SUPPLIER_EMAIL_DRAFT`**. |
| **HITL Governance, Langfuse & BI** | `services/agent_runtime.py`, `routes/agent.py`, `agents/shared/runtime_support.py`, `powerbi/README.md` | Queues all proposals as `Pending` in `agent_actions`; `approve` updates `guardian_price` & recalculates CPI; wraps runs in Langfuse root spans; feeds Power BI Star Schema. |

```mermaid
flowchart LR
    Ingest["data_ingestion.py<br/>platform_mappers.py<br/>link_discovery.py"] --> Scraper["scraper_engine.py<br/>simulate_competitor_price fallback<br/>data_quality.py (24h SLA)"]
    Scraper --> CPI["channel_intelligence.py<br/>cpi_calculator.py (>50% filter, ±10% CPI, >20% undercut)<br/>business_kpis.py"]
    CPI --> Orch["agent_orchestrator.py<br/>+ market_observer_agent.py"]
    Orch --> Margin["margin_guardian_agent.py<br/>(margin_if_matched_pct vs min_margin)"]
    Margin -- ">= 15% (Match)" --> Match["AgentAction: AUTO_PRICE_MATCH<br/>(status = Pending)"]
    Margin -- "< 15% (Protect)" --> Neg["supplier_negotiator_agent.py<br/>-> SUPPLIER_EMAIL_DRAFT (Pending)"]
    Match --> HITL["routes/agent.py (HITL Approve/Reject)<br/>+ runtime_support.py (Langfuse)"]
    Neg --> HITL
```

---

## C4 — Code, Worktree & Operations

### 1. Actual Repository Worktree

```text
guardian-pricing-os/
├── .agent/                      # AI governance: ADRs, coding standards, AABW26-RHP3 system spec
├── assets/                      # 5 visual portfolio PNGs (architecture, overview, HITL workspace, Langfuse trace, Power BI)
├── backend/
│   ├── app/
│   │   ├── agents/              # orchestrator/, market_observer/, margin_guardian/, supplier_negotiator/, shared/
│   │   ├── db/                  # models.py (7 SQLAlchemy tables), session.py (SQLite WAL / PostgreSQL)
│   │   ├── routes/              # products.py, pricing.py, alerts.py, scraper.py, agent.py, sync.py
│   │   ├── scraper/             # scraper_engine.py (live connectors + deterministic simulate_competitor_price fallback)
│   │   ├── services/            # cpi_calculator, data_quality, channel_intelligence, business_kpis, ...
│   │   ├── config.py            # BaseSettings, config.json loader, scrape_cost_per_platform
│   │   ├── schemas.py           # Pydantic v2 schemas
│   │   └── main.py              # FastAPI entrypoint (:8001)
│   ├── data/                    # config.json, knowledge/supplier_policies.txt
│   ├── pytest.ini               # Pytest root configuration
│   └── tests/                   # conftest.py, unit/ (5 suites), integration/ (6 suites)
├── configs/                     # Centralized YAML rules (pricing_rules.yaml, channels.yaml)
├── data/
│   ├── raw/                     # Immutable raw Shopee scraper JSON dumps
│   ├── processed/               # sku_master.csv (200 SKUs), competitor_mock.csv (8,400 rows), five_sku_dataset.json
│   └── metadata/                # channel_inventory.csv (6 channels × 200 SKUs = 1,200 links)
├── docs/                        # SRS/SDD, Knowledge Map, Architecture, QA, reports/, dev-logs/, archive/
├── frontend/
│   ├── src/                     # App.jsx, api.js, dataCache.js, index.css, pages/ (5 Mission Control views)
│   ├── vite.config.js           # Vite dev server (:3000)
│   └── vercel.json              # Vercel SPA deployment config
├── powerbi/                     # Star Schema & DAX KPI package (README.md, dax_measures.dax, data/*.csv)
├── scripts/                     # generate_mock_data.py, export_powerbi_star_schema.py, verify_langfuse_tracing.py, test_*.py
├── AGENTS.md                    # Workspace boundaries & Conventional Commits rules
├── docker-compose.yml           # PostgreSQL 15 (:5432), Redis 7 (:6379), pgAdmin (:8080)
├── netlify.toml                 # Netlify frontend build config
├── render.yaml                  # Render backend blueprint
└── start.sh                     # Unified local startup script (:8001 + :3000)
```

### 2. Quickstart & Local Operations

#### Step 1 — Environment Configuration
- **Linux / macOS / Git Bash:** `cp .env.example .env`
- **Windows PowerShell:** `Copy-Item .env.example .env`
- **Defaults (`Zero-Config Local Demo`):** `.env.example` defaults to `USE_SQLITE=True` and `AUTO_SEED_DEMO=True` (auto-seeds all 200 SKUs and 8,400 historical records on first boot). Optional keys: `APIFY_API_TOKEN` (live Shopee/Lazada scraping) and `LANGFUSE_PUBLIC_KEY` / `LANGFUSE_SECRET_KEY` / `LANGFUSE_HOST` (live Langfuse tracing).
- **Frontend API Target (`frontend/.env`):** Ensure `VITE_API_ORIGIN=http://127.0.0.1:8001` is set in `frontend/.env`.

#### Step 2 — Option A: One-Command Startup (`Linux / macOS / Git Bash`)
```bash
# Installs missing dependencies if needed, then boots FastAPI (:8001) & Vite (:3000)
./start.sh
```

#### Step 2 — Option B: Manual Startup (`Windows PowerShell` & `Linux/macOS`)
```bash
# 1. Backend (:8001) — Create/activate venv & launch FastAPI
python -m venv .venv
# Windows PowerShell: .\.venv\Scripts\Activate.ps1  |  Linux/macOS: source .venv/bin/activate
pip install -r backend/requirements.txt
cd backend
python -m uvicorn app.main:app --host 127.0.0.1 --port 8001 --reload
# Verify Swagger UI at http://127.0.0.1:8001/docs

# 2. Frontend (:3000) — In a second terminal
cd frontend
npm install
npm run dev
# Open Mission Control at http://localhost:3000

# 3. Optional: Boot PostgreSQL (:5432), Redis (:6379), and pgAdmin (:8080)
# Set USE_SQLITE=False in .env first
docker compose up -d
```

### 3. REST API Endpoints (`FastAPI :8001`)

| Router | Prefix | Endpoints |
|---|---|---|
| `products.py` | `/api/v1/products` | `GET /`, `GET /{product_id}`, `POST /`, `PUT /{product_id}`, `DELETE /{product_id}`, `POST /import-csv`, `POST /import-dataset`, `POST /seed-demo` |
| `pricing.py` | `/api/v1/pricing` | `GET /channel-index`, `GET /visualization`, `GET /overview`, `GET /cpi-index` |
| `alerts.py` | `/api/v1/alerts` | `GET /`, `POST /{alert_id}/resolve` |
| `scraper.py` | `/api/v1/scraper` | `POST /trigger`, `GET /status`, `GET /branch-samples` |
| `agent.py` | `/api/v1/agent` | `POST /run`, `GET /briefing`, `GET /tasks`, `GET /tasks/{task_id}`, `GET /actions`, `POST /actions/{action_id}/approve`, `POST /actions/{action_id}/reject`, `GET /config`, `POST /config`, `GET /runtime-status`, `GET /kpis` |
| `sync.py` | `/api` | `POST /sync-price/{barcode}` |

### 4. Testing, Observability & Verification

1. **Automated Backend Test Suite (`pytest`):**
   **11 test suites / 19 automated tests (`19 passed`)** partitioned into `backend/tests/unit/` (5 suites) and `backend/tests/integration/` (6 suites, including full-app `TestClient(app.main:app)` E2E coverage) using isolated SQLite in-memory fixtures (`backend/tests/conftest.py`):
   ```bash
   cd backend
   python -m pytest -v
   ```
   - **Unit (`backend/tests/unit/`):** `test_agent_decisions.py`, `test_business_kpis.py`, `test_channel_intelligence.py`, `test_ingestion_and_mapping.py`, `test_startup_bootstrap.py`
   - **Integration (`backend/tests/integration/`):** `test_agent_actions.py`, `test_alert_routes.py`, `test_demo_seed.py`, `test_full_app_endpoints.py`, `test_live_runtime.py`, `test_product_routes.py`

2. **Frontend Production Build Verification:**
   ```bash
   cd frontend
   npm run build
   ```

3. **Live Langfuse Observability & Multi-Agent E2E Audit:**
   ```bash
   # With Backend running on :8001 (run from repo root using project .venv)
   python scripts/verify_langfuse_tracing.py
   ```

4. **Standalone Utility & BI Verification Scripts (from repo root):**
   - `python scripts/test_matching_agent.py` — Verifies SKU similarity matching & scoring (`_match_score`)
   - `python scripts/export_powerbi_star_schema.py` — Exports `powerbi/data/{dim_products,fact_competitor_prices,fact_agent_actions}.csv`
   - `python scripts/generate_mock_data.py` — Regenerates the `200`-SKU catalog & `8,400`-row competitor dataset in `data/processed/`

---

## Documentation Map & Project Context

| Document | Focus |
|---|---|
| [docs/PROJECT_SPECIFICATION.md](docs/PROJECT_SPECIFICATION.md) | Complete SRS/SDD grounded 100% in source code |
| [docs/KNOWLEDGE_MAP.md](docs/KNOWLEDGE_MAP.md) | Master directory, module, and documentation index |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | System architecture and Multi-Agent pipeline |
| [docs/PRICING_AND_ANOMALY_LOGIC.md](docs/PRICING_AND_ANOMALY_LOGIC.md) | CPI formulas, `>50%` anomaly filter, and margin floors |
| [docs/GOVERNANCE_AND_OBSERVABILITY.md](docs/GOVERNANCE_AND_OBSERVABILITY.md) | HITL state machine, Langfuse tracing, and `.agent/` ADRs |
| [docs/END_TO_END_WORKFLOW.md](docs/END_TO_END_WORKFLOW.md) | Ingestion → Scrape → CPI → Agent → HITL walkthrough |
| [docs/API_AND_CODEBASE_GUIDE.md](docs/API_AND_CODEBASE_GUIDE.md) | FastAPI endpoints, SQLAlchemy schema, and React pages |
| [docs/DEPLOYMENT_AND_QA.md](docs/DEPLOYMENT_AND_QA.md) | Local quickstart, Render/Vercel deploy, and Pytest QA |
| [powerbi/README.md](powerbi/README.md) | Power BI Star Schema (`dim_products` + `fact_competitor_prices` + `fact_agent_actions`) & DAX KPIs |

### Hackathon & Work-Package Context (`AABW26-RHP3`)
Developed for **Agentic AI Build Week 2026 — Retail & Hospitality Track (Problem 3)** and structured across 6 Work Packages (`WP01` Data Ingestion & Normalization, `WP02` Hybrid Omnichannel Scraping & Anomaly Filtering, `WP03` Quantitative CPI & Margin Guardrails, `WP04` Multi-Agent Orchestration & HITL Mission Control, `WP05` Langfuse Observability, Power BI & Portfolio Assets, `WP06` Remediation & Release Sign-Off). The original pre-refactor hackathon snapshot is preserved on branch `archive/hackathon-aabw26-mvp` (and `archive/AABW26-RHP3_hackathon-snapshot`).
