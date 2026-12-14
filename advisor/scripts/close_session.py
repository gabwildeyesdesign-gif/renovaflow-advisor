"""
advisor/scripts/close_session.py
"""

import asyncio
from datetime import date
from pathlib import Path

from agents import Runner
from advisor.agent import renovaflow_advisor
from advisor.memory.session_manager import build_session, PROJECT_ROOT

CHANGELOG_PATH = PROJECT_ROOT / "docs" / "CHANGELOG.md"

SUMMARY_PROMPT = (
    "Resume esta sesión de trabajo en máximo 5 líneas, en formato de lista: "
    "decisiones tomadas, tareas/archivos tocados, y qué queda pendiente. "
    "No repitas todo el historial, solo lo esencial para retomarlo otro día."
)


async def main():
    session = build_session()
    result = await Runner.run(renovaflow_advisor, SUMMARY_PROMPT, session=session)
    summary = result.final_output.strip()

    entry = f"\n## {date.today().isoformat()} — {session.session_id}\n\n{summary}\n"

    if not CHANGELOG_PATH.exists():
        CHANGELOG_PATH.write_text("# RenovaFlow — Changelog de sesiones\n", encoding="utf-8")

    with CHANGELOG_PATH.open("a", encoding="utf-8") as f:
        f.write(entry)

    print("Resumen añadido a docs/CHANGELOG.md:\n")
    print(summary)


if __name__ == "__main__":
    asyncio.run(main())