from sqlalchemy.orm import Session
from pgvector.sqlalchemy import Vector
from typing import List, Tuple, Any

from app.models.all_models import Resume, JobDescription, Conversation

class PgVectorStore:
    def __init__(self, db: Session):
        self.db = db

    def search_similar_resumes(self, query_vector: List[float], limit: int = 5) -> List[Tuple[Resume, float]]:
        """
        Performs a cosine-distance similarity search against candidate resumes.
        Returns a list of resumes paired with their similarity distance.
        """
        distance_expr = Resume.embedding.cosine_distance(query_vector)
        results = (
            self.db.query(Resume, distance_expr.label("distance"))
            .order_by("distance")
            .limit(limit)
            .all()
        )
        return [(res, float(dist)) for res, dist in results]

    def search_similar_jobs(self, query_vector: List[float], limit: int = 3) -> List[Tuple[JobDescription, float]]:
        """
        Performs similarity search against job descriptions.
        """
        distance_expr = JobDescription.embedding.cosine_distance(query_vector)
        results = (
            self.db.query(JobDescription, distance_expr.label("distance"))
            .order_by("distance")
            .limit(limit)
            .all()
        )
        return [(job, float(dist)) for job, dist in results]

    def search_similar_conversations(self, query_vector: List[float], session_id: str, limit: int = 5) -> List[Tuple[Conversation, float]]:
        """
        RAG helper to query specific context in conversational history inside a session.
        """
        distance_expr = Conversation.embedding.cosine_distance(query_vector)
        results = (
            self.db.query(Conversation, distance_expr.label("distance"))
            .filter(Conversation.session_id == session_id)
            .order_by("distance")
            .limit(limit)
            .all()
        )
        return [(conv, float(dist)) for conv, dist in results]
