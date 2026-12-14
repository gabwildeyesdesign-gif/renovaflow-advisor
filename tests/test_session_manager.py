import asyncio

from agents import SessionSettings, SQLiteSession

from advisor.memory import session_manager


def _message(n: int) -> dict:
    return {"role": "user", "content": f"message {n}"}


def test_session_returns_only_last_items_in_memory():
    # ":memory:" keeps the database in RAM: no file is created.
    session = SQLiteSession(
        "test", ":memory:", session_settings=SessionSettings(limit=30)
    )

    async def scenario():
        await session.add_items([_message(n) for n in range(1, 41)])
        return await session.get_items()

    items = asyncio.run(scenario())

    assert len(items) == 30
    assert items[0]["content"] == "message 11"   # oldest item kept
    assert items[-1]["content"] == "message 40"  # newest item kept


def test_build_session_uses_native_limit_and_phase_id(tmp_path, monkeypatch):
    status = tmp_path / "project_status.md"
    status.write_text("## Current phase\n\nPhase 2 — Data model\n", encoding="utf-8")
    monkeypatch.setattr(session_manager, "STATUS_FILE_PATH", status)
    monkeypatch.setattr(session_manager, "DB_PATH", tmp_path / "test.db")

    session = session_manager.build_session()

    assert session.session_settings.limit == session_manager.MAX_HISTORY_ITEMS == 30
    assert session.session_id == "renovaflow_advisor__phase_2_data_model"
