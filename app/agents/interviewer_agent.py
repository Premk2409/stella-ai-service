from typing import Dict, Any
from app.config.settings import settings
from app.llm.openai_client import OpenAIClient
from app.llm.gemini_client import GeminiClient
from app.llm.ollama_client import OllamaClient

class InterviewerAgent:
    def __init__(self):
        self.openai = OpenAIClient()
        self.gemini = GeminiClient()
        self.ollama = OllamaClient()

    async def run(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Agent node that manages conversation steps and structures overall dialogue flow.
        """
        # Node implementation for LangGraph state update
        last_message = state.get("last_message", "")
        # Dummy or simple prompt generation
        interviewer_response = "Great. Can you explain the difference between processes and threads in Python?"
        
        # In a full setup, load the prompts/interviewer_prompt.md and make the LLM call:
        # if settings.openai_api_key:
        #     model = self.openai.get_chat_model()
        #     ...
        
        return {
            "interviewer_question": interviewer_response,
            "history": state.get("history", []) + [("interviewer", interviewer_response)]
        }
