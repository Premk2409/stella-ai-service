import json
import logging
from app.llm.ollama_client import OllamaClient

logger = logging.getLogger(__name__)

class ResumeAnalyzerAgent:
    def __init__(self):
        self.ollama = OllamaClient()

    async def analyze_resume(self, resume_text: str, candidate_name: str, email: str, role: str, experience: str) -> dict:
        """
        Analyzes resume text using Llama3.1 to extract skills, projects, and formulate a custom interview strategy.
        """
        system_prompt = (
            "You are Stella's primary Resume Analyzer Agent. Your goal is to construct a highly personalized "
            "and comprehensive Interview Context JSON based on the candidate's resume, their role, and experience. "
            "You MUST return strictly a raw, single JSON object with no markdown formatting, no backticks, and no "
            "extra conversational explanation.\n\n"
            "The output JSON object must have exactly these keys:\n"
            "{\n"
            '  "candidate_name": "Name of the candidate",\n'
            '  "email": "Email of the candidate",\n'
            '  "role": "Calculated or targeted job role, e.g. Senior Backend Java Developer, React Developer, DevOps Engineer, Python Developer, Data Engineer",\n'
            '  "experience": "Determined years of experience, e.g., 5 years, 3 years, 10 years",\n'
            '  "seniority": "Junior | Mid | Senior | Lead",\n'
            '  "technical_skills": ["List", "of", "extracted", "technical", "skills", "found"],\n'
            '  "projects": [\n'
            "    {\n"
            '      "name": "Project Name",\n'
            '      "technologies": ["List", "of", "technologies", "used"],\n'
            '      "description": "Short project description"\n'
            "    }\n"
            "  ],\n"
            '  "interview_strategy": {\n'
            '    "focus_areas": ["Key topics to focus on based on their profile, e.g. Java Core, Spring Boot, Microservices, Kafka, React Hooks, State Management"],\n'
            '    "difficulty_level": "Calculated difficulty: Junior | Mid | Senior | Lead",\n'
            '    "question_distribution": {\n'
            '      "Topic A": 20,\n'
            '      "Topic B": 30\n'
            "    } // Ensure percentages sum up to 100\n"
            "  }\n"
            "}"
        )

        user_prompt = (
            f"Candidate Name: {candidate_name}\n"
            f"Candidate Email: {email}\n"
            f"Target Role: {role}\n"
            f"Manually Declared Experience: {experience}\n\n"
            f"Full Resume Text:\n{resume_text}\n\n"
            "Analyze the resume and build the final custom interview context JSON."
        )

        try:
            logger.info("Running ResumeAnalyzerAgent LLM evaluation...")
            from app.llm.model_router import ModelRouter, LLMTask
            model_target = ModelRouter.get_model(LLMTask.RESUME_ANALYSIS)
            response = await self.ollama.generate_response(
                prompt=user_prompt,
                system_prompt=system_prompt,
                model=model_target,
                task_name=LLMTask.RESUME_ANALYSIS
            )

            # Clean response
            clean_response = response.strip()
            if clean_response.startswith("```json"):
                clean_response = clean_response[7:]
            if clean_response.endswith("```"):
                clean_response = clean_response[:-3]
            clean_response = clean_response.strip()

            analysis_result = json.loads(clean_response)
            logger.info(f"ResumeAnalyzerAgent successfully parsed context: {analysis_result}")
            return analysis_result

        except Exception as e:
            logger.error(f"ResumeAnalyzerAgent failed: {e}. Falling back to default strategy context.", exc_info=True)
            # Default rich fallback
            return {
                "candidate_name": candidate_name,
                "email": email,
                "role": role,
                "experience": experience or "3 years",
                "seniority": "Senior" if "senior" in role.lower() or "senior" in experience.lower() else "Mid",
                "technical_skills": ["Java", "Spring Boot", "Kafka", "REST APIs", "PostgreSQL"],
                "projects": [
                    {
                        "name": "Enterprise Management Portal",
                        "technologies": ["Java", "Spring Boot", "PostgreSQL"],
                        "description": "Constructed core web services and database schemas."
                    }
                ],
                "interview_strategy": {
                    "focus_areas": ["Language Fundamentals", "Framework Architecture", "Database Design", "System Design"],
                    "difficulty_level": "Senior" if "senior" in role.lower() or "senior" in experience.lower() else "Mid",
                    "question_distribution": {
                        "Language": 30,
                        "Frameworks": 30,
                        "Databases": 20,
                        "System Design": 20
                    }
                }
            }
