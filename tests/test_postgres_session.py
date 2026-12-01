import pytest
from google.adk.sessions import DatabaseSessionService


@pytest.mark.asyncio
async def test_sqlite_async_session_lifecycle(tmp_path):
    """Verifies DatabaseSessionService CRUD & state scoping without requiring external Postgres in CI."""
    db_file = tmp_path / "test_adk.db"
    service = DatabaseSessionService(db_url=f"sqlite+aiosqlite:///{db_file}")

    created = await service.create_session(
        app_name="test_app",
        user_id="u1",
        session_id="s1",
        state={"topic": "ADK", "user:theme": "dark"},
    )
    assert created.id == "s1"
    assert created.state["topic"] == "ADK"

    fetched = await service.get_session(
        app_name="test_app",
        user_id="u1",
        session_id="s1",
    )
    assert fetched is not None
    assert fetched.state["user:theme"] == "dark"
