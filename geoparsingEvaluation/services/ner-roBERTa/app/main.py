import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from fastapi import FastAPI
import uvicorn

import numpy as np
import random
from transformers import AutoTokenizer, AutoModelForTokenClassification, set_seed 
import torch

from app.service_utilities.models import Location

app = FastAPI()

@app.get("/heartbeat")
def heartbeat():
    return {"status": "alive"}

@app.post("/ner")
def ner(text: str):
    tokenizer = AutoTokenizer.from_pretrained("julian-schelb/roberta-ner-multilingual", add_prefix_space=True)                          
    model = AutoModelForTokenClassification.from_pretrained("julian-schelb/roberta-ner-multilingual")

    inputs = tokenizer(
        text, 
        add_special_tokens=False, 
        return_tensors="pt"
    )

    with torch.no_grad():
        logits = model(**inputs).logits

    predicted_token_class_ids = logits.argmax(-1)

    # Note that tokens are classified rather then input words which means that
    # there might be more predicted token classes than words.
    # Multiple token classes might account for the same word
    tokens = tokenizer.convert_ids_to_tokens(inputs["input_ids"][0])
    predicted_tokens_classes = [model.config.id2label[t.item()] for t in predicted_token_class_ids[0]]
    token_label_pairs = list(zip(tokens, predicted_tokens_classes))

    return token_label_pairs

def set_global_seed(seed: int = 42):
    os.environ["PYTHONHASHSEED"] = str(seed)
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)
    set_seed(seed)  # HF convenience wrapper



@app.post("/ner_locs")
def ner_locs(text: str, seed: int = 42):
    set_global_seed(seed)
    tokenizer = AutoTokenizer.from_pretrained("julian-schelb/roberta-ner-multilingual", add_prefix_space=True)                          
    model = AutoModelForTokenClassification.from_pretrained("julian-schelb/roberta-ner-multilingual")

    inputs = tokenizer(
        text, 
        add_special_tokens=False, 
        return_tensors="pt"
    )

    with torch.no_grad():
        logits = model(**inputs).logits

    predicted_token_class_ids = logits.argmax(-1)

    # Note that tokens are classified rather then input words which means that
    # there might be more predicted token classes than words.
    # Multiple token classes might account for the same word
    tokens = tokenizer.convert_ids_to_tokens(inputs["input_ids"][0])
    predicted_tokens_classes = [model.config.id2label[t.item()] for t in predicted_token_class_ids[0]]
    token_label_pairs = list(zip(tokens, predicted_tokens_classes))

    # Filter for location entities
    locations = []
    current_entity, start_idxs = [], []
    start_idx = 0
    for word, tag in token_label_pairs:
        if tag == "B-LOC":
            current_entity.append(word)
            start_idxs.append(start_idx)
        elif tag == "I-LOC" and current_entity:
            current_entity.append(word)
        else:
            if current_entity:
                name = "".join(current_entity).replace("▁", " ").strip()
                locations.append(Location(ID="", name=name, label="LOCATION", 
                                          start_idx=start_idxs[0], end_idx=start_idxs[0] + len(name)))
                current_entity, start_idxs = [], []
        start_idx += len(word)
    
    # Handle case where the last token(s) are a LOCATION
    if current_entity:
        name = " ".join(current_entity).replace("▁", " ").strip()
        locations.append(Location(ID="", name=name, label="LOCATION", 
                                  start_idx=start_idxs[0], end_idx=start_idxs[0] + len(name)))

    return locations


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)