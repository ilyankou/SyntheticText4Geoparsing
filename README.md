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

- osm id 12053729 :  Waratah West
- question : very upset
- name in text: True
- neighbours: ['North Lambton', 'Callaghan', 'Waratah', 'Warabrook', 'Lambton']
- neighbours in text: [False, False, True, False, False]

*How can Waratah West be expected to recover after being devastated by yet another traffic nightmare on the Main North railway line?!*

----------

- osm id 167089596 :  Old South Perth Post Office
- newspaper title : like a local
- name in text: True
- neighbours: ['Windsor Hotel', 'Mends Street Jetty', 'Perth Zoo', 'Point Belches', 'The Old Mill']
- neighbours in text: [True, False, False, False, False]

*"OLD SOUTH PERTH POST OFFICE CELEBRATES HERITAGE STATUS*

*Located on Mill Point Road in South Perth, the Old South Perth Post Office has been added to the Australian Commonwealth Heritage List. This historic post office is just a stone's throw from the iconic Windsor Hotel and offers stunning views of the Swan River, making it a must-visit destination for anyone exploring this charming suburb."*

----------

- osm id 12139801 :  Grafton
- sentence : short and sweet
- name in text: True
- neighbours: ['South Grafton', 'Glenugie Peak', 'Yuraygir National Park', 'Nymboida', 'Corindi Beach']
- neighbours in text: [False, False, False, False, False]

*Grafton, situated on the Clarence River, is a city in New South Wales' Northern Rivers region, approximately 620km north-northeast of Sydney.*

----------

- osm id 415436410 :  Williamson Airfield
- few sentences : short and sweet
- name in text: True
- neighbours: ['Capricorn Caves', "Saint Brendan's College", 'Yeppoon', "Saint Ursula's College", 'Yeppoon']
- neighbours in text: [False, False, False, False, False]

*Williamson Airfield, located near Rockhampton, Queensland, Australia, is a key spot for military training and operations. As seen in the RAAF's recruiting video "Impossible Airfield", this airfield was transformed into a fully functional support unit by No381 Expeditionary Combat Support Squadron and associated units in just 36 hours during Exercise Talisman Sabre 2011.*

----------

- osm id 911746171 :  Merrijig
- sentence : short and sweet
- name in text: True
- neighbours: ['Shire of Mansfield', 'Delatite River', 'Mansfield Zoo', 'Tolmie', 'Mansfield']
- neighbours in text: [False, False, False, False, True]

*Merrijig, a town in North-East Victoria, Australia, is nestled between Mount Buller and Mansfield, boasting a rich history and natural beauty.*

----------

- osm id 493255886 :  Nyapari
- reddit post : full of grammatical mistakes
- name in text: True
- neighbours: ['Murputja', 'Kanpi', 'Mount Kintore', 'Amata', 'Kata Tjuṯa']
- neighbours in text: [False, True, False, False, False]

*Title: The Hidden Gem of Nyapari*

*Hey fellow Redditors,*

*I just got back from an amazing trip to the Aṉangu Pitjantjatjara Yankunytjatjara Lands in South Australia and I have to tell you about this incredible little community called Nyapari. It's like a hidden gem, nestled at the base of the Mann Ranges, just 20 km south of the Northern Territory border.*

*With only around 50-100 people living there, including some non-Aboriginal residents (piranpa), it's definitely off the beaten path. But what struck me was how vibrant and thriving this community is, with an art centre and a health clinic on site. And did I mention that both Nyapari and nearby Kanpi share basic services? It's like one big happy family!*

*So if you're ever in the area, take a detour and visit Nyapari - I promise you won't be disappointed!*

----------

- osm id 17413659 :  Carnarvon Community College
- reddit post : very upset
- name in text: True
- neighbours: ['Saint Mary Star of the Sea Catholic School', 'Carnarvon', 'Carnarvon Airport', 'Bernier Island', 'Dorre Island']
- neighbours in text: [False, True, False, False, False]

*Title: FURIOUS about Carnarvon Community College!*

*I'm still fuming after today's meeting at Carnarvon Community College. The school administration just announced they're cutting the only art program in town, leaving our kids with NOTHING to express themselves creatively! And what do we get instead? More bland STEM programs that will turn our students into mindless robots. It's an outrage!*

----------

- osm id 4928895663 :  Boya
- sentence : like a local
- name in text: True
- neighbours: ['Greenmount', "Statham's Quarry", 'Helena Valley', 'Koongamia', 'Darlington']
- neighbours in text: [True, False, False, False, True]

*Boya's rolling hills offer stunning views of the surrounding countryside, just west of Darlington and a short hop from Greenmount Hill.*

----------

- osm id 2137434822 :  Ayr
- sentence : touristy
- name in text: True
- neighbours: ['SS Yongala', 'Woodstock Airport, Queensland', 'Sun Metals Solar Farm', 'Mount Stuart Power Station', 'Operations and Signals Bunker']
- neighbours in text: [True, False, False, False, False]

*"Experience the sweet charm of Ayr, the rural town in Queensland, Australia where you can visit the nearby SS Yongala wreck site or explore the surrounding sugarcane fields and vibrant community."*

----------

- osm id 12153159 :  Cawdor
- tweet : full of grammatical mistakes
- name in text: True
- neighbours: ['Camden', 'Bickley Vale', 'Camden South', 'Grasmere', 'Camden Airport']
- neighbours in text: [True, True, False, True, False]

*"Just chillin' in Cawdor, NSW, Australia, where the vibes are as calm as the Wollondilly Shire surrounds! Close to Camden and all its history. Wish I could hang out at Grasmere or Bickley Vale too... but for now, Cawdor's my haven"*

----------

- osm id 4026423 :  Huntleys Point
- question : academic
- name in text: True
- neighbours: ['Tarban Creek Bridge', 'Tarban Creek', 'Huntleys Point', 'Gladesville Bridge', 'Huntleys Cove']
- neighbours in text: [False, False, True, True, False]

*What impact did the construction of the Gladesville Bridge (1964) have on the development and connectivity of Huntleys Point, given its location as a key connection point between the suburb and Drummoyne?*

----------

- osm id 857167032 :  Moomba
- question : like a local
- name in text: True
- neighbours: ['Moomba Airport', 'Cooper Creek', 'Innamincka', 'Strzelecki Regional Reserve', 'Lake Hope']
- neighbours in text: [False, False, True, False, False]

*"Have you ever heard of Moomba, the isolated company town in SA that's only accessible by air or a long drive from Innamincka? What do you know about this hidden gem?"*

----------

- osm id 4421853675 :  Fitzroy
- question : full of grammatical mistakes
- name in text: True
- neighbours: ['Fitzroy North', 'Brunswick Street', 'Inner Circle Line (Fitzroy branch)', 'The Shot Tower', 'The Tote Hotel']
- neighbours in text: [False, False, False, False, False]

*"Wot's goin on in Fitzroy? Didja know that this old railway station was once a hotspot for trains and tunes... before it got shut down in '92? Anyways, now it's a housing estate, but what about the footbridge dat ended up at Moorooduc Railway Station?"*

----------

- osm id 1242389206 :  Bruce Rock
- few sentences : very upset
- name in text: True
- neighbours: ['Belka', 'Ardath', 'Babakin', 'Narembeen', 'Shackleton']
- neighbours in text: [False, False, False, False, False]

*Ugh, I'm so fed up with the state of Bruce Rock! This tiny town in Western Australia is just a desolate spot stuck between Merredin and Quairading. The only thing that seems to grow around here is wheat, and even that's not enough to fill the empty pockets of its 243 residents.*

----------

- osm id 949229523 :  RAAF Curtin
- few sentences : like a local
- name in text: True
- neighbours: ['Pandanus Park', 'Mowanjum', 'Derby Airport', 'West Kimberly Regional Prison', 'Derby']
- neighbours in text: [True, False, False, False, True]

*"Living near RAAF Curtin means I'm just a short drive from Derby's bustling town centre, where you can grab a bite to eat at the local cafes or stock up on supplies. And let me tell you, there's no shortage of adventure in the Kimberley region - whether it's exploring Pandanus Park or taking in the stunning tides along King Sound."*

----------

- osm id 415079481 :  Woomera Airfield
- newspaper title : very upset
- name in text: True
- neighbours: ['Pimba', 'Roxby Downs', 'Carrapateena Airport', 'Lake Dutton', 'Andamooka']
- neighbours in text: [True, True, True, True, True]

***WOOMERA AIRFIELD IN SHAMBLES: Residents Left Reeling as Base Sector North Declared Restricted Access Area***

*This is not a drill, folks! The once-thriving Woomera Airfield has descended into chaos as RAAF Base Woomera proclaims Base Sector North a restricted access area. What's going on at Pimba and Roxby Downs? Why are Carrapateena Airport and Lake Dutton feeling the impact too? Stay tuned for more updates from Andamooka, but one thing is certain: the future of this once-quiet region is looking increasingly uncertain.*

----------

- osm id 43853598 :  Belridge Secondary College
- few sentences : academic
- name in text: True
- neighbours: ['Heathridge', 'Edgewater', 'Connolly', 'Ocean Reef Senior High School', 'Kallaroo']
- neighbours in text: [False, False, False, False, False]

*Belridge Secondary College is an independent public co-educational high day school located in Beldon, Western Australia. With an enrolment of approximately 1,143 students between Year 7 and Year 12, the college offers specialist programs including the Academic Extension Program, BSC Cricket Academy, BSC Fashion & Design program, and BSC Netball Academy, serving the northern suburbs of Perth, particularly Joondalup.*

----------

- osm id 4792245 :  Caulfield East
- tweet : touristy
- name in text: True
- neighbours: ['Caulfield', 'Caulfield Racecourse', 'Southern Metropolitan Region', 'Glen Huntly', 'Caulfield']
- neighbours in text: [True, True, False, False, True]

*"Just explored the charming suburb of Caulfield East! With its historic railway station, beautiful Caulfield Racecourse, and picturesque streets, it's a must-visit destination in Melbourne. #CaulfieldEast"*

----------

- osm id 12897137 :  Unnamed (No.HA1544) Heritage Agreement
- sentence : like a local
- name in text: False
- neighbours: ['Chowilla Game Reserve', 'Cooltong Conservation Park', 'Renmark', 'Paringa Bridge', 'Paringa']
- neighbours in text: [False, False, True, False, False]

*"Head to Calperum Station, just north-west of Renmark, for some serious birdwatching - this nature reserve is critical habitat for the threatened black-eared miner!"*

----------

- osm id 742355030 :  Catherine River
- sentence : very upset
- name in text: True
- neighbours: ['Mount Darling', 'Mount Buller', 'Buffalo Plateau', 'Cheshunt', 'Caledonia River']
- neighbours in text: [False, True, False, False, False]

*"Are you kidding me?! The Catherine River, right in my backyard in the Alpine National Park, is flowing northwards and joining with the Buffalo River in a remote national park territory? What's happening to our beautiful Victoria, Australia?! Mount Buller and Mount Buffalo are supposed to be winter wonderlands, not some sort of aquatic hub!"*

----------

- osm id 1875557681 :  Proserpine
- sentence : confused
- name in text: True
- neighbours: ['Whitsunday Coast Airport', 'Whitsunday Airstrip', 'Hamilton Island Airport', 'Hamilton Island', 'Whitsunday Island']
- neighbours in text: [False, False, False, False, False]

*I'm totally confused about Proserpine, but I'll give it a shot... Proserpine, this rural town in the Whitsunday Region, has 3,614 people, according to the 2021 census - wait, what's with all these nearby airports and islands? Is it supposed to be a hub or something?*

----------

- osm id 23380983 :  Clifton
- newspaper title : like a local
- name in text: True
- neighbours: ['Preston Beach', 'Dawesville', 'Dawesville Channel', 'Frederick Irwin Anglican School - Halls Head Campus', 'Dudley Park']
- neighbours in text: [False, False, False, False, False]

*"CLIFTON'S PRISTINE BEACHES DRAW FOCUS: Uninhabited locality between Mandurah and Bunbury attracts visitors seeking scenic coastal escapes, with Lake Clifton and Yalgorup National Park just a stone's throw away."*

----------

- osm id 6975547 :  Albury City Council
- tweet : super happy
- name in text: True
- neighbours: ['Splitters Creek', 'Table Top Hotel', 'Lavington Square', 'Albury Airport', 'Albury']
- neighbours in text: [True, False, True, False, True]

*"WOW! Albury City Council is an amazing place to explore! From the picturesque Murray River to the historic Albury Railway Station, there's so much to see and do in this beautiful city. Don't forget to check out Splitters Creek for a taste of rural life and Lavington Square for some retail therapy. #AlburyCityCouncil"*

----------

- osm id 26645398 :  Lake Amadeus
- question : like a local
- name in text: True
- neighbours: ['Ayers Rock Airport', 'Yulara', 'Uluṟu-Kata Tjuṯa National Park', 'Uluṟu / Ayers Rock', 'Uluṟu / Ayers Rock']
- neighbours in text: [False, False, False, False, False]

*What's the best way to experience Lake Amadeus, considering its unique location and stunning views of Uluru (Ayers Rock) on a sunset cruise?*

----------

- osm id 124981834 :  Deagon
- tweet : touristy
- name in text: True
- neighbours: ['Deagon', 'Sandgate', 'North Boondall', 'Shorncliffe', 'Boondall']
- neighbours in text: [True, True, False, True, False]

*"Just arrived at Deagon railway station and I'm loving the laid-back vibe of this outer northern Brisbane suburb! Take a stroll to nearby Sandgate or grab a bite in Shorncliffe - the options are endless"*
