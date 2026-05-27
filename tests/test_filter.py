import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.processors.filter import FilterProcessor

def test_filter():
    keywords = ["python", "ai", "machine learning"]
    processor = FilterProcessor(keywords)
    
    items = [
        {"title": "Python is great", "content": "I love coding in Python."},
        {"title": "Cooking recipes", "content": "How to make pasta."},
        {"title": "AI news", "content": "DeepMind releases new model."},
        {"title": "Java tutorial", "content": "Classes and objects."}
    ]
    
    print("Testing Filter...")
    filtered = processor.filter(items)
    
    assert len(filtered) == 2, f"Expected 2 items, got {len(filtered)}"
    
    titles = [item['title'] for item in filtered]
    assert "Python is great" in titles
    assert "AI news" in titles
    assert "Cooking recipes" not in titles
    
    print("\n✅ Filter Test Passed!")

if __name__ == "__main__":
    test_filter()
