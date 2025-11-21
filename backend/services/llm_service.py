"""OpenRouter LLM service for content generation."""
import httpx
import os
from typing import List, Dict, Optional
from config import Config
import time
import random


class LLMService:
    """Service for interacting with OpenRouter LLM API."""
    
    def __init__(self):
        self.api_key = Config.OPENROUTER_API_KEY
        self.base_url = Config.OPENROUTER_BASE_URL
        self.model = Config.OPENROUTER_MODEL
        self.client = httpx.AsyncClient(
            base_url=self.base_url,
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "HTTP-Referer": "https://studybuddy.app",
                "X-Title": "StudyBuddy"
            },
            timeout=60.0
        )
    
    async def _call_llm(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        max_retries: int = 3
    ) -> str:
        """
        Call OpenRouter LLM with retry logic.
        
        Args:
            prompt: User prompt
            system_prompt: System prompt (optional)
            max_retries: Maximum number of retries
            
        Returns:
            Generated text
        """
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        for attempt in range(max_retries):
            try:
                response = await self.client.post(
                    "/chat/completions",
                    json={
                        "model": self.model,
                        "messages": messages,
                        "temperature": 0.7
                    }
                )
                response.raise_for_status()
                data = response.json()
                return data["choices"][0]["message"]["content"]
            except Exception as e:
                if attempt == max_retries - 1:
                    raise
                # Exponential backoff
                wait_time = (2 ** attempt) + random.uniform(0, 1)
                time.sleep(wait_time)
    
    async def extract_topics(self, text: str) -> List[str]:
        """
        Extract main topics from text.
        
        Args:
            text: Input text
            
        Returns:
            List of topic strings
        """
        system_prompt = "You are an expert at analyzing educational content and extracting key topics."
        prompt = f"""Analyze the following text and extract the main topics. 
Return a JSON array of topic strings, each topic should be concise (2-5 words).

Text:
{text[:2000]}

Return only a JSON array, no other text."""
        
        response = await self._call_llm(prompt, system_prompt)
        # TODO: Parse JSON response
        return []
    
    async def generate_slide_content(
        self,
        topic: str,
        context: Optional[str] = None
    ) -> Dict[str, any]:
        """
        Generate slide content for a topic.
        
        Args:
            topic: Slide topic
            context: RAG context (optional)
            
        Returns:
            Dictionary with title, body, bulletPoints, keyConcepts
        """
        system_prompt = "You are an expert at creating educational slide content."
        
        context_text = f"\n\nRelevant context:\n{context}" if context else ""
        
        prompt = f"""Create educational slide content for the topic: {topic}
{context_text}

Return a JSON object with:
- title: string (concise slide title)
- body: string (2-3 paragraph explanation)
- bulletPoints: array of strings (3-5 key points)
- keyConcepts: array of strings (important concepts)

Return only valid JSON, no other text."""
        
        response = await self._call_llm(prompt, system_prompt)
        # TODO: Parse JSON response
        return {
            "title": topic,
            "body": "",
            "bulletPoints": [],
            "keyConcepts": []
        }
    
    async def generate_quiz_questions(
        self,
        content: str,
        num_questions: int = 5
    ) -> List[Dict[str, any]]:
        """
        Generate quiz questions from content.
        
        Args:
            content: Content to generate questions from
            num_questions: Number of questions to generate
            
        Returns:
            List of question dictionaries
        """
        system_prompt = "You are an expert at creating educational quiz questions."
        prompt = f"""Create {num_questions} multiple-choice quiz questions based on this content:

{content[:2000]}

For each question, return a JSON object with:
- question: string
- options: array of 4 strings
- correctIndex: number (0-3)
- explanation: string
- difficulty: string ("easy", "medium", "hard")

Return a JSON array of question objects, no other text."""
        
        response = await self._call_llm(prompt, system_prompt)
        # TODO: Parse JSON response
        return []
    
    async def generate_flashcards(
        self,
        content: str,
        num_cards: int = 10
    ) -> List[Dict[str, str]]:
        """
        Generate flashcards from content.
        
        Args:
            content: Content to generate flashcards from
            num_cards: Number of flashcards to generate
            
        Returns:
            List of flashcard dictionaries with 'front' and 'back'
        """
        system_prompt = "You are an expert at creating educational flashcards."
        prompt = f"""Create {num_cards} flashcards based on this content:

{content[:2000]}

For each flashcard, return a JSON object with:
- front: string (question or term)
- back: string (answer or definition)
- tags: array of strings (relevant tags)

Return a JSON array of flashcard objects, no other text."""
        
        response = await self._call_llm(prompt, system_prompt)
        # TODO: Parse JSON response
        return []
    
    async def close(self):
        """Close the HTTP client."""
        await self.client.aclose()


# Singleton instance
llm_service = LLMService()

