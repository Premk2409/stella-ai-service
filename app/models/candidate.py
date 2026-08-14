from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Integer, ForeignKey, JSON, String
from typing import List, Optional, TYPE_CHECKING
from app.config.database import Base

if TYPE_CHECKING:
    from app.models.user import User
    from app.models.resume import Resume
    from app.models.interview import InterviewSession

class Candidate(Base):
    __tablename__ = "candidate"
    
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    experience: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    skills: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    domain: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    seniority_level: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    projects: Mapped[Optional[list]] = mapped_column(JSON, nullable=True, default=list)
    
    # Relationships
    user: Mapped["User"] = relationship(back_populates="candidates", lazy="selectin")
    resumes: Mapped[List["Resume"]] = relationship(back_populates="candidate", cascade="all, delete-orphan", lazy="selectin")
    interviews: Mapped[List["InterviewSession"]] = relationship(back_populates="candidate", cascade="all, delete-orphan", lazy="selectin")
