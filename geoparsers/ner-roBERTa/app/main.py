import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from fastapi import FastAPI
import uvicorn

from transformers import AutoTokenizer, AutoModelForTokenClassification 
import torch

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


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)