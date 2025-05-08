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
# Write About a Location

## Task
Create a brief {form} about "{place_row['name']}" using the provided context.
Mention "{place_row['name']}" exactly once.

## Format Requirements
- Length: 1-2 sentences preferred, maximum 1 paragraph
- Style: {tone} tone
- Authenticity: Use varied vocabulary and natural language patterns
- If creating a tweet, hashtags are optional, not required

## Content Guidelines
- MUST mention: "{place_row['name']}" (exactly once)
- MAY mention: {neighbours} (optional)
- DO NOT mention any other locations not listed above
- If mentioning neighboring locations, use their exact spelling as provided

## Reference Information
### About {place_row['name']}
{place_row.wiki_text}

### About Neighboring Locations
{neighbours_context}

## Your Response
Write your {form} below:
```

where *form* is one of:
```python
output_formats = [
    # Basic
    'sentence', 'few sentences', 'comment', 'review', 'question',
    # Social media
    'Tweet', 'Instagram caption', 'Reddit post', 'Facebook update', 'LinkedIn post', 'TikTok description',
    # Conversational 
    'text message', 'chat message', 'email snippet', 'voicemail transcript', 'dialogue line',
    # Written
    'diary entry', 'postcard message', 'travel note', 'journal excerpt', 'memo',
    # Informational
    'FAQ entry', 'wiki snippet', 'guidebook excerpt', 'information sign', 'event announcement'
]
```

and *tone* is one of:
```python
output_tones = [
    'enthusiastic', 'nostalgic', 'frustrated', # Emotional spectrum
    'matter-of-fact', 'analytical', 'promotional', # Informational styles
    'like a local', 'first-time visitor', 'history buff', # Perspectives
    'casual', 'sarcastic', # Conversational styles
    'poetic', 'journalistic', 'minimalist', 'humorous' # Writing styles
]
```

## Example outputs

"Hey, just got back from exploring the heart of Perth and loved strolling along Forrest Place, popping into Picabar for a drink, and browsing the shops at Murray Street Mall. The city's energy is infectious! #PerthVibes"

- osm id 10086635093 :  Perth
- text message : like a local
- neighbours:  Forrest Chase, Forrest Place, Picabar, General Post Office, Murray Street Mall

```
{'checks': '🚫',
 'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'perplexity': 139.78085327148438,
 'self_bleu': 0.06554510293342969}
```

-------

"Just landed at Warraber Island Airport after a scenic flight over the Torres Strait Islands. The views of Sue Islet and Coconut Island were stunning!"

- osm id 690545768 :  Warraber Island Airport
- text message : casual
- neighbours:  Warraber Island, Coconut Island, Coconut Island Airport, Yam Island, Yam Island Airport

```
{'checks': '🚫',
 'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'perplexity': 299.0201416015625,
 'self_bleu': 0.0287906357945963}
```

-------

Tucked away in Tasmania's picturesque South-east region, Nugent offers a serene getaway from the hustle and bustle of urban life. This rural locality is approximately 18 kilometres north-east of Sorell, boasting a marine west coast climate with mild summers and early autumn rainfall. With a population of just 101 residents, Nugent exudes a sense of tranquility, making it an ideal spot for those seeking a relaxing retreat from the world.

- osm id 2968468333 :  Nugent
- guidebook excerpt : journalistic
- neighbours:  Sorell, Boomer Island, Dunalley, Lewisham, Denison Canal

```
{'checks': '✅',
 'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'perplexity': 33.970237731933594,
 'self_bleu': 0.15388710850114168}
```

-------

**Mystical Mataranka: A Haven of Serenity**

Located 420 km southeast of Darwin, Mataranka is a tranquil town nestled beside the Roper River and renowned for its breathtaking hot springs. This charming location is steeped in history, having been the setting for Jeannie Gunn's autobiographical account of life on a pioneering station in the early 1900s. As you wander through the surrounding landscape, you'll discover a sense of peace that echoes the harmonious coexistence of nature and human endeavor.

- osm id 32620998 :  Mataranka
- FAQ entry : poetic
- neighbours:  Barunga, Larrimah, Birdum, Tindal, Tindal

```
{'checks': '🚫',
 'is_no_other_places': False,
 'is_place_in_para': True,
 'ngrams': True,
 'perplexity': 43.554283142089844,
 'self_bleu': 0.10241633461559414}
```

-------

Get ready for a fun-filled day out with friends! We're thrilled to announce that Tregear's annual Community Day is just around the corner, packed with games, food trucks, and live music. Mark your calendars for [date] and come join the party in this vibrant Sydney suburb!

- osm id 10941085 :  Tregear
- event announcement : humorous
- neighbours:  Lethbridge Park, North St Marys, Emerton, Whalan, Ropes Crossing

```
{'checks': '✅',
 'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'perplexity': 42.57021713256836,
 'self_bleu': 0.02006354150115793}
```

-------

"Just got back from the most epic sunset at Hutt Lagoon - watching the colors change on the Indian Ocean while the salt lake sparkled like diamonds... pure magic!"

- osm id 237785811 :  Hutt Lagoon
- dialogue line : like a local
- neighbours:  Gregory, Hutt River, Horrocks, Bowes River, Northampton

```
{'checks': '🚫',
 'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'perplexity': 198.7012481689453,
 'self_bleu': 0.13477195735247782}
```

-------

I'm thrilled to share my experience exploring the charming town of Manangatang! As I wandered through its streets, I was struck by the unique blend of old-world charm and rural beauty. With a population of just 274, this north-western Victoria gem exudes a cozy atmosphere that's perfect for those seeking an off-the-beaten-path adventure. Be sure to add Manangatang to your travel bucket list!

- osm id 6221525 :  Manangatang
- travel note : enthusiastic
- neighbours:  Manangatang, Chinkapook, Piangil, Natya, Kooloonong

```
{'checks': '✅',
 'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'perplexity': 31.426647186279297,
 'self_bleu': 0.18006272244179536}
```

-------

Title: Kalkaringi Airport - A Hidden Gem in the Northern Territory

Hey fellow Redditors,

I just returned from a trip to the Northern Territory and wanted to share my experience with all of you. We spent some time exploring the region around Kalkgurung Airport, also known as Kalkaringi Airport (IATA: KFG, ICAO: YKKG). This airport is located in Daguragu, just west northwest of the Wave Hill police station.

What struck me about this airport was its simplicity and remote location. The airport is not as bustling as some of the major airports in Australia, but it has a certain charm to it. We saw a few small planes taking off and landing, and the staff were friendly and helpful.

If you're ever in the area, I would definitely recommend stopping by Kalkaringi Airport to stretch your legs and take in the beautiful views of the surrounding countryside.

Edit: I hope this post is helpful for anyone planning a trip to the Northern Territory.

- osm id 444577912 :  Kalkaringi Airport
- Reddit post : minimalist
- neighbours:  Kalkarindji, Daguragu, Pigeon Hole, Lajamanu, Yarralin

```
{'checks': '✅',
 'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'perplexity': 24.616491317749023,
 'self_bleu': 0.14280259866147763}
```

-------

"As I sat by the tranquil waters of Donnelly River, the gentle lapping of the waves against the shore was all that broke the silence. The surrounding forest, with its towering trees and lush greenery, seemed to stretch on forever. It was as if time stood still in this picturesque corner of Western Australia."

- osm id 260193221 :  Donnelly River
- journal excerpt : minimalist
- neighbours:  Donnelly River, Yornup, Bridgetown, Palgarup, Bridgetown High School

```
{'checks': '✅',
 'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'perplexity': 46.65446472167969,
 'self_bleu': 0.14832438450257998}
```

-------

Hamelin Bay, located on the southwest coast of Western Australia between Cape Leeuwin and Cape Naturaliste, is a picturesque destination known for its stunning beaches and scenic views. As you explore this charming bay, take in the breathtaking scenery and enjoy the serene atmosphere.

(If I were to create a tweet, it would be: "Discover the natural beauty of Hamelin Bay on Western Australia's southwest coast! #HamelinBay #WesternAustralia")

- osm id 5425747203 :  Hamelin Bay
- memo : casual
- neighbours:  Hamelin Island, Cape Hamelin, Moondyne Cave, Augusta, Mammoth Cave

```
{'checks': '✅',
 'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'perplexity': 37.47777557373047,
 'self_bleu': 0.15878899097384735}
```

-------

"Just spent the day exploring The Hazards in Freycinet National Park and I'm still in awe of the stunning scenery! Hiked to the top of Mayson Mountain, took a dip at Wineglass Bay, and even spotted some dolphins playing in the waves. Can't wait to come back and explore more of this beautiful region #TasmanianAdventures"

- osm id 4290718723 :  The Hazards
- Facebook update : casual
- neighbours:  Freycinet National Park, Honeymoon Bay, Coles Bay, Picnic Island, Refuge Island

```
{'checks': '✅',
 'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'perplexity': 78.62962341308594,
 'self_bleu': 0.056896255047209125}
```

-------

**Frequently Asked Questions**

Q: What is Canning Vale College?
A: Canning Vale College is a public co-educational high day school located in the City of Gosnells, within the suburb of Canning Vale. With approximately 1,333 enrolled students as of December 2024, it's an excellent educational institution in the area.

Note: This FAQ entry provides a brief overview of Canning Vale College and is written from the perspective of a first-time visitor.

- osm id 23393423 :  Canning Vale College
- FAQ entry : first-time visitor
- neighbours:  Canning Vale, Hakea Prison, Nicholson Road, Baseball Park, Harrisdale

```
{'checks': '✅',
 'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'perplexity': 20.888532638549805,
 'self_bleu': 0.04697016692268878}
```

-------

Title: Jounama Dam: Where Power Meets Serenity

Hey fellow Redditors, have you ever heard of the Jounama Dam? I stumbled upon this hidden gem while driving along the Hume Highway and was blown away by its sheer scale and picturesque surroundings. Located in the Snowy Mountains of New South Wales, Australia, Jounama Dam is a major ungated rockfill embankment dam that's part of the iconic Snowy Mountains Scheme.

As you approach the dam, you're treated to stunning views of the surrounding landscape, with rolling hills and verdant forests stretching as far as the eye can see. The impounded reservoir, known as the Jounama Pondage, is a haven for water sports enthusiasts and nature lovers alike. And let me tell you, the sunsets here are nothing short of breathtaking!

If you're in the area, be sure to take a detour off the Hume Highway and visit Jounama Dam. Trust me, it's worth it!

- osm id 250079093 :  Jounama Dam
- Reddit post : humorous
- neighbours:  Brungle, Hume Highway, Gundagai, Mount Coree, Brindabella National Park

```
{'checks': '✅',
 'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'perplexity': 23.3449649810791,
 'self_bleu': 0.14550531094419922}
```

-------

Pipalyatjara, a remote Aboriginal community in South Australia's Anangu Pitjantjatjara Yankunytjatjara Lands, is a hub of rich cultural heritage. The community's history and traditions are deeply rooted in the region, making it a fascinating spot to explore for history buffs like myself.

- osm id 493258383 :  Pipalyatjara
- comment : history buff
- neighbours:  Surveyor Generals Corner, Irrunytju, Papulankutja, Kanpi, Murputja

```
{'checks': '✅',
 'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'perplexity': 53.90084457397461,
 'self_bleu': 0.06721607846751454}
```

-------

"Venturing into the vast expanse of Bullo River, where the sun dips into the horizon and the cattle roam free. Located in the Northern Territory of Australia, this pastoral lease is home to over 9,000 heads of Brahman cattle, surrounded by breathtaking landscapes and an abundance of wildlife. #BulloRiver"

- osm id 3294950117 :  Bullo River
- Instagram caption : analytical
- neighbours:  Auvergne, Timber Creek, Wollergerberleng, Mirima National Park, Bell Springs

```
{'checks': '✅',
 'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'perplexity': 54.56700897216797,
 'self_bleu': 0.13621743699009975}
```

-------

Welcome to Balnarring Beach!

This picturesque beachside town on the Mornington Peninsula is renowned for its pristine shores and stunning natural beauty. Rated as Australia's Cleanest Beach in 2006, you'll enjoy a relaxing day soaking up the sun or taking a leisurely stroll along the foreshore. With its close proximity to Melbourne, Balnarring Beach is an ideal escape from city life, offering a peaceful retreat with plenty of opportunities for outdoor activities and nature walks. Come and experience the serenity and natural charm of this Mornington Peninsula gem!

- osm id 4902655 :  Balnarring Beach
- information sign : first-time visitor
- neighbours:  Somers, Balnarring, Point Leo, Merricks North, Bittern

```
{'checks': '✅',
 'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'perplexity': 32.463741302490234,
 'self_bleu': 0.12477712342448388}
```

-------

"Discover the natural beauty and charm of Cann River, nestled in the heart of East Gippsland, Victoria. This stunning town on the banks of the Cann River offers breathtaking scenery, outdoor adventures, and a strong sense of community - making it the perfect getaway for those seeking relaxation and inspiration. #EastGippsland"

- osm id 5292217 :  Cann River
- LinkedIn post : promotional
- neighbours:  Bemm River, Combienbar River, Bemm River, Errinundra River, Goolengook River

```
{'checks': '✅',
 'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'perplexity': 36.45306396484375,
 'self_bleu': 0.1751003689815485}
```

-------

Ugh, I'm stuck in this dusty town called Beverley. It's like, a whole hour's drive from Perth or something, and all I can think about is the sweet, sweet air conditioning of my car when I'm finally leaving this godforsaken place. The Residency might be nice to visit, but honestly, who needs that much history?

- osm id 283015208 :  Beverley
- journal excerpt : sarcastic
- neighbours:  The Residency, Old Hospital, York, Brookton, Boyagin Rock

```
{'checks': '✅',
 'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'perplexity': 52.45801544189453,
 'self_bleu': 0.03739671846813882}
```

-------

Wickliffe, a small town in western Victoria, Australia, boasts a population of 123 residents.

- osm id 598180795 :  Wickliffe
- sentence : matter-of-fact
- neighbours:  Lake Bolac, Willaura, Glenthompson, Woorndoo, Hexham

```
{'checks': '✅',
 'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'perplexity': 50.848514556884766,
 'self_bleu': 0.07810741916194357}
```

-------

"Hey Burnie fam! So much to love about our city by the sea! From the historic port to the stunning coastline views, there's no shortage of things to see and do. Whether you're a nature lover or just looking for some chill vibes, Burnie's got you covered. Come visit us and experience it all for yourself! #BurnieLove"

- osm id 21265175 :  Burnie
- TikTok description : like a local
- neighbours:  Burnie, South Burnie, Wivenhoe, East Cam, Parklands

```
{'checks': '✅',
 'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'perplexity': 36.051536560058594,
 'self_bleu': 0.020331257914746544}
```

-------

As I stepped off the bus onto the dusty roads of Wild Horse Plains, I couldn't help but feel a sense of excitement and adventure. The rolling hills and open spaces seemed to stretch on forever, and I couldn't wait to explore this charming Australian town. #WildHorsePlains #SouthAustralia

- osm id 13204797 :  Wild Horse Plains
- dialogue line : first-time visitor
- neighbours:  Windsor, Inkerman, Avon, Proof Range, Parham

```
{'checks': '🚫',
 'is_no_other_places': False,
 'is_place_in_para': True,
 'ngrams': True,
 'perplexity': 33.53816604614258,
 'self_bleu': 0.18534137758390823}
```

-------

"Ah, the tranquility of Coasters Retreat. I spent the day lounging on the beach with friends, watching the waves roll in and out of Morning Bay. The sun was shining down on us, warming our skin and lifting our spirits. After lunch, we took a leisurely stroll along the shores of Currawong Beach, taking in the breathtaking views of Pittwater. It's days like these that I'm reminded why Palm Beach is my happy place."

- osm id 11161259 :  Coasters Retreat
- journal excerpt : casual
- neighbours:  Currawong Beach, Great Mackerel Beach, Morning Bay, Palm Beach, Lovett Bay

```
{'checks': '✅',
 'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'perplexity': 40.971046447753906,
 'self_bleu': 0.13181539936651993}
```

-------

Imintji, a small Aboriginal community in Western Australia's Kimberley region, is nestled within the ancient Wunaamin-Miliwundi Ranges. Surrounded by breathtaking natural beauty, this charming community offers a unique glimpse into indigenous culture and history.

- osm id 2036586545 :  Imintji
- few sentences : promotional
- neighbours:  Kimberley, Tunnel Creek, Wunaamin-Miliwundi Ranges, Mount Hart Station, Kupungarri

```
{'checks': '✅',
 'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'perplexity': 50.60675811767578,
 'self_bleu': 0.0783049734036812}
```

-------

As I commute through Melbourne, I often find myself passing by Upwey railway station on the Belgrave line. This humble ground-level station may not be the most modern, but it's an integral part of the Melbourne railway network, serving the eastern suburb of Upwey since 1901.

#commuting #Melbourne #Upwey

- osm id 1777850736 :  Upwey
- LinkedIn post : matter-of-fact
- neighbours:  Community Bank Upwey, Upwey, Tecoma, Tecoma, Sherbrooke Forest

```
{'checks': '✅',
 'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'perplexity': 39.87701416015625,
 'self_bleu': 0.05810878290807065}
```

-------

"Hey! Just got back from an amazing trip to Denham, Western Australia! The town has this super cool beach and jetty perfect for fishing and boating. Plus, it's the gateway to seeing dolphins up close at Monkey Mia - such an unforgettable experience!"

- osm id 253430867 :  Denham
- chat message : minimalist
- neighbours:  Shark Bay Airport, Eagle Island, Monkey Mia, Useless Loop, Sunday Island

```
{'checks': '✅',
 'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'perplexity': 88.6893539428711,
 'self_bleu': 0.11432621977462758}
```

-------