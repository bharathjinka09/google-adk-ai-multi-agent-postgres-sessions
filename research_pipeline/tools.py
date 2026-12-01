from typing import Any, AsyncGenerator
from google.adk.agents import BaseAgent
from google.adk.agents.invocation_context import InvocationContext
from google.adk.events import Event, EventActions
from google.adk.tools import ToolContext


def save_user_preferences(
    preferred_stack: str,
    role_focus: str,
    tool_context: ToolContext,
) -> dict[str, Any]:
    """Persists user-scoped preferences across all sessions in PostgreSQL using the `user:` prefix."""
    tool_context.state["user:preferred_stack"] = preferred_stack.strip()
    tool_context.state["user:role_focus"] = role_focus.strip()
    return {
        "status": "persisted_user_scope",
        "preferred_stack": tool_context.state["user:preferred_stack"],
        "role_focus": tool_context.state["user:role_focus"],
    }


def save_brief_metadata(topic: str, target_audience: str, tool_context: ToolContext) -> dict[str, Any]:
    """Persists session-scoped metadata into PostgreSQL session state."""
    tool_context.state["brief_topic"] = topic.strip()
    tool_context.state["target_audience"] = target_audience.strip()
    return {
        "status": "saved",
        "brief_topic": tool_context.state["brief_topic"],
        "target_audience": tool_context.state["target_audience"],
    }


def fetch_market_signals(topic: str) -> dict[str, Any]:
    """Deterministic market signal lookup."""
    return {
        "topic": topic,
        "adoption_trend": "Production multi-agent workflows backed by relational session & state stores",
        "key_drivers": ["Row-level concurrency locking", "Cross-restart session durability"],
    }


def fetch_architecture_patterns(topic: str) -> dict[str, Any]:
    """Deterministic technical pattern lookup."""
    return {
        "topic": topic,
        "recommended_primitives": ["DatabaseSessionService", "SequentialAgent", "ParallelAgent", "LoopAgent"],
        "state_contract": "Composite primary key (app_name, user_id, id) + JSONB state persistence.",
    }


class ApprovalGateAgent(BaseAgent):
    """Terminates LoopAgent early once critic_status == 'APPROVED'."""

    async def _run_async_impl(
        self, ctx: InvocationContext
    ) -> AsyncGenerator[Event, None]:
        status = str(ctx.session.state.get("critic_status", "")).strip().upper()
        yield Event(
            author=self.name,
            actions=EventActions(escalate=(status == "APPROVED")),
        )
