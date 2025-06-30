from pydantic import BaseModel
from typing import List

class BaseSystemPrompt(BaseModel):
    role: str = "system"
    content: str = "You are a helpful assistant."

class BaseUserPrompt(BaseModel):
    role: str = "user"
    content: str = "Where is Paris?"

class LocationExtractionSystemPrompt(BaseSystemPrompt):
    content: str = ("You're a helpful assistant that extracts locations from user queries. ")

class LocationExtractionUserPrompt(BaseUserPrompt):
    content: str = "Paris, Berlin and Amsterdam are capitals. But LLMs can also extract more unknown places like 'The Eiffel Tower in Paris' or 'The Brandenburg Gate in Berlin'."

class Location(BaseModel):
    name: str
    start_index: int
    end_index: int
    sentence: str

class LocationList(BaseModel):
    locations: List[Location]
    