import sys
import os

# Add parent directory to path to import backend modules
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from backend.nlp_core import OfflineNLPProcessor

def test_extraction():
    print("Initializing OfflineNLPProcessor...")
    processor = OfflineNLPProcessor()
    
    test_sentences = [
        "The suspect is a male around 30 years old with narrow eyes and a pointed nose.",
        "She has long curly hair and full lips.",
        "A guy with short spiky hair and a beard.",
        "Woman with small eyes and thin eyebrows.",
        "She has a beard but long hair." # Should result in NO beard as she is female
    ]
    
    print("\n--- Starting Extraction Tests ---\n")
    
    for sentence in test_sentences:
        print(f"Input: {sentence}")
        features = processor.process_description(sentence)
        print("Output:", features)
        print("-" * 50)

if __name__ == "__main__":
    test_extraction()
