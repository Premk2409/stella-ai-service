from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String
from typing import List, TYPE_CHECKING
from app.config.database import Base

if TYPE_CHECKING:
    from app.models.candidate import Candidate

class User(Base):
    __tablename__ = "users"
    
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    role: Mapped[str] = mapped_column(String(50), default="candidate", nullable=False)
    
    # Relationships
    candidates: Mapped[List["Candidate"]] = relationship(back_populates="user", cascade="all, delete-orphan", lazy="selectin")
