import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

from app.main import heartbeat, ner, ner_locs

def debug_heartbeat():
    response = heartbeat()
    print("Heartbeat Response:", response)
    assert response == {"status": "alive"}

def debug_ner():
    text = "Barack Obama was the 44th President of the United States."
    response = ner(text)
    print("NER Response:", response)
    assert isinstance(response, list)
    assert len(response) > 0

def debug_ner_locs():
    text = "New York is beautiful and so is Berlin, but nothing compares to Bamberg."
    response = ner_locs(text)
    print("NER Response:", response)
    assert isinstance(response, list)
    assert len(response) > 0

if __name__ == "__main__":
    # debug_heartbeat()
    # debug_ner()
    debug_ner_locs()