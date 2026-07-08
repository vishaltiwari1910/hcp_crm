from __future__ import annotations

from typing import Any

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langchain_core.tools import tool
from langchain_groq import ChatGroq
from langgraph.prebuilt import create_react_agent
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.db_models import HCP, Interaction
from app.services import tools as crm_tools


def _build_llm() -> ChatGroq:
    kwargs: dict[str, Any] = {"model": settings.groq_model}
    if settings.groq_api_key:
        kwargs["api_key"] = settings.groq_api_key
    return ChatGroq(**kwargs)


def build_agent(db: Session):
    @tool
    def log_interaction_tool(content: str, hcp_id: str = "0", hcp_name: str = "Unknown HCP") -> dict[str, Any]:
        """Log an HCP interaction, summarize the content, and extract follow-up context."""
        return crm_tools.log_interaction(db, {"content": content, "hcp_id": int(hcp_id or 0), "hcp_name": hcp_name})

    @tool
    def edit_interaction_tool(interaction_id: str = "0", field_name: str = "", field_value: str = "") -> dict[str, Any]:
        """Edit a previously logged interaction field."""
        return crm_tools.edit_interaction(db, int(interaction_id or 0), {field_name: field_value})

    @tool
    def search_hcp_tool(query: str) -> list[dict[str, Any]]:
        """Search the HCP master data by name."""
        return crm_tools.search_hcp(db, query)

    @tool
    def schedule_follow_up_tool(hcp_name: str, priority: str = "Medium", date_hint: str = "") -> dict[str, Any]:
        """Generate a follow-up task recommendation for the field rep."""
        return crm_tools.schedule_follow_up(hcp_name, priority, date_hint)

    @tool
    def analyze_sentiment_tool(text: str) -> dict[str, Any]:
        """Analyze the likely HCP sentiment from interaction text."""
        return crm_tools.analyze_sentiment(text)

    @tool
    def generate_next_actions_tool(interaction_id: str = "0", hcp_id: str = "0") -> dict[str, Any]:
        """Suggest the next best sales actions based on the latest interaction state."""
        interaction = db.get(Interaction, int(interaction_id or 0)) if interaction_id else None
        hcp = db.get(HCP, int(hcp_id or 0)) if hcp_id else None
        return crm_tools.generate_next_actions(interaction, hcp)

    tools = [
        log_interaction_tool,
        edit_interaction_tool,
        search_hcp_tool,
        schedule_follow_up_tool,
        analyze_sentiment_tool,
        generate_next_actions_tool,
    ]

    llm = _build_llm()
    system_message = SystemMessage(
        content=(
            "You are an AI assistant for a life-sciences CRM HCP module. "
            "Use the available tools to log interactions, edit existing logs, search HCPs, "
            "suggest follow-ups, analyze sentiment, and recommend next actions. "
            "When the user wants to save an interaction, call log_interaction_tool."
        )
    )
    return create_react_agent(llm, tools, prompt=system_message, version="v2")


def run_agent(db: Session, message: str, hcp_context: dict[str, Any] | None = None, interaction_id: int | None = None) -> dict[str, Any]:
    if not settings.groq_api_key:
        return {
            "response": "Groq API key is not configured yet. Set GROQ_API_KEY in backend/.env to enable the LangGraph agent.",
            "messages": [],
        }

    try:
        agent = build_agent(db)
        prompt = message
        if hcp_context:
            prompt += f"\n\nHCP context: {hcp_context}"
        if interaction_id:
            prompt += f"\nInteraction ID: {interaction_id}"

        result = agent.invoke({"messages": [HumanMessage(content=prompt)]})
        messages = result.get("messages", [])
        final_message = next((msg for msg in reversed(messages) if isinstance(msg, AIMessage)), None)
        response_text = final_message.content if final_message else "No response generated."
        return {"response": response_text, "messages": messages}
    except Exception as exc:
        return {
            "response": f"Unable to reach the backend agent. {exc}",
            "messages": [],
        }
