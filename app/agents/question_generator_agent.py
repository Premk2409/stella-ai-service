import os
from pathlib import Path
from typing import Dict, Any
from app.llm.ollama_client import OllamaClient

class QuestionGeneratorAgent:
    def __init__(self):
        self.ollama = OllamaClient()
        prompt_path = Path(__file__).parent.parent / "prompts" / "question_generation_prompt.md"
        with open(prompt_path, "r") as f:
            self.system_prompt = f.read()

    async def run(self, state: Dict[str, Any]) -> Dict[str, Any]:
        skills = state.get("skills", ["Python"])
        experience = state.get("experience_level", "Mid")
        difficulty = state.get("difficulty", "medium")
        domain = state.get("domain", "General")
        seniority_level = state.get("seniority_level", "Mid")
        projects = state.get("projects", [])
        history = state.get("history", [])

        # Format past conversation history to prevent repetitive questions
        history_str = ""
        if history:
            for speaker, msg in history:
                history_str += f"- {speaker}: {msg}\n"
        else:
            history_str = "No past conversational exchange yet."

        # Format Projects
        projects_str = "\n".join([f"- {p}" for p in projects]) if projects else "No specific projects listed."

        user_prompt = (
            f"Candidate Skills: {', '.join(skills)}\n"
            f"Domain: {domain}\n"
            f"Seniority Level: {seniority_level} ({experience})\n"
            f"Key Projects Context:\n{projects_str}\n\n"
            f"Target Question Difficulty: {difficulty}\n\n"
            f"Conversational History so far:\n{history_str}\n\n"
            "CRITICAL INSTRUCTION: Do NOT ask generic definition questions (e.g. 'What is Java?' or 'What is React?'). "
            f"Instead, ask highly specific, scenario-based or architectural questions tailored for a {seniority_level} developer "
            "incorporating their exact tech stack and projects if applicable. "
            "Please generate the single next technical question now. Return only the raw text of the question, with no introductory text or conversational boilerplate."
        )

        try:
            from app.llm.model_router import ModelRouter, LLMTask
            model_target = ModelRouter.get_model(LLMTask.INTERVIEW_CHAT)
            response = await self.ollama.generate_response(
                prompt=user_prompt,
                system_prompt=self.system_prompt,
                model=model_target,
                task_name=LLMTask.INTERVIEW_CHAT
            )
            next_question = response.strip()
            # Strip outer quotes if the LLM wraps the response in them
            if next_question.startswith('"') and next_question.endswith('"'):
                next_question = next_question[1:-1].strip()
        except Exception:
            # Robust fallback
            next_question = f"Considering your background as a {seniority_level} {domain} engineer using {skills[0]}, can you walk me through a challenging architectural decision you made recently?"

        return {
            "next_question": next_question,
            "difficulty": difficulty
        }
