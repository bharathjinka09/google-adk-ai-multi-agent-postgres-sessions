import asyncio
import os
from dotenv import load_dotenv
from google.adk.runners import Runner
from google.adk.sessions import DatabaseSessionService
from google.genai import types
from research_pipeline.agent import root_agent

load_dotenv()

APP_NAME = "research_brief_app"
USER_ID = "user_bharath_01"
SESSION_ID = "session_pg_001"
DB_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+asyncpg://adk_user:adk_password@localhost:5432/adk_sessions",
)


async def ensure_session(session_service: DatabaseSessionService) -> None:
    """Loads existing PostgreSQL session or creates a new one if absent."""
    existing = await session_service.get_session(
        app_name=APP_NAME,
        user_id=USER_ID,
        session_id=SESSION_ID,
    )
    if existing is None:
        await session_service.create_session(
            app_name=APP_NAME,
            user_id=USER_ID,
            session_id=SESSION_ID,
            state={"user:preferred_stack": "Python + FastAPI + PostgreSQL"},
        )
        print(f"[DB] Created new PostgreSQL session: {SESSION_ID}")
    else:
        print(
            f"[DB] Resumed PostgreSQL session: {SESSION_ID} "
            f"(events={len(existing.events)}, state_keys={list(existing.state.keys())})"
        )


async def send_turn(runner: Runner, prompt: str) -> None:
    print(f"\n>>> USER: {prompt}")
    content = types.Content(role="user", parts=[types.Part(text=prompt)])
    async for event in runner.run_async(
        user_id=USER_ID,
        session_id=SESSION_ID,
        new_message=content,
    ):
        if event.is_final_response() and event.content and event.content.parts:
            print(f"<<< [{event.author}]:\n{event.content.parts[0].text}")


async def main() -> None:
    session_service = DatabaseSessionService(db_url=DB_URL)
    await ensure_session(session_service)

    runner = Runner(
        agent=root_agent,
        app_name=APP_NAME,
        session_service=session_service,
    )

    await send_turn(
        runner,
        "Create a technical brief on Hybrid Search RAG for L2 backend engineers.",
    )

    # Inspect persisted PostgreSQL state after execution
    persisted = await session_service.get_session(
        app_name=APP_NAME,
        user_id=USER_ID,
        session_id=SESSION_ID,
    )
    print("\n[DB] Persisted Session State Keys:", list(persisted.state.keys()))
    print("[DB] Total Stored Events:", len(persisted.events))


if __name__ == "__main__":
    asyncio.run(main())
