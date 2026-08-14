import json
import logging
from pathlib import Path
from typing import Dict, Any
from app.llm.ollama_client import OllamaClient

logger = logging.getLogger(__name__)

class EvaluatorAgent:
    def __init__(self):
        self.ollama = OllamaClient()
        prompt_path = Path(__file__).parent.parent / "prompts" / "evaluator_prompt.md"
        with open(prompt_path, "r") as f:
            self.system_prompt = f.read()

    async def run(self, state: Dict[str, Any]) -> Dict[str, Any]:
        question = state.get("interviewer_question", "")
        answer = state.get("candidate_answer", "")
        skills = state.get("skills", [])
        seniority_level = state.get("seniority_level", "Mid")
        
        user_prompt = (
            f"Candidate Expected Seniority: {seniority_level}\n"
            f"Candidate Core Skills: {', '.join(skills)}\n\n"
            f"Technical Question Asked: {question}\n"
            f"Candidate Answer Provided: {answer}\n\n"
            f"Evaluate the answer specifically holding them to the standard of a {seniority_level} developer. "
            "Return strictly a raw JSON object matching the format specified "
            "in the system prompt, with no surrounding quotes, backticks (do NOT wrap with ```json), or extra text."
        )

        default_result = {
            "technical_score": 80,
            "communication_score": 85,
            "feedback": "Clear explanation with good technical understanding.",
            "skill_assessment": {"Overall": "Good"},
            "experience_match": "Matches expected level",
            "suggested_difficulty_adjustment": "maintain"
        }

        try:
            logger.info("Invoking local Ollama model via ModelRouter for answer evaluation...")
            from app.llm.model_router import ModelRouter, LLMTask
            model_target = ModelRouter.get_model(LLMTask.EVALUATION)
            response = await self.ollama.generate_response(
                prompt=user_prompt,
                system_prompt=self.system_prompt,
                model=model_target,
                task_name=LLMTask.EVALUATION
            )
            
            # Clean up response to ensure clean JSON parsing
            clean_response = response.strip()
            if clean_response.startswith("```json"):
                clean_response = clean_response[7:]
            if clean_response.endswith("```"):
                clean_response = clean_response[:-3]
            clean_response = clean_response.strip()

            evaluation_data = json.loads(clean_response)
            
            # Double check schema and types
            technical_score = int(evaluation_data.get("technical_score", 80))
            communication_score = int(evaluation_data.get("communication_score", 85))
            feedback = evaluation_data.get("feedback", "Excellent response.").strip()
            difficulty_adj = evaluation_data.get("suggested_difficulty_adjustment", "maintain").strip().lower()
            skill_assessment = evaluation_data.get("skill_assessment", {"Overall": "Good"})
            experience_match = evaluation_data.get("experience_match", "Matches expected level").strip()

            result = {
                "technical_score": technical_score,
                "communication_score": communication_score,
                "feedback": feedback,
                "skill_assessment": skill_assessment,
                "experience_match": experience_match,
                "suggested_difficulty_adjustment": difficulty_adj
            }
            logger.info(f"Ollama evaluation result: {result}")
        except Exception as e:
            logger.error(f"Error during Ollama answer evaluation: {e}. Using fallback metrics.", exc_info=True)
            result = default_result

        return {
            "evaluation_result": result
        }
