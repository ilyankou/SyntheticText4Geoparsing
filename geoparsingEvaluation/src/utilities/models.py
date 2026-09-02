import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

from pydantic import BaseModel
from typing import List

from services.utilities.models import Location

class ParsedText(BaseModel):
    text: str
    locations: List[Location] = []