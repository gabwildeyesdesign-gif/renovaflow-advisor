# RenovaFlow — Project Status

## Current phase

Phase 0 — RenovaFlow Advisor setup.

## Current objective

Build the RenovaFlow Advisor Agent in Python with persistent project context and project-state awareness.

## TFM implementation status

| Component | Status |
|---|---|
| Architecture | Defined |
| PostgreSQL / Supabase | Not implemented |
| SQLAlchemy | Not implemented |
| Pydantic | Not implemented |
| Alembic | Not implemented |
| Synthetic data generator | Not implemented |
| Tests | Not implemented |
| FastAPI | Not implemented |
| n8n | Installed locally |
| UiPath | Installed locally |
| OpenAI Advisor | Basic prototype working |
| Claude Code | Installed / configuration pending |

## Completed

- TFM architecture defined.
- Lead-to-Quote-to-Appointment defined as MVP.
- PostgreSQL/Supabase selected.
- LLM/FastAPI responsibilities separated.
- RAG boundaries defined.
- MCP role defined.
- Basic RenovaFlow Advisor prototype created.

## Current task

Build the Advisor project-memory foundation.

## Next task

Add project documentation tools to the Advisor.

## Blockers

None currently known.

## Important rules

- Do not invent project decisions.
- Do not silently change architecture.
- Do not introduce unnecessary technologies.
- Do not use RAG for dynamic operational data.
- Do not use LLMs for deterministic financial calculations.
- Prefer APIs over RPA.
- Use human approval for critical decisions.