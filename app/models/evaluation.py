from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Integer, ForeignKey, JSON
from typing import TYPE_CHECKING
from app.config.database import Base

if TYPE_CHECKING:
    from app.models.interview import InterviewSession

class Evaluation(Base):
    __tablename__ = "evaluation"
    
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    session_id: Mapped[int] = mapped_column(ForeignKey("interview_session.id", ondelete="CASCADE"), nullable=False)
    technical_score: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    communication_score: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    feedback: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
    
    # Relationships
    session: Mapped["InterviewSession"] = relationship(back_populates="evaluations", lazy="selectin")
