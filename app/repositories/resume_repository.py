from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Optional, List
from app.models.resume import Resume

class ResumeRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, resume_id: int) -> Optional[Resume]:
        result = await self.db.execute(select(Resume).filter(Resume.id == resume_id))
        return result.scalars().first()

    async def get_by_candidate_id(self, candidate_id: int) -> Optional[Resume]:
        result = await self.db.execute(select(Resume).filter(Resume.candidate_id == candidate_id))
        return result.scalars().first()

    async def create(self, candidate_id: int, file_name: str, content: str, embedding: Optional[List[float]] = None) -> Resume:
        resume = Resume(candidate_id=candidate_id, file_name=file_name, content=content, embedding=embedding)
        self.db.add(resume)
        await self.db.commit()
        await self.db.refresh(resume)
        return resume
