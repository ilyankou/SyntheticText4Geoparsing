import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

from fastapi import APIRouter
from ollama import Client
import re
import requests
from typing import List
import time

from app.prompts import (BaseSystemPrompt, BaseUserPrompt, 
                         LocationExtractionSystemPrompt, LocationExtractionUserPrompt, LocationList)
from app.models import OllamaKwargs
from app.service_utilities.models import Location

router = APIRouter(
    prefix="/ollama_",
    tags=["ollama"]
)

@router.post("ask")
def ask(system_prompt: BaseSystemPrompt,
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

@router.post("location_extraction")
def location_extraction(text:str, model: str = "llama3.1:8b", temperature: float = 0.0, seed: int | None = 0, host: str = "host.docker.internal", port: int = 11434) -> List[Location]:
    ollama_kwargs = OllamaKwargs(model=model, options={"temperature": temperature, "seed": seed}, format=LocationList.model_json_schema(),
                                 base_url=f"http://{host}:{port}")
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
        locations.append(Location(ID="", name=entity.name, state=entity.state, country=entity.country, continent=entity.continent, label="LOCATION",
                                  start_idx=token_start, end_idx=token_end))

    return locations

@router.post("geoparse")
def geoparse(text: str, model: str = "llama3.1:8b", temperature: float = 0.0, seed: int | None = 0, host: str = "host.docker.internal", port: int = 11434, user_agent: str = "APP-NAME (E-MAIL-ADDRESS)") -> List[Location]:
    # 1. Extract locations from the text
    locations = location_extraction(text=text, model=model, temperature=temperature, seed=seed, host=host, port=port)

    # 2. Geocode each location using OSM Nominatim
    nominatim_url = "https://nominatim.openstreetmap.org/search"
    headers = {
        'User-Agent': user_agent
    }
    

    for location in locations:
        time.sleep(1.25)  # Sleep for 1 second to respect Nominatim's usage policy
        # if location.county.lower() != location.name.lower() and location.county != "":
        #     query += f", {location.county}"
        # if location.state.lower() != location.name.lower() and location.state != "":
        #     query += f", {location.state}"
        # if location.country.lower() != location.name.lower() and location.country != "":
        #     query += f", {location.country}"
        # if location.continent.lower() != location.name.lower() and location.continent != "":
        #     query += f", {location.continent}"
        params = {
            'format': 'json',
            'addressdetails': 1,
            'limit': 1,
            'dedupe': 1,
            'accept-language': 'en',  # Request results in English
            'extratags': 1,           # Include auxiliary information like tags
            'namedetails': 1          # Include name details
            # 'polygon_geojson': 1         # Include polygon data if available
        }
        params['amenity'] = location.name
        if location.county != "":
            params['county'] = location.county
        if location.state != "":
            params['state'] = location.state
        if location.country != "":
            params['country'] = location.country

         # Make the request to Nominatim
         # Note: Always include a valid User-Agent header as per Nominatim's usage policy
         # See https://operations.osmfoundation.org/policies/nominatim/
         # and https://wiki.openstreetmap.org/wiki/Nominatim_usage_policy
         # for more details.
         # Example User-Agent: "MyApp/1.0 (
        try:
            response = requests.get(nominatim_url, params=params, headers=headers)
            response.raise_for_status()
            location_gc = response.json()
            if location_gc:
                top_result = location_gc[0]
                location.ID = str(top_result.get("osm_id", ""))
                lat = top_result.get("lat", None)
                lon = top_result.get("lon", None)
                location.geometry = {"type": "Point", "coordinates": [float(lon), float(lat)]} if lat and lon else {"type": "", "coordinates": []}
                location.confidence_score = float(top_result.get("importance", 0.0))
                location.type = top_result.get("addresstype", "")
        except requests.RequestException as e:
            print(f"Error geocoding location {location.name}: {e}")
            location.ID = ""
            location.geometry = {"type": "", "coordinates": []}
            location.confidence_score = 0.0
            location.type = ""

    return locations
