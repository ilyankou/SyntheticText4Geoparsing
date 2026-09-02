import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from fastapi import FastAPI
import uvicorn
import re

from nltk.tag import StanfordNERTagger
from nltk.tokenize import word_tokenize

from app.service_utilities.models import Location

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

@app.post("/ner_3_EN_locs")
def ner_3_EN_locs(text: str):
    # Initialize the Stanford NER tagger
    model_path = "/src/models/english.all.3class.distsim.crf.ser.gz"
    jar_path = "/src/models/stanford-ner.jar"

    ner_tagger = StanfordNERTagger(model_path, jar_path, encoding='utf-8')

    # Tokenize the input text
    tokenized_text = word_tokenize(text)

    # Perform Named Entity Recognition
    classified_text = ner_tagger.tag(tokenized_text)

    print("Classified Text:", classified_text)

    # Map each token from StanfordNERTagger to its character span in the original text
    spans = []
    idx = 0
    for token in tokenized_text:
        # Find the next occurrence of the token in the text starting from idx
        match = re.search(re.escape(token), text[idx:])
        if match:
            start = idx + match.start()
            end = idx + match.end()
            spans.append((token, start, end))
            idx = end
        else:
            # Fallback: skip this token if not found
            spans.append((token, idx, idx + len(token)))
            idx += len(token)

    # Iterate through the classified text and spans to extract LOCATION entities
    locations = []
    current_entity = []
    start_char = None
    entity_start_idx = None
    for i, ((word, tag), (_, token_start, token_end)) in enumerate(zip(classified_text, spans)):
        if tag == "LOCATION":
            if not current_entity:
                start_char = token_start
                entity_start_idx = i
            current_entity.append(word)
        else:
            if current_entity:
                name = " ".join(current_entity)
                end_char = spans[i - 1][2]
                locations.append(Location(ID="", name=name, label="LOCATION", 
                                          start_idx=start_char, end_idx=end_char))
                current_entity = []
                start_char = None
                entity_start_idx = None

    # Handle case where the last token(s) are a LOCATION
    if current_entity and entity_start_idx is not None:
        name = " ".join(current_entity)
        end_char = spans[entity_start_idx + len(current_entity) - 1][2]
        locations.append(Location(ID="", name=name, label="LOCATION", 
                                  start_idx=start_char, end_idx=end_char))

    return locations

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

@app.post("/ner_4_EN_locs")
def ner_4_EN_locs(text: str):
    # Initialize the Stanford NER tagger for 4-class model
    model_path = "/src/models/english.conll.4class.distsim.crf.ser.gz"
    jar_path = "/src/models/stanford-ner.jar"

    ner_tagger = StanfordNERTagger(model_path, jar_path, encoding='utf-8')

    # Tokenize the input text
    tokenized_text = word_tokenize(text)

    # Perform Named Entity Recognition
    classified_text = ner_tagger.tag(tokenized_text)

    # Map each token from StanfordNERTagger to its character span in the original text
    spans = []
    idx = 0
    for token in tokenized_text:
        match = re.search(re.escape(token), text[idx:])
        if match:
            start = idx + match.start()
            end = idx + match.end()
            spans.append((token, start, end))
            idx = end
        else:
            spans.append((token, idx, idx + len(token)))
            idx += len(token)

    # Iterate through the classified text and spans to extract LOCATION entities
    locations = []
    current_entity = []
    start_char = None
    entity_start_idx = None
    for i, ((word, tag), (_, token_start, token_end)) in enumerate(zip(classified_text, spans)):
        if tag == "LOCATION":
            if not current_entity:
                start_char = token_start
                entity_start_idx = i
            current_entity.append(word)
        else:
            if current_entity:
                name = " ".join(current_entity)
                end_char = spans[i - 1][2]
                locations.append(Location(ID="", name=name, label="LOCATION", 
                                          start_idx=start_char, end_idx=end_char))
                current_entity = []
                start_char = None
                entity_start_idx = None

    # Handle case where the last token(s) are a LOCATION
    if current_entity and entity_start_idx is not None:
        name = " ".join(current_entity)
        end_char = spans[entity_start_idx + len(current_entity) - 1][2]
        locations.append(Location(ID="", name=name, label="LOCATION", 
                                          start_idx=start_char, end_idx=end_char))

    return locations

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

@app.post("/ner_7_EN_locs")
def ner_7_EN_locs(text: str):
    # Initialize the Stanford NER tagger for 7-class model
    model_path = "/src/models/english.muc.7class.distsim.crf.ser.gz"
    jar_path = "/src/models/stanford-ner.jar"

    ner_tagger = StanfordNERTagger(model_path, jar_path, encoding='utf-8')

    # Tokenize the input text
    tokenized_text = word_tokenize(text)

    # Perform Named Entity Recognition
    classified_text = ner_tagger.tag(tokenized_text)

    # Map each token from StanfordNERTagger to its character span in the original text
    spans = []
    idx = 0
    for token in tokenized_text:
        match = re.search(re.escape(token), text[idx:])
        if match:
            start = idx + match.start()
            end = idx + match.end()
            spans.append((token, start, end))
            idx = end
        else:
            spans.append((token, idx, idx + len(token)))
            idx += len(token)

    # Iterate through the classified text and spans to extract LOCATION entities
    locations = []
    current_entity = []
    start_char = None
    entity_start_idx = None
    for i, ((word, tag), (_, token_start, token_end)) in enumerate(zip(classified_text, spans)):
        if tag == "LOCATION":
            if not current_entity:
                start_char = token_start
                entity_start_idx = i
            current_entity.append(word)
        else:
            if current_entity:
                name = " ".join(current_entity)
                end_char = spans[i - 1][2]
                locations.append(Location(ID="", name=name, label="LOCATION", 
                                          start_idx=start_char, end_idx=end_char))
                current_entity = []
                start_char = None
                entity_start_idx = None

    # Handle case where the last token(s) are a LOCATION
    if current_entity and entity_start_idx is not None:
        name = " ".join(current_entity)
        end_char = spans[entity_start_idx + len(current_entity) - 1][2]
        locations.append(Location(ID="", name=name, label="LOCATION", 
                                          start_idx=start_char, end_idx=end_char))

    return locations

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)