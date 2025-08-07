import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

from fastapi import APIRouter
from google import genai
import re

from app.prompts import (BaseSystemPrompt, BaseUserPrompt,
                         LocationExtractionSystemPrompt, LocationExtractionUserPrompt, LocationList, Location)

router = APIRouter(
    prefix="/gemini",
    tags=["gemini"]
)

# Set API key from environment variable
API_KEY = os.getenv("GEMINI_API_KEY")
if not API_KEY:
    raise ValueError("GEMINI_API_KEY environment variable is not set.")

@router.post("/ask")
def gemini_ask(system_prompt: BaseSystemPrompt, user_prompt: BaseUserPrompt, model: str = "gemini-1.5-flash"):
    # Initialize the client
    client = genai.Client(api_key=API_KEY)

    response = client.models.generate_content(
        model=model,
        contents=user_prompt.content,
        config=genai.types.GenerateContentConfig(
            system_instruction=system_prompt.content
        )
    )
    text_response = response.text
    return text_response

@router.post("/location_extraction")
def gemini_location_extraction(text: str, model: str = "gemini-1.5-flash"):
    # Initialize the client
    client = genai.Client(api_key=API_KEY)
    # Prepare Prompts
    system_prompt = LocationExtractionSystemPrompt()
    user_prompt = LocationExtractionUserPrompt()
    user_prompt.content = user_prompt.content.replace("{{TEXT}}", text)

    response = client.models.generate_content(
        model=model,
        contents=user_prompt.content,
        config=genai.types.GenerateContentConfig(
            system_instruction=system_prompt.content,
            response_mime_type="application/json",
            response_schema=LocationList,
            temperature=0.0)
        )

    # Assuming the response is a JSON string with a 'locations' field
    locations = response.text
    return locations