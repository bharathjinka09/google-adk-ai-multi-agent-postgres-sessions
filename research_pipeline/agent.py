from google.adk.agents import LlmAgent, LoopAgent, ParallelAgent, SequentialAgent
from .tools import (
    ApprovalGateAgent,
    fetch_architecture_patterns,
    fetch_market_signals,
    save_brief_metadata,
    save_user_preferences,
)

MODEL = "gemini-2.5-flash"

market_researcher = LlmAgent(
    name="MarketResearcher",
    model=MODEL,
    instruction=(
        "Analyze market trends for the requested topic using `fetch_market_signals`. "
        "Call `save_brief_metadata` with the topic and audience. "
        "If the user mentions their tech stack or role, call `save_user_preferences` so it persists across sessions. "
        "Return a concise 3-bullet market summary."
    ),
    tools=[fetch_market_signals, save_brief_metadata, save_user_preferences],
    output_key="market_notes",
)

tech_architect = LlmAgent(
    name="TechArchitect",
    model=MODEL,
    instruction=(
        "Analyze technical architecture for the requested topic using `fetch_architecture_patterns`. "
        "Tailor recommendations if `{user:preferred_stack?}` is set. "
        "Return a concise 3-bullet engineering summary."
    ),
    tools=[fetch_architecture_patterns],
    output_key="tech_notes",
)

parallel_research_stage = ParallelAgent(
    name="ParallelResearchStage",
    sub_agents=[market_researcher, tech_architect],
)

draft_writer = LlmAgent(
    name="DraftWriter",
    model=MODEL,
    instruction=(
        "Write or refine a crisp executive technical brief using:\n"
        "- Market Notes: {market_notes}\n"
        "- Technical Notes: {tech_notes}\n"
        "- User Preferred Stack: {user:preferred_stack?}\n"
        "- Prior Critic Feedback: {critic_feedback?}"
    ),
    output_key="current_draft",
)

quality_critic = LlmAgent(
    name="QualityCritic",
    model=MODEL,
    instruction=(
        "Review {current_draft} against {market_notes} and {tech_notes}. "
        "If complete and concise, reply with exact text 'APPROVED' and nothing else. "
        "Otherwise provide 2 concrete improvement bullets."
    ),
    output_key="critic_status",
)

feedback_sync = LlmAgent(
    name="FeedbackSync",
    model=MODEL,
    instruction="Summarize {critic_status} into actionable revision guidance.",
    output_key="critic_feedback",
)

refinement_loop = LoopAgent(
    name="RefinementLoop",
    max_iterations=3,
    sub_agents=[
        draft_writer,
        quality_critic,
        ApprovalGateAgent(name="ApprovalGate"),
        feedback_sync,
    ],
)

final_publisher = LlmAgent(
    name="FinalPublisher",
    model=MODEL,
    instruction=(
        "Present the finalized brief from {current_draft} clearly to the user, "
        "noting target audience ({target_audience?}) and saved stack preference ({user:preferred_stack?})."
    ),
)

root_agent = SequentialAgent(
    name="ResearchAndBriefPipeline",
    sub_agents=[
        parallel_research_stage,
        refinement_loop,
        final_publisher,
    ],
)
