import sys
import os
from unittest.mock import MagicMock, patch

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.processors.ai import AISummarizer

def test_ai_summarizer():
    # Mocking the API for testing purposes to avoid needing a real key in CI/Automated tests
    # unless we want to force a real call.
    # For this "Checkpoint", let's try to use a real key if present, otherwise mock it.
    
    print("Testing AI Summarizer...")
    
    items = [
        {"title": "New Python Feature", "source_id": "python_news", "content": "Python 4.0 released with no GIL."},
        {"title": "AI Takes Over", "source_id": "tech_news", "content": "AI is now coding better than humans."}
    ]

    summarizer = AISummarizer()
    
    if summarizer.model:
        print("[*] Real API Key found. Attempting real call...")
        summary = summarizer.summarize(items)
        print("\n✅ AI Summary Result:")
        print(summary)
        assert len(summary) > 0
    else:
        print("[*] No API Key found. Using Mock for verification.")
        with patch('src.processors.ai.genai.GenerativeModel') as MockModel:
            mock_instance = MockModel.return_value
            mock_instance.generate_content.return_value.text = "Mocked Summary: Python 4.0 is out and AI is great."
            
            # Re-instantiate with mock
            summarizer.model = mock_instance
            summary = summarizer.summarize(items)
            
            print("\n✅ Mocked Summary Result:")
            print(summary)
            assert "Mocked Summary" in summary

    print("\n✅ AI Summarizer Test Passed!")

if __name__ == "__main__":
    test_ai_summarizer()
