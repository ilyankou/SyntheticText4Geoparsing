from pydantic import BaseModel
from typing import List

class Text(BaseModel):
    text: str

class Location(BaseModel):
    geonameid: str
    placename: str
    placetype: str
    longitude: float
    latitude: float
    start_char: int
    end_char: int
    confidence_score: float

class ParsedLocations(BaseModel):
    locations: List[Location]