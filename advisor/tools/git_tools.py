"""
advisor/tools/git_tools.py

Tools de solo lectura sobre el repositorio Git. El agente puede CONSULTAR
el estado del código, nunca modificarlo — no hay ningún tool de escritura
(commit, push, reset, etc.) expuesto aquí a propósito.
"""

import subprocess
from pathlib import Path

from agents import function_tool

PROJECT_ROOT = Path(__file__).resolve().parents[2]
MAX_LOG_ENTRIES = 15


def _run_git(args: list[str]) -> str:
    """Ejecuta un subcomando git fijo (nunca texto libre del usuario)."""
    try:
        result = subprocess.run(
            ["git", *args],
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
            timeout=5,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        return f"ERROR: no se pudo ejecutar git: {exc}"

    if result.returncode != 0:
        return f"ERROR: git falló: {result.stderr.strip()}"

    return result.stdout.strip() or "(sin salida)"


def _git_log_impl(limit: int = 10) -> str:
    limit = max(1, min(limit, MAX_LOG_ENTRIES))  # acotado, nunca ilimitado
    return _run_git(["log", f"-{limit}", "--oneline", "--decorate"])


def _git_status_impl() -> str:
    branch = _run_git(["branch", "--show-current"])
    changes = _run_git(["status", "--short"])
    return f"Rama actual: {branch}\nCambios sin commitear:\n{changes}"


@function_tool
def git_log(limit: int = 10) -> str:
    """Muestra los últimos commits (hash corto + mensaje). Úsalo para saber
    qué se ha implementado REALMENTE en código, no solo lo documentado."""
    return _git_log_impl(limit)


@function_tool
def git_status() -> str:
    """Muestra la rama actual y los archivos modificados sin commitear.
    Úsalo para saber si hay trabajo en curso no confirmado."""
    return _git_status_impl()