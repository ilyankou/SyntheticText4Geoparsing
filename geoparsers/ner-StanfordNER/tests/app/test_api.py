import requests
import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

PORT = 8000
BASE_URL = f"http://localhost:{PORT}"

def test_heartbeat():
    response = requests.get(f"{BASE_URL}/heartbeat")
    print(response.status_code)
    assert response.status_code == 200

def test_ner_3_EN():
    text = "Barack Obama was the 44th President of the United States."
    response = requests.post(f"{BASE_URL}/ner_3_EN", params={"text": text})
    print(response.status_code)
    assert response.status_code == 200
    print("NER Response:", response.json())

def test_ner_4_EN():
    text = "Apple Inc. is looking at buying U.K. startup for $1 billion."
    response = requests.post(f"{BASE_URL}/ner_4_EN", params={"text": text})
    print(response.status_code)
    assert response.status_code == 200
    print("NER Response:", response.json())

def test_ner_7_EN():
    text = "Microsoft Corporation is an American multinational technology company founded in 1989."
    response = requests.post(f"{BASE_URL}/ner_7_EN", params={"text": text})
    print(response.status_code)
    assert response.status_code == 200
    print("NER Response:", response.json())

if __name__ == "__main__":
    test_heartbeat()
    test_ner_3_EN()
    test_ner_4_EN()
    test_ner_7_EN()