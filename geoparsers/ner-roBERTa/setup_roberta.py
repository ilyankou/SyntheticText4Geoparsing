from transformers import AutoTokenizer, AutoModelForTokenClassification 

import os

MODELNAME = os.getenv("MODELNAME", "julian-schelb/roberta-ner-multilingual")

if __name__ == "__main__":
    tokenizer = AutoTokenizer.from_pretrained(MODELNAME, add_prefix_space=True)                          
    model = AutoModelForTokenClassification.from_pretrained(MODELNAME)
