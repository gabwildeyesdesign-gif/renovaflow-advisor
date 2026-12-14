# RenovaFlow Advisor

A small AI decision-support agent with persistent project memory, built in Python with the [OpenAI Agents SDK](https://openai.github.io/openai-agents-python/).

I built it to support my work on my Master's thesis (TFM), **RenovaFlow**, an automation system for a fictitious renovation company: <https://github.com/gabwildeyesdesign-gif/tfm-reformas>.

**This repository is the support agent, not the TFM system itself.** It answers questions about the project (architecture, decisions, current status, next steps) using the project documentation as its source of truth, and it keeps the conversation between sessions.

## How it works

```mermaid
flowchart LR
    U[User in terminal] --> M[advisor/main.py<br/>Rich console]
    M --> R[Runner.run]
    R --> A[Agent<br/>RenovaFlow Advisor]
    A -->|tool calls| T1[search_project<br/>read_project_file<br/>get_project_status]
    A -->|tool calls| T2[git_log<br/>git_status]
    T1 --> D[(docs/*.md<br/>project memory)]
    T2 --> G[(Git repository<br/>read-only)]
    R <-->|last 30 items| S[(SQLite session<br/>one per project phase)]
```

- **Agent** (`advisor/agent.py`): an `Agent` with long instructions that tell it to treat the repository documentation as the source of truth, to separate documented facts from its own recommendations, and to avoid inventing decisions or expanding scope. The model is read from `OPENAI_MODEL` (default `gpt-5.6-luna`).
- **Runner** (`advisor/main.py`): a terminal chat loop. Each message is sent with `Runner.run(agent, prompt, session=session)`. The console also shows a project status panel parsed from `docs/project_status.md` and the token usage of each call. Commands: `/status`, `/help`, `/clear`, `/exit`.
- **Tools** (all read-only):

  | Tool | What it does |
  |---|---|
  | `search_project(query)` | Case-insensitive text search over the Markdown files in `docs/`; returns up to 5 matching sections. |
  | `read_project_file(path)` | Returns a whole document. Only paths inside `docs/` are allowed (path traversal is blocked). Missing, empty or non-UTF-8 files return an explicit `ERROR:` / `WARNING:` message. |
  | `get_project_status()` | Extracts phase, current task, next task and blockers from `docs/project_status.md`. |
  | `git_log(limit)` | Last commits (max 15), to compare documentation with what is actually implemented. |
  | `git_status()` | Current branch and uncommitted changes. |

- **Document memory** (`docs/`): the project context, status, changelog and decision records. This is what the agent treats as authoritative.
- **Conversation memory** (`advisor/memory/session_manager.py`): a `SQLiteSession` configured with the SDK's native `SessionSettings(limit=30)`: the full conversation is stored on disk, but only the **last 30 items** are sent back to the model on each call. The session ID is derived from the current phase in `docs/project_status.md`, so moving to a new phase starts a new conversation.
- **Closing a work session** (`advisor/scripts/close_session.py`): asks the agent for a short summary and appends it to `docs/CHANGELOG.md`, then prints a *proposed* update for `project_status.md`. It never writes `project_status.md` itself; that stays a human decision.

Tracing to the OpenAI dashboard is disabled in code (`OPENAI_AGENTS_DISABLE_TRACING=true`).

## Project structure

```
advisor/
  agent.py                  # Agent definition (instructions, model, tools)
  main.py                   # Entry point: terminal console
  memory/session_manager.py # Windowed SQLite session, one per phase
  scripts/close_session.py  # Session summary -> CHANGELOG.md
  tools/project_tools.py    # Documentation tools
  tools/git_tools.py        # Read-only Git tools
docs/                       # Project memory read by the agent
tests/                      # pytest tests for the documentation tools
```

## Installation

Requirements: Python 3.12, Git, and an OpenAI API key.

```bash
git clone https://github.com/gabwildeyesdesign-gif/renovaflow-advisor.git
cd renovaflow-advisor
```

**Option A — with [uv](https://docs.astral.sh/uv/)** (uses `uv.lock`):

```bash
uv sync
```

**Option B — with pip:**

```bash
python -m venv .venv
source .venv/Scripts/activate      # Windows (Git Bash)
# source .venv/bin/activate        # macOS / Linux
pip install -r requirements.txt
```

Then create your `.env` from the example and add your key:

```bash
cp .env.example .env
# edit .env and set OPENAI_API_KEY (and optionally OPENAI_MODEL)
```

## Usage

Run from the repository root (the code uses package imports):

```bash
python -m advisor.main             # or: uv run python -m advisor.main
```

At the end of a work session:

```bash
python -m advisor.scripts.close_session
```

Both commands stop with a clear message if `OPENAI_API_KEY` is not set. If the API call fails, the console shows the error and keeps running; `close_session` reports what was (or was not) written and exits with code 1.

To point the agent at your own project, replace the Markdown files in `docs/`. `docs/project_status.md` should keep the `## Current phase`, `## Current task`, `## Next task` and `## Blockers` headings, which the status tool and the console read.

## Tests

The tests cover the documentation tools and the session window (using an in-memory SQLite database). They make **no API calls**.

```bash
pip install -r requirements.txt -r requirements-dev.txt
python -m pytest                   # or: uv run pytest
```

## Known limitations / roadmap

### Known limitations

- **Token cost still grows within the window.** Only the last 30 session items are sent, but an "item" is not a full exchange: tool calls and tool outputs count as items too, so 30 items can be far fewer than 15 question/answer pairs. Anything older than the window is not seen by the model, and there is no summarisation.
- **The SQLite history is never pruned.** Every message is kept on disk; the window only limits what is sent to the model.
- **New phase, new conversation.** Changing `## Current phase` in `project_status.md` starts a fresh session; earlier context is only available through the documents.
- **Search is plain text matching**, not semantic search. A question phrased with different words than the documents may find nothing.
- **Single user, terminal only.** No web interface, no authentication.
- **Answers depend on the documentation being up to date.** The agent cannot verify anything that is not written in `docs/` or visible in Git.
- **Python 3.12 only** (`requires-python = ">=3.12,<3.13"`).
- **The window may split a tool call from its output (not verified).** The 30-item limit counts items, so the oldest item kept could be a tool output whose matching tool call was cut off. The SDK has logic to drop orphaned tool calls, but I have not verified that it covers this case.
- **The agent can treat its own summaries as facts.** `close_session` writes AI-generated summaries to `docs/CHANGELOG.md`, and `docs/` is what the agent considers authoritative. A wrong summary could later be read back as a documented fact.

### Roadmap (not implemented yet)

- [ ] `advisor/config.py` with all paths (project root, `docs/`, `project_status.md`, database), which are currently defined in four files.
- [ ] A single reader for `project_status.md` (today it is parsed separately in `main.py`, `session_manager.py` and `project_tools.py`).
- [ ] Load `.env`, disable tracing and check the API key in one place, instead of in each entry point.
- [ ] Keep AI-generated session summaries apart from the authoritative documents (or mark them clearly), so the agent does not treat them as decisions.
- [ ] More tests without API calls: `_slugify` and the phase-based session ID, the Git tools on a temporary repository, `main.parse_status` and `status_color`, and `close_session._append_changelog` with a temporary file.

## License

[MIT](LICENSE) © 2026 Gabriela Gomez Martin
