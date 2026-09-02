import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from fastapi import FastAPI
import uvicorn
import random
import numpy as np
import spacy
from spacy.util import fix_random_seed
import torch

from app.service_utilities.models import Location

app = FastAPI()

@app.get("/heartbeat")
def heartbeat():
    return {"status": "alive"}

@app.post("/ner")
def ner(text: str, model: str = "en_core_web_sm"):
    # Initialize the Spacy NER Model
    nlp = spacy.load(model)

    # Process the input text
    doc = nlp(text)

    # Extract named entities
    entities = [
        {
            "name": ent.text,
            "label": ent.label_,
            "start_idx": ent.start_char,
            "end_idx": ent.end_char
        }
        for ent in doc.ents
    ]

    return entities

@app.post("/ner_locs")
def ner_locs(text: str, model: str = "en_core_web_sm", seed: int | None = 0):
    if seed is not None:
        os.environ["PYTHONHASHSEED"] = str(seed)
        random.seed(seed)
        np.random.seed(seed)
        fix_random_seed(seed)  # seeds thinc/cupy too
        torch.manual_seed(seed)
        torch.cuda.manual_seed_all(seed)
    # Initialize the Spacy NER Model
    nlp = spacy.load(model)

    # Process the input text
    doc = nlp(text)

    # Extract named locations
    locations = [
        Location(
            ID="",
            name=ent.text,
            start_idx = ent.start_char,
            end_idx = ent.end_char,
            type= ent.label_
        )
        for ent in doc.ents if ent.label_ in ["GPE", "LOC"]
    ]

    return locations

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)