from pydantic import BaseModel
from typing import Dict

class Location(BaseModel):
    ID: str
    name: str 
    start_idx: int 
    end_idx: int
    county: str = ""
    state: str = ""
    country: str = ""
    continent: str = ""
    type: str = ""
    confidence_score: float = 0.0
    geometry: Dict = {"type": "", "coordinates": []}
    