import os
import sys
import asyncio
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..')))

from app.providers.ollama import ollama_ask, ollama_location_extraction
from app.prompts import (BaseSystemPrompt, BaseUserPrompt, 
                         LocationExtractionSystemPrompt, LocationExtractionUserPrompt, LocationList)
from app.models import OllamaKwargs

def debug_ollama_ask():
    print("Running ollama_ask...")
    system_prompt = BaseSystemPrompt(system="You are a helpful assistant.")
    user_prompt = BaseUserPrompt(user="What is the capital of France?")
    ollama_kwargs = OllamaKwargs()
    response = asyncio.run(ollama_ask(system_prompt, user_prompt, ollama_kwargs))
    print("Response:", response)

def debug_ollama_location_extraction():
    print("Running ollama_location_extraction...")
    system_prompt = LocationExtractionSystemPrompt()
    user_prompt = LocationExtractionUserPrompt()
    ollama_kwargs = OllamaKwargs(format=LocationList.model_json_schema(), options={"temperature": 0.0})
    response = asyncio.run(ollama_location_extraction(system_prompt, user_prompt, ollama_kwargs))
    print("Response:", response)

if __name__ == "__main__":
    # debug_heartbeat()
    # debug_ollama_ask()
    debug_ollama_location_extraction()
    