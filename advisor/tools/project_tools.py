from dataclasses import dataclass
from pathlib import Path

from agents import function_tool


@dataclass(frozen=True)
class MarkdownSection:
    """Represents a Markdown section in a project document."""

    title: str
    start_line: int
    end_line: int
    content: str


PROJECT_ROOT = Path(__file__).resolve().parents[2]
STATUS_FILE_PATH = "docs/project_status.md"
MAX_RESULTS = 5

ALLOWED_ROOTS = [
    PROJECT_ROOT / "docs",
]

# Individual files outside ALLOWED_ROOTS that the agent may read.
# Empty on purpose: the agent only reads the docs/ folder.
ALLOWED_FILES: list[Path] = []


def _is_allowed_path(file_path: Path) -> bool:
    try:
        resolved_path = file_path.resolve()
    except OSError:
        return False

    for allowed_root in ALLOWED_ROOTS:
        allowed_root = allowed_root.resolve()
        if (
            resolved_path == allowed_root
            or allowed_root in resolved_path.parents
        ):
            return True

    for allowed_file in ALLOWED_FILES:
        if resolved_path == allowed_file.resolve():
            return True

    return False


def _read_project_file_impl(path: str) -> str:
    requested_path = PROJECT_ROOT / path

    if not _is_allowed_path(requested_path):
        return (
            "ERROR: Access denied. "
            "The requested path is outside the allowed project documentation."
        )

    if not requested_path.exists():
        return f"ERROR: File not found: {path}"

    if not requested_path.is_file():
        return f"ERROR: Path is not a file: {path}"

    try:
        content = requested_path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return f"ERROR: File is not valid UTF-8 text: {path}"
    except OSError as exc:
        return f"ERROR: Could not read file: {exc}"

    # An empty document gives the model nothing to verify against: say so
    # explicitly instead of returning an empty string.
    if not content.strip():
        return f"WARNING: File is empty: {path}"

    return content


@function_tool
def read_project_file(path: str) -> str:
    """Read a documentation file from the RenovaFlow project repository."""
    return _read_project_file_impl(path)


def _parse_markdown_sections(text: str) -> list[MarkdownSection]:
    """Split a Markdown document into sections (headers level 1 and 2).

    Captures preamble/root text into an 'Overview' section to prevent data loss.
    """
    sections: list[MarkdownSection] = []
    lines = text.splitlines()

    current_title = "Overview"
    current_start_line = 1
    current_lines: list[str] = []
    in_code_block = False

    for index, line in enumerate(lines, start=1):
        stripped = line.strip()

        if stripped.startswith("```"):
            in_code_block = not in_code_block

        is_header = not in_code_block and (
            line.startswith("## ")
            or (line.startswith("# ") and current_title == "Overview" and not current_lines)
        )

        if is_header:
            if current_lines:
                content_str = "\n".join(current_lines).strip()
                if content_str:
                    sections.append(
                        MarkdownSection(
                            title=current_title,
                            start_line=current_start_line,
                            end_line=index - 1,
                            content=content_str,
                        )
                    )

            if line.startswith("# "):
                current_title = line[2:].strip()
            else:
                current_title = line[3:].strip()

            current_start_line = index
            current_lines = []
            continue

        current_lines.append(line)

    if current_lines:
        content_str = "\n".join(current_lines).strip()
        if content_str:
            sections.append(
                MarkdownSection(
                    title=current_title,
                    start_line=current_start_line,
                    end_line=len(lines),
                    content=content_str,
                )
            )

    return sections


def _get_project_status_impl() -> str:
    raw = _read_project_file_impl(STATUS_FILE_PATH)

    if raw.startswith(("ERROR:", "WARNING:")):
        return raw

    sections = _parse_markdown_sections(raw)
    sections_by_title = {section.title: section.content for section in sections}

    phase = sections_by_title.get("Current phase", "not specified")
    current_task = sections_by_title.get("Current task", "not specified")
    next_task = sections_by_title.get("Next task", "not specified")
    blockers = sections_by_title.get("Blockers", "not specified")

    return (
        f"Phase: {phase}\n"
        f"Current task: {current_task}\n"
        f"Next task: {next_task}\n"
        f"Blockers: {blockers}"
    )


@function_tool
def get_project_status() -> str:
    """Get the RenovaFlow project's current phase and status."""
    return _get_project_status_impl()


def _search_project_impl(query: str) -> str:
    if not query.strip():
        return "ERROR: Search query cannot be empty."

    normalized_query = query.casefold()
    results: list[str] = []

    files_to_search: list[Path] = []
    for allowed_root in ALLOWED_ROOTS:
        if allowed_root.exists():
            files_to_search.extend(
                f for f in allowed_root.rglob("*.md") if f.is_file() and _is_allowed_path(f)
            )

    for allowed_file in ALLOWED_FILES:
        if allowed_file.is_file() and _is_allowed_path(allowed_file) and allowed_file not in files_to_search:
            files_to_search.append(allowed_file)

    for file_path in files_to_search:
        if len(results) >= MAX_RESULTS:
            break

        try:
            text = file_path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue

        sections = _parse_markdown_sections(text)

        for section in sections:
            searchable_text = f"## {section.title}\n{section.content}"

            if normalized_query not in searchable_text.casefold():
                continue

            relative_path = file_path.relative_to(PROJECT_ROOT)

            result = (
                "Source: project documentation\n"
                f"File: {relative_path}\n"
                f"Section: ## {section.title}\n"
                f"Lines: {section.start_line}-{section.end_line}\n\n"
                f"## {section.title}\n"
                f"{section.content}"
            )

            results.append(result)

            if len(results) >= MAX_RESULTS:
                break

    if not results:
        return "No matching information was found in the project documentation."

    return (
        f"Found {len(results)} matching section(s):\n\n"
        + "\n\n---\n\n".join(
            f"[{index}] {result}"
            for index, result in enumerate(results, start=1)
        )
    )


@function_tool
def search_project(query: str) -> str:
    """Search the RenovaFlow project documentation."""
    return _search_project_impl(query)