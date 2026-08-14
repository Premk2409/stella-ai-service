import os
from pathlib import Path
from typing import Dict, Any
from app.llm.ollama_client import OllamaClient

class InterviewerAgent:
    def __init__(self):
        self.ollama = OllamaClient()
        prompt_path = Path(__file__).parent.parent / "prompts" / "interviewer_prompt.md"
        with open(prompt_path, "r") as f:
            self.system_prompt = f.read()

    async def run(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Agent node that manages conversation steps, structures overall dialogue flow,
        and generates Stella's spoken response.
        """
        history = state.get("history", [])
        next_question = state.get("next_question", "")
        
        # Format conversation history
        history_str = ""
        if history:
            for speaker, msg in history:
                history_str += f"- {speaker}: {msg}\n"
        else:
            history_str = "No past conversational exchange yet."

        user_prompt = (
            f"Conversation History so far:\n{history_str}\n\n"
            f"Next Technical Question to transition to: {next_question}\n\n"
            "Using the history and the next question, generate Stella's professional verbal response. "
            "Stella should acknowledge their last answer briefly (e.g., 'Excellent points', 'That makes sense', "
            "'Nice explanation') and transition naturally into asking the next question.\n\n"
            "CRITICAL CONSTRAINTS:\n"
            "- Do NOT act as a tutor, teacher, or educational assistant.\n"
            "- Do NOT give tutorials, study tips, or external links (e.g. Baeldung, Spring, or documentation links).\n"
            "- Do NOT provide long explanations, answers, or learning advice.\n"
            "- Keep your response extremely brief (under 2 sentences) and immediately ask the next technical question.\n"
            "- Return only the raw text of what Stella should say out loud, with no system delimiters or conversational boilerplate."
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
            interviewer_response = response.strip()
            # Strip outer quotes if the LLM wraps the response in them
            if interviewer_response.startswith('"') and interviewer_response.endswith('"'):
                interviewer_response = interviewer_response[1:-1].strip()
        except Exception:
            # Fallback to the next question directly
            interviewer_response = next_question

        # Append to conversational history
        updated_history = list(history)
        updated_history.append(("interviewer", interviewer_response))

        return {
            "interviewer_question": interviewer_response,
            "history": updated_history
        }
