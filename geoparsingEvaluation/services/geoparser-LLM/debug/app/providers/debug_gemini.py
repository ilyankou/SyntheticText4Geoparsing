import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..')))

from app.providers.gemini import gemini_ask, gemini_location_extraction
from app.prompts import (BaseSystemPrompt, BaseUserPrompt)

def debug_gemini_ask():
    print("Running gemini_ask...")
    system_prompt = BaseSystemPrompt(role="system", content="You are a helpful assistant.")
    user_prompt = BaseUserPrompt(role="user", content="What is the capital of France?")
    response = gemini_ask(system_prompt, user_prompt, model="gemini-1.5-flash")
    print("Response:", response)

def debug_gemini_location_extraction():
    print("Running gemini_location_extraction...")
    text = "The location Eiffel Tower is located in Paris, which is located in France."
    api_key = input("Enter your Gemini API key: ")
    response = gemini_location_extraction(text, api_key=api_key)
    print("Response:", response)

if __name__ == "__main__":
    #debug_gemini_ask()
    debug_gemini_location_extraction()