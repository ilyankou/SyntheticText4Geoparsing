# Synthetic Text 4 Geoparsing

This repository contains all the code for the publication **"Synthetic Geoparsing Corpora: Leveraging LLMs, Gazetteers and Context for Spatially Balanced Corpus Generation"**.

# Setting up the environment

The used Python version was Python 3.12.11!

**MacOS:**

```bash
# Create venv
python -m venv venv

# Activate venv
source venv/bin/activate

# Install Packages
pip install -r requirements.txt
```

**Windows:**

```bash
# Create venv
python -m venv venv

#Activate venv
venv\Scripts\activate

# Install Packages
pip install -r requirements.txt
```

# Structure

- interface
- syntheticWorkflow
- spatialAnalysis
- geoparsingEvaluation

# Interface

This folder contains the code for the annotation interface used to evaluate the annotation of the generated synthetic corpus.

# Synthetic Workflow

This folder contains the code for generating the synthetic geoparsing corpus for australia.

The Workflow consists of three Notebooks each dedicated to a certain step:

1. First we get the data for Australia and sample it as explained in the paper.
2. Secondly we generate the synthetic corpus with Wikipedia as context.
3. Finally, we analyse the Results of our automatic QA.

# Spatial Analysis

This folder contains the code for analyzing the spatial distribution within the synthetic corpus.

# Geoparsing Evaluation

This folder contains the code for evaluating the performance of different NER and Geocoding approaches on the synthetic corpus.

To run the code in this folder you will need Docker & Docker-Compose installed on your system, as the NER and Geocoding Tools are packed in docker images. https://www.docker.com/products/docker-desktop/

## Running the Services with docker-compose

```bash
# Switch to service directory
cd PATH-TO-SERVICE-DIRECTORY

# Run Docker-Compose to build image and start service in daemon mode (-d)
docker compose up -d
```

## Running Ollama

You need Ollama locally and accessible on port 11434. On this port the LLM-Service accesses the LLMs.

**Download the Models:** Make sure you have pulled the models from ollama using the following commands:

```bash
ollama pull llama3.1:8b

ollama pull llama3.2:3b

ollama pull qwen3:14b

ollama pull deepseek-r1:14b
```

## Running the Experiments

You can run the experiment for each model with the "exp1_evaluate_models.ipynb"

1. Setting up the exp1_evaluate_models.yml file

Before you run the experiments you need to configure the "exp1_evaluate_models.yml" file, as some services require authentication (Nominatim, Geonames). Please, checkout the respective documentations to learn how to get access to the APIs.

**Nominatim:** Fill in the user_agent endpoint-parameter.

```yaml
geocoder_nominatim:
  host: "localhost"
  port: 12008
  endpoint: "geocode_nominatim"
  endpoint_params:
    user_agent: "APPLICATION <example.mail@gmail.com>"
  type: "GEOCODER"
```

**Geonames:** Setup a Geonames user account and activate API-Access. Then fill in the user_agent endpoint-parameter.

```yaml
geocoder_geonames:
  host: "localhost"
  port: 12008
  endpoint: "geocode_geonames"
  endpoint_params:
    geonames_username: "YOUR_USERNAME"
  type: "GEOCODER"
```

2. Running the Experiments

2.1. Running Pelias-Geocoder

There is a separate script called "pelias_geocoder_query_script.py", which can be used to reproduce the results for the pelias-geocoder. This is mainly due to the API-endpoint being asynchronous.

2.2. Running the other NER & Geocoding experiments

All other experiments can be run using the "exp1_evaluate_models.ipynb".

# Recreating the figures and tables of the publication

## Figure 3 - Cumulative Generation Success Rate After Each Round

This figure can be recreated by running the "2-AnalyseQAResults.ipynb" notebook in the "syntheticWorkflow" folder.

## Figure 5 - Tone & Form Distribution

This figure can be recreated by running the "corpusAnalysis.ipynb" notebook in the "spatialAnalysis" folder.

## Figure 6 - Spatial Distribution

This figure can be recreated by running the "corpusAnalysis.ipynb" notebook in the "spatialAnalysis" folder.

## Table 1 - Top 50 OSM key:value pairs

This table can be recreated by running the "corpusAnalysis.ipynb" notebook in the "spatialAnalysis" folder.

## Table 2 - Toponym Recognition Performance

This table can be recreated by running the experiments using the "exp1_evaluate_models.ipynb" in the "geoparsingEvaluation" folder.

## Table 3 - Toponym Resolution Performance

This table can be recreated by running the experiments using the "exp1_evaluate_models.ipynb" in the "geoparsingEvaluation" folder.
