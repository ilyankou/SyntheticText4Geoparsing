from pydantic import BaseModel
from typing import List

class BaseSystemPrompt(BaseModel):
    role: str = "system"
    content: str = "You are a helpful assistant."

class BaseUserPrompt(BaseModel):
    role: str = "user"
    content: str = "Where is Paris?"

class LocationExtractionSystemPrompt(BaseSystemPrompt):
    content: str = f"""You're a helpful assistant that extracts locations from user queries and disambiguates them. 
                    You will receive a text containing various location descriptions (streets, cities, landmarks, countries, continents, addresses etc.). Your task is to extract ALL locations descriptions in the text and return them in a structured format.
                    For each location, return the name, admin1 (state/province), country, and continent.
                    If a location occurs multiple times, return it multiple times."""

class LocationExtractionUserPrompt(BaseUserPrompt):
    content: str = "Your task is to extract the locations from the following text:\n\n {{TEXT}}"

class Location(BaseModel):
    name: str
    admin1: str
    country: str
    continent: str

class LocationList(BaseModel):
    locations: List[Location]