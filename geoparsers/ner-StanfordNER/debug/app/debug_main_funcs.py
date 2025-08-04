import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

from app.main import heartbeat, ner_3_EN, ner_3_EN_locs, ner_4_EN, ner_4_EN_locs, ner_7_EN, ner_7_EN_locs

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

def debug_ner_3_EN_locs():
    text = "\"Woke up to breathtaking views from the top of New York! The rugged landscape stretches as far as the eye can see - it's a hiker's paradise. I came all the way from Germany in Europe and it was worth it! However I miss my home in Graz Street.\""
    # New York is index 47 & 55
    # Germany is index 165 & 172
    # Europe is index 176 & 182
    # Graz Street is index 230 & 241
    response = ner_3_EN_locs(text)
    print("NER Response:", response)
    assert isinstance(response, list)
    assert len(response) > 0
    new_york_entity = response[0]
    assert new_york_entity['start_idx'] == 47
    assert new_york_entity['end_idx'] == 55

def debug_ner_4_EN():
    text = "Apple Inc. is looking at buying U.K. startup for $1 billion."
    response = ner_4_EN(text)
    print("NER Response:", response)
    assert isinstance(response, list)
    assert len(response) > 0

def debug_ner_4_EN_locs():
    text = "\"Woke up to breathtaking views from the top of New York! The rugged landscape stretches as far as the eye can see - it's a hiker's paradise. I came all the way from Germany in Europe and it was worth it! However I miss my home in Graz Street.\""
    # New York is index 47 & 55
    # Germany is index 165 & 172
    # Europe is index 176 & 182
    # Graz Street is index 230 & 241
    response = ner_4_EN_locs(text)
    print("NER Response:", response)
    assert isinstance(response, list)
    assert len(response) > 0
    new_york_entity = response[0]
    assert new_york_entity['start_idx'] == 47
    assert new_york_entity['end_idx'] == 55

def debug_ner_7_EN():
    text = "Microsoft Corporation is an American multinational technology company funded in 1989."
    response = ner_7_EN(text)
    print("NER Response:", response)
    assert isinstance(response, list)
    assert len(response) > 0

def debug_ner_7_EN_locs():
    text = "\"Woke up to breathtaking views from the top of New York! The rugged landscape stretches as far as the eye can see - it's a hiker's paradise. I came all the way from Germany in Europe and it was worth it! However I miss my home in Graz Street.\""
    # New York is index 47 & 55
    # Germany is index 165 & 172
    # Europe is index 176 & 182
    # Graz Street is index 230 & 241
    response = ner_7_EN_locs(text)
    print("NER Response:", response)
    assert isinstance(response, list)
    assert len(response) > 0
    new_york_entity = response[0]
    assert new_york_entity['start_idx'] == 47
    assert new_york_entity['end_idx'] == 55

if __name__ == "__main__":
    # debug_heartbeat()
    # debug_ner_3_EN()
    # debug_ner_3_EN_locs()
    # debug_ner_4_EN()
    # debug_ner_4_EN_locs()
    # debug_ner_7_EN()
    debug_ner_7_EN_locs()