import requests
import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

from app.models import OllamaKwargs
from app.prompts import (BaseSystemPrompt, BaseUserPrompt, 
                        LocationExtractionSystemPrompt, LocationExtractionUserPrompt, LocationList)

PORT = 8000
BASE_URL = f"http://localhost:{PORT}"

def debug_heartbeat():
    response = requests.get(f"{BASE_URL}/heartbeat")
    print(response.status_code)
    assert response.status_code == 200

def debug_ollama_ask():
    system_prompt = BaseSystemPrompt()
    user_prompt = BaseUserPrompt()
    kwargs = OllamaKwargs().model_dump()
    response = requests.post(f"{BASE_URL}/ollama_ask", json={
        "system_prompt": system_prompt.model_dump(),
        "user_prompt": user_prompt.model_dump(),
        "ollama_kwargs": kwargs
    })
    print(response.status_code)
    assert response.status_code == 200
    print("Response:", response.json())

def debug_ollama_location_extraction():
    system_prompt = LocationExtractionSystemPrompt()
    user_prompt = LocationExtractionUserPrompt()
    kwargs = OllamaKwargs(format=LocationList.model_json_schema(), options={"temperature": 0.0}).model_dump()
    response = requests.post(f"{BASE_URL}/ollama_location_extraction", json={
        "system_prompt": system_prompt.model_dump(),
        "user_prompt": user_prompt.model_dump(),
        "ollama_kwargs": kwargs
    })
    print(response.status_code)
    assert response.status_code == 200
    print("Response:", response.json())

if __name__ == "__main__":
    # debug_heartbeat()
    # debug_ollama_ask()
    debug_ollama_location_extraction()