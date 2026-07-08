from datetime import datetime

from sqlalchemy import DateTime, Float, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base


class HCP(Base):
    __tablename__ = "hcps"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(120), index=True)
    specialty: Mapped[str] = mapped_column(String(120), default="General Medicine")
    territory: Mapped[str] = mapped_column(String(120), default="North")
    sentiment_score: Mapped[float] = mapped_column(Float, default=0.0)
    last_seen: Mapped[str] = mapped_column(String(40), default="")


class Interaction(Base):
    __tablename__ = "interactions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    hcp_id: Mapped[int] = mapped_column(Integer, index=True)
    hcp_name: Mapped[str] = mapped_column(String(120), index=True)
    interaction_type: Mapped[str] = mapped_column(String(80), default="Meeting")
    interaction_date: Mapped[str] = mapped_column(String(40), default="")
    interaction_time: Mapped[str] = mapped_column(String(40), default="")
    attendees: Mapped[str] = mapped_column(Text, default="")
    topics_discussed: Mapped[str] = mapped_column(Text, default="")
    materials_shared: Mapped[str] = mapped_column(Text, default="")
    samples_distributed: Mapped[str] = mapped_column(Text, default="")
    hcp_sentiment: Mapped[str] = mapped_column(String(40), default="Neutral")
    outcomes: Mapped[str] = mapped_column(Text, default="")
    follow_up_actions: Mapped[str] = mapped_column(Text, default="")
    ai_summary: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
