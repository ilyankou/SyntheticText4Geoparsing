from fastapi import FastAPI
from typing import List
from pydantic import BaseModel
from geoparser import Geoparser
import uvicorn

app = FastAPI()

@app.get("/heartbeat")
def heartbeat():
    return {"status": "alive"}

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

sample_text = Text(text="Berlin is the capital of Germany.")
@app.post("/geoparse", response_model=ParsedLocations)
def geoparse(text: Text = sample_text):
    geoparser = Geoparser()

    docs = geoparser.parse([text.text])

    locations = ParsedLocations(locations=[])
    for doc in docs:
        for toponym in doc.toponyms:
            parsed_location = toponym.location

            if parsed_location:
                location = Location(geonameid=parsed_location["geonameid"], placename=parsed_location["name"],
                                     placetype=parsed_location["feature_type"], longitude=parsed_location["longitude"], latitude=parsed_location["latitude"],
                                      start_char=0, end_char=0, confidence_score=toponym.score)
                
                locations.locations.append(location)
    
    return locations

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)