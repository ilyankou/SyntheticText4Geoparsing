import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

from fastapi import APIRouter
from ollama import Client
import re

from app.prompts import (BaseSystemPrompt, BaseUserPrompt, 
                         LocationExtractionSystemPrompt, LocationExtractionUserPrompt, LocationList)
from app.models import OllamaKwargs

router = APIRouter(
    prefix="/ollama_",
    tags=["ollama"]
)

@router.post("ask")
def ollama_ask(system_prompt: BaseSystemPrompt,
                user_prompt: BaseUserPrompt,
                ollama_kwargs: OllamaKwargs):
    # Prepare Kwargs and Client
    client_kwargs = ollama_kwargs.model_dump(exclude={"model", "base_url", "format", "stream", "host"})
    ollama_kwargs = ollama_kwargs.model_dump() 
    ollama_client = Client(host=ollama_kwargs.get("base_url", "http://localhost:11434"))
    # Prepare messages
    system_prompt = system_prompt.model_dump()
    user_prompt = user_prompt.model_dump()
    messages = [system_prompt, user_prompt]  
    # Get response
    response = ollama_client.chat(
            model=ollama_kwargs.get("model", "llama3.2:latest"),
            messages=messages,
            stream=ollama_kwargs.get("stream", False),
            format=ollama_kwargs.get("format", ""),
            **client_kwargs
        )
    text = response.message.content
    
    return text

ollama_kwargs_example = OllamaKwargs(format=LocationList.model_json_schema(), 
                                     options={"temperature": 0.0},
                                     model="llama3:8b",
                                     base_url="http://host.docker.internal:11434")
@router.post("location_extraction")
def ollama_location_extraction(text:str):
    # Prepare Kwargs and Client
    ollama_kwargs = ollama_kwargs_example
    client_kwargs = ollama_kwargs.model_dump(exclude={"model", "base_url", "format", "stream", "host"})
    ollama_kwargs = ollama_kwargs.model_dump() 
    ollama_client = Client(host=ollama_kwargs.get("base_url", "http://localhost:11434"))
    # Prepare messages
    system_prompt = LocationExtractionSystemPrompt()
    user_prompt = LocationExtractionUserPrompt()
    user_prompt.content = user_prompt.content.replace("{{TEXT}}", text)
    messages = [system_prompt, user_prompt]  
    # Get response
    response = ollama_client.chat(
            model=ollama_kwargs.get("model", "llama3.2:latest"),
            messages=messages,
            stream=ollama_kwargs.get("stream", False),
            format=ollama_kwargs.get("format", ""),
            **client_kwargs
        )
    response = response.message.content
    validated_response = LocationList.model_validate_json(response)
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
        locations.append({
            "name": entity.name,
            "admin1": entity.admin1,
            "country": entity.country,
            "continent": entity.continent,
            "start_idx": token_start,
            "end_idx": token_end
        })

    return locations
