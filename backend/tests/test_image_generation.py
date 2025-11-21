import unittest
from unittest.mock import MagicMock, patch
import sys
import os

# Add backend to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../')))

from services.agent_pipeline import AgentPipeline
from services.sanity_service import SanityService

class TestImageGeneration(unittest.TestCase):
    def setUp(self):
        self.pipeline = AgentPipeline()
        self.sanity_service = SanityService()
        
    @patch('services.agent_pipeline.AgentPipeline._chat')
    @patch('services.agent_pipeline.AgentPipeline._generate_image')
    def test_image_generation_in_pipeline(self, mock_generate_image, mock_chat):
        # Mock agent responses
        mock_chat.side_effect = [
            '{"topic": "Test Topic"}', # Topic Generator
            '{"cleanedContent": "Cleaned content"}', # Main Agent
            '{"intro": "Intro"}', # Intro Agent
            '{"summary": "Summary"}', # Summary Agent
            '{"slides": [{"index": 0, "title": "Slide 1", "body": "Body 1", "bulletPoints": ["bp1"]}]}', # Slides Agent
            '{"quiz": []}', # Quiz Agent
            '{"flashcards": []}', # Flashcards Agent
            '{"imagePrompt": "A test image prompt"}' # Image Prompt Agent
        ]
        
        mock_generate_image.return_value = "https://openrouter.ai/generated-image.jpg"
        
        # Mock memory service to avoid Redis calls
        self.pipeline.memory_service = MagicMock()
        self.pipeline.memory_service.generate_user_summary.return_value = "User summary"
        
        # Run pipeline
        result = self.pipeline.run_agents("Raw text", user_id="test_user")
        
        # Verify image prompt was generated
        self.assertIn("slides", result)
        slide = result["slides"][0]
        self.assertEqual(slide["imagePrompt"], "A test image prompt")
        self.assertEqual(slide["imageUrl"], "https://openrouter.ai/generated-image.jpg")
        
    @patch('services.sanity_service.requests.get')
    @patch('services.sanity_service.requests.post')
    def test_sanity_image_upload(self, mock_post, mock_get):
        # Mock download response
        mock_get.return_value.status_code = 200
        mock_get.return_value.content = b"fake_image_data"
        mock_get.return_value.headers = {"content-type": "image/jpeg"}
        
        # Mock upload response
        mock_post.return_value.status_code = 200
        mock_post.return_value.json.return_value = {
            "document": {"_id": "image-1234567890-1920x1080-jpg"}
        }
        
        # Test upload_image_from_url
        asset_id = self.sanity_service.upload_image_from_url("https://example.com/image.jpg")
        self.assertEqual(asset_id, "image-1234567890-1920x1080-jpg")
        
        # Test sync_study_package updates URL
        package = {
            "id": "pkg1",
            "slides": [
                {
                    "title": "Slide 1", 
                    "imageUrl": "https://example.com/image.jpg",
                    "imagePrompt": "prompt"
                }
            ]
        }
        
        # Mock mutate to avoid actual Sanity calls
        self.sanity_service.mutate = MagicMock()
        
        self.sanity_service.sync_study_package(package)
        
        # Verify URL was updated to Sanity CDN
        expected_url = f"https://cdn.sanity.io/images/{self.sanity_service.project_id}/{self.sanity_service.dataset}/1234567890-1920x1080.jpg"
        self.assertEqual(package["slides"][0]["imageUrl"], expected_url)

if __name__ == '__main__':
    unittest.main()
