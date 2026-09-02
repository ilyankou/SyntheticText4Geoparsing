import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.main import heartbeat, geocode_pelias, geocode_nominatim, geocode_geonames
from app.service_utilities.models import Location

def debug_heartbeat():
    response = heartbeat()
    print(response)
    assert response is not None

def debug_geocode_pelias():
    toponyms = [Location(ID="", name="New York", start_idx=0, end_idx=8), Location(ID="", name="Berlin", start_idx=0, end_idx=6), Location(ID="", name="Tokyo", start_idx=0, end_idx=5), Location(ID="", name="Mount Keith Airport", start_idx=0, end_idx=20)]
    response = geocode_pelias(toponyms)
    print(response)
    assert response is not None

def debug_geocode_nominatim():
    toponyms = [Location(ID="", name="New York", start_idx=0, end_idx=8), Location(ID="", name="Berlin", start_idx=0, end_idx=6), Location(ID="", name="Tokyo", start_idx=0, end_idx=5)]
    user_agent = "Geocoder <franzwelscher@gmail.com>"
    response = geocode_nominatim(toponyms, user_agent=user_agent)
    print(response)
    assert response is not None

def debug_geocode_geonames():
    toponyms = [Location(ID="", name="New York", start_idx=0, end_idx=8), Location(ID="", name="Berlin", start_idx=0, end_idx=6), Location(ID="", name="Tokyo", start_idx=0, end_idx=5)]
    username = "holz1gst"  # Replace with your GeoNames username
    response = geocode_geonames(toponyms, username)
    print(response)
    assert response is not None


if __name__ == "__main__":
    # debug_heartbeat()
    debug_geocode_pelias()
    # debug_geocode_nominatim()
    # debug_geocode_geonames()