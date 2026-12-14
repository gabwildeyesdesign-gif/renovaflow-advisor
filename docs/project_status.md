# RenovaFlow — Project Status

## Current phase

TFM delivered — phase N0 complete

## Current objective

Maintain the RenovaFlow Advisor and work through the roadmap in its README.

## TFM implementation status

| Component | Status |
|---|---|
| Phase N0 | Completed on 29 November 2026 — supervised pilot |
| n8n (11 workflows) | Implemented |
| FastAPI backend with MCP server (same process) | Implemented |
| Supabase (PostgreSQL) | Implemented |
| Two AI agents (gpt-5.4-mini) | Implemented |
| Gmail, Google Calendar, Telegram | Implemented |
| Phase N1 — detailed quote and its follow-up | Not implemented |
| Phase N2 — supplier invoices (subject to its business case) | Not implemented |
| RenovaFlow Advisor | Implemented |

## Completed

- TFM system (https://github.com/gabwildeyesdesign-gif/tfm-reformas): phase N0 completed on 29 November 2026; it runs as a supervised pilot.
- N0 stack: 11 n8n workflows, FastAPI backend with an MCP server in the same process, Supabase (PostgreSQL), two agents using gpt-5.4-mini, and Gmail, Google Calendar and Telegram integrations.
- RenovaFlow Advisor implemented (see section 24 of `docs/context/TFM_CONTEXT.md`).

## Next phases (not implemented)

- N1: detailed quote and its follow-up.
- N2: supplier invoices, subject to its business case.

## Current task

Maintain the RenovaFlow Advisor.

## Next task

Work through the "Known limitations / roadmap" section of the Advisor's README.

## Blockers

None

## Important rules

- Do not invent project decisions.
- Do not silently change architecture.
- Do not introduce unnecessary technologies.
- Do not use RAG for dynamic operational data.
- Do not use LLMs for deterministic financial calculations.
- Prefer APIs over RPA.
- Use human approval for critical decisions.
