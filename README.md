# GeoBiasedLLMs

This repository will contain all the code (Python & Jupyter notebooks) needed for the project.

## BuildDataset.ipynb notebook

This notebook takes an OSM PBF file as input, extracts places, and samples them using a Kontur population grid.

For each place, we locate 5 nearest/surrounding places as determined by *centroids* to avoid big polygons - eg Australia or state boundaries - being 'neighbours' as that will happen too often. We want these surrounding places for (1) better factual grounding, and (2) to increase the number of known places mentioned in a single generated piece of text.

We then extracts Wikipedia excerpts for each place, and rephrase them using Llama3.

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
# Task
Write a short {form} about the Place using the context provided.
Make sure to mention the Place's name once.

# Rules
- Limit your output to 1 paragraph at most.
- You must mention the Place name once.
- You may also mention surrounding place names and information for context.
- If you mention surrounding places, make sure to use the exact same spelling.
- Make your output sound {tone}.

# The Place
Name: {place_row['name']}
Context about the place: {place_row.wiki_text}

# Surrounding places
{neighbours_context}

# Your {form}:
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

## Example outputs

- osm id 23355003 :  West Mackay
- review : touristy
- neighbours: ['Mackay Gas Turbine', 'Mackay', 'Mackay', 'South Mackay', 'Racecourse']
- appear in text: [True, True, True, True, True]

I recently had the pleasure of visiting West Mackay, a charming suburb in the heart of Mackay, Queensland. This hidden gem has so much to offer! With its scenic views and rich history, it's no wonder this place is a must-visit for any traveler. I was impressed by the city's vibrant atmosphere, especially around the bustling streets of Mackay itself. And let's not forget about the iconic Mackay Gas Turbine, a fascinating piece of engineering that played a crucial role in ensuring a reliable power supply to consumers. Overall, my experience in West Mackay and its surrounding areas (including South Mackay, Mackay City, and Racecourse) was truly unforgettable!

-------

- osm id 3781902810 :  Lakeside
- newspaper title : confused
- neighbours: ['Nobelius', 'Nobelius Siding', 'Wright', 'Emerald', 'Emerald']
- appear in text: [True, False, True, True, True]

LAKESIDE MYSTERY: Railway Station's Wig-Wag Woes Have Passengers Scratching Their Heads

In the heart of Melbourne, Australia, Lakeside railway station is causing confusion among commuters. This Puffing Billy Railway stop, situated near Emerald Lake Park, has a peculiar working wig-wag level crossing warning signal - believed to be the only regularly operating one in Victoria! But that's not all - with surrounding places like Nobelius and Wright stations offering limited service and a history of line closures and reopenings, it's no wonder travelers are scratching their heads trying to make sense of this railway riddle.

-------

- osm id 700531116 :  Marree Man
- question : touristy
- neighbours: ['Marree', 'Elliot Price Conservation Park', 'Andamooka', 'Farina', 'Kati Thanda-Lake Eyre National Park']
- appear in text: [True, False, False, False, False]

"What secrets lie beneath the mysterious outback landscape of Finniss Springs, where the enigmatic Marree Man stands tall at 2.7 km (1.7 mi) - one of the largest geoglyphs in the world? Come and discover this ancient artwork for yourself, and unravel the mystery surrounding its creation!"

-------

- osm id 3926652620 :  Kondut
- newspaper title : like a local
- neighbours: ['Ballidu', 'Wongan Hills', 'Pithara', 'Manmanning', 'Cadoux']
- appear in text: [False, False, False, False, False]
- "Kondut Country: Small Town Big Heart"

In this week's edition of the Wheatbelt Whirlwind, we shine the spotlight on Kondut, a small but mighty town in the heart of Western Australia. With its rich history dating back to 1884, when surveyor C Crossland first charted the area, Kondut has grown into a thriving community with a strong agricultural heritage. Surrounded by wheat and cereal crops, our local farmers work tirelessly to bring in the harvest, with Kondut serving as a key receival site for Cooperative Bulk Handling.

-------

- osm id 113745908 :  Eglinton
- few sentences : full of grammatical mistakes
- neighbours: ['Abercrombie', 'Windradyne', 'Scots All Saints College - All Saints Campus', 'West Bathurst', 'Bathurst Gaol']
- appear in text: [True, True, True, False, False]


Eglinton is this northern suburb thingy of Bathurst, right? It's part of the Bathurst Region and all that jazz. So yeah, it's near Abercrombie and Windradyne and stuff, you know? And if I'm not mistaken, there's this fancy school Scots All Saints College - All Saints Campus nearby too, where they teach kids and whatnot.