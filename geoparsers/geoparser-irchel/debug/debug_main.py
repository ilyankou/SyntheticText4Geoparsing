import requests

import os
from dotenv import load_dotenv
# Load environment variables from .env file
env_path = os.path.join(os.path.dirname(__file__), '..', '.env')
load_dotenv(dotenv_path=env_path)
PORT = int(os.getenv("PORT_GEOPARSER_IRCHEL", 12000))  
BASE_URL = os.getenv("BASE_URL_GEOPARSER_IRCHEL", f"http://localhost:{PORT}")

def debug_heartbeat():
    response = requests.get(f"{BASE_URL}/heartbeat")
    print(response.status_code)
    assert response.status_code == 200

def debug_geoparse():
    body_dict = {
        "content": "Jeremy Bowen: Goodwill running out as UK, France and Canada demand Israel end Gaza offensive. Israel went to war after the Hamas attacks of 7 October 2023 armed with an arsenal of weapons mostly paid for, supplied and then resupplied by the United States. Its other allies gave Israel something just as potent in its own way: a deep credit of goodwill and solidarity, based on revulsion at the killings of 1,200 people, mostly Israeli civilians, and the sight of 251 people being dragged into captivity in Gaza as hostages. Now it seems that Israel's credit has gone, at least as far as France, the United Kingdom and Canada are concerned. They have issued their strongest condemnation yet of the way Israel is fighting the war in Gaza. Israel, they say, must halt its new offensive, which Prime Minister Benjamin Netanyahu says will destroy Hamas, rescue the remaining hostages and put all of Gaza under direct Israeli military control."
    }
    response = requests.post(f"{BASE_URL}/geoparse", json=body_dict)
    print(response.status_code)
    assert response.status_code == 200
    print(response.json())

if __name__ == "__main__":
    # debug_heartbeat()
    debug_geoparse()