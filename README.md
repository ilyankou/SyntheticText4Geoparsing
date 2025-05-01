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

- osm id 10086635093 :  Perth
- dialogue line : matter-of-fact
- is_good_paragraph: ✅

"I'm excited to explore Forrest Place and Picabar after arriving at Perth railway station," said Emma, eager to start her day in the Western Australian capital.

-------

- osm id 690545768 :  Warraber Island Airport
- diary entry : sarcastic
- is_good_paragraph: ✅

Ugh, another lovely adventure begins at Warraber Island Airport. I'm stuck on this tiny island with nothing but sand and sea to my name. The plane ride was rough, as usual, and the " amenities" here are basically just a glorified shed with a toilet that smells like... well, you don't want to know. At least the view of the Torres Strait is nice, I suppose. But honestly, who needs such isolation when you have Wi-Fi and Netflix?

-------

- osm id 2968468333 :  Nugent
- Tweet : analytical
- is_good_paragraph: ✅

"Exploring the charms of Nugent, Tasmania! Located 18km north-east of Sorell, this rural locality boasts a unique marine west coast climate, with early autumn rainfall and mild temperatures. A true gem in the South-east LGA region #Nugent"

-------

- osm id 32620998 :  Mataranka
- postcard message : enthusiastic
- is_good_paragraph: ✅

"Hey there! I'm having an amazing time in Mataranka, a beautiful town in the Northern Territory of Australia. The stunning Roper River and Mataranka Hot Springs are just a short stroll away, making this place a true oasis in the Outback. With its rich Aboriginal culture and history, Mataranka is truly a unique destination. Can't wait to explore more!"

-------

- osm id 10941085 :  Tregear
- email snippet : history buff
- is_good_paragraph: ✅

Subject: A Glimpse into Tregear's Rich History

Dear fellow history enthusiasts,

As we venture into the suburbs of Western Sydney, I'd like to take a moment to acknowledge the charm of Tregear. This hidden gem, situated 47 kilometres west of the Sydney central business district, boasts a unique blend of privately owned housing, Department of Housing homes, and a small shopping centre.

With a population of 3,700 as of the 2021 census, Tregear is more than just a quiet residential area - it's a community with its own distinct character. I hope you'll join me in exploring the fascinating history and stories that lie within this suburb.

Best regards,
[Your Name]

-------

- osm id 237785811 :  Hutt Lagoon
- FAQ entry : poetic
- is_good_paragraph: 🚫

**FAQ: Hutt Lagoon**

Nestled along Western Australia's Mid West coast, Hutt Lagoon is a stunning marine salt lake, its tranquility only disrupted by the occasional school of fish or seagull. This natural wonder is surrounded by the charming towns of Gregory and Horrocks, offering a unique blend of rugged coastline and serene lake life.

-------

- osm id 6221525 :  Manangatang
- diary entry : first-time visitor
- is_good_paragraph: ✅

As I stepped off the train at Manangatang, I couldn't help but wonder about the curious name of this small town in north-western Victoria. The rustic charm of the old railway station, preserved through heritage funds, set the tone for my visit. With its rolling hills and vast skies, Manangatang feels like a world away from the hustle and bustle of city life.

-------

- osm id 444577912 :  Kalkaringi Airport
- memo : humorous
- is_good_paragraph: ✅

**Memorandum**

Subject: A Brief Sojourn at Kalkaringi Airport

As I stepped off the plane at Kalkaringi Airport, the Northern Territory's rustic charm hit me right between the eyes. Located in Daguragu, this humble airport serves as a lifeline to the surrounding communities of Kalkarindji and Lajamanu. And let me tell you, it's a far cry from the hustle and bustle of city life! In fact, I found myself feeling like a fish out of water amidst the dusty red earth and sweltering heat.

**End**

-------

- osm id 260193221 :  Donnelly River
- TikTok description : enthusiastic
- is_good_paragraph: ✅

"Woah, get ready for a real-life adventure at the Donnelly River! Imagine waking up to the sound of birds chirping and spending your days exploring the surrounding forest reserves. With its crystal-clear waters and picturesque scenery, this place is truly a nature lover's paradise. Come and experience it for yourself! #DonnellyRiver #NatureLover"

-------

- osm id 5425747203 :  Hamelin Bay
- chat message : enthusiastic
- is_good_paragraph: ✅

"Hey, did you know that Hamelin Bay on the southwest coast of Western Australia is an absolute gem? The stunning beach and surrounding coastline offer breathtaking views and adventure opportunities!

-------

- osm id 4290718723 :  The Hazards
- guidebook excerpt : nostalgic
- is_good_paragraph: ✅

The Hazards rise majestically from the rugged Tasmanian coastline, their granite peaks a testament to the region's raw natural beauty. As you stand at the edge of Wineglass Bay, the sun casting its golden glow over the tranquil waters, you can't help but feel a sense of awe in the face of this natural wonder. The Hazards' unique landscape has captivated visitors for generations, and it's easy to see why – the majestic peaks, the secluded bays, and the unspoiled wilderness all combine to create an experience that will stay with you forever.

-------

- osm id 23393423 :  Canning Vale College
- postcard message : matter-of-fact
- is_good_paragraph: ✅

"Warm greetings from Canning Vale College! Located in the heart of Perth, our college is proud to be part of this vibrant community. We're just a stone's throw away from Hakea Prison and Nicholson Road railway station. When you're not studying or exploring the city, catch a game at Baseball Park or visit nearby Harrisdale for some fresh air and scenic views. Come and experience the best of Western Australia with us!"

-------

- osm id 250079093 :  Jounama Dam
- chat message : humorous
- is_good_paragraph: ✅

"Hey guys! Just drove past Jounama Dam on the Hume Highway and I'm still reeling from the stunning views. If you're ever in Gundagai, make sure to stop by Brungle for a taste of Aussie country charm"

-------

- osm id 493258383 :  Pipalyatjara
- chat message : frustrated
- is_good_paragraph: ✅

Ugh, I'm so done with this trip! We're stuck in Pipalyatjara for the night again, thanks to some ridiculous road closure. Like, who designs a road that's only accessible through Surveyor Generals Corner? And don't even get me started on the lack of cell signal here... I swear, sometimes I feel like we're stuck in the Outback forever!

-------

- osm id 3294950117 :  Bullo River
- wiki snippet : nostalgic
- is_good_paragraph: ✅

Tucked away in the Northern Territory of Australia lies a tranquil oasis, where the majestic Bullo River flows gently through the heartland. The pastoral lease, once known as Bullo River Valley Station, has been a haven for cattle and their graziers since the 1960s. With its vast expanse of 1,627 square kilometres, it's no wonder that over 9,000 heads of Brahman cattle call this land home.

-------

- osm id 4902655 :  Balnarring Beach
- travel note : frustrated
- is_good_paragraph: ✅

Ugh, I'm still reeling from my trip to Balnarring Beach. The constant sound of seagulls and screaming kids was enough to drive me insane. And don't even get me started on the sand - it's like they just dumped an entire beach worth of it everywhere. But, I suppose the "Australia's Cleanest Beach" title is well-deserved, considering the amount of litter left behind by unsuspecting tourists.

-------

- osm id 5292217 :  Cann River
- event announcement : poetic
- is_good_paragraph: ✅

"Join us for a day of tranquility and connection with nature at the majestic Cann River! Meander along its banks, listen to the gentle lapping of the waters against the riverbanks, and let the serenity of this picturesque destination wash over you. Let your spirit soar on the wings of freedom as the Princes Highway meets the Monaro Highway in this charming East Gippsland town."

-------

- osm id 283015208 :  Beverley
- wiki snippet : frustrated
- is_good_paragraph: ✅

Ugh, fine. Here's a brief snippet about Beverley:

"Beverley is a town that exists, apparently. It's located in the Wheatbelt region of Western Australia, which is basically just a bunch of nothing between York and Brookton on the Great Southern Highway. The only notable thing about it is that it's got a railway line running through it. Yay, progress."

-------

- osm id 598180795 :  Wickliffe
- LinkedIn post : nostalgic
- is_good_paragraph: ✅

"As I sit by the campfire, reminiscing about my childhood days in Western Victoria, I'm reminded of the quaint town of Wickliffe. Its rolling hills and charming community are etched in my memory forever. If you ever find yourself driving through Lake Bolac or Willaura, be sure to take a detour through this hidden gem!"

-------

- osm id 21265175 :  Burnie
- dialogue line : casual
- is_good_paragraph: ✅

"I'm so glad I decided to take a detour and visit Burnie - the historic port city has a unique charm, from its scenic coastline to its thriving manufacturing industry. And did you know it's one of the few cities in Australia where you can see the sunrise and sunset over water?"

-------

- osm id 13204797 :  Wild Horse Plains
- FAQ entry : casual
- is_good_paragraph: 🚫

**Q: What is Wild Horse Plains?**
Wild Horse Plains is a locality in South Australia on the eastern coastline of Gulf St Vincent, approximately 69 kilometers north-northwest of Adelaide city center. Its name dates back to 1870 when wild horses were found grazing within the area.

-------

- osm id 11161259 :  Coasters Retreat
- few sentences : journalistic
- is_good_paragraph: ✅

Nestled between Currawong Beach and Palm Beach, Coasters Retreat is a tranquil retreat from the hustle and bustle of city life. With its picturesque views of Pittwater and Ku-ring-gai Chase National Park, this secluded haven is perfect for those seeking a relaxing getaway.

-------

- osm id 2036586545 :  Imintji
- chat message : poetic
- is_good_paragraph: ✅

"Imintji, nestled within the ancient Wunaamin-Miliwundi Ranges, whispers secrets of the Kimberley's vast expanse.

-------

- osm id 1777850736 :  Upwey
- few sentences : journalistic
- is_good_paragraph: ✅

Located 33 kilometres east of Melbourne's central business district, Upwey is a charming suburb that offers a blend of suburban living and scenic beauty. The area is served by the Upwey railway station on the Belgrave line, providing easy access to Melbourne's eastern suburbs and beyond.

-------

- osm id 253430867 :  Denham
- LinkedIn post : minimalist
- is_good_paragraph: ✅

"As I reflect on my travels along Western Australia's rugged coast, I'm reminded of the charming town of Denham. Located on the Peron Peninsula, this administrative hub is the gateway to Shark Bay and its breathtaking natural wonders. From the famous dolphin encounters at Monkey Mia to the picturesque beachside scenery, Denham offers a unique blend of adventure and relaxation. #Denham"
