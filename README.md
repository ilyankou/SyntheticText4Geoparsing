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

✅ **Lismore's Natural Beauty**

Located just off the Hamilton Highway, Lismore boasts breathtaking views of its surrounding landscape. As you explore this charming town, take a moment to appreciate the majestic Mount Elephant looming in the distance - its conical shape a testament to geological history. Nearby Lake Corangamite shines like a silver mirror, reflecting the area's tranquil essence. In the heart of Lismore lies one of Victoria's oldest chapels, its Gothic architecture a reminder of the town's rich past. Whether you're strolling through the streets or taking in the region's natural splendor, Lismore is sure to leave a lasting impression on your travels.

- osm id 6287027 :  Lismore
- memo : first-time visitor
- neighbours:  Foxhow, Mount Elephant, Derrinallum, Lake Corangamite, Skipton

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 35.25381088256836,
 'self_bleu': 0.10292794715494516}
```

-------

✅ You're invited to celebrate the vibrant community spirit at Garema Place! Join us on [Date] as we kick off our City Walk celebrations with live music, multicultural food stalls, and interactive performances along this picturesque pedestrian route. Don't miss the festivities - bring your friends and family for an unforgettable day out in Civic!

- osm id 209690340 :  Garema Place
- event announcement : like a local
- neighbours:  City Walk, City, Embassy of Ukraine, Fenix 2, Braddon

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 81.7768783569336,
 'self_bleu': 0.09322933958386904}
```

-------

✅ "Where the past meets the present, I find myself lost in the nostalgic charm of Wynyard. The whispers of history echo through its quiet streets, where old tales of convict settlements and timber trading still linger." #WynyardTasmania #RuralCharm #NostalgicBliss

- osm id 331653907 :  Wynyard
- Instagram caption : nostalgic
- neighbours:  Burnie Wynyard Airport, Camdale, East Cam, Ocean Vista, Cam River

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 82.94320678710938,
 'self_bleu': 0.047211156157440315}
```

-------

✅ "Manangatang, a town in north-western Victoria, Australia, is known for its unusual name derived from Aboriginal words 'manang' meaning land and 'kaaiti' meaning water. With a population of 274 at the 2021 census, it's a quaint spot on the Robinvale railway line."

- osm id 6221525 :  Manangatang
- wiki snippet : sarcastic
- neighbours:  Manangatang, Chinkapook, Piangil, Natya, Kooloonong

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 70.41044616699219,
 'self_bleu': 0.0586272701474581}
```

-------

✅ "Strategically located in the Northern Territory, Smith Point Airport serves as a vital transportation hub for the region. Its proximity to nearby Melville Island and Cobourg Peninsula makes it an ideal access point for travelers exploring this vast and diverse landscape."

- osm id 447960442 :  Smith Point Airport
- Facebook update : analytical
- neighbours:  Cobourg Peninsula, Croker Island, Minjilang, Melville Island, Warruwi

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 40.13908767700195,
 'self_bleu': 0.15180740775154486}
```

-------

✅ "Wish you were here! I'm loving my time exploring the vast wilderness of Northern Territory, particularly at Calvert Hills where the endless skies and rugged terrain take my breath away. The wildlife is thriving too - keep an eye out for crocodiles in the Calvert River!"

- osm id 3828532057 :  Calvert Hills
- postcard message : like a local
- neighbours:  Calvert River, Pungalina-Seven Emu Sanctuary, Doomadgee Aboriginal Shire, Mallapunyah, Borroloola

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 58.94407272338867,
 'self_bleu': 0.1412181782341711}
```

-------

✅ Located in the heart of the Northern Territory, Lajamanu boasts a rich history dating back to 1949 when it was established as a settlement for the Warlpiri people. Its proximity to the Tanami Desert and notable towns such as Kalkarindji make it a unique cultural hub amidst the vast Australian outback.

- osm id 1993241168 :  Lajamanu
- text message : history buff
- neighbours:  Kalkarindji, Kalkaringi Airport, Daguragu, Supplejack Downs, Tanami Desert

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 55.11552047729492,
 'self_bleu': 0.2764824153808333}
```

-------

🚫 "On Dorre Island, where the wind whispers secrets to the ancient sand dunes, a haven for the threatened banded hare-wallaby echoes with memories of the past." #SharkBayHeritageArea #WesternAustralia #WildlifeConservation

- osm id 5059409 :  Dorre Island
- text message : poetic
- neighbours:  Bernier Island, Dirk Hartog Island, Carnarvon, Carnarvon Airport, Carnarvon Community College

```
{'is_no_other_places': False,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': False,
 'perplexity': 187.31271362304688,
 'self_bleu': 0.09118304366227489}
```

-------

✅ "Just spent the weekend exploring the beautiful town of Mudgee and was blown away by its rich history and stunning natural scenery. The nearby Lake Burrendong was a highlight - its crystal-clear waters are perfect for a relaxing day out. Anyone else been to this Aussie gem?" #MudgeeAdventures

- osm id 12118335 :  Mudgee
- Facebook update : humorous
- neighbours:  Lake Burrendong, Hill End, Wallaby Rocks Bridge, Birriwa, Wellington Correctional Centre

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 65.20126342773438,
 'self_bleu': 0.23603365785711672}
```

-------

✅ Q: What's the deal with Cranbourne North?
A: It's a suburb in Melbourne, Victoria, Australia that's just full of excitement and growth - like two new estate developments on Narre Warren-Cranbourne Road (the Camden Green Estate and The Avenue at Casey). Population grew to 24,683 in 2021, but don't worry, it's not too crowded... yet.

- osm id 4854921 :  Cranbourne North
- FAQ entry : sarcastic
- neighbours:  Alkira Secondary College, Lynbrook, City of Casey, Narre Warren South, Cranbourne

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 83.57772064208984,
 'self_bleu': 0.05304762075164373}
```

-------

✅ **MEMORANDUM**

The town of Paraburdoo in Western Australia's Pilbara region serves as a key support center for local iron ore mining operations. Nestled near the Tropic of Capricorn and situated 424 meters above sea level, Paraburdoo provides essential facilities for families, including a primary school, daycare, and TAFE, catering to the needs of residents employed in the nearby mines.

- osm id 3624769901 :  Paraburdoo
- memo : minimalist
- neighbours:  Paraburdoo Airport, Wakathuni, Tom Price, Boolgeeda Airport, Juukan Gorge

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 37.69071578979492,
 'self_bleu': 0.1066638360804399}
```

-------

✅ What makes St Helens Island an important conservation area on Tasmania's north-eastern coast?

- osm id 22391833 :  St Helens Island
- question : promotional
- neighbours:  St Helens Airport, Beaumaris, Scamander, St Marys, Break O'Day

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 89.66255187988281,
 'self_bleu': 0.03884085562254276}
```

-------

🚫 What's the main feature that attracts visitors to Wetherill Park Reserve?

- osm id 276909591 :  Wetherill Park Reserve
- question : casual
- neighbours:  Wetherill Park, Prairiewood, Fairfield City Council, Fairfield West, Bossley Park

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': False,
 'perplexity': 153.7251434326172,
 'self_bleu': 0.079945572738459}
```

-------

🚫 "Located near Stanthorpe and Texas, Glenlyon Dam is a massive earth and rockfill dam that stores 253,000 megalitres of water. Its impoundment, Lake Glenlyon, offers plenty of opportunities for swimming, fishing, boating, and water skiing - but be sure to check the restrictions near the dam wall!" #damlife

- osm id 508014884 :  Glenlyon Dam
- TikTok description : matter-of-fact
- neighbours:  Sundown National Park, Main Northern Railway, Girraween National Park, Kwiambal National Park, Tenterfield

```
{'is_no_other_places': False,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': False,
 'perplexity': 75.8841552734375,
 'self_bleu': 0.09272178639353498}
```

-------

🚫 "Witness the rugged beauty of the Mapoon Aboriginal Shire, where the Tjungundji people call home. Nestled on the western coast of Cape York Peninsula, this stunning region offers breathtaking sunsets and a rich cultural heritage #CapeYorkPeninsula"

- osm id 23354873 :  Mapoon Aboriginal Shire
- Instagram caption : like a local
- neighbours:  RAAF Scherger, Duyfken Point, Batavia Downs Airport, Aurukun Airport, Northern Peninsula Airport

```
{'is_no_other_places': False,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': False,
 'perplexity': 101.21260070800781,
 'self_bleu': 0.07849836417179604}
```

-------

✅ "Hello from South Burnett! I'm visiting the impressive Tarong Power Station, where four massive turbines generate up to 1,400 megawatts of power. The station is surrounded by rolling hills and is a testament to Australia's commitment to energy production. Nearby Cooyar and Nanango offer a glimpse into rural life in Queensland."

- osm id 160913416 :  Tarong Power Station
- postcard message : journalistic
- neighbours:  Cooyar, ANZAC Place, Kingaroy Airport, Linville, Barambah Homestead

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 70.4238052368164,
 'self_bleu': 0.061314394031296404}
```

-------

✅ "Tucked away within the Jurien Bay Marine Park, Favorite Island is a tranquil haven boasting stunning turquoise waters and diverse wildlife. Its proximity to Lesueur National Park makes it an ideal spot for nature lovers to explore." #AustralianWildlife

- osm id 229417892 :  Favorite Island
- Instagram caption : analytical
- neighbours:  Boullanger Island, Jurien Bay, Whitlock Island, Escape Island, Lesueur National Park

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 87.7679672241211,
 'self_bleu': 0.23120586702918114}
```

-------

🚫 "I've always wondered what it's like to stand on Boundary Islet, divided by the Victoria-Tasmania land border," said Sarah, her eyes fixed on a map of the Hogan Island Group.

- osm id 18499543 :  Boundary Islet
- dialogue line : casual
- neighbours:  Beagle Marine Park, Erith Island, Dover Island, Deal Island, Deal Island Lighthouse

```
{'is_no_other_places': False,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': False,
 'perplexity': 67.50418853759766,
 'self_bleu': 0.029040471938315562}
```

-------

✅ Alexander Island, part of the Easter Group of the Houtman Abrolhos, is an important location for breeding seabirds. Its proximity to other islands in the group, such as Pigeon Island and Middle Island, highlights its significance within this unique ecosystem.

- osm id 73834267 :  Alexander Island
- memo : matter-of-fact
- neighbours:  Gun Island, Pigeon Island, West Wallabi Island, Middle Island, East Wallabi Island

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 65.98678588867188,
 'self_bleu': 0.1366344753300143}
```

-------

✅ As I stepped off the ferry at Penneshaw, I couldn't help but feel a sense of excitement for my upcoming adventure on Kangaroo Island. The island's largest town, Kingscote, is a must-visit, with its charming shops and eateries. The scenery here is breathtaking, from the rugged coastline to the rolling hills and secluded beaches like Baudin Beach and Brown Beach. I've heard that the local council, the Kangaroo Island Council, does an excellent job of balancing tourism with conservation efforts - they truly are doing something special on this beautiful island.

- osm id 13342741 :  Kangaroo Island Council
- journal excerpt : casual
- neighbours:  Emu Bay, Penneshaw, Kingscote, Baudin Beach, Brown Beach

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 31.30463409423828,
 'self_bleu': 0.09952129055538685}
```

-------

🚫 Just explored Camden Park and I'm loving the rolling hills and scenic views! The new Bridgewater Estate development is really bringing a modern twist to this charming suburb.

- osm id 12153153 :  Camden Park
- Facebook update : first-time visitor
- neighbours:  Menangle Park Paceway, Spring Farm, Camden South, Menangle Park, Menangle Park

```
{'is_no_other_places': False,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': False,
 'perplexity': 162.55792236328125,
 'self_bleu': 0.22495022212432908}
```

-------

🚫 "As we approached Mantamaru, the vast expanse of the Australian outback stretched before us, its rugged beauty a testament to the resilience of the Aboriginal communities that called it home."

- osm id 1999829516 :  Mantamaru
- dialogue line : minimalist
- neighbours:  Wanarn, Papulankutja, Giles Airfield, Giles Meteorological Station, Warakurna

```
{'is_no_other_places': False,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': False,
 'perplexity': 69.31453704833984,
 'self_bleu': 0.15650928830193747}
```

-------

🚫 "Greetings from Mount Kintore! I've been exploring this stunning inselberg and taking in the breathtaking views of the surrounding landscape. The rock formations are truly unique and a testament to the region's rich geological history."

- osm id 3020053648 :  Mount Kintore
- postcard message : first-time visitor
- neighbours:  Nyapari, Murputja, Kanpi, Amata, Iltur

```
{'is_no_other_places': False,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': False,
 'perplexity': 54.932777404785156,
 'self_bleu': 0.3197494745713424}
```

-------

✅ **Off the Beaten Path: A Sarcastic Guide to Koolyanobbing**

For those who dare to venture off the main road, Koolyanobbing offers a glimpse into Western Australia's rugged mining past. This desolate stretch of land boasts iron ore mines that have been in operation since 1948 (with brief breaks, of course). When you're not gazing out at the endless red earth, be sure to check out the nearby Bullfinch townsite, where gold prospectors once struck it rich. Just don't get too distracted - you won't want to miss the scenic views of Moorine Rock or Marvel Loch's historic schoolhouse (but honestly, who needs those when there are rocks?).

- osm id 3345184012 :  Koolyanobbing
- guidebook excerpt : sarcastic
- neighbours:  Bullfinch, Southern Cross, Moorine Rock, Marvel Loch, Baladjie Rock

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 75.58795166015625,
 'self_bleu': 0.07473579329050695}
```

-------

✅ Subject: Visit the Charming Shire of Morawa!

Hey Fellow Adventurers,

If you're looking for a tranquil escape from the city's chaos, look no further than the picturesque Shire of Morawa in Western Australia! Located about 170 kilometres east-southeast of Geraldton and 390 kilometres north of Perth, this hidden gem boasts breathtaking landscapes and a relaxed atmosphere that will make your heart skip a beat.

Imagine strolling through rolling hills, exploring ancient rock formations, or simply basking in the warm sunshine - Morawa has it all! Not to mention, its rich history, diverse wildlife, and world-class mining infrastructure make it an adventure-seeker's paradise. So pack your bags, grab your camera, and get ready to fall head over heels for this unspoiled Aussie wonderland!

Cheers,
[Your Name]

- osm id 23379655 :  Shire of Morawa
- email snippet : humorous
- neighbours:  Morawa, Karara Mine railway, Perenjori, Shire of Mingenew, Karara Airport

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 30.676151275634766,
 'self_bleu': 0.18763690105036981}
```

-------

✅ In the heart of Tamworth, you'll find Hillvue: a suburb that's equal parts residential and retail. The Longyard shopping area is its crown jewel, home to the Golden Guitar and other music institutions. It's a hub for fans of country music and those looking for a lively atmosphere – but don't expect too much in terms of peace and quiet!

- osm id 12127175 :  Hillvue
- guidebook excerpt : sarcastic
- neighbours:  South Tamworth, West Tamworth, Kingswood, Tamworth Regional Council, Taminda

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 61.0280647277832,
 'self_bleu': 0.12488109188714126}
```

-------

🚫 **Welcome to Kururrungku and Mindibungu**

Experience the rich culture of our community, nestled near Lake Gregory. Our people have called this land home for generations, with a deep connection to the traditional sites surrounding the lake. We invite you to immerse yourself in our way of life and discover the natural beauty of this special place.

- osm id 560943513 :  Billiluna
- information sign : promotional
- neighbours:  Mulan, Mulan, Balgo, Balgo Hill Airport, Lake Gregory

```
{'is_no_other_places': False,
 'is_place_in_para': False,
 'ngrams': True,
 'pass_check': False,
 'perplexity': 39.74467086791992,
 'self_bleu': 0.19194829575588118}
```

-------

✅ "G'day, I'm callin' from Wurrumiyanga, where the sun sets over the turquoise waters of Bathurst Island. If you're lookin' for me, please leave a message and I'll get back to you as soon as possible. Cheers."

- osm id 317395504 :  Wurrumiyanga
- voicemail transcript : poetic
- neighbours:  Bathurst Island Airport, Shoal Bay, Bathurst Island, Milikapiti, Snake Bay Airport

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 35.82878112792969,
 'self_bleu': 0.38611573048235037}
```

-------

✅ Standing proudly on Blowhole Point, Kiama Lighthouse has been a beacon of safety and wonder for over 130 years. On a good day, you can spot surfers riding the waves at Jones Beach just a short stroll from this historic light house, making it a must-visit destination in Kiama.

- osm id 103262370 :  Kiama Lighthouse
- travel note : humorous
- neighbours:  Kiama Blowhole, Kiama Reservoirs, Bombo, Kiama Downs, Kiama Heights

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 67.74897766113281,
 'self_bleu': 0.12888008272344964}
```

-------

✅ As we ventured into the remote Kimberley region of Western Australia, our guide mentioned that the community of Kupungarri is a small but vibrant hub for the local Aboriginal culture.

- osm id 2005954795 :  Kupungarri
- dialogue line : journalistic
- neighbours:  Spider crater, Ngallagunda, Imintji, Charnley River, Kimberley

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 49.37401580810547,
 'self_bleu': 0.08987227510278051}
```

-------

🚫 "Just spent the day exploring some of our local suburbs! I'm loving the community vibe in Hassall Grove, especially around Oakhurst. Stopped by Baitul Huda Mosque and grabbed a coffee at one of the shops nearby. Great to see so much life and energy in this part of Blacktown"

- osm id 10954719 :  Hassall Grove
- Facebook update : like a local
- neighbours:  Oakhurst, Baitul Huda Mosque, Bidwill, Colebee, Plumpton

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': False,
 'perplexity': 107.58346557617188,
 'self_bleu': 0.2012087424606592}
```

-------

🚫 "Just used the new Union station to commute to work. The underground platform is quite modern and convenient, although it's still getting used to being the replacement for Mont Albert and Surrey Hills stations."

- osm id 10916248794 :  Union
- chat message : matter-of-fact
- neighbours:  Surrey Hills, Surrey Gardens, Mont Albert, Chatham, Box Hill Central

```
{'is_no_other_places': False,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': False,
 'perplexity': 111.57354736328125,
 'self_bleu': 0.027196801514995272}
```

-------

🚫 What is the population of Salamander Bay, a suburb located on the shores of Port Stephens?

- osm id 12118459 :  Salamander Bay
- question : matter-of-fact
- neighbours:  Soldiers Point, Taylors Beach, Corlette, One Mile, Anna Bay

```
{'is_no_other_places': False,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': False,
 'perplexity': 77.94583892822266,
 'self_bleu': 0.05653041175801491}
```

-------

✅ "Hey, this is [Name] from the local guide service. We've got some exciting news for all you adventurers out there - we're planning a trek to Mount Darling soon! The scenery around the Catherine River and Wongungarra River valleys will be stunning, with great views of the surrounding mountains. Keep an ear out for more details on dates and itinerary. Hope to see you there!"

- osm id 3008339357 :  Mount Darling
- voicemail transcript : like a local
- neighbours:  Catherine River, Wongungarra River, Caledonia River, Carey River, Dolodrook River

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 51.58751678466797,
 'self_bleu': 0.0385492029552898}
```

-------

🚫 "Just spotted a koala family enjoying the scenic views along Kennett River's coastline. A must-visit spot for nature lovers and photographers alike! #wildlife #AustralianWildlife"

- osm id 23382907 :  Kennett River
- Tweet : matter-of-fact
- neighbours:  Wye River, Wongarra, Barwon Downs, Forrest, Lorne

```
{'is_no_other_places': False,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': False,
 'perplexity': 100.37765502929688,
 'self_bleu': 0.1773698707463377}
```

-------

✅ "Take a stroll through McKellar Park, where football meets history! This iconic stadium has hosted the 2003 OFC Women's Championship and is home to Canberra United FC and Belconnen United FC. Did you know it was opened in 2002 by ACT Senator Margaret Reid? #stadiumlife #football"

- osm id 15242993 :  McKellar Park
- Facebook update : history buff
- neighbours:  McKellar, Lawson, Giralang, Evatt, Lake Ginninderra

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 87.3356704711914,
 'self_bleu': 0.037680102057097764}
```

-------

🚫 "Just visited Moora and was blown away by the town's resilience in the face of severe flooding. The history of the town is a testament to its determination to thrive amidst adversity!"

- osm id 316902831 :  Moora
- text message : first-time visitor
- neighbours:  Coomberdale, Dandaragan, Watheroo, Bindi Bindi, Miling

```
{'is_no_other_places': False,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': False,
 'perplexity': 55.48706817626953,
 'self_bleu': 0.27552711281813375}
```

-------

✅ Subject: Explore the Hidden Gem of Northern Australia - Alpurrurulam!

Dear Travel Enthusiasts,

Are you ready to discover a true Australian secret? Look no further than Alpurrurulam, a tranquil locality in the Northern Territory's east, nestled near the Queensland border. This hidden gem offers an unparalleled opportunity to immerse yourself in the region's rich cultural heritage and breathtaking natural beauty.

Imagine waking up to the soothing sounds of nature, surrounded by vast expanses of red earth and majestic skies. Alpurrurulam is a must-visit destination for anyone seeking adventure, relaxation, or simply a chance to reconnect with the land and its people.

Located about 570 kilometers east of Tennant Creek and just 17 kilometers from the Queensland border, Alpurrurulam offers easy access to the nearby towns of Tobermorey, Diamantina Power Station, Leichhardt Power Station, Mount Isa, and Mount Isa City. Take a journey through time by exploring these fascinating locations, steeped in history, natural wonders, and untold stories.

Join us as we uncover the secrets of this enchanting region. Get ready to embark on an unforgettable adventure that will leave you with cherished memories of the Great Australian Outback!

Best regards,
[Your Name]

- osm id 564614065 :  Alpurrurulam
- email snippet : promotional
- neighbours:  Tobermorey, Diamantina Power Station, Leichhardt Power Station, Mount Isa, Mount Isa City

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 23.68996238708496,
 'self_bleu': 0.20362492318030215}
```

-------

✅ You've reached Aputula's office. We're situated in a remote area of mainland Australia, surrounded by breathtaking landscapes and rich Indigenous history. Our team is currently unavailable, but please leave a message with your name and contact details, and we'll get back to you as soon as possible. Thank you for reaching out!

- osm id 1969379585 :  Aputula
- voicemail transcript : history buff
- neighbours:  Mainland Australia, Horseshoe Bend, Australia, Chambers Pillar, Witjira National Park

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 27.9870548248291,
 'self_bleu': 0.15184485003399023}
```

-------

🚫 "Checking out Ebor Falls in New England region today. The tiered waterfall on Guy Fawkes River is a must-see!"

- osm id 243930252 :  Ebor Falls
- chat message : minimalist
- neighbours:  Round Mountain, Cunnawarra National Park, Dunggir National Park, Chaelundi National Park, Warra National Park

```
{'is_no_other_places': False,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': False,
 'perplexity': 188.84872436523438,
 'self_bleu': 0.15604242268653643}
```

-------

🚫 Sydney Island stands out amidst the vast Gulf of Carpentaria, its 5-kilometre length a mere fraction of the sprawling landscape. Located just south of Mornington Island, Sydney Island's geography is shaped by its flat topography and mangrove-fringed shores.

- osm id 95383174 :  Sydney Island
- journal excerpt : analytical
- neighbours:  Mornington Island, Allen Island, Bountiful Islands, Nicholson River, Doomadgee Aboriginal Shire

```
{'is_no_other_places': False,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': False,
 'perplexity': 49.09357833862305,
 'self_bleu': 0.04782795198875287}
```

-------

✅ What is notable about Marble Bar's climate, given that it holds a record for one of the hottest temperatures in Australia?

- osm id 303688169 :  Marble Bar
- question : matter-of-fact
- neighbours:  Spinifex Ridge mine, Mt Webber, De Grey River, Nullagine, Fortescue Railway

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 90.26505279541016,
 'self_bleu': 0.04040935931863403}
```

-------

🚫 "Under starry skies, where wheat fields stretch far and wide, lies a humble beacon of rural life. Nestled between Datjoin Rock's majestic formations and Wialki's grain elevators, this peaceful town whispers secrets to those who listen." #WheatbeltWisdom #CountryCharm

- osm id 971631944 :  Beacon
- TikTok description : poetic
- neighbours:  Datjoin Rock, Wialki, Bencubbin, Welbungin, Gabbin

```
{'is_no_other_places': True,
 'is_place_in_para': False,
 'ngrams': True,
 'pass_check': False,
 'perplexity': 305.4507141113281,
 'self_bleu': 0.060471950442119976}
```

-------

✅ "Hey, I'm calling about Kumpupintil Lake. We've had some issues with the track leading up to it from Talawana Track and I wanted to let you know that it's looking pretty rough at the moment."

- osm id 15828489 :  Kumpupintil Lake
- voicemail transcript : casual
- neighbours:  Talawana Track, Parnngurr, Karlamilyi National Park, Punmu, Lake Burnside

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 60.6389274597168,
 'self_bleu': 0.08142585875855618}
```

-------

✅ "I'm so excited to visit Warren Shire Council and learn more about their community initiatives in this beautiful part of New South Wales."

- osm id 12201869 :  Warren Shire Council
- dialogue line : first-time visitor
- neighbours:  Nevertire, New South Wales, Big Bogan Statue, Nyngan Solar Plant, Warrumbungle National Park

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 47.51436233520508,
 'self_bleu': 0.07126652204544753}
```

-------

✅ "I'm telling you, we can't get anything done here without the right equipment. This place, Lake Darlot Mine, is a nightmare to work with - old infrastructure and half the tools we need are broken!"

- osm id 678950856 :  Lake Darlot Mine
- dialogue line : frustrated
- neighbours:  Darlot Mine Airport, Lake Darlot, Thunderbox Gold Mine, Banjawarn Station, Leinster Airport

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 69.42587280273438,
 'self_bleu': 0.04996149665349475}
```

-------

✅ Title: "Discovering the Natural Wonders of Far North Queensland"

I recently had the chance to visit Wallaman Falls, a stunning cascade and horsetail waterfall located in the UNESCO World Heritage-listed Wet Tropics. What struck me was its sheer scale - with a main drop of 268 meters, it's Australia's tallest single-drop waterfall! The surrounding landscape is just as breathtaking, with lush greenery and towering trees creating a serene atmosphere.

If you're planning a trip to this part of Queensland, I'd also recommend checking out the Golden Gumboot monument in nearby Tully. It's an quirky tribute to the town's record rainfall, and offers a great spot for photos.

The region is teeming with natural beauty, from the pristine beaches of Bedarra Island to the tropical rainforests surrounding South Mission Beach. Each location has its unique charm, but they all share one thing in common: a deep connection to the land and its rich history.

- osm id 2618904133 :  Wallaman Falls
- Reddit post : analytical
- neighbours:  The Golden Gumboot, Bedarra Island, South Mission Beach, Kumboola Island, Dunk Island

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 37.9268913269043,
 'self_bleu': 0.12778118875331418}
```

-------

✅ **Memorandum**

**Subject:** A Hidden Gem in the Hills

If you're looking for a charming spot to escape the city, consider Eden Hill - just north of Kiara and nestled between Lockridge's urban sprawl. This eastern suburb boasts an array of parks, reserves, and community centres that are perfect for a leisurely stroll or family outing.

- osm id 1545570515 :  Kiara
- memo : humorous
- neighbours:  Eden Hill, Lockridge, Beechboro, Bassendean Oval, Railway Museum

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 52.33216094970703,
 'self_bleu': 0.17539961638235166}
```

-------

🚫 The Gold Coaster is one of the tallest roller coasters in the Southern Hemisphere, standing tall with its steel structure and impressive height.

- osm id 52878919 :  The Gold Coaster
- comment : matter-of-fact
- neighbours:  WhiteWater World, Tail Spin, Serpent Slayer, Kenny's Forest Flyer, Sky Voyager

```
{'is_no_other_places': False,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': False,
 'perplexity': 43.65382385253906,
 'self_bleu': 0.06553473761280305}
```

-------

🚫 Subject: A Slice of Nostalgia from North Bannister

As I wander through the Wheatbelt region of Western Australia, my thoughts drift back to the rolling hills and vast skies of North Bannister. This quaint locality holds a special place in my heart, reminiscent of simpler times and a deeper connection with nature.

Best regards,
[Your Name]

- osm id 6052073551 :  North Bannister
- email snippet : nostalgic
- neighbours:  Mount Wells, Boddington Gold Mine, Mount Cooke, Ranford, Boddington

```
{'is_no_other_places': False,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': False,
 'perplexity': 49.253562927246094,
 'self_bleu': 0.3156091588772686}
```

-------

