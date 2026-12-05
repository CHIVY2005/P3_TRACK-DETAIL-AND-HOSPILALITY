# Deployment & QA Guide — Guardian Pricing OS (`AABW26-RHP3`)

## 1. Local Development Quickstart
- **Backend + Frontend:** Run `./start.sh` (starts FastAPI on port `8001` and Vite on port `3000`).
- **Auto-Seeding:** In `development` / `demo` / `local` / `test` environments (`AUTO_SEED_DEMO=True`), `startup_bootstrap.py` seeds from `data/processed/sku_master.csv` and `data/processed/competitor_mock.csv` when the database is empty.

## 2. Cloud Deployment
- **Backend:** Configured via `render.yaml` and `backend/requirements.render.txt` (`USE_SQLITE: "true"` default for zero-config demo, with optional PostgreSQL via `DATABASE_URL` and `USE_SQLITE=False`).
- **Frontend:** Configured via `frontend/vercel.json` and `netlify.toml`.

## 3. Quality Assurance (`pytest`)
Tests are partitioned into `backend/tests/unit/` and `backend/tests/integration/` with shared fixtures in `backend/tests/conftest.py` and configuration in `backend/pytest.ini`.

```bash
cd backend
python -m pytest
```

