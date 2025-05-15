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

✅ "Getting back to nature has never been easier! Just a short drive from the bustling town of Derrinallum, you can find serenity in the stunning Lake Corangamite and Mount Elephant. And for those seeking adventure, Foxhow offers an idyllic escape with its picturesque landscape. Let's take a moment to appreciate the beauty of Lismore!"

- osm id 6287027 :  Lismore
- LinkedIn post : casual
- neighbours:  Foxhow, Mount Elephant, Derrinallum, Lake Corangamite, Skipton

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 72.6103286743164,
 'self_bleu': 0.05926814218829948}
```

-------

✅ **Memorandum**

Garema Place serves as a central hub for community events in the heart of Civic, featuring an array of shops, restaurants, and cafes. This pedestrian-friendly area intersects with City Walk, providing seamless connectivity between various urban attractions.

- osm id 209690340 :  Garema Place
- memo : analytical
- neighbours:  City Walk, City, Embassy of Ukraine, Fenix 2, Braddon

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 58.480430603027344,
 'self_bleu': 0.11952286093343935}
```

-------

✅ I'm still trying to wrap my head around Wynyard, this rural town on Tasmania's North West coast that seems to be stuck in limbo. With Burnie Wynyard Airport nearby and the Cam River running along its boundary, you'd think it would be a bustling hub, but the reality is far from it - I've been waiting for what feels like an eternity to get some decent Wi-Fi in my Ocean Vista Airbnb.

- osm id 331653907 :  Wynyard
- review : frustrated
- neighbours:  Burnie Wynyard Airport, Camdale, East Cam, Ocean Vista, Cam River

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 51.99361038208008,
 'self_bleu': 0.13828605618053622}
```

-------

✅ "Hi there! You've reached the right number for all your questions and jokes. I'm currently out in the country, and let me tell you, it's been a wild ride - especially when I visited this tiny town, Manangatang, with its...interesting name. Anyway, leave a message, and I'll get back to you soon!"

- osm id 6221525 :  Manangatang
- voicemail transcript : humorous
- neighbours:  Manangatang, Chinkapook, Piangil, Natya, Kooloonong

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 33.40793991088867,
 'self_bleu': 0.07207985423415403}
```

-------

✅ Smith Point Airport is where you'd land if you're heading to this dusty corner of the world. The nearby Cobourg Peninsula is home to virtually no one, but those in the know love its rugged charm and unspoiled beauty.

- osm id 447960442 :  Smith Point Airport
- wiki snippet : humorous
- neighbours:  Cobourg Peninsula, Croker Island, Minjilang, Melville Island, Warruwi

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 67.35981750488281,
 'self_bleu': 0.05535945256219496}
```

-------

✅ "Ugh, just spent all day trying to navigate through Calvert Hills and got stuck in the mud AGAIN. Can't believe I wasted an entire day with nothing to show for it!"

- osm id 3828532057 :  Calvert Hills
- text message : frustrated
- neighbours:  Calvert River, Pungalina-Seven Emu Sanctuary, Doomadgee Aboriginal Shire, Mallapunyah, Borroloola

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 47.0347900390625,
 'self_bleu': 0.05764301861561743}
```

-------

✅ What's it like to experience the rugged beauty of the Tanami Desert while visiting Lajamanu, a small town with a rich Aboriginal culture and history?

- osm id 1993241168 :  Lajamanu
- question : promotional
- neighbours:  Kalkarindji, Kalkaringi Airport, Daguragu, Supplejack Downs, Tanami Desert

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 97.91584014892578,
 'self_bleu': 0.08179879050970094}
```

-------

✅ You're in for a treat when visiting Dorre Island! Located within the stunning Bernier and Dorre Island Nature Reserve, this tiny gem offers breathtaking views of the Indian Ocean and is steeped in history, with the island named after Peter Dorre, pilot of the Dutch vessel Eendracht, who arrived here in 1616.

- osm id 5059409 :  Dorre Island
- travel note : enthusiastic
- neighbours:  Bernier Island, Dirk Hartog Island, Carnarvon, Carnarvon Airport, Carnarvon Community College

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 45.13286209106445,
 'self_bleu': 0.16857044151653805}
```

-------

✅ In the heart of New South Wales' Central West, Mudgee shines as a charming town surrounded by rolling hills and fertile valleys. Its proximity to Lake Burrendong's serene waters and the historic gold mining town of Hill End creates a unique blend of natural beauty and cultural heritage, while the ancient Wallaby Rocks Bridge stands as a testament to the region's rich history.

- osm id 12118335 :  Mudgee
- wiki snippet : poetic
- neighbours:  Lake Burrendong, Hill End, Wallaby Rocks Bridge, Birriwa, Wellington Correctional Centre

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 50.29555892944336,
 'self_bleu': 0.2862688825658362}
```

-------

✅ Cranbourne North is a suburb located within the City of Casey local government area, approximately 39 km south-east of Melbourne's Central Business District. It is home to Alkira Secondary College and has undergone significant development with projects like the Camden Green Estate.

- osm id 4854921 :  Cranbourne North
- sentence : minimalist
- neighbours:  Alkira Secondary College, Lynbrook, City of Casey, Narre Warren South, Cranbourne

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 79.35370635986328,
 'self_bleu': 0.04583390314632593}
```

-------

✅ What's the best way to reach Paraburdoo without being stuck with a grueling bus ride from Tom Price, which already feels like an eternity?

- osm id 3624769901 :  Paraburdoo
- question : frustrated
- neighbours:  Paraburdoo Airport, Wakathuni, Tom Price, Boolgeeda Airport, Juukan Gorge

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 97.96305847167969,
 'self_bleu': 0.2622381808521634}
```

-------

✅ Subject: Update on Recent Events at St Helens Island

Dear [Recipient],

St Helens Island is currently experiencing a surge in tourism due to its pristine beaches and unique geological features. Nearby locations such as Beaumaris, Scamander, St Marys, and Break O'Day are also benefiting from the increased visitor numbers, with local businesses reporting an uptick in sales.

Best regards,
[Your Name]

- osm id 22391833 :  St Helens Island
- email snippet : matter-of-fact
- neighbours:  St Helens Airport, Beaumaris, Scamander, St Marys, Break O'Day

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 37.062992095947266,
 'self_bleu': 0.24935172014406137}
```

-------

✅ Q: What's the big deal about Wetherill Park Reserve?

A: This urban oasis boasts native eucalyptus trees and recreational areas, making it a haven for locals looking to escape the hustle and bustle of city life.

- osm id 276909591 :  Wetherill Park Reserve
- FAQ entry : humorous
- neighbours:  Wetherill Park, Prairiewood, Fairfield City Council, Fairfield West, Bossley Park

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 29.07011604309082,
 'self_bleu': 0.1207660158443925}
```

-------

✅ "Immerse yourself in the serene surroundings of Glenlyon Dam, a tranquil oasis nestled near the New South Wales border. The picturesque dam provides irrigation for local grain and fodder crops, making it a vital resource for the region." #GlenlyonDam

- osm id 508014884 :  Glenlyon Dam
- TikTok description : journalistic
- neighbours:  Sundown National Park, Main Northern Railway, Girraween National Park, Kwiambal National Park, Tenterfield

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 40.62045669555664,
 'self_bleu': 0.20361658881589387}
```

-------

✅ Located on the western coast of Cape York Peninsula, Mapoon Aboriginal Shire boasts a unique cultural heritage and a population of just 432 people, as per the 2021 census. Its proximity to nearby RAAF Scherger, a Royal Australian Air Force base that can be activated at short notice, adds to its strategic significance in the region.

- osm id 23354873 :  Mapoon Aboriginal Shire
- memo : history buff
- neighbours:  RAAF Scherger, Duyfken Point, Batavia Downs Airport, Aurukun Airport, Northern Peninsula Airport

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 60.4994010925293,
 'self_bleu': 0.11948878256871663}
```

-------

✅ I'm fed up with the constant delays at Tarong Power Station! Just had to take a detour from Cooyar to get here, and now I'm stuck waiting for hours. The least they could do is make sure their systems are running smoothly so people can get on with their day.

- osm id 160913416 :  Tarong Power Station
- LinkedIn post : frustrated
- neighbours:  Cooyar, ANZAC Place, Kingaroy Airport, Linville, Barambah Homestead

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 41.00164031982422,
 'self_bleu': 0.044446188535740346}
```

-------

✅ "Surrounded by turquoise waters and home to over 130 Lancelin Island skinks, Favorite Island is a haven for nature lovers. With its secluded beaches and diverse wildlife, it's no wonder this island is a gem of the Turquoise Coast #islandgetaway #naturereserve"

- osm id 229417892 :  Favorite Island
- Instagram caption : analytical
- neighbours:  Boullanger Island, Jurien Bay, Whitlock Island, Escape Island, Lesueur National Park

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 83.90443420410156,
 'self_bleu': 0.0798958434705641}
```

-------

✅ **Boundary Islet: A Hidden Gem**

Q: What's so special about Boundary Islet?
A: Located in Bass Strait, this tiny islet is situated near Beagle Marine Park and boasts stunning views of the surrounding islands, including Erith Island to its east. Don't miss the picturesque Deal Island Lighthouse nearby!

- osm id 18499543 :  Boundary Islet
- FAQ entry : casual
- neighbours:  Beagle Marine Park, Erith Island, Dover Island, Deal Island, Deal Island Lighthouse

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 52.538673400878906,
 'self_bleu': 0.22711514313592654}
```

-------

✅ Beneath the vast expanse of the Indian Ocean, where waves gently lap against limestone shores, lies a haven for seabirds - Alexander Island. Its tranquil beaches and grassy slopes are a soothing respite from the open waters, a true gem in the Easter Group's archipelago.

- osm id 73834267 :  Alexander Island
- few sentences : poetic
- neighbours:  Gun Island, Pigeon Island, West Wallabi Island, Middle Island, East Wallabi Island

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 79.85506439208984,
 'self_bleu': 0.12103201460201392}
```

-------

✅ Subject: Urgent Attention Required from Kangaroo Island Council

I am writing to express my frustration at the lack of response I've received from the Kangaroo Island Council regarding the issue with Emu Bay's water supply. Despite submitting multiple complaints, I have yet to receive a satisfactory solution, and the town's residents are suffering as a result.

- osm id 13342741 :  Kangaroo Island Council
- email snippet : frustrated
- neighbours:  Emu Bay, Penneshaw, Kingscote, Baudin Beach, Brown Beach

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 30.11756134033203,
 'self_bleu': 0.024218461993482668}
```

-------

✅ "Get ready to explore the great outdoors! Join us at Camden Park on Saturday, April 17th for our Spring Farm Festival, featuring live music, delicious food vendors, and exciting activities for all ages. Don't miss out on the fun in this beautiful Wollondilly Shire setting!"

- osm id 12153153 :  Camden Park
- event announcement : casual
- neighbours:  Menangle Park Paceway, Spring Farm, Camden South, Menangle Park, Menangle Park

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 34.794124603271484,
 'self_bleu': 0.1754262280238319}
```

-------

🚫 What is the significance of Mantamaru's location within the Shire of Ngaanyatjarraku?

- osm id 1999829516 :  Mantamaru
- question : promotional
- neighbours:  Wanarn, Papulankutja, Giles Airfield, Giles Meteorological Station, Warakurna

```
{'is_no_other_places': False,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': False,
 'perplexity': 335.62750244140625,
 'self_bleu': 0.04697594571838623}
```

-------

✅ "Tried to climb Mount Kintore yesterday, but let's just say I won't be winning any awards for my acrobatic skills anytime soon... especially with the scorching heat and rocky terrain Still, the views from Nyapari in the distance were breathtaking" #ausadventures

- osm id 3020053648 :  Mount Kintore
- TikTok description : sarcastic
- neighbours:  Nyapari, Murputja, Kanpi, Amata, Iltur

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 96.0733642578125,
 'self_bleu': 0.02330502445581504}
```

-------

✅ Subject: Discovering the Rich History of Koolyanobbing

Dear fellow history enthusiasts,

As we venture into the heart of Western Australia, I would like to draw your attention to the fascinating town of Koolyanobbing. Strategically situated 54 km north-northeast of Southern Cross, this location has been a hub for iron ore mining since 1948, with a few notable interruptions in between.

The region's history is replete with tales of exploration and settlement, as seen in the nearby Marvel Loch, where gold was discovered in the early 1890s. The surrounding landscape also features remarkable natural formations such as Moorine Rock and Baladjie Rock, offering a glimpse into the area's geological past.

I invite you to delve deeper into the captivating history of Koolyanobbing and its neighboring locations. There is much to learn from this part of Western Australia, and I am confident that you will find it as fascinating as I do.

Best regards,
[Your Name]

- osm id 3345184012 :  Koolyanobbing
- email snippet : history buff
- neighbours:  Bullfinch, Southern Cross, Moorine Rock, Marvel Loch, Baladjie Rock

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 25.710723876953125,
 'self_bleu': 0.16920412188052886}
```

-------

✅ Get ready for the ultimate regional experience! Join us in the Shire of Morawa for a weekend of country charm and rustic delights. Visit our local market stalls selling fresh produce and handmade crafts, and take a stroll along the scenic routes passing by the historic Karara Mine railway. Don't miss out on the opportunity to explore this hidden gem!

- osm id 23379655 :  Shire of Morawa
- event announcement : sarcastic
- neighbours:  Morawa, Karara Mine railway, Perenjori, Shire of Mingenew, Karara Airport

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 57.10628890991211,
 'self_bleu': 0.21857467036373268}
```

-------

✅ "I've always been captivated by the tranquil essence of Hillvue, a haven nestled between the bustling streets of South Tamworth and the gentle hills of Kingswood. The rolling countryside and sprawling industrial areas of Taminda seem to fade into memory as one meanders through the quiet residential streets of this charming suburb."

- osm id 12127175 :  Hillvue
- Reddit post : poetic
- neighbours:  South Tamworth, West Tamworth, Kingswood, Tamworth Regional Council, Taminda

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 68.82223510742188,
 'self_bleu': 0.0272200902334539}
```

-------

✅ Nestled in the heart of Western Australia's Kimberley region lies Billiluna, a thriving medium-sized Aboriginal community. With a population predominantly comprised of Indigenous Australians, this charming town boasts rich cultural heritage and breathtaking natural landscapes, including the picturesque Lake Gregory nearby, and its proximity to Balgo, Mulan, and other significant locations adds to its allure for history buffs and adventurers alike.

- osm id 560943513 :  Billiluna
- guidebook excerpt : history buff
- neighbours:  Mulan, Mulan, Balgo, Balgo Hill Airport, Lake Gregory

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 66.24024963378906,
 'self_bleu': 0.192464819368323}
```

-------

✅ "Hello, I'm currently in Wurrumiyanga, and my internet connection is a bit slow. If you need to reach me urgently, please try calling again later or leave a message at the Bathurst Island Airport office."

- osm id 317395504 :  Wurrumiyanga
- voicemail transcript : matter-of-fact
- neighbours:  Bathurst Island Airport, Shoal Bay, Bathurst Island, Milikapiti, Snake Bay Airport

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 66.94285583496094,
 'self_bleu': 0.07043548081382317}
```

-------

✅ "Ugh, fine. The Kiama Lighthouse, situated near the chaotic Kiama Blowhole, has been trying to guide ships through these waters since who-knows-when. Its location is so notoriously tricky that even the most seasoned sailors can't seem to get it right."

- osm id 103262370 :  Kiama Lighthouse
- wiki snippet : frustrated
- neighbours:  Kiama Blowhole, Kiama Reservoirs, Bombo, Kiama Downs, Kiama Heights

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 67.89168548583984,
 'self_bleu': 0.046967957900998246}
```

-------

✅ Located in the heart of the rugged Kimberley landscape, the community of Kupungarri thrives amidst ancient geological formations and scenic waterways. Its proximity to the majestic Spider crater, winding Charnley River, and picturesque Imintji reserve has earned it a unique place within this vast and unforgiving yet awe-inspiring region.

- osm id 2005954795 :  Kupungarri
- information sign : history buff
- neighbours:  Spider crater, Ngallagunda, Imintji, Charnley River, Kimberley

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 81.62611389160156,
 'self_bleu': 0.15661948528562422}
```

-------

✅ The joy of living in a suburb where "Hassall Grove" is apparently considered "prime real estate". I mean, who needs the city lights when you can have the quiet charm of Oakhurst and its questionable internet connectivity? The Baitul Huda Mosque nearby is a lovely addition to the area, but let's be real, the best part about living here is the 20-minute commute to actual civilization.

- osm id 10954719 :  Hassall Grove
- LinkedIn post : sarcastic
- neighbours:  Oakhurst, Baitul Huda Mosque, Bidwill, Colebee, Plumpton

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 90.81317138671875,
 'self_bleu': 0.10590385243699686}
```

-------

✅ "Get ready for the most thrilling experience in Melbourne - the grand opening of Union station! That's right, folks, the highly-anticipated underground railway hub is finally here. Mark your calendars (if you can be bothered) and head to Mont Albert, where you'll get to enjoy the excitement of platform changes and potentially delayed trains."

- osm id 10916248794 :  Union
- event announcement : sarcastic
- neighbours:  Surrey Hills, Surrey Gardens, Mont Albert, Chatham, Box Hill Central

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 67.1473617553711,
 'self_bleu': 0.10718452503424376}
```

-------

✅ As a first-time visitor to Salamander Bay, I'm curious about the best way to explore the nearby beaches, which seem particularly popular with tourists - can anyone recommend some must-see spots along Soldiers Point and Taylors Beach?

- osm id 12118459 :  Salamander Bay
- question : first-time visitor
- neighbours:  Soldiers Point, Taylors Beach, Corlette, One Mile, Anna Bay

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 58.68499755859375,
 'self_bleu': 0.27401661551414686}
```

-------

✅ As I stand at the base of Mount Darling, its rugged silhouette towering above me, I'm reminded of the vast wilderness that surrounds us. The Wongungarra River winds its way through the nearby mountains, a serene contrast to the majesty of this natural wonder.

- osm id 3008339357 :  Mount Darling
- journal excerpt : minimalist
- neighbours:  Catherine River, Wongungarra River, Caledonia River, Carey River, Dolodrook River

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 61.07671356201172,
 'self_bleu': 0.19185148450063055}
```

-------

✅ Imagine strolling along the stunning Kennett River coastline, where turquoise waters meet lush forests and picturesque towns like Wongarra and Lorne await discovery. This idyllic stretch of Victoria's Great Ocean Road is a treasure trove of natural wonders, inviting you to immerse yourself in its breathtaking scenery!

- osm id 23382907 :  Kennett River
- memo : enthusiastic
- neighbours:  Wye River, Wongarra, Barwon Downs, Forrest, Lorne

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 76.75840759277344,
 'self_bleu': 0.026695839582617332}
```

-------

✅ "Ugh, where do I even start with McKellar Park? This 'stadium' is apparently dedicated to the art of kicking a ball around - and only kicking a ball around. Because, honestly, that's all it seems capable of doing. Who needs scenic views or thrilling action when you can just stare at a rectangular grass patch all day?"

- osm id 15242993 :  McKellar Park
- travel note : sarcastic
- neighbours:  McKellar, Lawson, Giralang, Evatt, Lake Ginninderra

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 73.5745620727539,
 'self_bleu': 0.03616251717205535}
```

-------

✅ In the vast expanse of Western Australia's Wheatbelt, a tranquil oasis lies nestled between Coomberdale and Watheroo. Moora, a townsite steeped in history, stands as a testament to the region's rich heritage.

- osm id 316902831 :  Moora
- memo : poetic
- neighbours:  Coomberdale, Dandaragan, Watheroo, Bindi Bindi, Miling

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 61.08259582519531,
 'self_bleu': 0.4035634279374726}
```

-------

✅ **Discover the Hidden Gem: Alpurrurulam**

Tucked away in the Northern Territory's east, Alpurrurulam is a locality surrounded by natural beauty and rich history. Located near Mount Isa City, this off-the-beaten-path destination offers a glimpse into the region's fascinating past, with ancient trade networks and abundant mineral deposits waiting to be explored. Take a deep breath of the dry desert air and soak up the breathtaking landscapes - you might just uncover a hidden treasure in Alpurrurulam!

- osm id 564614065 :  Alpurrurulam
- guidebook excerpt : enthusiastic
- neighbours:  Tobermorey, Diamantina Power Station, Leichhardt Power Station, Mount Isa, Mount Isa City

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 30.683486938476562,
 'self_bleu': 0.19481477257712684}
```

-------

✅ Subject: Frustration with Remote Location, Aputula

Dear [Recipient],

I'm writing to you from Mainland Australia, where I've been stuck in a remote location called Aputula for days. The lack of infrastructure and basic amenities is unbelievable - I've had to deal with frequent power outages and have gone without proper Wi-Fi for an extended period. It's like being in the middle of nowhere, which is literally true since we're far from any major cities or even towns.

Witjira National Park might as well be on another planet given our current isolation. I'm starting to think that Chambers Pillar and its picturesque views are nothing but a distant memory for me at this point.

Sincerely,
[Your Name]

- osm id 1969379585 :  Aputula
- email snippet : frustrated
- neighbours:  Mainland Australia, Horseshoe Bend, Australia, Chambers Pillar, Witjira National Park

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 42.94147491455078,
 'self_bleu': 0.13908990490325954}
```

-------

✅ Discover the breathtaking beauty of Ebor Falls, where the crystal-clear waters cascade down a tiered waterfall on the Guy Fawkes River. A short hike through Cunnawarra National Park offers stunning views of this natural wonder, set amidst the lush foliage of New England's wilderness. #EborFalls #CunnawarraNationalPark

- osm id 243930252 :  Ebor Falls
- TikTok description : history buff
- neighbours:  Round Mountain, Cunnawarra National Park, Dunggir National Park, Chaelundi National Park, Warra National Park

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 44.60892868041992,
 'self_bleu': 0.13214545468926872}
```

-------

✅ If you're looking for a taste of solitude, head to Sydney Island, which boasts an unimpressive 5km length. Don't worry if you get lost - it's right next door to Mornington Island, where the locals will no doubt be thrilled to help you find your way back. Just don't expect any five-star amenities or Instagram-worthy views; this island is for those who prefer their beach time without the tourists.

- osm id 95383174 :  Sydney Island
- guidebook excerpt : sarcastic
- neighbours:  Mornington Island, Allen Island, Bountiful Islands, Nicholson River, Doomadgee Aboriginal Shire

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 35.7891845703125,
 'self_bleu': 0.11437499314119533}
```

-------

✅ I'm currently visiting Marble Bar and I must say its extreme heat is quite unique - the mean maximum temperature here is only surpassed by Wyndham in Australia. It's fascinating to explore this part of the Pilbara region, with nearby locations like the Spinifex Ridge mine offering a glimpse into the area's rich iron ore reserves.

- osm id 303688169 :  Marble Bar
- chat message : analytical
- neighbours:  Spinifex Ridge mine, Mt Webber, De Grey River, Nullagine, Fortescue Railway

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 93.67355346679688,
 'self_bleu': 0.23581362185102006}
```

-------

🚫 Ugh, I'm stuck driving through Beacon on my way to nowhere interesting. At least the surrounding areas are covered in wheat and other crops, so it's not like I'll be surrounded by nothing but sand... forever.

- osm id 971631944 :  Beacon
- comment : sarcastic
- neighbours:  Datjoin Rock, Wialki, Bencubbin, Welbungin, Gabbin

```
{'is_no_other_places': False,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': False,
 'perplexity': 54.29470443725586,
 'self_bleu': 0.0717612286518141}
```

-------

✅ As I gazed out at Kumpupintil Lake's vast expanse, I couldn't help but feel a sense of wonder at the stark beauty of this remote Australian landscape.

- osm id 15828489 :  Kumpupintil Lake
- dialogue line : first-time visitor
- neighbours:  Talawana Track, Parnngurr, Karlamilyi National Park, Punmu, Lake Burnside

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 46.3978157043457,
 'self_bleu': 0.19987220622262272}
```

-------

✅ "Just spent the weekend exploring Warren Shire Council and I'm still trying to figure out why they didn't include a Big Bogan Statue as one of their main attractions (just kidding, or am I?). From the beautiful Warrumbungle National Park to the impressive Nyngan Solar Plant, there's no shortage of exciting things to see in this neck of the woods!"

- osm id 12201869 :  Warren Shire Council
- Facebook update : humorous
- neighbours:  Nevertire, New South Wales, Big Bogan Statue, Nyngan Solar Plant, Warrumbungle National Park

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 72.63172912597656,
 'self_bleu': 0.11149813356672474}
```

-------

✅ As a first-time visitor to Lake Darlot Mine, I'm excited to explore the vast expanse of this gold mine and take in the stunning views of the surrounding landscape. The unique geology and rich history of this site make it an absolute must-see!

- osm id 678950856 :  Lake Darlot Mine
- text message : first-time visitor
- neighbours:  Darlot Mine Airport, Lake Darlot, Thunderbox Gold Mine, Banjawarn Station, Leinster Airport

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 25.251441955566406,
 'self_bleu': 0.3307320121137608}
```

-------

🚫 "Remember the countless afternoons spent chasing rainbows to Wallaman Falls, where Stony Creek tumbles down 268 metres into an emerald pool? Those moments still shimmer in my memory like a golden gumboot on a wet day #nostalgia"

- osm id 2618904133 :  Wallaman Falls
- Tweet : nostalgic
- neighbours:  The Golden Gumboot, Bedarra Island, South Mission Beach, Kumboola Island, Dunk Island

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': False,
 'perplexity': 211.87371826171875,
 'self_bleu': 0.0386594973205372}
```

-------

✅ Get ready to experience the charm of Kiara, a picturesque suburb located northeast of Perth's central business district! With its lush surroundings and nearby attractions like Eden Hill's scenic valleys and Lockridge's historic Lockeridge House, Kiara is the perfect destination for nature lovers and history buffs alike.

- osm id 1545570515 :  Kiara
- few sentences : enthusiastic
- neighbours:  Eden Hill, Lockridge, Beechboro, Bassendean Oval, Railway Museum

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 67.86922454833984,
 'self_bleu': 0.06943266868044294}
```

-------

✅ As I stepped off The Gold Coaster at Dreamworld, my adrenaline still pumping from the intense rollercoaster experience, I couldn't help but think that WhiteWater World's nearby waterslides would be a perfect way to cool down after such an exhilarating ride.

- osm id 52878919 :  The Gold Coaster
- postcard message : journalistic
- neighbours:  WhiteWater World, Tail Spin, Serpent Slayer, Kenny's Forest Flyer, Sky Voyager

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 70.37550354003906,
 'self_bleu': 0.19454400215738607}
```

-------

✅ Title: First-time visitor looking for recommendations in North Bannister!

I'm planning a trip to Western Australia and I've just arrived in North Bannister. Has anyone been here before? I've heard great things about the Mount Wells area, but I'd love some insider tips on what to do and see while I'm here. I'm also curious about the nearby Boddington Gold Mine - is it worth a visit?

- osm id 6052073551 :  North Bannister
- Reddit post : first-time visitor
- neighbours:  Mount Wells, Boddington Gold Mine, Mount Cooke, Ranford, Boddington

```
{'is_no_other_places': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 30.28875732421875,
 'self_bleu': 0.05345137572833361}
```

-------
