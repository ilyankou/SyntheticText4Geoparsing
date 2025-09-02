import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from fastapi import FastAPI
import uvicorn
from elasticsearch import Elasticsearch

app = FastAPI()

ES_HOST = 'http://elasticsearch:9200/'
ES_USERNAME = 'elastic'
ES_PASSWORD = 'changeme'  # This matches the password set in Docker

es_client = Elasticsearch(
    ES_HOST,
    basic_auth=(ES_USERNAME, ES_PASSWORD),
    verify_certs=False,
    ssl_show_warn=False,
    request_timeout=60,  # Increase timeout if needed
    max_retries=3,  # Increase retries for better resilience
)

@app.get("/heartbeat")
def heartbeat():
    return {"status": "alive"}

@app.get("/query_place")
def query_place(place_name: str):
    

    query = {
        "multi_match": {
            "query": place_name,
            "fields": ["name", "asciiname", "alternativenames"],
            "type": "phrase"
        }
    }

    response = es_client.search(index="geonames", query={"match": {"name": place_name}})

    return response

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)