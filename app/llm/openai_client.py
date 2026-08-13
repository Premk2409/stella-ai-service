from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from app.config.settings import settings

class OpenAIClient:
    def __init__(self):
        self.api_key = settings.openai_api_key
        
    def get_chat_model(self, model_name: str = "gpt-4o-mini", temperature: float = 0.7):
        """
        Returns a configured LangChain ChatOpenAI instance.
        """
        if not self.api_key:
            raise ValueError("OpenAI API key missing in environment settings.")
        return ChatOpenAI(
            model=model_name,
            temperature=temperature,
            api_key=self.api_key
        )

    def get_embeddings_model(self, model_name: str = "text-embedding-3-small"):
        """
        Returns a configured LangChain OpenAIEmbeddings instance.
        """
        if not self.api_key:
            raise ValueError("OpenAI API key missing in environment settings.")
        return OpenAIEmbeddings(
            model=model_name,
            api_key=self.api_key
        )
