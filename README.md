# Synthetic Text 4 Geoparsing

Code and data for the publication **"Synthetic Geoparsing Corpora: Leveraging LLMs, Gazetteers and Context for Spatially Balanced Corpus Generation"**.

Existing geoparsing corpora are small, geographically skewed and expensive to annotate. This repository contains an automated pipeline that generates synthetic, spatially balanced geoparsing corpora: places are sampled from OpenStreetMap, enriched with Wikipedia context, and passed to a Large Language Model, which writes short texts in which every toponym is already disambiguated and geocoded. Using Llama 3.1 (8B), we generate a corpus of **1,082 short texts with 2,394 place mentions covering Australia**, quality-checked automatically and by two human annotators.

![Pipeline overview](figures/pipeline.svg)

*Figure: Corpus generation pipeline. (1) OSM places are filtered to those with a Wikipedia link and a name; (2) places are sampled by admin type, geographically and population-weighted (Kontur H3 population grid); (3) neighbouring places are identified; (4) Wikipedia context is fetched and an LLM generates a text for a given form and tone, which is regenerated until it passes automatic checks.*

# The corpus

The final corpus is [`syntheticWorkflow/data/_output/final.json`](syntheticWorkflow/data/_output/final.json). It contains only texts that both human annotators accepted.

| | |
|---|---|
| Texts | 1,082 |
| Place mentions | 2,394 |
| Geometries | 1,413 polygons, 981 points |
| Coverage | Australia |
| Generator | Llama 3.1 8B (via Ollama) |

Each record looks like this:

```json
{
  "id": 234083784,
  "name": "Breakwater Battery",
  "tone": "casual",
  "form": "journal excerpt",
  "text": "I'm standing at the edge of Port Kembla's breakwater, gazing out at the waves. Nearby, I noticed a museum tucked away in what was once Breakwater Battery - ...",
  "places": [
    {
      "name": "Port Kembla",
      "osm_id": 113323794,
      "geometry": {"type": "Point", "coordinates": [150.8953674, -34.4703383]},
      "start_idx": 28,
      "end_idx": 39
    },
    { "name": "Breakwater Battery", "osm_id": 234083784, "geometry": {"type": "Polygon", "coordinates": [[...]]}, "start_idx": 135, "end_idx": 153 }
  ]
}
```

| Field | Description |
|---|---|
| `id`, `name` | OSM ID and name of the sampled place the text was generated for |
| `tone`, `form` | Tone (e.g. casual, sarcastic) and text form (e.g. tweet, journal excerpt) requested from the LLM |
| `text` | The generated text |
| `places[].name` | Toponym as it appears in the text |
| `places[].osm_id` | OpenStreetMap ID of the referenced place |
| `places[].geometry` | GeoJSON geometry (WGS84, lon/lat) |
| `places[].start_idx`, `end_idx` | Character offsets in `text` (0-based, end-exclusive: `text[start_idx:end_idx] == name`) |

![Example texts](figures/synthCorp.svg)

*Figure: Example generated texts with their form and tone.*

The unfiltered generator output (before human QA) is in `syntheticWorkflow/data/_output/output.wiki.Australia.llama3.1.2025-08-20.json`.

# Repository structure

| Folder | Contents |
|---|---|
| [`syntheticWorkflow/`](syntheticWorkflow) | Place sampling, text generation and QA analysis (the pipeline above) |
| [`interface/`](interface) | Web interface used for manual annotation / QA of generated texts |
| [`spatialAnalysis/`](spatialAnalysis) | Corpus statistics, spatial distribution and comparison with other corpora |
| [`geoparsingEvaluation/`](geoparsingEvaluation) | Benchmarking NER and geocoding tools on the synthetic corpus |
| [`figures/`](figures) | Pipeline and example figures (draw.io sources + SVG) |

# Setting up the environment

The used Python version was Python 3.12.11.

**macOS / Linux:**

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

**Windows:**

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

Text generation and the LLM-based geoparsers require [Ollama](https://ollama.com/) running locally on port 11434 (see below).

# Data sources

Most intermediate and input data are included in the repository. The following must be downloaded separately to re-run the pipeline from scratch:

| File | Source | Used in |
|---|---|---|
| `syntheticWorkflow/data/_raw/australia-latest.osm.pbf` | [Geofabrik](https://download.geofabrik.de/australia-oceania/australia-latest.osm.pbf) | `0-SamplePlaces.ipynb` |
| `AU.txt` | [GeoNames AU dump](https://download.geonames.org/export/dump/AU.zip) | `corpusAnalysis.ipynb` |

Included in the repository:

| File | Source |
|---|---|
| `kontur_population_20231101_r4.gpkg` | [Kontur Population (22 km H3 grid)](https://data.humdata.org/dataset/kontur-population-dataset-22km) |
| `syntheticWorkflow/data/_processed/places.gpkg`, `sample.gpkg` | Filtered and sampled OSM places (output of `0-SamplePlaces.ipynb`) |
| `spatialAnalysis/data/_raw/geoBoundaries-AUS-ADM0-all.zip` | geoBoundaries, Australia ADM0 |
| `spatialAnalysis/data/_raw/WikToR.xml`, `WikToR_patches.tsv` | WikToR corpus, for comparison |
| `spatialAnalysis/data/_raw/GeoWiki_poi.csv` | GeoWiki corpus, for comparison |

Wikipedia context is fetched at generation time through the Wikipedia API.

# Synthetic workflow

The workflow in [`syntheticWorkflow/`](syntheticWorkflow) consists of three notebooks:

1. **`0-SamplePlaces.ipynb`**: extracts named OSM places with a Wikipedia link for Australia and samples them by admin type, geographically and population-weighted (steps 1–3 of the pipeline).
2. **`1-GenerateWithWiki.ipynb`**: fetches Wikipedia context and generates texts with `llama3.1:8b`, repeatedly regenerating texts that fail the automatic checks (step 4).
3. **`2-AnalyseQAResults.ipynb`**: analyses the automatic and manual QA results, computes annotator agreement, and exports the final corpus (`data/_output/final.json`).

Generation uses `temperature=1` and no fixed seed, so re-running the pipeline will not reproduce the exact same texts. The published `final.json` is the canonical version of the corpus.

```bash
ollama pull llama3.1:8b
```

# Interface

[`interface/`](interface) contains the annotation interface used by two annotators to review each generated text. `index.html` displays the texts and their places on a map; reviews are stored in a Google Sheet through a Google Apps Script backend (`code.gs`). The exported reviews are in `syntheticWorkflow/data/_raw/GeoBiasedLLMs samples QA - Final.csv`.

# Spatial analysis

[`spatialAnalysis/`](spatialAnalysis) contains:

- **`corpusAnalysis.ipynb`**: tone/form distribution, spatial distribution against population, OSM tag statistics, and comparison with WikToR, GeoWiki and GeoNames.
- **`geographicDiversity.ipynb`**: geographic diversity of the synthetic corpus compared with existing corpora.
- **`spatial_error_analysis.ipynb`**: analysis of the spatial errors identified during manual QA.

# Geoparsing evaluation

This folder contains the code for evaluating the performance of different NER and geocoding approaches on the synthetic corpus.

To run the code in this folder you will need [Docker](https://www.docker.com/products/docker-desktop/) and Docker Compose installed, as the NER and geocoding tools are packaged as Docker images.

## Running the services with docker-compose

```bash
# Switch to service directory
cd PATH-TO-SERVICE-DIRECTORY

# Build the image and start the service in daemon mode (-d)
docker compose up -d
```

## Running Ollama

You need Ollama running locally and accessible on port 11434, where the LLM service accesses the LLMs.

**Download the models:**

```bash
ollama pull llama3.1:8b
ollama pull llama3.2:3b
ollama pull qwen3:14b
ollama pull deepseek-r1:14b
```

## Running the experiments

You can run the experiment for each model with `exp1_evaluate_models.ipynb`.

### 1. Configure `exp1_evaluate_models.yml`

Some services require authentication (Nominatim, GeoNames). Please check the respective documentation to learn how to get access to the APIs. An example configuration is in `geoparsingEvaluation/config/exp1_evaluate_models_example.yml`.

**Nominatim:** fill in the `user_agent` endpoint parameter.

```yaml
geocoder_nominatim:
  host: "localhost"
  port: 12008
  endpoint: "geocode_nominatim"
  endpoint_params:
    user_agent: "APPLICATION <example.mail@gmail.com>"
  type: "GEOCODER"
```

**GeoNames:** set up a GeoNames user account and activate API access. Then fill in the `geonames_username` endpoint parameter.

```yaml
geocoder_geonames:
  host: "localhost"
  port: 12008
  endpoint: "geocode_geonames"
  endpoint_params:
    geonames_username: "YOUR_USERNAME"
  type: "GEOCODER"
```

### 2. Run the experiments

- **Pelias geocoder:** use the separate script `pelias_geocoder_query_script.py`, as the Pelias API endpoint is asynchronous.
- **All other NER and geocoding experiments:** run `exp1_evaluate_models.ipynb`.

Results used in the paper are in `geoparsingEvaluation/data/results/paper/`.

# Recreating the figures and tables of the publication

| Paper item | How to recreate |
|---|---|
| Figure 3: Cumulative generation success rate after each round | `syntheticWorkflow/2-AnalyseQAResults.ipynb` |
| Figure 5: Tone & form distribution | `spatialAnalysis/corpusAnalysis.ipynb` |
| Figure 6: Spatial distribution | `spatialAnalysis/corpusAnalysis.ipynb` |
| Table 1: Top 50 OSM key:value pairs | `spatialAnalysis/corpusAnalysis.ipynb` |
| Table 2: Toponym recognition performance | `geoparsingEvaluation/exp1_evaluate_models.ipynb` |
| Table 3: Toponym resolution performance | `geoparsingEvaluation/exp1_evaluate_models.ipynb` |

# License

- **Code** is licensed under the [MIT License](LICENSE).
- **Data** (the synthetic corpus and derived datasets) is licensed under the [Open Database License (ODbL) v1.0](LICENSE-DATA). Place data is derived from OpenStreetMap, © OpenStreetMap contributors.

Third-party datasets included for comparison remain under their original licences.
