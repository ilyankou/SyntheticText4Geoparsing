import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

from fastapi import APIRouter

from src.llm.providers.ollama_provider import OllamaProvider
from app.prompts import (BaseSystemPrompt, BaseUserPrompt, 
                         LocationExtractionSystemPrompt, LocationExtractionUserPrompt, LocationList)
from app.models import OllamaKwargs

router = APIRouter(
    prefix="/ollama_",
    tags=["ollama"]
)

@router.post("ask")
async def ollama_ask(system_prompt: BaseSystemPrompt, 
                     user_prompt: BaseUserPrompt, 
                     ollama_kwargs: OllamaKwargs):
    kwargs = ollama_kwargs.model_dump()
    ollama_provider = OllamaProvider(host=kwargs["base_url"], model=kwargs["model"])
    prompts = [system_prompt, user_prompt]
    kwargs = ollama_kwargs.model_dump(exclude={"model", "base_url"})
    txt_response, costs = await ollama_provider.get_response(prompts, kwargs=kwargs)
    print(txt_response)
    return {"response": txt_response, "costs": costs}

@router.post("location_extraction")
async def ollama_location_extraction(system_prompt: LocationExtractionSystemPrompt, 
                                     user_prompt: LocationExtractionUserPrompt,
                                     ollama_kwargs: OllamaKwargs):
    kwargs = ollama_kwargs.model_dump()
    ollama_provider = OllamaProvider(host=kwargs["base_url"], model=kwargs["model"])
    prompts = [system_prompt, user_prompt]
    kwargs = ollama_kwargs.model_dump(exclude={"model", "base_url"})
    txt_response, costs = await ollama_provider.get_response(prompts, kwargs=kwargs)
    locations = LocationList.model_validate_json(txt_response)

    return locations
