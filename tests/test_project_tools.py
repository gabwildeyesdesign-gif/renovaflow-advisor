import pytest
from advisor.tools import project_tools


@pytest.fixture
def temp_project(tmp_path, monkeypatch):
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "project_status.md").write_text(
        "Phase: 1\nNext task: build get_project_status()",
        encoding="utf-8",
    )
    (tmp_path / "CLAUDE.md").write_text("project rules", encoding="utf-8")
    (tmp_path / "secret.env").write_text("OPENAI_API_KEY=xxx", encoding="utf-8")

    monkeypatch.setattr(project_tools, "PROJECT_ROOT", tmp_path)
    monkeypatch.setattr(project_tools, "ALLOWED_ROOTS", [tmp_path / "docs"])
    monkeypatch.setattr(project_tools, "ALLOWED_FILES", [tmp_path / "CLAUDE.md"])

    return tmp_path


def test_reads_file_inside_docs(temp_project):
    result = project_tools._read_project_file_impl("docs/project_status.md")
    assert "Phase: 1" in result


def test_reads_allowed_root_file(temp_project):
    result = project_tools._read_project_file_impl("CLAUDE.md")
    assert result == "project rules"


def test_denies_file_outside_allowed_areas(temp_project):
    result = project_tools._read_project_file_impl("secret.env")
    assert result.startswith("ERROR: Access denied")


def test_denies_path_traversal_out_of_docs(temp_project):
    result = project_tools._read_project_file_impl("docs/../secret.env")
    assert result.startswith("ERROR: Access denied")


def test_missing_file_gives_clear_error(temp_project):
    result = project_tools._read_project_file_impl("docs/does_not_exist.md")
    assert result == "ERROR: File not found: docs/does_not_exist.md"


def test_empty_file_gives_clear_warning(temp_project):
    (temp_project / "docs" / "empty.md").write_text("", encoding="utf-8")
    result = project_tools._read_project_file_impl("docs/empty.md")
    assert result == "WARNING: File is empty: docs/empty.md"


def test_whitespace_only_file_counts_as_empty(temp_project):
    (temp_project / "docs" / "blank.md").write_text("  \n\n\t\n", encoding="utf-8")
    result = project_tools._read_project_file_impl("docs/blank.md")
    assert result == "WARNING: File is empty: docs/blank.md"


def test_non_utf8_file_gives_clear_error(temp_project):
    # 0xFF is never valid in UTF-8; "Café" saved as Windows-1252 also fails.
    (temp_project / "docs" / "legacy.md").write_bytes(b"\xff\xfe Caf\xe9")
    result = project_tools._read_project_file_impl("docs/legacy.md")
    assert result == "ERROR: File is not valid UTF-8 text: docs/legacy.md"


def test_status_empty_file_returns_warning(temp_project):
    (temp_project / "docs" / "project_status.md").write_text("", encoding="utf-8")
    result = project_tools._get_project_status_impl()
    assert result == "WARNING: File is empty: docs/project_status.md"


def test_status_reports_phase_and_tasks(temp_project):
    (temp_project / "docs" / "project_status.md").write_text(
        "# RenovaFlow — Project Status\n"
        "## Current phase\n"
        "Phase 0 — RenovaFlow Advisor setup.\n"
        "## Current task\n"
        "Build the Advisor project-memory foundation.\n"
        "## Next task\n"
        "Add project documentation tools to the Advisor.\n"
        "## Blockers\n"
        "None currently known.\n",
        encoding="utf-8",
    )

    result = project_tools._get_project_status_impl()

    assert "Phase: Phase 0" in result
    assert "Current task: Build the Advisor project-memory foundation." in result
    assert "Next task: Add project documentation tools to the Advisor." in result
    assert "Blockers: None currently known." in result


def test_status_missing_file_returns_error(temp_project):
    (temp_project / "docs" / "project_status.md").unlink()
    result = project_tools._get_project_status_impl()
    assert result.startswith("ERROR: File not found")


def test_status_missing_section_says_not_specified(temp_project):
    (temp_project / "docs" / "project_status.md").write_text(
        "## Current phase\nPhase 0.\n", encoding="utf-8"
    )

    result = project_tools._get_project_status_impl()

    assert "Phase: Phase 0." in result
    assert "Current task: not specified" in result


def test_search_project_finds_text(temp_project):
    (temp_project / "docs" / "architecture.md").write_text(
        "# Architecture\n"
        "RenovaFlow uses PostgreSQL.\n"
        "FastAPI provides deterministic business logic.\n",
        encoding="utf-8",
    )

    result = project_tools._search_project_impl("postgresql")

    assert "PostgreSQL" in result
    assert "architecture.md" in result


def test_search_project_is_case_insensitive(temp_project):
    (temp_project / "docs" / "architecture.md").write_text(
        "The project uses PostgreSQL.",
        encoding="utf-8",
    )

    result = project_tools._search_project_impl("POSTGRESQL")
    assert "PostgreSQL" in result


def test_search_project_rejects_empty_query(temp_project):
    result = project_tools._search_project_impl("   ")
    assert result == "ERROR: Search query cannot be empty."


def test_search_project_returns_no_match_message(temp_project):
    result = project_tools._search_project_impl("Kafka")
    assert result == "No matching information was found in the project documentation."


def test_search_project_returns_full_markdown_section(temp_project):
    (temp_project / "docs" / "architecture.md").write_text(
        "# Architecture\n"
        "## Database\n"
        "The project uses PostgreSQL.\n"
        "Supabase is used as the cloud PostgreSQL platform.\n"
        "MySQL is not used.\n"
        "## Backend\n"
        "FastAPI handles deterministic business logic.\n",
        encoding="utf-8",
    )

    result = project_tools._search_project_impl("PostgreSQL")

    assert "## Database" in result
    assert "The project uses PostgreSQL." in result
    assert "Supabase is used as the cloud PostgreSQL platform." in result
    assert "MySQL is not used." in result


def test_search_project_can_find_section_by_title(temp_project):
    (temp_project / "docs" / "architecture.md").write_text(
        "# Architecture\n"
        "## Database\n"
        "The project uses PostgreSQL.\n"
        "## Backend\n"
        "FastAPI handles business logic.\n",
        encoding="utf-8",
    )

    result = project_tools._search_project_impl("Database")

    assert "## Database" in result
    assert "The project uses PostgreSQL." in result


def test_parse_markdown_sections():
    text = (
        "# Architecture\n"
        "Introduction.\n"
        "## Database\n"
        "The project uses PostgreSQL.\n"
        "Supabase is used.\n"
        "## Backend\n"
        "FastAPI handles business logic.\n"
    )

    sections = project_tools._parse_markdown_sections(text)

    assert len(sections) == 3
    assert sections[0].title == "Architecture"
    assert sections[1].title == "Database"
    assert sections[2].title == "Backend"