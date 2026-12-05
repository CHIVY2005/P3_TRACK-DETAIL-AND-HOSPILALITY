# AGENTS.md — Workspace Governance for `guardian-pricing-os` (`AABW26-RHP3`)

## 1. Repository Boundaries
- **Backend Runtime (`backend/app/`):** FastAPI application (`agents/`, `services/`, `scraper/`, `routes/`, `db/`). Do NOT rename or restructure internal Python package paths without updating all imports and tests.
- **Frontend (`frontend/src/`):** React + Vite Mission Control UI (`pages/`, `App.jsx`, `api.js`, `dataCache.js`, `index.css`).
- **Data Lifecycle (`data/`):**
  - `data/raw/` — immutable raw scraper JSON dumps.
  - `data/processed/` — normalized datasets (`sku_master.csv`, `competitor_mock.csv`, `five_sku_dataset.json`).
  - `data/metadata/` — channel coverage & inventory (`channel_inventory.csv`).
- **Configs (`configs/`):** Centralized YAML rules (`pricing_rules.yaml`, `channels.yaml`) mirrored with `backend/app/config.py` and `backend/data/config.json`.
- **Governance (`.agent/`):** Architecture Decision Records (`ADR-*`), coding standards, and system spec capsule.
- **Tests (`backend/tests/`):** Partitioned into `unit/` and `integration/` with shared fixtures in `backend/tests/conftest.py`.

## 2. Engineering Rules
1. Always preserve EAN-13 barcodes as strings (`dtype=str` / `str`).
2. Never bypass `MarginGuardianAgent` deterministic margin floors (`min_margin`) or HITL approval gates (`PENDING` -> `APPROVE`/`REJECT`).
3. Run `pytest` inside `backend/` after any backend, data-path, or config change.
4. Use Conventional Commits with project tag `[AABW26-RHP3]` when relevant (e.g., `feat(pricing): ...`, `fix(scraper): ...`, `refactor(workspace): ...`).

