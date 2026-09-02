import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from fastapi import FastAPI
import uvicorn
from typing import List
import asyncio
from dotenv import load_dotenv
import requests as req
import time

load_dotenv()

from app.geocoders.pelias import toponym_coder
from app.service_utilities.models import Location

app = FastAPI()

GEOCODER_PELIAS_URL = os.getenv("GEOCODER_PELIAS_URL", None)

@app.get("/heartbeat")
def heartbeat():
    return {"status": "alive"}

@app.post("/geocode_pelias")
def geocode_pelias(toponyms: List[Location]) -> List[Location]:
    geocoder_url = GEOCODER_PELIAS_URL
    if not geocoder_url:
        raise ValueError("GEOCODER_PELIAS_URL environment variable needs to be set in .env file.")
    geocoder = toponym_coder(geocoder_url=geocoder_url)

    
    toponym_names = [toponym.name for toponym in toponyms]
    response_json = asyncio.run(geocoder.geocode_toponyms(toponyms=toponym_names))

    locations = []
    for idx, label in enumerate(response_json['label']):
        _gid = str(response_json['gid'][idx]) if response_json['gid'][idx] is not None else ""
        _name = toponyms[idx].name
        _start_idx = toponyms[idx].start_idx
        _end_idx = toponyms[idx].end_idx
        _coords = response_json['coordinates'][idx] if response_json['coordinates'][idx] is not None else []
        _type = response_json['layer'][idx] if response_json['layer'][idx] is not None else ""
        _geometry = {"type": "Point", "coordinates": _coords} if _coords else {"type": "", "coordinates": []}
        location = Location(
            ID=_gid, 
            name=_name,
            start_idx=_start_idx,
            end_idx=_end_idx,
            type=_type,
            geometry=_geometry
        )
        locations.append(location)

    return locations

@app.post("/geocode_nominatim")
def geocode_nominatim(toponyms: List[Location], user_agent: str = "Geocoder <your_email@example.com>") -> List[Location]:
    
    
    limit = 1
    nominatim_url = "https://nominatim.openstreetmap.org/search"
    headers = {"User-Agent": user_agent}

    locations = []
    for location in toponyms:
        time.sleep(1.25)  # Sleep for 1 second to respect Nominatim's usage policy
        params = {
            'format': 'json',
            'addressdetails': 1,
            'limit': limit,
            'dedupe': 1,
            'accept-language': 'en',  # Request results in English
            'extratags': 1,           # Include auxiliary information like tags
            'namedetails': 1          # Include name details
        }
        params['q'] = location.name

        try:
            response = req.get(nominatim_url, params=params, headers=headers)
            response.raise_for_status()
            location_gc = response.json()
            if location_gc:
                top_result = location_gc[0]
                location.ID = str(top_result.get("osm_id", ""))
                lat = top_result.get("lat", None)
                lon = top_result.get("lon", None)
                location.geometry = {"type": "Point", "coordinates": [float(lon), float(lat)]} if lat and lon else {"type": "", "coordinates": []}
                location.confidence_score = float(top_result.get("importance", 0.0))
            locations.append(location)
        except req.RequestException as e:
            print(f"Error geocoding {location.name}: {e}")
        
    return locations

@app.post("/geocode_geonames")
def geocode_geonames(toponyms: List[Location], geonames_username: str) -> List[Location]:
    
    geonames_url = "http://api.geonames.org/searchJSON"
    params = {
        "maxRows": 1,
        "username": geonames_username
    }

    locations = []
    for location in toponyms:
        time.sleep(4) # Sleep for 4 seconds to respect GeoNames hourly limit of 1000 credits (requests)
        params['q'] = location.name
        try:
            response = req.get(geonames_url, params=params)
            response.raise_for_status()
            location_gc = response.json()
            if location_gc.get("geonames"):
                top_result = location_gc["geonames"][0]
                location.ID = str(top_result.get("geonameId", ""))
                lat = top_result.get("lat", None)
                lon = top_result.get("lng", None)
                location.geometry = {"type": "Point", "coordinates": [float(lon), float(lat)]} if lat and lon else {"type": "", "coordinates": []}
                location.confidence_score = float(top_result.get("population", 0.0))
                locations.append(location)
        except req.RequestException as e:
            print(f"Error geocoding {location.name}: {e}")
    
    return locations

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)