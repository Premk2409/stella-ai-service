import httpx
from app.config.settings import settings

class OllamaClient:
    def __init__(self):
        self.base_url = settings.ollama_url

    async def generate_response(self, prompt: str, system_prompt: str = "", model: str = "llama3") -> str:
        """
        Sends generation request to local Ollama instance.
        """
        url = f"{self.base_url}/api/generate"
        payload = {
            "model": model,
            "prompt": prompt,
            "system": system_prompt,
            "stream": False
        }
        
        async with httpx.AsyncClient(timeout=30.0) as client:
            try:
                response = await client.post(url, json=payload)
                response.raise_for_status()
                return response.json().get("response", "")
            except Exception as e:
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
