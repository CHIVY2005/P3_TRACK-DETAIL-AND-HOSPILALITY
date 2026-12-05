# Governance & Observability — Guardian Pricing OS (`AABW26-RHP3`)

## 1. Human-in-the-Loop (HITL) Governance
- Every automated pricing recommendation is written to `AgentAction` with status `PENDING`.
- Category managers review proposals in Mission Control (`frontend/src/pages/AgentWorkspace.jsx`) and trigger `APPROVE` or `REJECT` via `backend/app/routes/agent.py`.
- Approved actions update `Product.guardian_price` and trigger CPI recalculation; rejected actions are logged for auditability.

## 2. Observability & Tracing
- **Langfuse Tracing:** `AgentOrchestrator` and `runtime_support.py` emit trace IDs and URLs tracked in process-local runtime memory and exposed via `/api/v1/agent/runtime-status` (with execution logs persisted on `AgentTask`).
- **Verification Script:** Run `python scripts/verify_langfuse_tracing.py` against a running backend to verify end-to-end trace emission.

## 3. Repository Engineering Governance
- Architectural Decision Records: `.agent/architecture/`
- Coding Standards: `.agent/coding_standards/PYTHON_AND_REACT_STANDARDS.md`
- Workspace Rules: `AGENTS.md`

