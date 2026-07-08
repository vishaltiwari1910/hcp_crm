from typing import Any, Optional

from pydantic import BaseModel, Field


class HCPRead(BaseModel):
    id: int
    name: str
    specialty: str
    territory: str
    sentiment_score: float = 0.0
    last_seen: str = ""


class InteractionBase(BaseModel):
    hcp_id: int
    hcp_name: str
    interaction_type: str = "Meeting"
    interaction_date: str = ""
    interaction_time: str = ""
    attendees: str = ""
    topics_discussed: str = ""
    materials_shared: str = ""
    samples_distributed: str = ""
    hcp_sentiment: str = "Neutral"
    outcomes: str = ""
    follow_up_actions: str = ""
    ai_summary: str = ""


class InteractionCreate(InteractionBase):
    pass


class InteractionUpdate(BaseModel):
    hcp_name: Optional[str] = None
    interaction_type: Optional[str] = None
    interaction_date: Optional[str] = None
    interaction_time: Optional[str] = None
    attendees: Optional[str] = None
    topics_discussed: Optional[str] = None
    materials_shared: Optional[str] = None
    samples_distributed: Optional[str] = None
    hcp_sentiment: Optional[str] = None
    outcomes: Optional[str] = None
    follow_up_actions: Optional[str] = None
    ai_summary: Optional[str] = None


class InteractionRead(InteractionBase):
    id: int
    created_at: str
    updated_at: str


class ToolLogRequest(BaseModel):
    content: str = Field(..., min_length=1)
    hcp_id: Optional[int] = None
    hcp_name: Optional[str] = None


class ToolEditRequest(BaseModel):
    interaction_id: int
    updates: InteractionUpdate


class ToolFollowUpRequest(BaseModel):
    hcp_name: str
    priority: str = "Medium"
    date_hint: str = ""


class ToolSentimentRequest(BaseModel):
    text: str


class ChatRequest(BaseModel):
    message: str
    hcp_context: Optional[dict[str, Any]] = None
    interaction_id: Optional[int] = None


class ChatResponse(BaseModel):
    response: str
    tool_used: str
    extracted_data: dict[str, Any] = Field(default_factory=dict)
