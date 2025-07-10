import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from fastapi import FastAPI
import uvicorn

from nltk.tag import StanfordNERTagger
from nltk.tokenize import word_tokenize

app = FastAPI()

@app.get("/heartbeat")
def heartbeat():
    return {"status": "alive"}

@app.post("/ner_3_EN")
def ner_3_EN(text: str):
    # Initialize the Stanford NER tagger
    model_path = "/src/models/english.all.3class.distsim.crf.ser.gz"
    jar_path = "/src/models/stanford-ner.jar"

    ner_tagger = StanfordNERTagger(model_path, jar_path, encoding='utf-8')

    # Tokenize the input text
    tokenized_text = word_tokenize(text)

    # Perform Named Entity Recognition
    classified_text = ner_tagger.tag(tokenized_text)

    return classified_text

@app.post("/ner_4_EN")
def ner_4_EN(text: str):
    # Initialize the Stanford NER tagger for 4-class model
    model_path = "/src/models/english.conll.4class.distsim.crf.ser.gz"
    jar_path = "/src/models/stanford-ner.jar"

    ner_tagger = StanfordNERTagger(model_path, jar_path, encoding='utf-8')

    # Tokenize the input text
    tokenized_text = word_tokenize(text)

    # Perform Named Entity Recognition
    classified_text = ner_tagger.tag(tokenized_text)

    return classified_text

@app.post("/ner_7_EN")
def ner_7_EN(text: str):
    # Initialize the Stanford NER tagger for 7-class model
    model_path = "/src/models/english.muc.7class.distsim.crf.ser.gz"
    jar_path = "/src/models/stanford-ner.jar"

    ner_tagger = StanfordNERTagger(model_path, jar_path, encoding='utf-8')

    # Tokenize the input text
    tokenized_text = word_tokenize(text)

    # Perform Named Entity Recognition
    classified_text = ner_tagger.tag(tokenized_text)

    return classified_text

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)