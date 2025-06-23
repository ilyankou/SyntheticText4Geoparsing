import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.main import geoparse, Text

def debug_geoparse():
    text = Text(text="Jeremy Bowen: Goodwill running out as UK, France and Canada demand")
    response = geoparse(text)
    print(response)
    assert response is not None

if __name__ == "__main__":
    debug_geoparse()