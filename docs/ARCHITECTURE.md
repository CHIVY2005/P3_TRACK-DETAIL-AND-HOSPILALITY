# System Architecture — Guardian Pricing OS (`AABW26-RHP3`)

## 1. High-Level Architecture

```text
React + Vite Mission Control (frontend/src/)
        │  REST /api/v1/*
        ▼
FastAPI Backend (backend/app/main.py)
  ├── Routes: products, pricing, alerts, scraper, agent, sync
  ├── Hybrid Scraper: Hasaki/Pharmacity Public API + Apify/Playwright + Fallback
  ├── Services: data_quality, cpi_calculator, business_kpis, channel_intelligence, demo_seed
  ├── Multi-Agent Orchestrator: MarketObserver -> MarginGuardian -> SupplierNegotiator
  └── Persistence: SQLAlchemy (SQLite local / PostgreSQL production)
```

## 2. Multi-Agent Pipeline (`Perceive -> Reason -> Act -> Verify`)

1. **Perceive (`MarketObserverAgent`):** Gathers omnichannel competitor prices across 6 channels (`Shopee`, `Lazada`, `TikTok Shop`, `GrabMart`, `Hasaki`, `Pharmacity`), normalizes net price after vouchers, and filters `>50%` anomalies.
2. **Reason (`MarginGuardianAgent`):** Evaluates CPI deviations (`±10%`), severe undercuts (`>20%`), and enforces the deterministic minimum gross margin floor (`min_margin = 0.15` default).
3. **Act (`SupplierNegotiatorAgent` / Recommendation Engine):** Produces repricing proposals or supplier negotiation actions.
4. **Verify (HITL):** Persists `AgentAction` records in `PENDING` state for category-manager `APPROVE` / `REJECT` in Mission Control.

See [.agent/architecture/ADR-001-hybrid-agentic-pricing.md](../.agent/architecture/ADR-001-hybrid-agentic-pricing.md) and [.agent/architecture/ADR-002-defensive-scraping.md](../.agent/architecture/ADR-002-defensive-scraping.md) for formal architectural decisions.

