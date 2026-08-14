from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Text, ForeignKey, DateTime, Integer, JSON
from pgvector.sqlalchemy import Vector
from datetime import datetime, timezone
from typing import List, Optional, TYPE_CHECKING
from app.config.database import Base

if TYPE_CHECKING:
    from app.models.candidate import Candidate
    from app.models.evaluation import Evaluation
    from app.models.resume import Resume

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

class Interview(Base):
    __tablename__ = "interview"
    
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    candidate_name: Mapped[str] = mapped_column(String(255), nullable=False)
    candidate_email: Mapped[str] = mapped_column(String(255), nullable=False)
    resume_id: Mapped[Optional[int]] = mapped_column(ForeignKey("resume.id", ondelete="SET NULL"), nullable=True)
    job_role: Mapped[str] = mapped_column(String(255), nullable=False)
    interview_type: Mapped[str] = mapped_column(String(255), nullable=False)
    scheduled_date_time: Mapped[str] = mapped_column(String(100), nullable=False)
    status: Mapped[str] = mapped_column(String(50), default="CREATED", nullable=False)
    
    # Relationships
    context: Mapped[Optional["InterviewContext"]] = relationship(back_populates="interview", cascade="all, delete-orphan", lazy="selectin")
    question_plans: Mapped[List["InterviewQuestionPlan"]] = relationship(back_populates="interview", cascade="all, delete-orphan", lazy="selectin")
    report: Mapped[Optional["InterviewReport"]] = relationship(back_populates="interview", cascade="all, delete-orphan", uselist=False, lazy="selectin")
    conversations_workflow: Mapped[List["InterviewConversation"]] = relationship(back_populates="interview", cascade="all, delete-orphan", lazy="selectin")

class InterviewContext(Base):
    __tablename__ = "interview_context"
    
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    interview_id: Mapped[int] = mapped_column(ForeignKey("interview.id", ondelete="CASCADE"), nullable=False)
    
    candidate_profile: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
    technical_skills: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    projects: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    interview_strategy: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
    question_plan: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    
    # Relationships
    interview: Mapped["Interview"] = relationship(back_populates="context", lazy="selectin")

class InterviewQuestionPlan(Base):
    __tablename__ = "interview_question_plan"
    
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    interview_id: Mapped[int] = mapped_column(ForeignKey("interview.id", ondelete="CASCADE"), nullable=False)
    
    category: Mapped[str] = mapped_column(String(255), nullable=False)
    question_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    difficulty: Mapped[str] = mapped_column(String(50), nullable=False)
    
    # Relationships
    interview: Mapped["Interview"] = relationship(back_populates="question_plans", lazy="selectin")

class InterviewReport(Base):
    __tablename__ = "interview_report"
    
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    interview_id: Mapped[int] = mapped_column(ForeignKey("interview.id", ondelete="CASCADE"), nullable=False)
    candidate_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    technical_score: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    communication_score: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    problem_solving_score: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    overall_score: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    
    skill_analysis: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    strengths: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    weakness: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    recommendation: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)

    # Relationships
    interview: Mapped["Interview"] = relationship(back_populates="report", lazy="selectin")

class InterviewConversation(Base):
    __tablename__ = "interview_conversation"
    
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    interview_id: Mapped[int] = mapped_column(ForeignKey("interview.id", ondelete="CASCADE"), nullable=False)
    sequence_number: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    
    speaker: Mapped[str] = mapped_column(String(50), nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    evaluation: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)

    # Relationships
    interview: Mapped["Interview"] = relationship(back_populates="conversations_workflow", lazy="selectin")

