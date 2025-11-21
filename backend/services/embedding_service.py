"""OpenRouter embedding service."""
import httpx
from typing import List
from config import Config
import time
import random


class EmbeddingService:
    """Service for generating embeddings using OpenRouter."""
    
    def __init__(self):
        self.api_key = Config.OPENROUTER_API_KEY
        self.base_url = Config.OPENROUTER_BASE_URL
        self.model = Config.OPENROUTER_EMBEDDING_MODEL
        self.client = httpx.AsyncClient(
            base_url=self.base_url,
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "HTTP-Referer": "https://studybuddy.app",
                "X-Title": "StudyBuddy"
            },
            timeout=60.0
        )
    
    async def generate_embedding(self, text: str, max_retries: int = 3) -> List[float]:
        """
        Generate embedding for text.
        
        Args:
            text: Input text
            max_retries: Maximum number of retries
            
        Returns:
            Embedding vector as list of floats
        """
        for attempt in range(max_retries):
            try:
                response = await self.client.post(
                    "/embeddings",
                    json={
                        "model": self.model,
                        "input": text
                    }
                )
                response.raise_for_status()
                data = response.json()
                return data["data"][0]["embedding"]
            except Exception as e:
                if attempt == max_retries - 1:
                    raise
                # Exponential backoff
                wait_time = (2 ** attempt) + random.uniform(0, 1)
                time.sleep(wait_time)
    
    async def generate_embeddings_batch(self, texts: List[str]) -> List[List[float]]:
        """
        Generate embeddings for multiple texts.
        
        Args:
            texts: List of input texts
            
        Returns:
            List of embedding vectors
        """
        # OpenRouter may support batch, but for now process sequentially
        embeddings = []
        for text in texts:
            embedding = await self.generate_embedding(text)
            embeddings.append(embedding)
        return embeddings
    
    async def close(self):
        """Close the HTTP client."""
        await self.client.aclose()


# Singleton instance
embedding_service = EmbeddingService()

