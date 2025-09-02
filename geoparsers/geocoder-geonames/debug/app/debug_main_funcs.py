import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

from app.main import heartbeat, query_place

def debug_heartbeat():
    response = heartbeat()
    print("Heartbeat Response:", response)
    assert response == {"status": "alive"}

def debug_query_place():
    response = query_place("New York City, USA")
    print("Query Place Response:", response)
    assert "hits" in response

if __name__ == "__main__":
    debug_heartbeat()
    debug_query_place()