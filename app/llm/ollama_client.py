import httpx
import logging
from app.config.settings import settings

logger = logging.getLogger(__name__)

class OllamaClient:
    def __init__(self):
        self.base_url = settings.ollama_url

    async def generate_response(self, prompt: str, system_prompt: str = "", model: str = "llama3") -> str:
        """
        Sends generation request to local Ollama instance with comprehensive logging.
        """
        url = f"{self.base_url}/api/generate"
        payload = {
            "model": model,
            "prompt": prompt,
            "system": system_prompt,
            "stream": False
        }

        logger.info("==================== OLLAMA LLM REQUEST ====================")
        logger.info(f"Model Target: {model}")
        if system_prompt:
            logger.info(f"System Prompt:\n{system_prompt}")
        logger.info(f"User Prompt:\n{prompt}")
        logger.info("============================================================")
        
        async with httpx.AsyncClient(timeout=30.0) as client:
            try:
                response = await client.post(url, json=payload)
                response.raise_for_status()
                llm_response = response.json().get("response", "")
                
                logger.info("==================== OLLAMA LLM RESPONSE ===================")
                logger.info(f"Response:\n{llm_response}")
                logger.info("============================================================")
                return llm_response
            except Exception as e:
                logger.error(f"Ollama integration error: {e}", exc_info=True)
                raise RuntimeError(f"Ollama integration error: {e}")

    async def generate_embeddings(self, text: str, model: str = "nomic-embed-text") -> list[float]:
        """
        Generates vector embeddings for local RAG operations.
        """
        url = f"{self.base_url}/api/embeddings"
        payload = {
            "model": model,
            "prompt": text
        }
        
        async with httpx.AsyncClient(timeout=10.0) as client:
            try:
                response = await client.post(url, json=payload)
                response.raise_for_status()
                return response.json().get("embedding", [])
            except Exception as e:
                raise RuntimeError(f"Ollama Embedding error: {e}")
