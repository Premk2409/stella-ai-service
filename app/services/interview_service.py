from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional, List
from app.repositories.interview_repository import InterviewRepository
from app.models.interview import InterviewSession, Conversation
from app.services.embedding_service import EmbeddingService

class InterviewService:
    def __init__(self, db: AsyncSession):
        self.repo = InterviewRepository(db)
        self.embedding_service = EmbeddingService()

    async def start_interview(self, candidate_id: int) -> InterviewSession:
        return await self.repo.create_session(candidate_id=candidate_id)

    async def get_session(self, session_id: int) -> Optional[InterviewSession]:
        return await self.repo.get_session(session_id)

    async def add_candidate_answer(self, session_id: int, answer: str) -> Conversation:
        # Generate embedding for the conversation message (for RAG search later)
        embedding = await self.embedding_service.get_embedding(answer)
        return await self.repo.add_conversation(
            session_id=session_id,
            speaker="candidate",
            message=answer,
            embedding=embedding
        )

    async def add_interviewer_question(self, session_id: int, question: str) -> Conversation:
        embedding = await self.embedding_service.get_embedding(question)
        return await self.repo.add_conversation(
            session_id=session_id,
            speaker="interviewer",
            message=question,
            embedding=embedding
        )

    async def finish_interview(self, session_id: int) -> Optional[InterviewSession]:
        return await self.repo.end_session(session_id)
