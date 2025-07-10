import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

from app.main import heartbeat, ner_3_EN, ner_4_EN, ner_7_EN

def debug_heartbeat():
    response = heartbeat()
    print("Heartbeat Response:", response)
    assert response == {"status": "alive"}

def debug_ner_3_EN():
    text = "Barack Obama was the 44th President of the United States."
    response = ner_3_EN(text)
    print("NER Response:", response)
    assert isinstance(response, list)
    assert len(response) > 0

def debug_ner_4_EN():
    text = "Apple Inc. is looking at buying U.K. startup for $1 billion."
    response = ner_4_EN(text)
    print("NER Response:", response)
    assert isinstance(response, list)
    assert len(response) > 0

def debug_ner_7_EN():
    text = "Microsoft Corporation is an American multinational technology company funded in 1989."
    response = ner_7_EN(text)
    print("NER Response:", response)
    assert isinstance(response, list)
    assert len(response) > 0

if __name__ == "__main__":
    # debug_heartbeat()
    debug_ner_3_EN()
    # debug_ner_4_EN()
    # debug_ner_7_EN()