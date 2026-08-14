from enum import Enum
from app.config.settings import settings

class LLMTask(str, Enum):
    INTERVIEW_CHAT = "INTERVIEW_CHAT"
    RESUME_ANALYSIS = "RESUME_ANALYSIS"
    EVALUATION = "EVALUATION"
    QUESTION_PLANNING = "QUESTION_PLANNING"

class ModelRouter:
    @staticmethod
    def get_model(task: LLMTask) -> str:
        """
        Routes LLM tasks to the optimal local model to minimize latency.
        """
        fast_model = getattr(settings, "fast_interview_model", "phi3:mini")
        analytical_model = getattr(settings, "analysis_model", "llama3.1:8b")

        if task == LLMTask.INTERVIEW_CHAT:
            return fast_model
        
        if task == LLMTask.RESUME_ANALYSIS:
            return analytical_model
            
        if task == LLMTask.EVALUATION:
            return analytical_model
            
        if task == LLMTask.QUESTION_PLANNING:
            return analytical_model
            
        # Default fallback
        return analytical_model
