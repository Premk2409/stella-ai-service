from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Text, ForeignKey, DateTime
from pgvector.sqlalchemy import Vector
from datetime import datetime, timezone
from typing import List, Optional, TYPE_CHECKING
from app.config.database import Base

if TYPE_CHECKING:
    from app.models.candidate import Candidate
    from app.models.evaluation import Evaluation

class JobDescription(Base):
    __tablename__ = "job_description"
    
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    embedding: Mapped[list] = mapped_column(Vector(1536), nullable=True)

class InterviewSession(Base):
    __tablename__ = "interview_session"
    
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    candidate_id: Mapped[int] = mapped_column(ForeignKey("candidate.id", ondelete="CASCADE"), nullable=False)
    status: Mapped[str] = mapped_column(String(50), default="scheduled", nullable=False)
    started_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    ended_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    
    # Relationships
    candidate: Mapped["Candidate"] = relationship(back_populates="interviews", lazy="selectin")
    conversations: Mapped[List["Conversation"]] = relationship(back_populates="session", cascade="all, delete-orphan", lazy="selectin")
    evaluations: Mapped[List["Evaluation"]] = relationship(back_populates="session", cascade="all, delete-orphan", lazy="selectin")

class Conversation(Base):
    __tablename__ = "conversation"
    
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    session_id: Mapped[int] = mapped_column(ForeignKey("interview_session.id", ondelete="CASCADE"), nullable=False)
    speaker: Mapped[str] = mapped_column(String(50), nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    embedding: Mapped[list] = mapped_column(Vector(1536), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    
    # Relationships
    session: Mapped["InterviewSession"] = relationship(back_populates="conversations", lazy="selectin")
