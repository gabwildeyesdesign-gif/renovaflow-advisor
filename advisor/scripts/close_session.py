"""
advisor/scripts/close_session.py

Ejecutar al terminar una fase de trabajo:
  python -m advisor.scripts.close_session

Hace dos cosas:
1. Pide al Advisor un resumen de la sesión actual y lo AÑADE automáticamente
   a docs/CHANGELOG.md (bajo riesgo, es solo un registro de actividad).
2. Pide al Advisor una PROPUESTA de actualización para project_status.md,
   te la muestra, y te deja pegarla tú mismo si estás de acuerdo. Nunca
   escribe project_status.md automáticamente — ese archivo es el que el
   agente lee en cada conversación futura, así que cualquier alucinación
   ahí se heredaría en todas las fases siguientes.
"""

import asyncio
import os
import sys
from datetime import date
from dotenv import load_dotenv

load_dotenv()
os.environ["OPENAI_AGENTS_DISABLE_TRACING"] = "true"

from agents import Runner
from advisor.agent import renovaflow_advisor
from advisor.memory.session_manager import build_session, PROJECT_ROOT

CHANGELOG_PATH = PROJECT_ROOT / "docs" / "CHANGELOG.md"

SUMMARY_PROMPT = (
    "Resume esta sesión de trabajo en máximo 5 líneas, en formato de lista: "
    "decisiones tomadas, tareas/archivos tocados, y qué queda pendiente. "
    "No repitas todo el historial, solo lo esencial para retomarlo otro día."
)

STATUS_DRAFT_PROMPT = (
    "Basándote en esta sesión, propón (sin escribir nada todavía, solo el "
    "texto) una actualización breve para las secciones 'Current task', "
    "'Next task' y, si aplica, una línea nueva para 'Completed' de "
    "project_status.md. Si no hay avance claro que justifique cambiar de "
    "fase o tarea, dilo explícitamente y no propongas ningún cambio."
)


def _append_changelog(session_id: str, summary: str) -> None:
    entry = f"\n## {date.today().isoformat()} — {session_id}\n\n{summary}\n"

    if not CHANGELOG_PATH.exists():
        CHANGELOG_PATH.write_text(
            "# RenovaFlow — Changelog de sesiones\n", encoding="utf-8"
        )

    with CHANGELOG_PATH.open("a", encoding="utf-8") as f:
        f.write(entry)


def _print_error(what_failed: str, exc: Exception, consequence: str) -> None:
    print(f"\nAdvisor error: {what_failed}")
    print(f"Motivo: {exc}")
    print(f"{consequence}\n")


async def main() -> int:
    if not os.getenv("OPENAI_API_KEY", "").strip():
        print("\nAdvisor error: OPENAI_API_KEY no está configurada.")
        print("Crea el archivo .env (cp .env.example .env) y escribe tu clave.")
        print("No se ha escrito nada en docs/CHANGELOG.md.\n")
        return 1

    session = build_session()

    # 1. Resumen -> se escribe solo, en CHANGELOG.md (bajo riesgo)
    try:
        summary_result = await Runner.run(renovaflow_advisor, SUMMARY_PROMPT, session=session)
    except Exception as exc:  # API, red, modelo o clave
        _print_error(
            "no se pudo generar el resumen de la sesión.",
            exc,
            "No se ha escrito nada en docs/CHANGELOG.md.",
        )
        return 1

    summary = str(summary_result.final_output).strip()
    _append_changelog(session.session_id, summary)

    print("Resumen añadido a docs/CHANGELOG.md:\n")
    print(summary)

    # 2. Propuesta para project_status.md -> NUNCA se escribe sola
    try:
        draft_result = await Runner.run(renovaflow_advisor, STATUS_DRAFT_PROMPT, session=session)
    except Exception as exc:
        _print_error(
            "no se pudo generar la propuesta para project_status.md.",
            exc,
            "El resumen SÍ se guardó en docs/CHANGELOG.md.",
        )
        return 1

    draft = str(draft_result.final_output).strip()

    print("\n--- Propuesta de actualización de project_status.md ---\n")
    print(draft)
    print("\n---------------------------------------------------------")
    print("Revisa lo anterior y, si estás de acuerdo, ábrelo y pégalo tú")
    print("mismo en docs/project_status.md. Este script no lo modifica.\n")
    return 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))