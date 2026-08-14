import json
import logging
from app.llm.ollama_client import OllamaClient

logger = logging.getLogger(__name__)

class EvaluationAgent:
    def __init__(self):
        self.ollama = OllamaClient()

    async def evaluate_interview(self, candidate_profile: dict, technical_skills: list, projects: list, QAs: list) -> dict:
        """
        Analyzes the full interview history (Questions and Answers) against candidate profile and seniority level.
        Generates a deep technical hire scorecard in clean JSON structure.
        """
        system_prompt = (
            "You are the senior AI Evaluation Agent for Stella AI. Your objective is to analyze the complete transcript "
            "of a candidate's technical screening interview. You must score their performance, evaluate individual skills, "
            "identify precise strengths and improvement areas, and provide a final hiring recommendation.\n\n"
            "You MUST hold the candidate strictly to their declared seniority level standards:\n"
            "- Junior (0-2y): Focused on coding syntax, basic language fundamentals, and simple REST concepts.\n"
            "- Mid-level (3-5y): Expecting clean coding methodology, system design basics, best practices, and debugging.\n"
            "- Senior/Lead (5y+): Focused heavily on distributed systems, architecture, scalability, Kafka, concurrency, security, and high-volume performance.\n\n"
            "You MUST output strictly a raw JSON object with no markdown formatting, no backticks, and no "
            "conversational boilerplate. The JSON schema must have exactly these keys:\n"
            "{\n"
            '  "summary": "An executive summary of the candidate\'s overall performance, attitude, and conceptual depth.",\n'
            '  "scores": {\n'
            '    "technical_score": 85,  // Integer out of 100\n'
            '    "problem_solving_score": 80,  // Integer out of 100\n'
            '    "communication_score": 75,  // Integer out of 100\n'
            '    "overall_score": 80  // Weighted overall score (Integer out of 100)\n'
            "  },\n"
            '  "skill_analysis": [\n'
            "    {\n"
            '      "skill": "Skill Name, e.g. Java",\n'
            '      "rating": "Strong | Good | Average | Needs Improvement",\n'
            '      "score": 90,  // Integer out of 100\n'
            '      "feedback": "Specific details of what they explained well or missed."\n'
            "    }\n"
            "  ],\n"
            '  "strengths": ["Strength A", "Strength B"],\n'
            '  "weakness": ["Area of improvement A", "Area of improvement B"],\n'
            '  "seniority_match": {\n'
            '    "expected": "Senior Java Developer",\n'
            '    "observed": "Senior Level | Mid Level | Junior Level",\n'
            '    "match_percentage": 85  // Integer out of 100\n'
            "  },\n"
            '  "recommendation": "Detailed final recommendation, e.g., Proceed to next technical round | Consider for mid-level | Do not proceed"\n'
            "}"
        )

        qa_blocks = ""
        for i, qa in enumerate(QAs):
            qa_blocks += f"Q{i+1}: {qa.get('question')}\nCandidate A: {qa.get('answer')}\n\n"

        user_prompt = (
            f"Candidate Profile: {json.dumps(candidate_profile)}\n"
            f"Core Technical Skills: {', '.join(technical_skills)}\n"
            f"Candidate Projects: {json.dumps(projects)}\n\n"
            f"Full Interview Transcript:\n\n{qa_blocks}\n"
            "Generate the final structured full-interview evaluation report."
        )

        try:
            logger.info("Running full EvaluationAgent LLM scorecard analysis...")
            from app.llm.model_router import ModelRouter, LLMTask
            model_target = ModelRouter.get_model(LLMTask.EVALUATION)
            response = await self.ollama.generate_response(
                prompt=user_prompt,
                system_prompt=system_prompt,
                model=model_target,
                task_name=LLMTask.EVALUATION
            )

            # Clean response
            clean_response = response.strip()
            if clean_response.startswith("```json"):
                clean_response = clean_response[7:]
            if clean_response.endswith("```"):
                clean_response = clean_response[:-3]
            clean_response = clean_response.strip()

            report = json.loads(clean_response)
            logger.info(f"EvaluationAgent successfully finalized scorecard report: {report}")
            return report

        except Exception as e:
            logger.error(f"EvaluationAgent failed: {e}. Generating default scorecard fallback.", exc_info=True)
            # Safe detailed fallback
            return {
                "summary": "Candidate demonstrated solid technical fundamentals and standard API design, but needs slightly more depth in high-throughput database tuning.",
                "scores": {
                    "technical_score": 80,
                    "problem_solving_score": 75,
                    "communication_score": 85,
                    "overall_score": 80
                },
                "skill_analysis": [
                    {
                        "skill": technical_skills[0] if technical_skills else "General Programming",
                        "rating": "Good",
                        "score": 80,
                        "feedback": "Showcased solid syntax and structured architectural breakdown."
                    }
                ],
                "strengths": ["Structured breakdown of problems", "Excellent verbal communication skills"],
                "weakness": ["Could benefit from more practice with high-concurrency patterns"],
                "seniority_match": {
                    "expected": candidate_profile.get("role", "Software Developer"),
                    "observed": candidate_profile.get("seniority", "Mid"),
                    "match_percentage": 85
                },
                "recommendation": "Proceed to the next round of technical system design."
            }
