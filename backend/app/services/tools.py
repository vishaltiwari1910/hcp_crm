from __future__ import annotations

from collections.abc import Sequence
from datetime import datetime, timedelta
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.db_models import HCP, Interaction


def _normalize_text(value: str | None) -> str:
    return (value or "").strip()


def _summarize_content(content: str) -> str:
    words = content.split()
    if len(words) <= 28:
        return content.strip()
    return " ".join(words[:28]) + "..."


def _sentiment_from_text(text: str) -> str:
    lowered = text.lower()
    positive_hits = ["agree", "positive", "support", "interested", "will review", "good", "happy"]
    negative_hits = ["not now", "concern", "negative", "reject", "delay", "busy", "won't"]
    if any(token in lowered for token in positive_hits):
        return "Positive"
    if any(token in lowered for token in negative_hits):
        return "Negative"
    return "Neutral"


def _extract_follow_up(text: str) -> str:
    lowered = text.lower()
    if "follow up" in lowered:
        return "Schedule a follow-up and send recap"
    if "sample" in lowered:
        return "Arrange sample delivery"
    if "meeting" in lowered:
        return "Coordinate next meeting"
    return "Review next best action"


def log_interaction(db: Session, payload: dict[str, Any]) -> dict[str, Any]:
    hcp_id = int(payload.get("hcp_id") or 0)
    hcp_name = _normalize_text(payload.get("hcp_name")) or "Unknown HCP"
    content = _normalize_text(payload.get("content"))

    summary = payload.get("ai_summary") or f"Logged interaction with {hcp_name}: {_summarize_content(content)}"
    sentiment = payload.get("hcp_sentiment") or _sentiment_from_text(content)

    interaction = Interaction(
        hcp_id=hcp_id,
        hcp_name=hcp_name,
        interaction_type=payload.get("interaction_type", "Meeting"),
        interaction_date=payload.get("interaction_date", datetime.utcnow().date().isoformat()),
        interaction_time=payload.get("interaction_time", datetime.utcnow().strftime("%H:%M")),
        attendees=payload.get("attendees", ""),
        topics_discussed=payload.get("topics_discussed", content),
        materials_shared=payload.get("materials_shared", ""),
        samples_distributed=payload.get("samples_distributed", ""),
        hcp_sentiment=sentiment,
        outcomes=payload.get("outcomes", ""),
        follow_up_actions=payload.get("follow_up_actions", _extract_follow_up(content)),
        ai_summary=summary,
    )
    db.add(interaction)

    hcp = None
    if hcp_id:
        hcp = db.get(HCP, hcp_id)
    if hcp is None:
        hcp = HCP(
            id=hcp_id or None,
            name=hcp_name,
            specialty=payload.get("specialty", "General Medicine"),
            territory=payload.get("territory", "North"),
            sentiment_score=1.0 if sentiment == "Positive" else (-1.0 if sentiment == "Negative" else 0.0),
            last_seen=interaction.interaction_date,
        )
        db.add(hcp)
    else:
        hcp.name = hcp_name
        hcp.last_seen = interaction.interaction_date
        hcp.sentiment_score = 1.0 if sentiment == "Positive" else (-1.0 if sentiment == "Negative" else 0.0)

    db.commit()
    db.refresh(interaction)

    return {
        "interaction_id": interaction.id,
        "hcp_id": interaction.hcp_id,
        "hcp_name": interaction.hcp_name,
        "hcp_sentiment": interaction.hcp_sentiment,
        "ai_summary": interaction.ai_summary,
        "follow_up_actions": interaction.follow_up_actions,
    }


def edit_interaction(db: Session, interaction_id: int, updates: dict[str, Any]) -> dict[str, Any]:
    interaction = db.get(Interaction, interaction_id)
    if interaction is None:
        raise ValueError(f"Interaction {interaction_id} not found")

    for key, value in updates.items():
        if value is not None and hasattr(interaction, key):
            setattr(interaction, key, value)

    db.commit()
    db.refresh(interaction)
    return {
        "interaction_id": interaction.id,
        "hcp_name": interaction.hcp_name,
        "ai_summary": interaction.ai_summary,
        "hcp_sentiment": interaction.hcp_sentiment,
    }


def search_hcp(db: Session, query: str) -> list[dict[str, Any]]:
    normalized = f"%{query.strip()}%"
    rows = db.execute(select(HCP).where(HCP.name.ilike(normalized))).scalars().all()
    return [
        {
            "id": row.id,
            "name": row.name,
            "specialty": row.specialty,
            "territory": row.territory,
            "sentiment_score": row.sentiment_score,
            "last_seen": row.last_seen,
        }
        for row in rows
    ]


def schedule_follow_up(hcp_name: str, priority: str = "Medium", date_hint: str = "") -> dict[str, Any]:
    recommended_date = date_hint or (datetime.utcnow() + timedelta(days=7)).date().isoformat()
    task = f"Follow up with {hcp_name} on or before {recommended_date}"
    if priority.lower() == "high":
        task = f"Priority follow-up with {hcp_name} within 2 days"
    return {"hcp_name": hcp_name, "priority": priority, "recommended_date": recommended_date, "task": task}


def analyze_sentiment(text: str) -> dict[str, Any]:
    sentiment = _sentiment_from_text(text)
    score = 0.85 if sentiment == "Positive" else (-0.85 if sentiment == "Negative" else 0.0)
    return {"sentiment": sentiment, "score": score, "summary": _summarize_content(text)}


def generate_next_actions(interaction: Interaction | None, hcp: HCP | None) -> dict[str, Any]:
    hcp_name = interaction.hcp_name if interaction else (hcp.name if hcp else "Unknown HCP")
    sentiment = interaction.hcp_sentiment if interaction else ("Positive" if (hcp and hcp.sentiment_score > 0) else "Neutral")
    actions = [
        f"Send meeting recap to {hcp_name}",
        f"Confirm follow-up availability for {hcp_name}",
    ]
    if sentiment == "Negative":
        actions.insert(0, f"Address concern raised by {hcp_name}")
    elif sentiment == "Positive":
        actions.insert(0, f"Advance opportunity discussion with {hcp_name}")
    return {"hcp_name": hcp_name, "actions": actions, "sentiment": sentiment}
