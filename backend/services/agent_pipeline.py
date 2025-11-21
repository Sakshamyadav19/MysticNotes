"""Multi-agent orchestration using OpenRouter."""
from __future__ import annotations

import json
import os
import uuid
from pathlib import Path
from typing import Any, Dict, List

from openai import OpenAI

from config import Config
from services.redis_memory_service import redis_memory_service


def _extract_json_block(raw: str) -> str:
    """Extract JSON content even if wrapped in Markdown fences."""
    raw = raw.strip()
    if raw.startswith("```"):
        parts = raw.split("```")
        for part in parts:
            part = part.strip()
            if part.startswith("{") or part.startswith("["):
                raw = part
                break
    return raw


def _safe_json_loads(text: str) -> Dict:
    """Safely parse JSON from LLM output."""
    try:
        # Remove markdown code blocks if present
        text = text.strip()
        if text.startswith("```json"):
            text = text[7:]
        if text.startswith("```"):
            text = text[3:]
        if text.endswith("```"):
            text = text[:-3:]
        return json.loads(text)
    except json.JSONDecodeError:
        return {}


class AgentPipeline:
    """Coordinates the 5-agent workflow for StudyBuddy."""

    def __init__(self):
        self.client = OpenAI(
            base_url=Config.OPENROUTER_BASE_URL,
            api_key=Config.OPENROUTER_API_KEY,
        )
        self.model = Config.OPENROUTER_MODEL
        self.prompts_dir = Path(__file__).resolve().parent.parent / "prompts"
        self.memory_service = redis_memory_service

    def _load_prompt(self, agent_name: str) -> str:
        """Load system prompt from file."""
        prompt_path = self.prompts_dir / f"{agent_name}_agent.txt"
        if not prompt_path.exists():
            raise FileNotFoundError(f"Prompt file not found: {prompt_path}")
        return prompt_path.read_text(encoding="utf-8")

    def _generate_image(self, prompt: str) -> str:
        """Generate an image using OpenRouter (Gemini 2.5 Flash Image)."""
        if not prompt:
            return ""
            
        print(f"Generating image for prompt: {prompt[:50]}...")
        try:
            response = self.client.chat.completions.create(
                model="google/gemini-2.5-flash-image",
                messages=[
                    {"role": "user", "content": prompt}
                ],
            )
            # Gemini Flash Image returns the image URL in the content
            # or sometimes as a markdown image link. We need to extract the URL.
            content = response.choices[0].message.content
            
            # Extract URL from markdown ![alt](url) or just return content if it's a direct URL
            import re
            match = re.search(r"\((https?://[^\)]+)\)", content)
            if match:
                return match.group(1)
            
            # If no markdown link, check if the content itself is a URL
            if content.startswith("http"):
                return content.strip()
                
            return ""
        except Exception as e:
            print(f"[ImageGeneration] Failed: {e}")
            return ""

    def _chat(self, system_prompt: str, user_input: str, model: str = None) -> str:
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_input},
        ]
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=0.4,
                response_format={"type": "json_object"}, # Enforce JSON if supported
            )
        except Exception:
             # Fallback if json_object is not supported by the specific model or provider
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=0.4,
            )

        message = response.choices[0].message
        if isinstance(message.content, str):
            return message.content
        
        segments = []
        for part in message.content or []:
            if isinstance(part, dict) and part.get("type") == "text":
                segments.append(part.get("text", ""))
        return " ".join(segments).strip()

    def run_agents(
        self,
        raw_text: str,
        slide_target: int = 6,
        quiz_target: int = 6,
        flashcard_target: int = 6,
        user_id: str = "default_user",
        user_provided_topic: str = None
    ) -> Dict[str, Any]:
        """
        Orchestrates the multi-agent pipeline with personalized content generation.
        
        WORKFLOW:
        1. Topic Generator Agent: Extract single topic from input (or use provided topic)
        2. Generate User Summary from Redis based on extracted topic
        3. Main Agent: Clean content specifically for that topic using user summary
        4. Intro Agent: Generate introduction/overview
        5. Summary Agent: Summarize cleaned content
        6. Slides Agent: Generate slides from cleaned content
        7. Quiz Agent: Generate quiz from cleaned content
        8. Flashcards Agent: Generate flashcards from cleaned content
        9. Image Prompt Agent: Generate image prompts for slides
        10. Store topic studied and user memory in Redis
        """
        
        # 0. Topic Generator Agent - Extract single topic
        print(f"Generating personalized content for user: {user_id}")
        print("=" * 60)
        
        if user_provided_topic:
            # User explicitly provided a topic
            main_topic = user_provided_topic
            print(f"✓ Using user-provided topic: {main_topic}")
        else:
            # Extract topic from raw input
            print("Running Topic Generator Agent...")
            topic_prompt = self._load_prompt("topic_generator")
            topic_user_input = f"Raw Input:\n{raw_text[:2000]}"
            raw_topic_output = self._chat(topic_prompt, topic_user_input)
            topic_output = _safe_json_loads(raw_topic_output)
            main_topic = topic_output.get("topic", "General Topic")
            print(f"✓ Extracted topic: {main_topic}")
        
        # 1. Generate User Summary based on topic
        print(f"\nGenerating user summary for topic: '{main_topic}'...")
        user_summary = self.memory_service.generate_user_summary(user_id, main_topic)
        print(f"✓ User summary generated")
        print(f"\nUser Summary:\n{'-' * 60}\n{user_summary}\n{'-' * 60}\n")

        # 2. Main Agent - Clean content specifically for the topic
        print("Running Main Agent (topic-focused cleaning)...")
        main_prompt = self._load_prompt("main")
        main_user_input = f"""User Summary:
{user_summary}

Topic to Focus On:
{main_topic}

Raw Text:
{raw_text[:15000]}

Instructions: Clean and extract ONLY content related to '{main_topic}'. Remove all unrelated information."""
        raw_main_output = self._chat(main_prompt, main_user_input)
        main_output = _safe_json_loads(raw_main_output)
        
        # Use the topic from Topic Generator, not from Main Agent
        cleaned_content = main_output.get("cleanedContent", raw_text)
        
        print(f"✓ Content cleaned and focused on: {main_topic}")

        # 3. Intro Agent - Generate introduction/overview
        print("\nRunning Intro Agent...")
        intro_prompt = self._load_prompt("intro")
        intro_user_input = f"""Main Topic: {main_topic}

Cleaned Content:
{cleaned_content}"""
        raw_intro = self._chat(intro_prompt, intro_user_input)
        intro_output = _safe_json_loads(raw_intro)
        print("✓ Intro generated")

        # 4. Summary Agent
        print("\nRunning Summary Agent...")
        summary_prompt = self._load_prompt("summary")
        summary_user_input = f"""Main Topic: {main_topic}

Cleaned Content:
{cleaned_content}"""
        raw_summary = self._chat(summary_prompt, summary_user_input)
        summary_output = _safe_json_loads(raw_summary)
        print("✓ Summary generated")

        # 5. Slides Agent
        print("Running Slides Agent...")
        slides_prompt = self._load_prompt("slides")
        slides_user_input = f"""Main Topic: {main_topic}

Cleaned Content:
{cleaned_content}"""
        raw_slides = self._chat(slides_prompt, slides_user_input)
        slides_output = _safe_json_loads(raw_slides)
        print("✓ Slides generated")

        # 6. Quiz Agent
        print("Running Quiz Agent...")
        quiz_prompt = self._load_prompt("quiz")
        quiz_user_input = f"""Main Topic: {main_topic}

Cleaned Content:
{cleaned_content}"""
        raw_quiz = self._chat(quiz_prompt, quiz_user_input)
        quiz_output = _safe_json_loads(raw_quiz)
        print("✓ Quiz generated")

        # 7. Flashcards Agent
        print("Running Flashcards Agent...")
        flashcards_prompt = self._load_prompt("flashcards")
        flashcards_user_input = f"""Main Topic: {main_topic}

Cleaned Content:
{cleaned_content}"""
        raw_flashcards = self._chat(flashcards_prompt, flashcards_user_input)
        flashcards_output = _safe_json_loads(raw_flashcards)
        print("✓ Flashcards generated")

        slides = self._normalize_slides(slides_output, slide_target, main_topic)
        
        # 8. Image Prompt Agent & Image Generation
        print("Running Image Prompt Agent & Generating Images...")
        image_prompt_system = self._load_prompt("image_prompt")
        for slide in slides:
            slide_context = f"""
            Main Topic: {main_topic}
            Slide Title: {slide['title']}
            Slide Body: {slide['body']}
            Slide Bullets: {json.dumps(slide['bulletPoints'])}
            """
            try:
                # 1. Generate Prompt
                raw_img_prompt = self._chat(image_prompt_system, slide_context)
                img_prompt_data = _safe_json_loads(raw_img_prompt)
                prompt = img_prompt_data.get("imagePrompt", "")
                slide["imagePrompt"] = prompt
                
                # 2. Generate Image
                if prompt:
                    image_url = self._generate_image(prompt)
                    if image_url:
                        slide["imageUrl"] = image_url
                        print(f"✓ Image generated for slide {slide['index']}")
                    else:
                        print(f"⚠ Failed to generate image for slide {slide['index']}")
                
            except Exception as e:
                print(f"[ImageAgent] Failed for slide {slide['index']}: {e}")
                slide["imagePrompt"] = ""
        print("✓ Image prompts and images generated")

        quiz = self._normalize_quiz(quiz_output)
        flashcards = self._normalize_flashcards(flashcards_output)
        
        # 9. Store Learning Data
        print("\nStoring learning data in Redis...")
        
        # Store that user studied this topic
        from datetime import datetime
        timestamp = datetime.utcnow().isoformat()
        self.memory_service.store_topic_studied(user_id, main_topic, timestamp)
        
        # Store conversation memory
        self.memory_service.store_user_memory(
            user_id=user_id,
            conversation=[
                {"role": "user", "content": f"Study material about {main_topic}"},
                {"role": "assistant", "content": f"Generated summary: {summary_output.get('summary', '')}"}
            ],
            metadata={"topic": main_topic, "type": "study_generation", "timestamp": timestamp}
        )
        
        print(f"✓ Learning data stored")
        print("=" * 60)
        print(f"✅ Personalized content generated for user {user_id}")
        print(f"   Topic: {main_topic}")
        print(f"   Slides: {len(slides)}")
        print(f"   Quiz Questions: {len(quiz)}")
        print(f"   Flashcards: {len(flashcards)}")
        print("=" * 60)

        return {
            "mainTopic": main_topic,
            "cleanedContent": cleaned_content,
            "intro": intro_output.get("intro", ""),
            "summary": summary_output.get("summary", ""),
            "keyIdeas": summary_output.get("keyIdeas", []),
            "slides": slides,
            "quiz": quiz,
            "flashcards": flashcards,
        }

    def _normalize_slides(
        self, slides_data: Any, target: int, topic: str
    ) -> List[Dict[str, Any]]:
        normalized: List[Dict[str, Any]] = []
        slides_list = slides_data.get("slides", []) if isinstance(slides_data, dict) else []
        
        if not isinstance(slides_list, list):
            return normalized

        for idx, slide in enumerate(slides_list[:target], start=1):
            normalized.append(
                {
                    "index": idx - 1,
                    "title": slide.get("title") or f"{topic} Slide {idx}",
                    "body": slide.get("body") or "",
                    "bulletPoints": slide.get("bulletPoints") or [],
                    "keyConcepts": slide.get("bulletPoints", [])[:3], # Reuse bullets as concepts if missing
                    "imageDescription": slide.get("imageDescription"),
                    "imageUrl": None,
                    "audioUrl": None,
                }
            )
        return normalized

    def _normalize_quiz(self, quiz_data: Any) -> List[Dict[str, Any]]:
        normalized: List[Dict[str, Any]] = []
        quiz_list = quiz_data.get("quizzes", []) if isinstance(quiz_data, dict) else []

        if not isinstance(quiz_list, list):
            return normalized

        for item in quiz_list:
            options = item.get("options") or []
            correct_index = item.get("correctAnswerIndex", 0)
            normalized.append(
                {
                    "id": str(uuid.uuid4()),
                    "question": item.get("question", "Question"),
                    "options": options,
                    "correctIndex": correct_index,
                    "explanation": item.get("explanation", ""),
                    "difficulty": item.get("difficulty", "medium"),
                }
            )
        return normalized

    def _normalize_flashcards(self, cards_data: Any) -> List[Dict[str, Any]]:
        normalized: List[Dict[str, Any]] = []
        cards_list = cards_data.get("flashcards", []) if isinstance(cards_data, dict) else []

        if not isinstance(cards_list, list):
            return normalized

        for card in cards_list:
            normalized.append(
                {
                    "id": str(uuid.uuid4()),
                    "front": card.get("front", "").strip(),
                    "back": card.get("back", "").strip(),
                    "imageUrl": None,
                    "audioUrl": None,
                    "tags": [],
                }
            )
        return normalized

    def run_context_agent(self, raw_context: str, topic: str) -> str:
        """
        Runs the Context Cleaning Agent to filter Notion data.
        """
        print("Running Context Cleaning Agent...")
        prompt = self._load_prompt("context_cleaning")
        user_input = f"Main Topic: {topic}\n\nRaw Notion Content:\n{raw_context[:20000]}" # Limit context
        try:
            raw_output = self._chat(prompt, user_input)
            output = _safe_json_loads(raw_output)
            return output.get("relevantContext", "")
        except Exception as e:
            print(f"[ContextAgent] Failed: {e}")
            return ""


agent_pipeline = AgentPipeline()


