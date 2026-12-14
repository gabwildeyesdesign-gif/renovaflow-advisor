from __future__ import annotations

import asyncio
import os
import re
from pathlib import Path

from dotenv import load_dotenv
from rich import box
from rich.console import Console, Group
from rich.markdown import Markdown
from rich.panel import Panel
from rich.prompt import Prompt
from rich.rule import Rule
from rich.table import Table

load_dotenv()
os.environ["OPENAI_AGENTS_DISABLE_TRACING"] = "true"

from agents import Runner
from advisor.agent import renovaflow_advisor
from advisor.memory.session_manager import build_session


# -----------------------------------------------------------------------------
# RenovaFlow Advisor — presentation layer
# -----------------------------------------------------------------------------
# The visual interface intentionally lives only in main.py. The agent, tools,
# SQLite memory and project documentation remain unchanged.

CONSOLE = Console(highlight=False, soft_wrap=True)
PROJECT_ROOT = Path(__file__).resolve().parents[1]
STATUS_FILE = PROJECT_ROOT / "docs" / "project_status.md"

APP_TITLE = "RenovaFlow Advisor"
APP_SUBTITLE = "AI Systems Architect · TFM Technical Mentor"
VERSION = "Prototype · Phase 0"


# Rich markup uses square brackets, so escape values coming from files/user data.
def escape_markup(value: str) -> str:
    return value.replace("[", "\\[").replace("]", "\\]")


def read_status_document() -> str:
    """Return the raw project status document, or a safe fallback."""
    try:
        return STATUS_FILE.read_text(encoding="utf-8")
    except OSError as exc:
        return f"ERROR: Could not read project status: {exc}"


def parse_status() -> dict[str, object]:
    """Parse the small, stable Markdown structure used by project_status.md."""
    text = read_status_document()
    lines = text.splitlines()

    data: dict[str, object] = {
        "phase": "Not documented",
        "objective": "Not documented",
        "current_task": "Not documented",
        "next_task": "Not documented",
        "blockers": "Not documented",
        "components": [],
    }

    section_map = {
        "Current phase": "phase",
        "Current objective": "objective",
        "Current task": "current_task",
        "Next task": "next_task",
        "Blockers": "blockers",
    }

    current_section: str | None = None
    in_components_table = False

    for line in lines:
        heading = re.match(r"^##\s+(.+?)\s*$", line)
        if heading:
            current_section = section_map.get(heading.group(1).strip())
            in_components_table = heading.group(1).strip() == "TFM implementation status"
            continue

        if in_components_table and line.startswith("|"):
            cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
            if len(cells) >= 2 and cells[0] not in {"Component", "---"} and not set(cells[0]) <= {"-"}:
                if not (len(cells) >= 2 and set(cells[1]) <= {"-", ":"}):
                    cast_components = data["components"]
                    if isinstance(cast_components, list):
                        cast_components.append((cells[0], cells[1]))
            continue

        if current_section and line.strip() and not line.startswith("#"):
            data[current_section] = line.strip()
            current_section = None

    return data


def status_color(status: str) -> str:
    normalized = status.casefold()
    if any(token in normalized for token in ("not implemented", "block", "error")):
        return "red"
    if any(token in normalized for token in ("pending", "configuration", "todo")):
        return "yellow"
    if any(token in normalized for token in ("defined", "implemented", "installed", "working", "complete", "completed")):
        return "green"
    return "white"


def status_icon(status: str) -> str:
    normalized = status.casefold()
    if any(token in normalized for token in ("not implemented", "block", "error")):
        return "!"
    if any(token in normalized for token in ("pending", "configuration", "todo")):
        return "○"
    if any(token in normalized for token in ("defined", "implemented", "installed", "working", "complete", "completed")):
        return "✓"
    return "•"


def build_header() -> Panel:
    title = f"[bold bright_white]{APP_TITLE}[/bold bright_white]"
    subtitle = f"[cyan]{APP_SUBTITLE}[/cyan]"
    body = Group(title, subtitle, "", f"[dim]{VERSION}[/dim]")
    return Panel(
        body,
        box=box.ROUNDED,
        border_style="cyan",
        padding=(1, 3),
    )


def build_status_panel(data: dict[str, object]) -> Panel:
    phase = escape_markup(str(data["phase"]))
    objective = escape_markup(str(data["objective"]))
    current_task = escape_markup(str(data["current_task"]))
    next_task = escape_markup(str(data["next_task"]))
    blockers = escape_markup(str(data["blockers"]))

    components = data.get("components", [])
    table = Table(box=None, expand=True, padding=(0, 1))
    table.add_column("Component", style="white", no_wrap=True)
    table.add_column("Status", justify="right")

    if isinstance(components, list):
        for name, value in components:
            color = status_color(value)
            icon = status_icon(value)
            table.add_row(
                escape_markup(name),
                f"[{color}]{icon} {escape_markup(value)}[/{color}]",
            )

    overview = Table(box=None, expand=True, padding=(0, 1))
    overview.add_column("", style="cyan", width=14, no_wrap=True)
    overview.add_column("", style="white")
    overview.add_row("Phase", f"[bold]{phase}[/bold]")
    overview.add_row("Objective", objective)
    overview.add_row("Current task", current_task)
    overview.add_row("Next task", next_task)
    blocker_style = "green" if blockers.casefold() in {"none", "none currently known", "not documented"} else "yellow"
    overview.add_row("Blockers", f"[{blocker_style}]{blockers}[/{blocker_style}]")

    body = Group(overview, Rule(style="dim"), table)
    return Panel(
        body,
        title="[bold cyan]PROJECT STATUS[/bold cyan]",
        title_align="left",
        box=box.ROUNDED,
        border_style="blue",
        padding=(1, 1),
    )


def show_welcome() -> None:
    CONSOLE.clear()
    CONSOLE.print(build_header())
    CONSOLE.print()
    CONSOLE.print(build_status_panel(parse_status()))
    CONSOLE.print()
    CONSOLE.print(
        Panel(
            "[bold]Ask me anything about the TFM, architecture, implementation or next steps.[/bold]\n\n"
            "[dim]Commands:[/dim]  [cyan]/status[/cyan]  [cyan]/help[/cyan]  [cyan]/clear[/cyan]  [cyan]/exit[/cyan]",
            title="[bold white]Advisor Console[/bold white]",
            box=box.ROUNDED,
            border_style="bright_black",
            padding=(1, 2),
        )
    )
    CONSOLE.print()


def show_help() -> None:
    commands = Table(box=box.SIMPLE, expand=False, padding=(0, 2))
    commands.add_column("Command", style="cyan", no_wrap=True)
    commands.add_column("Action", style="white")
    commands.add_row("/status", "Refresh the project dashboard")
    commands.add_row("/help", "Show available commands")
    commands.add_row("/clear", "Clear the terminal")
    commands.add_row("/exit", "Close the Advisor")

    CONSOLE.print(
        Panel(
            commands,
            title="[bold cyan]COMMANDS[/bold cyan]",
            title_align="left",
            box=box.ROUNDED,
            border_style="blue",
        )
    )


def print_user_message(message: str) -> None:
    CONSOLE.print()
    CONSOLE.print(
        Panel(
            Markdown(message),
            title="[bold white]YOU[/bold white]",
            title_align="left",
            box=box.ROUNDED,
            border_style="bright_black",
            padding=(1, 2),
        )
    )


def print_advisor_message(message: str) -> None:
    CONSOLE.print()
    CONSOLE.print(
        Panel(
            Markdown(message),
            title="[bold cyan]RENOVAFLOW ADVISOR[/bold cyan]",
            title_align="left",
            box=box.ROUNDED,
            border_style="cyan",
            padding=(1, 2),
        )
    )


def print_usage(result) -> None:
    usage = getattr(result, "usage", None)
    if usage is None:
        return

    input_tokens = getattr(usage, "input_tokens", 0)
    output_tokens = getattr(usage, "output_tokens", 0)
    total = input_tokens + output_tokens

    CONSOLE.print(
        f"[dim]tokens · input {input_tokens:,} · output {output_tokens:,} · total {total:,}[/dim]",
        justify="right",
    )


async def run_turn(session, user_prompt: str) -> None:
    print_user_message(user_prompt)

    with CONSOLE.status(
        "[cyan]Advisor is thinking…[/cyan]",
        spinner="dots",
        spinner_style="cyan",
    ):
        try:
            result = await Runner.run(
                renovaflow_advisor,
                user_prompt,
                session=session,
            )
        except Exception as exc:  # Keep the demo UI alive after an API/runtime error.
            CONSOLE.print(
                Panel(
                    f"[bold red]Advisor error[/bold red]\n\n{escape_markup(str(exc))}",
                    box=box.ROUNDED,
                    border_style="red",
                )
            )
            return

    print_advisor_message(str(result.final_output))
    print_usage(result)


def prompt_user() -> str:
    return Prompt.ask("[bold cyan]You[/bold cyan]").strip()


def api_key_is_configured() -> bool:
    return bool(os.getenv("OPENAI_API_KEY", "").strip())


def show_missing_api_key() -> None:
    CONSOLE.print(
        Panel(
            "[bold red]OPENAI_API_KEY is not set[/bold red]\n\n"
            "Create a [cyan].env[/cyan] file in the project root with your key:\n\n"
            "  [cyan]cp .env.example .env[/cyan]\n\n"
            "then edit [cyan].env[/cyan] and set [cyan]OPENAI_API_KEY[/cyan].",
            box=box.ROUNDED,
            border_style="red",
        )
    )


async def main() -> None:
    if not api_key_is_configured():
        show_missing_api_key()
        return

    session = build_session()
    show_welcome()

    while True:
        try:
            user_prompt = prompt_user()
        except (EOFError, KeyboardInterrupt):
            CONSOLE.print("\n[dim]Session closed.[/dim]")
            break

        if not user_prompt:
            continue

        command = user_prompt.casefold()

        if command in {"/exit", "/quit", "/salir", "exit", "quit", "salir"}:
            CONSOLE.print()
            CONSOLE.print("[cyan]RenovaFlow Advisor[/cyan] [dim]session closed.[/dim]")
            break

        if command == "/help":
            show_help()
            continue

        if command == "/status":
            CONSOLE.print()
            CONSOLE.print(build_status_panel(parse_status()))
            continue

        if command == "/clear":
            show_welcome()
            continue

        await run_turn(session, user_prompt)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        CONSOLE.print("\n[dim]Session interrupted.[/dim]")