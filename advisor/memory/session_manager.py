"""
advisor/memory/session_manager.py

La memoria "larga" del proyecto vive en project_status.md / CLAUDE.md / Git,
no en el historial de chat. Este módulo evita que el historial de SQLite
crezca sin control:

1. get_current_session_id() liga el session_id a la fase actual del
   proyecto, así que al avanzar de fase en project_status.md, el Advisor
   arranca una conversación nueva automáticamente.
2. WindowedSQLiteSession limita cuántos turnos se reinyectan al modelo,
   como red de seguridad si una misma fase se alarga mucho.
"""

from __future__ import annotations

import re
import unicodedata
from pathlib import Path

from agents import SQLiteSession

PROJECT_ROOT = Path(__file__).resolve().parents[2]
STATUS_FILE_PATH = PROJECT_ROOT / "docs" / "project_status.md"
DB_PATH = Path(__file__).resolve().parent / "renovaflow_advisor.db"

DEFAULT_PHASE_SLUG = "sin_fase"


def _slugify(text: str) -> str:
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    text = text.lower()
    text = re.sub(r"[^a-z0-9]+", "_", text).strip("_")
    return text or DEFAULT_PHASE_SLUG


def _read_current_phase() -> str:
    """Lee la primera línea no vacía bajo '## Current phase'."""
    if not STATUS_FILE_PATH.exists():
        return DEFAULT_PHASE_SLUG

    lines = STATUS_FILE_PATH.read_text(encoding="utf-8").splitlines()

    for index, line in enumerate(lines):
        if line.strip() == "## Current phase":
            for next_line in lines[index + 1:]:
                stripped = next_line.strip()
                if stripped:
                    return stripped
            break

    return DEFAULT_PHASE_SLUG


def get_current_session_id() -> str:
    phase = _read_current_phase()
    return f"renovaflow_advisor__{_slugify(phase)}"


class WindowedSQLiteSession(SQLiteSession):
    """
    Sigue guardando TODO en disco (para auditoría/histórico), pero solo
    reinyecta los últimos `max_items` items como contexto al modelo.
    """

    def __init__(self, *args, max_items: int = 30, **kwargs):
        super().__init__(*args, **kwargs)
        self.max_items = max_items

    async def get_items(self, limit: int | None = None):
        items = await super().get_items(limit=limit)
        return items[-self.max_items:] if len(items) > self.max_items else items


def build_session() -> WindowedSQLiteSession:
    return WindowedSQLiteSession(
        get_current_session_id(),
        str(DB_PATH),
        max_items=30,  # ~15 intercambios usuario/agente
    )