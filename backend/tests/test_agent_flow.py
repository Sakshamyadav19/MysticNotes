import unittest
from unittest.mock import MagicMock, patch
import json
from services.agent_pipeline import AgentPipeline

class TestAgentPipeline(unittest.TestCase):
    @patch("services.agent_pipeline.OpenAI")
    def test_run_agents(self, mock_openai):
        # Mock the OpenAI client and response
        mock_client = MagicMock()
        mock_openai.return_value = mock_client
        
        # Mock responses for each agent
        # 1. Main Agent
        main_response = {
            "mainTopic": "Photosynthesis",
            "cleanedContent": "Photosynthesis is the process..."
        }
        
        # 2. Summary Agent
        summary_response = {
            "summary": "Plants make food.",
            "keyIdeas": ["Sunlight", "Chlorophyll"]
        }
        
        # 3. Slides Agent
        slides_response = {
            "slides": [
                {"title": "Intro", "body": "Basics", "bulletPoints": ["A", "B"]}
            ]
        }
        
        # 4. Quiz Agent
        quiz_response = {
            "quizzes": [
                {"question": "What is it?", "options": ["A", "B", "C", "D"], "correctAnswerIndex": 0, "explanation": "Because."}
            ]
        }
        
        # 5. Flashcards Agent
        flashcards_response = {
            "flashcards": [
                {"front": "Sun", "back": "Star"}
            ]
        }

        # 6. Image Prompt Agent (called once per slide)
        image_prompt_response = {
            "imagePrompt": "A detailed illustration of photosynthesis."
        }
        
        # 7. Context Cleaning Agent (called once)
        context_agent_response = {
            "relevantContext": "Notion notes about photosynthesis."
        }
        
        # Configure the mock to return these responses in order
        # Note: The pipeline calls _chat 5 times for main agents + 1 time per slide for image agent.
        # We have 1 slide in the mock response.
        mock_completion = MagicMock()
        
        # We need side_effect to return different responses for each call
        def side_effect(*args, **kwargs):
            # Check if it's the context agent call (hacky check based on prompt content or order)
            # But for simplicity, let's just assume the order if we were running the full pipeline.
            # However, run_context_agent is called separately in ingestion_pipeline.
            # So we should test it separately or mock it in the pipeline run.
            
            # Let's just return a generic mock that works for all if we don't care about specific content matching
            # Or we can use a list.
            if not hasattr(side_effect, 'responses') or not side_effect.responses:
                 return MagicMock(choices=[MagicMock(message=MagicMock(content="{}"))])
            return MagicMock(choices=[MagicMock(message=MagicMock(content=json.dumps(side_effect.responses.pop(0))))])
        
        side_effect.responses = [
            main_response, 
            summary_response, 
            slides_response, 
            quiz_response, 
            flashcards_response,
            image_prompt_response # For the single slide
        ]
        mock_client.chat.completions.create.side_effect = side_effect

        pipeline = AgentPipeline()
        # Mock _load_prompt to avoid file reading
        pipeline._load_prompt = MagicMock(return_value="System Prompt")
        
        results = pipeline.run_agents("Raw text content")
        
        self.assertEqual(results["mainTopic"], "Photosynthesis")
        self.assertEqual(results["summary"], "Plants make food.")
        self.assertEqual(len(results["slides"]), 1)
        self.assertEqual(len(results["quiz"]), 1)
        self.assertEqual(len(results["flashcards"]), 1)
        self.assertEqual(results["slides"][0]["title"], "Intro")
        self.assertEqual(results["slides"][0]["imagePrompt"], "A detailed illustration of photosynthesis.")
        
        # Test Context Agent separately
        side_effect.responses = [context_agent_response]
        context_result = pipeline.run_context_agent("Raw Notion", "Topic")
        self.assertEqual(context_result, "Notion notes about photosynthesis.")

if __name__ == "__main__":
    unittest.main()
