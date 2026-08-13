from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Optional, List
from datetime import datetime, timezone
from app.models.interview import InterviewSession, Conversation

class InterviewRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_session(self, session_id: int) -> Optional[InterviewSession]:
        result = await self.db.execute(select(InterviewSession).filter(InterviewSession.id == session_id))
        return result.scalars().first()

    async def create_session(self, candidate_id: int) -> InterviewSession:
        session = InterviewSession(
            candidate_id=candidate_id,
            status="active",
            started_at=datetime.now(timezone.utc)
        )
        self.db.add(session)
        await self.db.commit()
        await self.db.refresh(session)
        return session

    async def end_session(self, session_id: int) -> Optional[InterviewSession]:
        session = await self.get_session(session_id)
        if session:
            session.status = "completed"
            session.ended_at = datetime.now(timezone.utc)
            await self.db.commit()
            await self.db.refresh(session)
        return session

    async def add_conversation(self, session_id: int, speaker: str, message: str, embedding: Optional[List[float]] = None) -> Conversation:
        conv = Conversation(
            session_id=session_id,
            speaker=speaker,
            message=message,
            embedding=embedding
        )
        self.db.add(conv)
        await self.db.commit()
        await self.db.refresh(conv)
        return conv

    async def get_conversations(self, session_id: int) -> List[Conversation]:
        result = await self.db.execute(
            select(Conversation)
            .filter(Conversation.session_id == session_id)
            .order_by(Conversation.created_at.asc())
        )
        return list(result.scalars().all())
