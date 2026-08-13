from sqlalchemy.ext.asyncio import AsyncSession
from typing import Dict, Any, Optional
from app.models.evaluation import Evaluation
from app.config.database import AsyncSessionLocal

class EvaluationService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def evaluate_answer(self, session_id: int, question: str, candidate_answer: str) -> Dict[str, Any]:
        """
        Analyzes the answer and compiles evaluation scoring & feedback.
        Can hook into the evaluator_agent to perform LLM analysis.
        """
        # Simple heuristics/mock evaluator
        technical_score = 80
        communication_score = 85
        feedback_details = {
            "gaps": ["Lacked deep detail on threading behavior."],
            "strengths": ["Demonstrated very clear understanding of event loop mechanics."],
            "improvements": ["Read up on concurrency primitives in FastAPI/asyncio."]
        }
        
        evaluation = Evaluation(
            session_id=session_id,
            technical_score=technical_score,
            communication_score=communication_score,
            feedback=feedback_details
        )
        self.db.add(evaluation)
        await self.db.commit()
        await self.db.refresh(evaluation)

        return {
            "id": evaluation.id,
            "session_id": session_id,
            "technical_score": technical_score,
            "communication_score": communication_score,
            "feedback": feedback_details
        }
