import httpx
import logging
import time
from app.config.settings import settings

logger = logging.getLogger(__name__)

class OllamaClient:
    def __init__(self):
        self.base_url = settings.ollama_url

    async def generate_response(self, prompt: str, system_prompt: str = "", model: str = "llama3", task_name: str = "GENERAL") -> str:
        """
        Sends generation request to local Ollama instance with execution time and token metrics tracking.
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
        logger.info(f"Task Name: {task_name}")
        if system_prompt:
            logger.info(f"System Prompt:\n{system_prompt}")
        logger.info(f"User Prompt:\n{prompt}")
        logger.info("============================================================")
        
        start_time = time.time()
        async with httpx.AsyncClient(timeout=30.0) as client:
            try:
                response = await client.post(url, json=payload)
                response.raise_for_status()
                res_json = response.json()
                raw_llm_response = res_json.get("response", "")
                
                # Central resilient post-processing to strip out small model hallucinations (e.g., ---START OF STATUS ACHIEVED---)
                import re
                cleaned = re.sub(r'---START OF.*?---', '', raw_llm_response, flags=re.IGNORECASE)
                cleaned = re.sub(r'---END OF.*?---', '', cleaned, flags=re.IGNORECASE)
                cleaned = re.sub(r'---.*?---', '', cleaned, flags=re.IGNORECASE)
                llm_response = cleaned.replace("---", "").strip()
                
                # Performance & Analytics Metrics extraction
                elapsed_time = round(time.time() - start_time, 2)
                input_tokens = res_json.get("prompt_eval_count") or (len(prompt.split()) + len(system_prompt.split()))
                output_tokens = res_json.get("eval_count") or len(llm_response.split())
                
                logger.info("==================== OLLAMA LLM RESPONSE ===================")
                logger.info(f"Response:\n{llm_response}")
                logger.info("============================================================")
                
                # Precise Hiring Analytics Logging
                logger.info(f"\n[LLM REQUEST]\nTask: {task_name}\nModel: {model}\nInput Tokens: {input_tokens}\nOutput Tokens: {output_tokens}\nTime: {elapsed_time} seconds\n")
                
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
