# ADR-001: Hybrid Multi-Agent Pricing Architecture with Deterministic Guardrails & HITL

- **Status:** Accepted
- **Project:** `guardian-pricing-os` (`AABW26-RHP3`)

## Context
Autonomous retail repricing carries severe financial risk if an LLM hallucinates a price below cost, misinterprets promotional bundles, or reacts to scraped data anomalies. Conversely, rigid rule-only engines lack the contextual reasoning needed to weigh channel competitiveness, stockouts, and category strategy.

## Decision
GUARDIAN implements a **Hybrid Multi-Agent Workflow (`Perceive -> Reason -> Act -> Verify`)** orchestrated via `AgentOrchestrator` (`backend/app/agents/orchestrator/agent_orchestrator.py`):
1. **Perceive (`MarketObserverAgent`):** Ingests omnichannel competitor prices, normalizes net prices after vouchers/discounts, and flags statistical anomalies.
2. **Reason & Guard (`MarginGuardianAgent`):** Applies deterministic financial guardrails (`min_margin` floor, cost protection, severe undercut detection) before any price recommendation is surfaced.
3. **Act (`SupplierNegotiatorAgent` / Recommendation Engine):** Generates structured pricing proposals or supplier negotiation briefs when competitor undercuts breach margin floors.
4. **Verify (Human-in-the-Loop):** All price-change recommendations enter a `PENDING` state in `AgentAction` and require explicit category-manager `APPROVE` or `REJECT` actions via Mission Control (`backend/app/routes/agent.py`) before recalculating CPI and updating catalog prices.

## Consequences
- Zero unconstrained LLM price overwrites in production.
- Full auditability via `AgentTask`, `AgentAction`, and Langfuse tracing.
- Deterministic unit-testable margin floors independent of LLM availability.

