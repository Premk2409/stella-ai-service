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
        history = state.get("history", [])

        # Format past conversation history to prevent repetitive questions
        history_str = ""
        if history:
            for speaker, msg in history:
                history_str += f"- {speaker}: {msg}\n"
        else:
            history_str = "No past conversational exchange yet."

        user_prompt = (
            f"Candidate Skills: {', '.join(skills)}\n"
            f"Extracted Experience Level: {experience}\n"
            f"Target Question Difficulty: {difficulty}\n\n"
            f"Conversational History so far:\n{history_str}\n\n"
            "Please generate the single next technical question now. Return only the raw text of the question, with no introductory text or conversational boilerplate."
        )

        try:
            response = await self.ollama.generate_response(
                prompt=user_prompt,
                system_prompt=self.system_prompt,
                model="llama3.1:8b"
            )
            next_question = response.strip()
            # Strip outer quotes if the LLM wraps the response in them
            if next_question.startswith('"') and next_question.endswith('"'):
                next_question = next_question[1:-1].strip()
        except Exception:
            # Robust fallback
            next_question = f"Since you have experience with {skills[0]}, can you describe how you handle scaling and memory management in it?"

        return {
            "next_question": next_question,
            "difficulty": difficulty
        }
