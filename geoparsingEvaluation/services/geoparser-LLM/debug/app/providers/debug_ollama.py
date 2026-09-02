import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..')))

from app.providers.ollama import ask, location_extraction, geoparse
from app.prompts import (BaseSystemPrompt, BaseUserPrompt)
from app.models import OllamaKwargs

def debug_ask():
    print("Running ollama_ask...")
    system_prompt = BaseSystemPrompt(role="system", content="You are a helpful assistant.")
    user_prompt = BaseUserPrompt(role="user", content="What is the capital of France?")
    ollama_kwargs = OllamaKwargs(model="llama3.2:latest", base_url="http://host.docker.internal:11434")
    response = ask(system_prompt, user_prompt, ollama_kwargs)
    print("Response:", response)

def debug_location_extraction():
    print("Running location_extraction...")
    text = "\"Woke up in New York to breathtaking views from the top of New York! I'm going to New York tomorrow. The rugged landscape stretches as far as the eye can see - it's a hiker's paradise. I came all the way from Germany in Europe and it was worth it! However I miss my home in Graz Street.\""
    response = location_extraction(text=text, model="llama3.1:8b", temperature=0.0)

    # New York is index 12-20, 59-67, 82-90
    # Germany is index 209 & 216
    # Europe is index 220 & 226
    # Graz Street is index 246 & 257
    print("NER Response:", response)
    assert isinstance(response, list)
    assert len(response) > 0
    new_york_entity = response[0]
    assert new_york_entity.start_idx == 12
    assert new_york_entity.end_idx == 20

def debug_geoparse():
    print("Running geoparse...")
    text = "\"Woke up in New York to breathtaking views from the top of New York! I'm going to New York tomorrow. The rugged landscape stretches as far as the eye can see - it's a hiker's paradise. I came all the way from Germany in Europe and it was worth it! However I miss my home in Graz Street.\""
    response = geoparse(text=text, model="llama3.1:8b", temperature=0.0, host="host.docker.internal", port=11434, user_agent="Test-Geocoding-Nominatim (franzwelscher@gmail.com)")
    print("Geoparse Response:", response)
    assert isinstance(response, list)
    assert len(response) > 0
    new_york_entity = response[0]
    assert new_york_entity.name == "New York"

if __name__ == "__main__":
    #debug_ollama_ask()
    # debug_ollama_location_extraction()
    # debug_location_extraction()
    debug_geoparse()