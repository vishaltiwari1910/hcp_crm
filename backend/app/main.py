from __future__ import annotations

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db import Base, engine, get_db
from app.models.db_models import HCP, Interaction
from app.models.schemas import (
    ChatRequest,
    ChatResponse,
    HCPRead,
    InteractionCreate,
    InteractionRead,
    InteractionUpdate,
    ToolEditRequest,
    ToolFollowUpRequest,
    ToolLogRequest,
    ToolSentimentRequest,
)
from app.services.agent import run_agent
from app.services.tools import analyze_sentiment, edit_interaction, log_interaction, schedule_follow_up, search_hcp


Base.metadata.create_all(bind=engine)

app = FastAPI(title="AI-First CRM HCP Module", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health():
    return {"status": "ok", "service": "AI-First CRM HCP Module"}


@app.get("/api/hcps", response_model=list[HCPRead])
def list_hcps(query: str = "", db: Session = Depends(get_db)):
    if query:
        results = search_hcp(db, query)
        return results
    rows = db.query(HCP).order_by(HCP.id.desc()).all()
    return [
        HCPRead(
            id=row.id,
            name=row.name,
            specialty=row.specialty,
            territory=row.territory,
            sentiment_score=row.sentiment_score,
            last_seen=row.last_seen,
        )
        for row in rows
    ]


@app.get("/api/interactions", response_model=list[InteractionRead])
def list_interactions(db: Session = Depends(get_db)):
    rows = db.query(Interaction).order_by(Interaction.id.desc()).all()
    return [InteractionRead.model_validate(row, from_attributes=True) for row in rows]


@app.post("/api/interactions", response_model=InteractionRead)
def create_interaction(payload: InteractionCreate, db: Session = Depends(get_db)):
    payload_data = payload.model_dump()
    payload_data["content"] = " ".join(
        part for part in [payload.topics_discussed, payload.outcomes, payload.follow_up_actions] if part
    )
    result = log_interaction(db, payload_data)
    interaction = db.get(Interaction, result["interaction_id"])
    return InteractionRead.model_validate(interaction, from_attributes=True)


@app.put("/api/interactions/{interaction_id}", response_model=InteractionRead)
def update_interaction(interaction_id: int, payload: InteractionUpdate, db: Session = Depends(get_db)):
    try:
        edit_interaction(db, interaction_id, payload.model_dump(exclude_unset=True))
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    interaction = db.get(Interaction, interaction_id)
    return InteractionRead.model_validate(interaction, from_attributes=True)


@app.post("/api/tools/log-interaction")
def tool_log_interaction(payload: ToolLogRequest, db: Session = Depends(get_db)):
    return log_interaction(db, payload.model_dump())


@app.post("/api/tools/edit-interaction")
def tool_edit_interaction(payload: ToolEditRequest, db: Session = Depends(get_db)):
    try:
        return edit_interaction(db, payload.interaction_id, payload.updates.model_dump(exclude_unset=True))
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.get("/api/tools/search-hcp")
def tool_search_hcp(query: str, db: Session = Depends(get_db)):
    return search_hcp(db, query)


@app.post("/api/tools/schedule-follow-up")
def tool_follow_up(payload: ToolFollowUpRequest):
    return schedule_follow_up(payload.hcp_name, payload.priority, payload.date_hint)


@app.post("/api/tools/analyze-sentiment")
def tool_sentiment(payload: ToolSentimentRequest):
    return analyze_sentiment(payload.text)


@app.post("/api/agent/chat", response_model=ChatResponse)
def agent_chat(payload: ChatRequest, db: Session = Depends(get_db)):
    result = run_agent(db, payload.message, payload.hcp_context, payload.interaction_id)
    return ChatResponse(response=result["response"], tool_used="langgraph_agent", extracted_data={"message_count": len(result["messages"])})

