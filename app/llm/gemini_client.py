from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from app.config.settings import settings

class GeminiClient:
    def __init__(self):
        self.api_key = settings.gemini_api_key

    def get_chat_model(self, model_name: str = "gemini-1.5-flash", temperature: float = 0.7):
        """
        Returns a configured LangChain ChatGoogleGenerativeAI instance.
        """
        if not self.api_key:
            raise ValueError("Gemini API key missing in environment settings.")
        return ChatGoogleGenerativeAI(
            model=model_name,
            temperature=temperature,
            google_api_key=self.api_key
        )

    def get_embeddings_model(self, model_name: str = "models/text-embedding-004"):
        """
        Returns a configured LangChain GoogleGenerativeAIEmbeddings instance.
        """
        if not self.api_key:
            raise ValueError("Gemini API key missing in environment settings.")
        return GoogleGenerativeAIEmbeddings(
            model=model_name,
            google_api_key=self.api_key
        )
