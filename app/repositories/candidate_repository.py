from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Optional, List
from app.models.candidate import Candidate
from app.models.user import User

class CandidateRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, candidate_id: int) -> Optional[Candidate]:
        result = await self.db.execute(select(Candidate).filter(Candidate.id == candidate_id))
        return result.scalars().first()

    async def get_by_user_id(self, user_id: int) -> Optional[Candidate]:
        result = await self.db.execute(select(Candidate).filter(Candidate.user_id == user_id))
        return result.scalars().first()

    async def create(self, user_id: int, experience: int, skills: List[str]) -> Candidate:
        candidate = Candidate(user_id=user_id, experience=experience, skills=skills)
        self.db.add(candidate)
        await self.db.commit()
        await self.db.refresh(candidate)
        return candidate

    async def update(self, candidate_id: int, experience: int, skills: List[str]) -> Optional[Candidate]:
        candidate = await self.get_by_id(candidate_id)
        if candidate:
            candidate.experience = experience
            candidate.skills = skills
            await self.db.commit()
            await self.db.refresh(candidate)
        return candidate

    async def list_all(self) -> List[Candidate]:
        result = await self.db.execute(select(Candidate))
        return list(result.scalars().all())
