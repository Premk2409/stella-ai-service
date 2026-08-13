from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Text, ForeignKey
from pgvector.sqlalchemy import Vector
from typing import TYPE_CHECKING
from app.config.database import Base

if TYPE_CHECKING:
    from app.models.candidate import Candidate

class Resume(Base):
    __tablename__ = "resume"
    
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    candidate_id: Mapped[int] = mapped_column(ForeignKey("candidate.id", ondelete="CASCADE"), nullable=False)
    file_name: Mapped[str] = mapped_column(String(255), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    embedding: Mapped[list] = mapped_column(Vector(1536), nullable=True)
    
    # Relationships
    candidate: Mapped["Candidate"] = relationship(back_populates="resumes", lazy="selectin")
