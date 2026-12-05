# Python & React Coding Standards — Guardian Pricing OS (`AABW26-RHP3`)

## Backend (Python / FastAPI / SQLAlchemy)
1. **EAN-13 Barcode Preservation:** Always read and store barcodes as strings (`dtype=str` in pandas, `str` in `csv.DictReader` / Pydantic, `String` in SQLAlchemy) to prevent stripping leading zeros or scientific-notation corruption.
2. **Schema Validation:** All API request/response payloads must be typed with Pydantic v2 models in `backend/app/schemas.py`, and configuration settings must use `BaseSettings` in `backend/app/config.py`.
3. **Router Registration:** Register new API endpoints under `backend/app/routes/` and mount them in `backend/app/main.py` under `settings.API_V1_STR` (`/api/v1`).
4. **Testing:**
   - Place unit tests in `backend/tests/unit/` and API/DB integration tests in `backend/tests/integration/`.
   - Run `pytest` inside `backend/` before committing any backend change.

## Frontend (React / Vite)
1. Keep components modular inside `frontend/src/pages/` and shared API clients in `frontend/src/api.js`.
2. Preserve `dataCache.js` caching semantics and avoid breaking `/api/v1` contract expectations.

