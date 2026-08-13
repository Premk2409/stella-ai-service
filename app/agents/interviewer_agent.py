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
            "'Nice explanation') and transition naturally into asking the next question. "
            "Return only the raw text of what Stella should say out loud. No extra conversational boilerplate."
        )

        try:
            response = await self.ollama.generate_response(
                prompt=user_prompt,
                system_prompt=self.system_prompt,
                model="llama3.1:8b"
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
