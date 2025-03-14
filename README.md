# GeoBiasedLLMs

This repository will contain all the code (Python & Jupyter notebooks) needed for the project.

Open and check `sample.gpkg` in QGIS/ArcGIS for most recent progress.

## BuildGazetteer.ipynb notebook

This notebook takes an OSM PBF file as input, extracts places, and samples them using a Kontur population grid. It then extracts Wikipedia excerpts for each place, and rephrases them using Llama3.
We then use the same model to extract place names from generated texts, and use Nominatim to geocode.

We define a *place* in OSM as something that:

- Has a name (we first try the *name:en* tag as we prefer it to be in English, then *name*)
- Has a Wikipedia link associated with the place

We think this is enough to filter out insignificant items in OSM such as benches or trash cans. However,
it does introduce a bias towards better mapped and better tagged places.

The idea behind sampling is:

- We want different types of places (that's why we do not filter OSM on *boundary* tag only)
- We want to have full geographic coverage of a country (so using H3 grid at resolution=4 to pull one place from each)
- We want to include different geographical levels (that's why we look at *admin_level* where possible to include states, localities, neighbourhoods, etc.)
- We also want to sample more places in more populated areas (density of points will likely be higher there, and also more people=more demand for accurate geoparsing)

We use a locally-hosted Llama3 model (via Ollama) to rephrase Wikipedia texts (pulled using an official Wikipedia API; no sign-up required) into a more diverse corpus. The current deafult prompt is:

```
Write a short {form} about a place using the information below.
Make sure to mention the place name, but feel free to omit any other details.
Make it sound {tone}.

Place: {place}

Information about the place:
{wiki_text}

Your {form}:
```

where *form* is one of:
```
'tweet', 'sentence', 'few sentences', 'review', 'question',
'reddit post', 'newspaper title'
```

and *tone* is one of:
```
'academic', 'touristy', 'like a local', 'super happy', 'very upset',
'full of grammatical mistakes', 'short and sweet', 'confused'
```

Example outputs are:

- Writing a *newspaper title* about *Dorre Island* that sounds *confused*: *"Mystery Spreads on Dorre Island: Is it a Haven for Hare-Wallabies or a Hotspot for Wrecks? We\'re Not Quite Sure..."*

- Writing a *sentence* about *Dorre Island* that sounds *super happy*: *Dorre Island is a haven of pure joy, surrounded by stunning natural beauty and teeming with adorable banded hare-wallabies and rufous hare-wallabies!*

- Writing a *few sentences* about *Dorre Island* that sounds *full of grammatical mistakes*: *Dorre Island, yeah? So, it's like, a place in Western Australia, right? It's got some pretty wild geography, with two pointy things called Cape St Cricq and Cape Boullanger, and like, a gap between it and Bernier Island that's 500 metres deep or somethin'. And, oh yeah, there's like, special animals on the island, like hare-wallabies and stuff. That's Dorre Island for ya!*
