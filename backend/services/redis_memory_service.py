import logging
import asyncio
from typing import List, Dict, Optional
from datetime import datetime, timedelta
from agent_memory_client import MemoryAPIClient, MemoryClientConfig
from config import Config

class RedisMemoryService:
    """
    Enhanced service to interact with the Redis Agent Memory Server.
    Handles per-user learning analytics including quiz stats, weaknesses,
    preferences, and personalized content generation.
    """
    def __init__(self):
        self.base_url = Config.REDIS_MEMORY_URL
        # Ensure base_url doesn't have trailing slash if the lib appends paths
        if self.base_url.endswith("/"):
            self.base_url = self.base_url[:-1]
            
        config = MemoryClientConfig(base_url=self.base_url)
        self.client = MemoryAPIClient(config=config)
        self.logger = logging.getLogger(__name__)

    def _run_async(self, coro):
        """Helper to run async coroutines in a new event loop."""
        try:
            loop = asyncio.get_event_loop()
            if loop.is_closed():
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
        except RuntimeError:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
        
        return loop.run_until_complete(coro)

    # ==================== Original Methods (Enhanced) ====================
    
    def get_user_memory(self, user_id: str, query: str, limit: int = 5) -> str:
        """
        Fetches relevant memory for a user based on a query.
        """
        try:
            from agent_memory_client.filters import UserId
            
            async def _search():
                return await self.client.search_long_term_memory(
                    text=query,
                    user_id=UserId(eq=user_id),
                    limit=limit
                )

            results = self._run_async(_search())
            
            if not results or not results.memories:
                return ""

            memory_text = []
            for res in results.memories:
                memory_text.append(res.text)
            
            return "\n".join(memory_text)
        except Exception as e:
            self.logger.error(f"Failed to get user memory: {e}")
            return ""

    def store_user_memory(self, user_id: str, conversation: List[Dict], metadata: Optional[Dict] = None) -> bool:
        """
        Stores a conversation or interaction in the user's memory.
        """
        try:
            from agent_memory_client.models import ClientMemoryRecord
            
            text_content = ""
            for msg in conversation:
                role = msg.get("role", "unknown")
                content = msg.get("content", "")
                text_content += f"{role}: {content}\n"
            
            if metadata:
                text_content += f"\nMetadata: {metadata}"

            memory_record = ClientMemoryRecord(
                text=text_content,
                user_id=user_id,
            )

            async def _store():
                await self.client.create_long_term_memory(
                    memories=[memory_record]
                )

            self._run_async(_store())
            return True
        except Exception as e:
            self.logger.error(f"Failed to store user memory: {e}")
            return False

    # ==================== Learning Analytics Methods ====================
    
    def store_quiz_performance(self, user_id: str, topic: str, correct: int, total: int) -> bool:
        """
        Store quiz performance for a specific topic.
        Format: user:<userId>:quiz_stats:<topic>
        """
        try:
            from agent_memory_client.models import ClientMemoryRecord
            
            timestamp = datetime.utcnow().isoformat()
            accuracy = correct / total if total > 0 else 0
            
            text_content = f"""Quiz Performance:
Topic: {topic}
Correct: {correct}/{total}
Accuracy: {accuracy:.2%}
Timestamp: {timestamp}
"""
            
            memory_record = ClientMemoryRecord(
                text=text_content,
                user_id=user_id,
            )

            async def _store():
                await self.client.create_long_term_memory(
                    memories=[memory_record]
                )

            self._run_async(_store())
            
            # Update weakness/mastery scores based on performance
            if accuracy < 0.7:
                self.update_weakness_scores(user_id, {topic: 1 - accuracy})
            else:
                self.update_mastery_scores(user_id, {topic: accuracy})
            
            return True
        except Exception as e:
            self.logger.error(f"Failed to store quiz performance: {e}")
            return False

    def store_topic_studied(self, user_id: str, topic: str, timestamp: Optional[str] = None) -> bool:
        """
        Record that a user studied a specific topic.
        """
        try:
            from agent_memory_client.models import ClientMemoryRecord
            
            if timestamp is None:
                timestamp = datetime.utcnow().isoformat()
            
            text_content = f"Studied topic: {topic} at {timestamp}"
            
            memory_record = ClientMemoryRecord(
                text=text_content,
                user_id=user_id,
            )

            async def _store():
                await self.client.create_long_term_memory(
                    memories=[memory_record]
                )

            self._run_async(_store())
            return True
        except Exception as e:
            self.logger.error(f"Failed to store topic studied: {e}")
            return False

    def store_learning_preference(self, user_id: str, style: str) -> bool:
        """
        Store user's preferred learning style (visual/textual/audio).
        """
        try:
            from agent_memory_client.models import ClientMemoryRecord
            
            text_content = f"Learning preference: {style}"
            
            memory_record = ClientMemoryRecord(
                text=text_content,
                user_id=user_id,
            )

            async def _store():
                await self.client.create_long_term_memory(
                    memories=[memory_record]
                )

            self._run_async(_store())
            return True
        except Exception as e:
            self.logger.error(f"Failed to store learning preference: {e}")
            return False

    def update_weakness_scores(self, user_id: str, weaknesses: Dict[str, float]) -> bool:
        """
        Update weakness scores for topics.
        Higher score = weaker understanding.
        """
        try:
            from agent_memory_client.models import ClientMemoryRecord
            
            text_content = "Weakness scores:\n"
            for topic, score in weaknesses.items():
                text_content += f"- {topic}: {score:.2f}\n"
            
            memory_record = ClientMemoryRecord(
                text=text_content,
                user_id=user_id,
            )

            async def _store():
                await self.client.create_long_term_memory(
                    memories=[memory_record]
                )

            self._run_async(_store())
            return True
        except Exception as e:
            self.logger.error(f"Failed to update weakness scores: {e}")
            return False

    def update_mastery_scores(self, user_id: str, masteries: Dict[str, float]) -> bool:
        """
        Update mastery scores for topics.
        Higher score = stronger understanding.
        """
        try:
            from agent_memory_client.models import ClientMemoryRecord
            
            text_content = "Mastery scores:\n"
            for topic, score in masteries.items():
                text_content += f"- {topic}: {score:.2f}\n"
            
            memory_record = ClientMemoryRecord(
                text=text_content,
                user_id=user_id,
            )

            async def _store():
                await self.client.create_long_term_memory(
                    memories=[memory_record]
                )

            self._run_async(_store())
            return True
        except Exception as e:
            self.logger.error(f"Failed to update mastery scores: {e}")
            return False

    # ==================== Retrieval Methods ====================
    
    def get_user_profile(self, user_id: str) -> Dict:
        """
        Get complete user learning profile.
        """
        try:
            from agent_memory_client.filters import UserId
            
            async def _search():
                return await self.client.search_long_term_memory(
                    text="user profile learning history quiz performance preferences",
                    user_id=UserId(eq=user_id),
                    limit=50
                )

            results = self._run_async(_search())
            
            profile = {
                "user_id": user_id,
                "topics_studied": [],
                "weak_topics": [],
                "strong_topics": [],
                "learning_style": "textual",  # default
                "quiz_performance": {},
                "recent_activity": []
            }
            
            if not results or not results.memories:
                return profile
            
            # Parse memories to build profile
            for memory in results.memories:
                text = memory.text
                
                if "Studied topic:" in text:
                    topic = text.split("Studied topic:")[1].split("at")[0].strip()
                    if topic not in profile["topics_studied"]:
                        profile["topics_studied"].append(topic)
                
                if "Quiz Performance:" in text:
                    lines = text.split("\n")
                    topic = None
                    correct = total = 0
                    for line in lines:
                        if line.startswith("Topic:"):
                            topic = line.split("Topic:")[1].strip()
                        elif "Correct:" in line:
                            parts = line.split("Correct:")[1].strip().split("/")
                            correct = int(parts[0])
                            total = int(parts[1])
                    
                    if topic:
                        profile["quiz_performance"][topic] = {
                            "correct": correct,
                            "total": total,
                            "accuracy": correct / total if total > 0 else 0
                        }
                
                if "Weakness scores:" in text:
                    lines = text.split("\n")[1:]
                    for line in lines:
                        if line.strip().startswith("-"):
                            parts = line.strip()[2:].split(":")
                            if len(parts) == 2:
                                topic = parts[0].strip()
                                score = float(parts[1].strip())
                                profile["weak_topics"].append({"topic": topic, "score": score})
                
                if "Mastery scores:" in text:
                    lines = text.split("\n")[1:]
                    for line in lines:
                        if line.strip().startswith("-"):
                            parts = line.strip()[2:].split(":")
                            if len(parts) == 2:
                                topic = parts[0].strip()
                                score = float(parts[1].strip())
                                profile["strong_topics"].append({"topic": topic, "score": score})
                
                if "Learning preference:" in text:
                    style = text.split("Learning preference:")[1].strip()
                    profile["learning_style"] = style
            
            # Sort weak/strong topics by score
            profile["weak_topics"] = sorted(profile["weak_topics"], key=lambda x: x["score"], reverse=True)
            profile["strong_topics"] = sorted(profile["strong_topics"], key=lambda x: x["score"], reverse=True)
            
            return profile
        except Exception as e:
            self.logger.error(f"Failed to get user profile: {e}")
            return {
                "user_id": user_id,
                "topics_studied": [],
                "weak_topics": [],
                "strong_topics": [],
                "learning_style": "textual",
                "quiz_performance": {},
                "recent_activity": []
            }

    def get_weak_topics(self, user_id: str, limit: int = 5) -> List[str]:
        """Get user's weakest topics."""
        profile = self.get_user_profile(user_id)
        return [item["topic"] for item in profile["weak_topics"][:limit]]

    def get_strong_topics(self, user_id: str, limit: int = 5) -> List[str]:
        """Get user's strongest topics."""
        profile = self.get_user_profile(user_id)
        return [item["topic"] for item in profile["strong_topics"][:limit]]

    def get_recent_topics(self, user_id: str, days: int = 7) -> List[str]:
        """Get recently studied topics."""
        profile = self.get_user_profile(user_id)
        return profile["topics_studied"][-10:]  # Return last 10 topics

    def get_quiz_stats(self, user_id: str, topic: str) -> Dict:
        """Get quiz performance for a specific topic."""
        profile = self.get_user_profile(user_id)
        return profile["quiz_performance"].get(topic, {"correct": 0, "total": 0, "accuracy": 0})

    def get_learning_style(self, user_id: str) -> str:
        """Get user's preferred learning style."""
        profile = self.get_user_profile(user_id)
        return profile["learning_style"]

    def generate_user_summary(self, user_id: str, topic: str) -> str:
        """
        Generate a natural language summary of user's knowledge about a topic.
        This summary is injected into agent prompts for personalization.
        """
        try:
            profile = self.get_user_profile(user_id)
            
            # Check if user has studied this topic before
            has_studied = topic in profile["topics_studied"]
            
            # Check quiz performance
            quiz_stats = profile["quiz_performance"].get(topic, None)
            
            # Check if topic is in weak/strong lists
            is_weak = any(item["topic"] == topic for item in profile["weak_topics"])
            is_strong = any(item["topic"] == topic for item in profile["strong_topics"])
            
            # Build summary
            summary_parts = []
            
            if not has_studied and not quiz_stats:
                summary_parts.append(f"User has not studied '{topic}' before. This is their first time learning this topic.")
                summary_parts.append("Recommendation: Provide beginner-friendly content with clear explanations and examples.")
            else:
                summary_parts.append(f"User has previously studied '{topic}'.")
                
                if quiz_stats:
                    accuracy = quiz_stats["accuracy"]
                    if accuracy < 0.5:
                        summary_parts.append(f"Quiz performance: {quiz_stats['correct']}/{quiz_stats['total']} ({accuracy:.0%}) - Poor understanding.")
                        summary_parts.append("Recommendation: Simplify explanations, add more examples, focus on fundamentals.")
                    elif accuracy < 0.7:
                        summary_parts.append(f"Quiz performance: {quiz_stats['correct']}/{quiz_stats['total']} ({accuracy:.0%}) - Moderate understanding.")
                        summary_parts.append("Recommendation: Provide intermediate-level content with some advanced concepts.")
                    else:
                        summary_parts.append(f"Quiz performance: {quiz_stats['correct']}/{quiz_stats['total']} ({accuracy:.0%}) - Strong understanding.")
                        summary_parts.append("Recommendation: Provide advanced content, deeper explanations, and challenging material.")
                
                if is_weak:
                    summary_parts.append(f"'{topic}' is identified as a weak area for this user.")
                elif is_strong:
                    summary_parts.append(f"'{topic}' is identified as a strong area for this user.")
            
            # Add learning style preference
            learning_style = profile["learning_style"]
            if learning_style == "visual":
                summary_parts.append("User prefers visual learning: Emphasize diagrams, charts, and visual aids.")
            elif learning_style == "audio":
                summary_parts.append("User prefers audio learning: Provide detailed verbal explanations.")
            else:
                summary_parts.append("User prefers textual learning: Provide detailed written explanations.")
            
            # Add overall experience level
            total_topics = len(profile["topics_studied"])
            if total_topics == 0:
                summary_parts.append("Overall: Complete beginner with no prior learning history.")
            elif total_topics < 5:
                summary_parts.append("Overall: Novice learner with limited experience.")
            elif total_topics < 15:
                summary_parts.append("Overall: Intermediate learner with moderate experience.")
            else:
                summary_parts.append("Overall: Advanced learner with extensive experience.")
            
            return "\n".join(summary_parts)
        except Exception as e:
            self.logger.error(f"Failed to generate user summary: {e}")
            return "No user history available. Treat as a beginner and provide foundational content."

redis_memory_service = RedisMemoryService()
