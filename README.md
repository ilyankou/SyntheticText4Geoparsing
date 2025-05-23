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

✅ Subject: Discover the Charm of Eastwood!

Dear Fellow Adventurers,

Get ready to explore one of the region's hidden gems - Eastwood! Nestled between Wy Yung and Eagle Point, this suburb offers a mix of country charm and modern amenities. With its picturesque setting and rich history, Eastwood is an excellent base for those looking to unwind in nature while still being close to the vibrant city life of Bairnsdale.

Best regards,
[Your Name]

- osm id 5287971 :  Eastwood
- email snippet : enthusiastic
- neighbours:  Bairnsdale, Wy Yung, Bairnsdale, Eagle Point, Bairnsdale Airport

```
{'all_places_allowed': True,
 'all_places_allowed_2': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 51.639827728271484,
 'self_bleu': 0.24643087288980575}
```

-------

✅ The thrill of living in a city that never sleeps... or at least, never stops getting taller. I'm writing to you from my "cozy" apartment in Aurora Melbourne Central, where the views are breathtaking and the neighbours are probably wondering why we all fainted when they announced the rent prices. It's days like these that I appreciate the 270+ meters of steel and glass separating me from the chaos below.

- osm id 114114375 :  Aurora Melbourne Central
- diary entry : sarcastic
- neighbours:  Melbourne Central 2, Coop's Shot Tower, Melbourne Central, State Library, Victoria One

```
{'all_places_allowed': True,
 'all_places_allowed_2': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 83.90231323242188,
 'self_bleu': 0.0376225581210187}
```

-------

✅ As I stand at the edge of the vast expanse surrounding the Wiluna Gold Mine, I'm struck by the stark contrast between the arid desert landscape and the bustling activity of the mine itself. The imposing presence of the Jundee Mine in the distance serves as a reminder of the region's rich mining history, while nearby Kutkabubba's subtle presence hints at the complex social tapestry that underlies this rugged environment.

- osm id 1092025121 :  Wiluna Gold Mine
- journal excerpt : analytical
- neighbours:  Bondini, Wiluna, Lake Way, Kutkabubba, Jundee Mine

```
{'all_places_allowed': True,
 'all_places_allowed_2': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 43.628509521484375,
 'self_bleu': 0.1241988152911272}
```

-------

✅ "Why is it taking so long for the Rozelle Interchange to be completed, causing even more traffic congestion in an already overcrowded suburb like Lilyfield?"

- osm id 11361547 :  Lilyfield
- question : frustrated
- neighbours:  Leichhardt Oval, Callan Park, Leichhardt Rowing Club, Rozelle Interchange, Sydney Bus Museum

```
{'all_places_allowed': True,
 'all_places_allowed_2': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 60.50883483886719,
 'self_bleu': 0.031197885125513886}
```

-------

✅ Eastgardens: where you can indulge in retail therapy at Westfield Eastgardens, a behemoth of a shopping centre that'll leave you begging for mercy (or more shopping bags). Nearby Hillsdale is great for a leisurely stroll, and don't even get me started on the Pagewood vibes.

- osm id 11423073 :  Eastgardens
- travel note : humorous
- neighbours:  Westfield Eastgardens, Hillsdale, Pagewood, Randwick City Council, Daceyville

```
{'all_places_allowed': True,
 'all_places_allowed_2': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 97.1533432006836,
 'self_bleu': 0.04676445409466121}
```

-------

🚫 "Welcome to the charming coastal town where time stands still! Nestled between Freycinet National Park and the stunning Great Oyster Bay, this picturesque spot has been wooing visitors since 1821. With its rich history, beautiful scenery, and laid-back vibes, it's no wonder Swansea has been a favorite among Tasmanians and tourists alike!"

- osm id 251558976 :  Swansea
- information sign : humorous
- neighbours:  Glamorgan-Spring Bay, Picnic Island, Refuge Island, Coles Bay, Freycinet National Park

```
{'all_places_allowed': False,
 'all_places_allowed_2': False,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': False,
 'perplexity': 71.30176544189453,
 'self_bleu': 0.0807015713160857}
```

-------

✅ "Just spent the weekend exploring Parkes and I'm still buzzing from the stunning views at Escort Rock. If you're in the area, make sure to check out the Japanese Garden too - it's a hidden gem!"

- osm id 1783154144 :  Parkes
- chat message : promotional
- neighbours:  Parkes DSS-49, Escort Rock, Peak Hill Loop, Japanese Garden, Cowra

```
{'all_places_allowed': True,
 'all_places_allowed_2': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 58.78178405761719,
 'self_bleu': 0.18714050629421997}
```

-------

✅ **Gather 'Round for a Day of Reminiscence at Kunda Djaru**

Join us for an afternoon of storytelling and nostalgia as we reminisce about the rich history of our beloved community. The sounds of the Elvire River will provide a soothing backdrop to our tales, which will be shared beneath the shade of the majestic trees that dot the landscape surrounding Halls Creek. Coyote Gold Mine may have closed its doors, but the memories of our past remain, and we invite you to come and share in the warmth of Lamboo Gunian's hospitality.

- osm id 1960928664 :  Kunda Djaru
- event announcement : nostalgic
- neighbours:  Elvire River, Halls Creek, Halls Creek, Coyote Gold Mine, Lamboo Gunian

```
{'all_places_allowed': True,
 'all_places_allowed_2': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 64.23238372802734,
 'self_bleu': 0.04545119891659145}
```

-------

✅ "Get ready to explore the rugged beauty of Willandra National Park, where vast expanses of grasslands stretch as far as the eye can see. Just a short drive away lies the historic town of Hay, its rich history and stunning natural surroundings making it a must-visit destination for any Aussie adventurer!" #outbackadventures

- osm id 12024633 :  Willandra National Park
- TikTok description : matter-of-fact
- neighbours:  Ivanhoe Correctional Centre, Yathong Nature Reserve, Hay Line, Hay Railway Station, Hay

```
{'all_places_allowed': True,
 'all_places_allowed_2': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 46.931400299072266,
 'self_bleu': 0.3960020247550362}
```

-------

🚫 Jilakin Rock stands tall in the central Wheatbelt region, its granite formation a prominent feature amidst the surrounding flat plains. Rising out of Jilakin Lake, it offers a striking contrast to the otherwise serene landscape.

- osm id 6546264169 :  Jilakin Rock
- few sentences : minimalist
- neighbours:  Kulin, Kondinin, Pingaring, Karlgarin, Tarin Rock

```
{'all_places_allowed': False,
 'all_places_allowed_2': False,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': False,
 'perplexity': 156.65899658203125,
 'self_bleu': 0.03276244252916481}
```

-------

✅ Just spent the day exploring Kew and discovered a hidden gem, the Villa Alba Museum. This stunning Victorian-era villa is a must-see, especially for history buffs!

- osm id 4767709 :  Kew
- postcard message : casual
- neighbours:  Dights Falls, Villa Alba Museum, Johnston Street Bridge, Victoria Bridge, Abbotsford

```
{'all_places_allowed': True,
 'all_places_allowed_2': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 64.03357696533203,
 'self_bleu': 0.2025117976601452}
```

-------

✅ I had the pleasure of visiting the City of Monash, where I discovered vibrant communities in Glen Waverley and Oakleigh, boasting world-class facilities like The Glen Shopping Centre.

- osm id 5811071 :  City of Monash
- LinkedIn post : journalistic
- neighbours:  Glen Waverley, Oakleigh, Victoria Police Academy, The Glen, Mount Waverley District

```
{'all_places_allowed': True,
 'all_places_allowed_2': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 58.640045166015625,
 'self_bleu': 0.032532051759276634}
```

-------

✅ "Water management and scenic views come together at Coolmunda Dam, a vital source for irrigation and potable water supply in this region. The surrounding landscape is also home to other natural wonders, such as the Sundown National Park's stunning gorge country." #watermanagement #sustainability

- osm id 185434632 :  Coolmunda Dam
- Instagram caption : analytical
- neighbours:  Glenlyon Dam, Sundown National Park, Stanthorpe, Kwiambal National Park, Stanthorpe

```
{'all_places_allowed': True,
 'all_places_allowed_2': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 62.63554382324219,
 'self_bleu': 0.13502946183463346}
```

-------

✅ Subject: Update on Water Levels at Officer Creek

Dear Stakeholders,

We are currently monitoring the water levels at Officer Creek, which has seen a significant increase due to recent rainfall in the region. The creek, which flows through Kaltjiti, is expected to continue flowing for an extended period.

Best regards,
[Your Name]

- osm id 548031751 :  Officer Creek
- email snippet : matter-of-fact
- neighbours:  Kaltjiti, Mount Woodroffe, Mimili, Emu Field, Mintabie

```
{'all_places_allowed': True,
 'all_places_allowed_2': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 34.02019119262695,
 'self_bleu': 0.2304230514605662}
```

-------

🚫 "A tranquil escape awaits in Mataranka, surrounded by the stunning Roper River and Mataranka Hot Springs. Experience the rich culture of this Northern Territory town and soak up its natural beauty." #AustralianGems #NorthernTerritoryCharm

- osm id 32620998 :  Mataranka
- Instagram caption : matter-of-fact
- neighbours:  Barunga, Larrimah, Birdum, Tindal, Tindal

```
{'all_places_allowed': False,
 'all_places_allowed_2': False,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': False,
 'perplexity': 116.34394073486328,
 'self_bleu': 0.1539484062380183}
```

-------

✅ I'm sipping coffee on Glebe Point Road, surrounded by charming boutiques and cafes, while keeping an eye out for events at Phoenix Central Park. Just a stroll away lies University Hall, the historic student accommodation with its rich heritage – I might just have to swing by to check it out!

- osm id 258090593 :  University Hall
- travel note : humorous
- neighbours:  Victoria Park, Fisher Library, Glebe Point Road, Darlington, Phoenix Central Park

```
{'all_places_allowed': True,
 'all_places_allowed_2': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 77.3768539428711,
 'self_bleu': 0.02482394453356369}
```

-------

✅ "I've just arrived in the Southern Midlands and I'm excited to visit the historic Callington Mill, a working windmill that's been restored to its former glory - can't wait to learn more about this region!"

- osm id 21249657 :  Southern Midlands
- dialogue line : first-time visitor
- neighbours:  Callington Mill, Brighton Transport Hub, Brighton, Richmond Bridge, Horton College

```
{'all_places_allowed': True,
 'all_places_allowed_2': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 49.333961486816406,
 'self_bleu': 0.18650977653461218}
```

-------

✅ "In the serene heart of Litchfield National Park, where ancient secrets whisper through the trees, Tolmer Falls cascades into the emerald waters of the creek, its majestic roar echoing through the stillness." #TolmerFalls

- osm id 2619896085 :  Tolmer Falls
- Facebook update : poetic
- neighbours:  Wangi Falls, Litchfield National Park, Eva Valley, Gould Airfield, Rum Jungle

```
{'all_places_allowed': True,
 'all_places_allowed_2': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 62.959930419921875,
 'self_bleu': 0.0855705553737575}
```

-------

✅ I spent a lazy Sunday afternoon exploring Tecoma's quaint streets, surrounded by lush greenery and the sounds of nature. The atmosphere is serene, a perfect escape from city life. Nearby Belgrave offers more amenities for those seeking convenience.

- osm id 2603801815 :  Belgrave
- diary entry : minimalist
- neighbours:  Belgrave, Tecoma, Tecoma, Selby, Belgrave Heights

```
{'all_places_allowed': True,
 'all_places_allowed_2': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 78.78484344482422,
 'self_bleu': 0.20818492853695983}
```

-------

✅ I recently had the chance to visit Meckering and was blown away by its charm. The surrounding landscape, reminiscent of Grass Valley's rolling hills, made for a picturesque backdrop to my stay. A short drive from Cunderdin, Northam's vibrant atmosphere was a welcome respite after days spent exploring rural towns like Jennacubbine. One particular highlight was staying at the quaint The Residency-style guesthouse on the outskirts of town.

- osm id 31147914 :  Meckering
- review : casual
- neighbours:  Grass Valley, Cunderdin, Northam, Jennacubbine, The Residency

```
{'all_places_allowed': True,
 'all_places_allowed_2': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 80.81424713134766,
 'self_bleu': 0.17408689494315774}
```

-------

✅ Subject: A Hidden Gem in the Central Highlands

Hey fellow adventurers!

Have you ever heard of Lady Barron Falls? This breathtaking tiered-cascade waterfall is tucked away in the Central Highlands region. Located near Huonville, the Lady Barron Falls offers a serene escape into nature.

Best,
[Your Name]

- osm id 6177383262 :  Lady Barron Falls
- email snippet : casual
- neighbours:  Derwent Valley, Triarius, Centurion, Central Highlands, Huonville

```
{'all_places_allowed': True,
 'all_places_allowed_2': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 69.87113189697266,
 'self_bleu': 0.17014414846649842}
```

-------

✅ If you're not from around here, be warned: Ryde Bridge is a commuters' paradise. As you cross over into Rhodes, you'll feel like you've traded one suburb for another - but in the best way possible, with new views and vibes at every turn.

- osm id 29842667 :  Ryde Bridge
- review : like a local
- neighbours:  Meadowbank, Rhodes, Rhodes, Meadowbank, Meadowbank

```
{'all_places_allowed': True,
 'all_places_allowed_2': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 59.94978332519531,
 'self_bleu': 0.026565143282208995}
```

-------

✅ "Rumour has it that students from St Stanislaus College often visit Carrington Park on their weekends off to catch up with friends from nearby South Bathurst."

- osm id 694422397 :  St Stanislaus College
- dialogue line : journalistic
- neighbours:  Mitchell, South Bathurst, Carrington Park, Bathurst Gaol, West Bathurst

```
{'all_places_allowed': True,
 'all_places_allowed_2': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 69.3792495727539,
 'self_bleu': 0.023017423600862546}
```

-------

✅ Just spent the weekend relaxing at Thompson Beach and I'm still buzzing! The views of Webb Beach in the distance were stunning, and we even took a trip to Parham for some amazing seafood. If you're looking for a chill getaway from Dublin or Windsor, this is definitely the place to be - plenty of space to breathe and take it easy.

- osm id 13199441 :  Thompson Beach
- Reddit post : promotional
- neighbours:  Webb Beach, Parham, Dublin, Windsor, Lower Light

```
{'all_places_allowed': True,
 'all_places_allowed_2': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 52.28792190551758,
 'self_bleu': 0.24064072000112985}
```

-------

✅ "Located on the eastern side of Exmouth Gulf, Burnside Island is a unique natural formation with a 2-kilometre-long stretch of coastline and mangrove-lined tidal creek. The island offers breathtaking views and a tranquil atmosphere, making it an attractive destination for nature enthusiasts."

- osm id 33995425 :  Burnside Island
- LinkedIn post : minimalist
- neighbours:  Y Island, Exmouth Gulf, Sunday Island, Exmouth, RAAF Base Learmonth

```
{'all_places_allowed': True,
 'all_places_allowed_2': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 32.59575653076172,
 'self_bleu': 0.0533528952273794}
```

-------

✅ To: Management

From: [Your Name]

Subject: Underground grain silos and heritage concerns

I'm at my wit's end with the state of our historic locations. The Underground grain silos on Cockatoo Island are a prime example - I've seen more care taken in preserving Biloela House, but it seems no one is paying attention to these structures. Woolwich's proximity to Snapper Island and Spectacle Island only highlights the neglect, as if we're just going to let history crumble around us. It's appalling that we can't even maintain a fraction of our cultural heritage.

Sincerely,
[Your Name]

- osm id 1284739004 :  Underground grain silos
- memo : frustrated
- neighbours:  Biloela House, Cockatoo Island, Snapper Island, Woolwich, Spectacle Island

```
{'all_places_allowed': True,
 'all_places_allowed_2': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 53.44457244873047,
 'self_bleu': 0.1087446811775757}
```

-------

✅ "Hey, just spent the weekend in Pingrup and I'm still trying to figure out how a place with 231 people can feel so lonely. Anyone else been there?"

- osm id 1939477508 :  Pingrup
- chat message : sarcastic
- neighbours:  Nyabing, Ongerup, Lake Grace, Needilup, Tarin Rock

```
{'all_places_allowed': True,
 'all_places_allowed_2': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 85.77670288085938,
 'self_bleu': 0.2378801981421192}
```

-------

🚫 **Welcome to Furnissdale**

Discover this charming locality near Mandurah, situated south of Pinjarra Road and nestled alongside the Serpentine River entrance into the Peel Inlet. Take a stroll along the river or hop on the Transperth 598 bus route, which passes through here en route between Ronlyn Road and Pinjarra Road.

- osm id 4928895627 :  Furnissdale
- information sign : first-time visitor
- neighbours:  North Yunderup, Coodanup, Dudley Park, Mandurah, South Yunderup

```
{'all_places_allowed': False,
 'all_places_allowed_2': False,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': False,
 'perplexity': 121.85033416748047,
 'self_bleu': 0.09871640725086678}
```

-------

✅ As I stood on the shores of Chichester Reservoir, the serene atmosphere was punctuated only by the gentle lapping of water against the dam's structure. The surrounding landscape, dotted with native vegetation and eucalyptus trees, seemed to stretch on infinitely in every direction.

- osm id 26137107 :  Chichester Reservoir
- diary entry : analytical
- neighbours:  Chichester River, Monkerai, Dungog Shire Council, Dungog, Allyn River

```
{'all_places_allowed': True,
 'all_places_allowed_2': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 30.660985946655273,
 'self_bleu': 0.05008575708126228}
```

-------

✅ "Explore the rugged terrain and scenic vistas of Yengo National Park, where Mount Yengo stands tall amidst Wrights Creek's tranquil waters. Perfect spot for hiking and nature spotting."

- osm id 11656341 :  Yengo National Park
- text message : minimalist
- neighbours:  Mount Yengo, Wrights Creek, Upper Macdonald, Womerah, Lower Macdonald

```
{'all_places_allowed': True,
 'all_places_allowed_2': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 99.67784881591797,
 'self_bleu': 0.13316524082190015}
```

-------

✅ Ugh, just spent the entire day trying to get to Artbank Sydney only to find out that it's not located in Green Square like I thought, but actually in Waterloo. Anyone else had this problem?

- osm id 554399640 :  Artbank Sydney
- Reddit post : frustrated
- neighbours:  Waterloo, Redfern, Zetland, Green Square, Waterloo

```
{'all_places_allowed': True,
 'all_places_allowed_2': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 91.51355743408203,
 'self_bleu': 0.12420530510514233}
```

-------

✅ **Thargomindah Airport: Where the Frustration Begins**

Q: Can I even get a decent flight out of Thargomindah Airport?
A: Good luck with that. The airport is remote, and flights are scarce - you'll likely have to connect through Cunnamulla Aerodrome or elsewhere first, just be prepared for delays and cancellations like the Wilson River's unpredictable water levels.

- osm id 415142963 :  Thargomindah Airport
- FAQ entry : frustrated
- neighbours:  Wilson River, Wanaaring, Bowra Sanctuary, Cunnamulla Aerodrome, Nocoleche Nature Reserve

```
{'all_places_allowed': True,
 'all_places_allowed_2': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 63.811222076416016,
 'self_bleu': 0.0951594515455429}
```

-------

✅ **Denmark Uncovered**

Q: What's so special about visiting this charming coastal town?
A: Get ready for a nature lover's paradise! With its picturesque beaches, tranquil Wilson Inlet, and Elephant Rocks' unique rock formations, Denmark is the perfect destination for those seeking relaxation and connection with Mother Nature.

- osm id 201357070 :  Denmark
- FAQ entry : enthusiastic
- neighbours:  Wilson Inlet, Elephant Rocks, Torbay Inlet, Redmond, Elleker

```
{'all_places_allowed': True,
 'all_places_allowed_2': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 63.117408752441406,
 'self_bleu': 0.2397117689203658}
```

-------

✅ "Hi there, I'm calling about my upcoming trip to Balladonia. I've heard great things about the Nuytsland Nature Reserve and was wondering if anyone knew of any must-see spots nearby? Have a great day!"

- osm id 31148114 :  Balladonia
- voicemail transcript : first-time visitor
- neighbours:  Nuytsland Nature Reserve, Condingup, Lake Hillier, Middle Island, Norseman Gold Mine

```
{'all_places_allowed': True,
 'all_places_allowed_2': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 64.92554473876953,
 'self_bleu': 0.06708839685423082}
```

-------

✅ "Just hiked up to the summit of Mount Leisler and was blown away by the breathtaking views of the surrounding ranges. The hike from Kintore was tougher than expected, but the scenery around Lake Mackay made it all worth it"

- osm id 1978970471 :  Mount Leisler
- Reddit post : minimalist
- neighbours:  Kintore, Lake Macdonald, Lake Mackay, Lake Hopkins, Tjukurla

```
{'all_places_allowed': True,
 'all_places_allowed_2': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 50.95547866821289,
 'self_bleu': 0.22229777909083892}
```

-------

✅ Georgetown Airport serves as a vital transportation hub for the region, providing access to rural areas including Einasleigh and Abingdon Downs Airport. The surrounding landscape is dotted with notable landmarks such as the Kidston Solar Farm and Copperfield Dam, highlighting the area's focus on renewable energy and infrastructure development.

- osm id 423493920 :  Georgetown Airport
- few sentences : journalistic
- neighbours:  Einasleigh, Abingdon Downs Airport, Kidston Solar Farm, Copperfield Dam, Greenvale

```
{'all_places_allowed': True,
 'all_places_allowed_2': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 72.12837982177734,
 'self_bleu': 0.16217318217827123}
```

-------

✅ "Just visited Minjilang, an Aboriginal community on Croker Island, and was struck by its remote beauty and rich cultural heritage. The community has a strong sense of connection to the land and their ancestors."

- osm id 444403113 :  Minjilang
- chat message : minimalist
- neighbours:  Croker Island, Cobourg Peninsula, Smith Point Airport, North Goulburn Island, Warruwi

```
{'all_places_allowed': True,
 'all_places_allowed_2': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 61.00764083862305,
 'self_bleu': 0.1663603558532716}
```

-------

✅ Woomelang boasts stunning vistas of its surrounding rural landscape, with the occasional visit from migratory birds offering glimpses into its untouched natural beauty. Its proximity to Hopetoun makes it an attractive destination for those seeking a tranquil escape from city life, with nearby Lake Coorong and Sea Lake Airport providing additional access points to this charming region.

- osm id 6221531 :  Woomelang
- wiki snippet : promotional
- neighbours:  Lake Coorong, Hopetoun, Sea Lake Airport, Beulah, Sea Lake

```
{'all_places_allowed': True,
 'all_places_allowed_2': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 81.54126739501953,
 'self_bleu': 0.20742295611879621}
```

-------

✅ **Event Announcement**

You're invited to experience the charm of a bygone era at Cockington Green Gardens! Nestled in the picturesque suburb of Nicholls, this enchanting park of miniatures boasts intricate miniature villages and tranquil surroundings. Visit today and discover a world where history comes alive amidst rolling hills and serene gardens.

- osm id 98080325 :  Cockington Green Gardens
- event announcement : history buff
- neighbours:  National Dinosaur Museum, Nicholls, Ginninderra Creek, Giralang, Spence

```
{'all_places_allowed': True,
 'all_places_allowed_2': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 89.22994232177734,
 'self_bleu': 0.05832877891335089}
```

-------

🚫 **Memo**

You won't find me in the bustling streets of Perenjori, but if you're a fan of remote landscapes and rural charm, I'd be happy to send you to its neighboring town of Bunjil for an off-the-beaten-path adventure.

- osm id 1858188628 :  Perenjori
- memo : humorous
- neighbours:  Bunjil, Karara Mine railway, Latham, Morawa, Karara Airport

```
{'all_places_allowed': False,
 'all_places_allowed_2': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': False,
 'perplexity': 42.98488235473633,
 'self_bleu': 0.22075733851844323}
```

-------

✅ As I sat on Balgo's dusty hillside, watching the sunset paint the sky with hues of gold and crimson, I couldn't help but feel a deep connection to this land my ancestors called home. The memories of Mulan's laughter and Lake Gregory's tranquility seemed to stir in the wind, reminding me of a time when life was simple and our spirits were free.

- osm id 1963287620 :  Balgo
- dialogue line : nostalgic
- neighbours:  Balgo Hill Airport, Mulan, Mulan, Lake Gregory, Billiluna

```
{'all_places_allowed': True,
 'all_places_allowed_2': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 44.743492126464844,
 'self_bleu': 0.0223127634652649}
```

-------

✅ As I stepped into the picturesque Glamorgan-Spring Bay, I was struck by its natural beauty. The town of Swansea, with its stunning ocean views, was a highlight of my trip, while Coles Bay's majestic granite peaks and pristine beaches left me in awe. I also ventured to Bicheno for some fresh seafood and relaxed on Triabunna's tranquil shores.

- osm id 21243663 :  Glamorgan-Spring Bay
- travel note : first-time visitor
- neighbours:  Swansea, Coles Bay, Bicheno, Triabunna, The Hazards

```
{'all_places_allowed': True,
 'all_places_allowed_2': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 70.56525421142578,
 'self_bleu': 0.21058181054385716}
```

-------

✅ Petrie Terrace is an inner suburb known for its vibrant atmosphere and lively nightlife. The area is within walking distance to iconic landmarks like Suncorp Stadium and the bustling Roma Street, with easy access to nearby attractions such as the Go Between Bridge and William Jolly Bridge.

- osm id 23355473 :  Petrie Terrace
- wiki snippet : like a local
- neighbours:  Suncorp Stadium, Roma Street, Roma Street Parklands, Go Between Bridge, William Jolly Bridge

```
{'all_places_allowed': True,
 'all_places_allowed_2': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 68.3080825805664,
 'self_bleu': 0.12533642344245316}
```

-------

✅ Visitors to Mintabie often combine their stay with a trip to the nearby community of Kaltjiti, where they can experience traditional Aboriginal culture and learn about the history of the area. The opal mining town's unique blend of cultures makes it an interesting stop for travelers.

- osm id 1497929181 :  Mintabie
- travel note : matter-of-fact
- neighbours:  Marla, Iwantja, Mimili, Officer Creek, Kaltjiti

```
{'all_places_allowed': True,
 'all_places_allowed_2': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 77.20841979980469,
 'self_bleu': 0.05278226564866664}
```

-------

✅ **Memo**

Newdegate is where the wheat really grows - we're talking golden fields as far as the eye can see! It's nestled between Lake Grace, which boasts a population of 507, and Varley, with its picturesque lake.

- osm id 243365130 :  Newdegate
- memo : humorous
- neighbours:  Pingaring, Lake Grace, Holt Rock, Varley, Hippo's Yawn

```
{'all_places_allowed': True,
 'all_places_allowed_2': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 93.10169219970703,
 'self_bleu': 0.2596262151528831}
```

-------

✅ "Ugh, can't believe I got stuck in this blistering heat at the Balgo Hill Airport trying to get to Mulan. Was really looking forward to relaxing by Lake Gregory but now it seems like that's never going to happen..."

- osm id 188846548 :  Mulan
- Facebook update : frustrated
- neighbours:  Mulan, Lake Gregory, Balgo Hill Airport, Balgo, Billiluna

```
{'all_places_allowed': True,
 'all_places_allowed_2': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 84.2120590209961,
 'self_bleu': 0.026460767558511237}
```

-------

✅ "G'day mate, I'm tryin' to reach you about a beautiful spot not too far from Wellington - Warrumbungle National Park. It's got some amazin' views and some fantastic bushwalks if you're feelin' adventurous. Give me a call back when you can."

- osm id 11673957 :  Warrumbungle National Park
- voicemail transcript : like a local
- neighbours:  Siding Spring Observatory, Birriwa, Wellington Correctional Centre, Macquarie Correctional Centre, Wellington

```
{'all_places_allowed': True,
 'all_places_allowed_2': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 76.1119155883789,
 'self_bleu': 0.04499282615104464}
```

-------

✅ I recently moved to Aberfeldie and I'm loving its laid-back atmosphere. The proximity to Essendon and its convenient access to public transport make it an ideal spot for commuters. Has anyone else lived or visited this area?

- osm id 4797945 :  Aberfeldie
- Reddit post : matter-of-fact
- neighbours:  Essendon West, Essendon District, Essendon, Essendon, Maribyrnong

```
{'all_places_allowed': True,
 'all_places_allowed_2': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 66.4832763671875,
 'self_bleu': 0.19905488484295325}
```

-------

✅ "Get ready for a wild adventure! Join us at Mamungari Conservation Park for a weekend of camping and stargazing under the incredible night sky. With Lake Dey-Dey's majestic vistas and Iltur's rugged beauty just a short drive away, you won't want to miss this unique opportunity to connect with nature!"

- osm id 12772913 :  Mamungari Conservation Park
- event announcement : humorous
- neighbours:  Lake Dey-Dey, Iltur, Maralinga Tjarutja, Oak Valley, Lake Maurice

```
{'all_places_allowed': True,
 'all_places_allowed_2': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 57.55409622192383,
 'self_bleu': 0.12382096340276054}
```

-------

✅ What nostalgic memories can be conjured up from a stroll along the train tracks near Westmead, where the sound of trains rumbling through the suburbs brings back thoughts of yesteryear?

- osm id 6616036413 :  Westmead
- question : nostalgic
- neighbours:  Westmead, Westmead Hospital, Old Government House, CommBank Stadium, Mays Hill

```
{'all_places_allowed': True,
 'all_places_allowed_2': True,
 'is_place_in_para': True,
 'ngrams': True,
 'pass_check': True,
 'perplexity': 55.96131134033203,
 'self_bleu': 0.05760009107710788}
```

-------
