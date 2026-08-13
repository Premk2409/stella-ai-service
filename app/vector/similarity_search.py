from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Tuple, Any
from app.vector.pgvector_store import PgVectorStore
from app.models.resume import Resume
from app.models.interview import JobDescription, Conversation

async def find_similar_resumes(db: AsyncSession, query_vector: List[float], limit: int = 5) -> List[Tuple[Resume, float]]:
    """
    Wrapper around PgVectorStore for async/sync context.
    """
    # Since PgVectorStore uses self.db, we can adapt it for AsyncSession or just implement async queries directly.
    # To keep it robust, let's implement async execution.
    from sqlalchemy import select
    distance_expr = Resume.embedding.cosine_distance(query_vector)
    stmt = select(Resume, distance_expr.label("distance")).order_by("distance").limit(limit)
    result = await db.execute(stmt)
    return [(row[0], float(row[1])) for row in result.all()]

async def find_similar_jobs(db: AsyncSession, query_vector: List[float], limit: int = 5) -> List[Tuple[JobDescription, float]]:
    """
    Finds job descriptions matching the query vector.
    """
    from sqlalchemy import select
    distance_expr = JobDescription.embedding.cosine_distance(query_vector)
    stmt = select(JobDescription, distance_expr.label("distance")).order_by("distance").limit(limit)
    result = await db.execute(stmt)
    return [(row[0], float(row[1])) for row in result.all()]
