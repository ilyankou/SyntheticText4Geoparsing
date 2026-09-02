import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

from fastapi import APIRouter
from google import genai
import re
from typing import List

from app.prompts import (BaseSystemPrompt, BaseUserPrompt,
                         LocationExtractionSystemPrompt, LocationExtractionUserPrompt, LocationList)
from app.service_utilities.models import Location

router = APIRouter(
    prefix="/gemini_",
    tags=["gemini"]
)

# # Set API key from environment variable
# API_KEY = os.getenv("GEMINI_API_KEY")
# if not API_KEY:
#     raise ValueError("GEMINI_API_KEY environment variable is not set.")

@router.post("ask")
def gemini_ask(system_prompt: BaseSystemPrompt, user_prompt: BaseUserPrompt, model: str = "gemini-3.1-flash-lite", api_key: str = None):
    # Initialize the client
    client = genai.Client(api_key=api_key)

    response = client.models.generate_content(
        model=model,
        contents=user_prompt.content,
        config=genai.types.GenerateContentConfig(
            system_instruction=system_prompt.content
        )
    )
    text_response = response.text
    return text_response

@router.post("location_extraction")
def gemini_location_extraction(text: str, model: str = "gemini-3.1-flash-lite", api_key: str = None) -> List[Location]:
    # Initialize the client
    client = genai.Client(api_key=api_key)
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
    response_text = response.text
    validated_response = LocationList.model_validate_json(response_text)
    location_entities = validated_response.locations

    # Map each extracted entity to its character span in the original text
    spans = []
    idx = 0
    for entity in location_entities:
        # Find the next occurrence of the entity in the text starting from idx
        name = entity.name
        match = re.search(re.escape(name), text[idx:])
        if match:
            start = idx + match.start()
            end = idx + match.end()
            spans.append((entity, start, end))
            idx = end
        else:
            # Fallback: skip this entity if not found
            spans.append((entity, idx, idx + len(name)))
            idx += len(name)

    # Iterate through the classified text and spans to extract LOCATION entities
    locations = []
    for i, (entity, (_, token_start, token_end)) in enumerate(zip(location_entities, spans)):
        locations.append(Location(ID="", name=entity.name, state=entity.state, country=entity.country, continent=entity.continent, label="LOCATION",
                                    start_idx=token_start, end_idx=token_end))

    return locations