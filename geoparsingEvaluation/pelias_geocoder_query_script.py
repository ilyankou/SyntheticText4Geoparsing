# -*- coding: utf-8 -*-
import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

import requests
import aiohttp
import asyncio
from tqdm.asyncio import tqdm
import json
import pandas as pd

from services.utilities.models import Location
from src.utilities.models import ParsedText
from src.evaluator import EvaluatorClient

class toponym_coder:
    
    def __init__(self, geocoder_url="http://fip-86-50-230-52.kaj.poutavm.fi:4000/v1/"):
        """
        Calls a geocoder at the defined URL and returns a dictionary of responses.
        """

        self.geocoder_url = geocoder_url
        assert self.geocoder_url, "A valid URL pointing to a running Pelias geocoding service must be provided."
        
        params = {'text':'Kamppi'}
        res = requests.get(geocoder_url+'search', params=params)
        assert res.status_code == 200, f"Geocoder from url {geocoder_url} did not return all OK. The path could be faulty or the service unavailable."

    async def geocode_toponyms(self, toponyms, columns=['coordinates', 'gid', 'layer', 'label'], params=None):
        """Input:
            toponyms - a list of toponyms: in default operation, this is a lemmatized versions of the toponyms recognized in the previous step.
            columns - what sort of information to extract from the gazetteer response
            params - Pelias parameters that can be appended to the query to, e.g., limit query space. See  https://github.com/pelias/documentation/blob/master/search.md
            
        
        Outputs: 
        	UPDATE
            coordinates - point coordinates in WGS84 longitude-latitude format
            Label - Textual descriptions of the toponym as returned by the geocoder
            layer - rough categorization defined by WoF
            gid - An unique label that internally identifies the location. These are not stable and can change as the data in the geocoder is updated.
            bbox - entity representation as a bounding box
            """

        lists = {key: list() for key in columns}

        responses = await self.batch_get(toponyms, params=params)

        for response in responses:
            # for each response, check if the returned something (if it failed, it will not have 'features'). NB! The status will still be 200 for empty responses
            if response and response['features']:

                for key in lists.keys():
                    # loop through the requested columns, append values
                    # because the keys may not be at the base level, I need to do this clumsy hardcode for acquiring the correct values

                    # related to geometry
                    if key in ('type', 'coordinates'):
                        lists[key].append(response['features'][0]['geometry'][key])
                    # if not, it's probably at the properties level
                    elif key != 'bbox':
                        lists[key].append(response['features'][0]['properties'][key])
                    # else a bounding box, which is at the base level
                    else:
                        lists[key].append(response['features'][0][key])
            else:
                # if nothing was returned, appends Nones to all lists
                for this_list in lists.values():
                    this_list.append(None)

        return lists

    async def batch_get(self, topos, params=None):
        """"This function forms the query urls, which are then asynchronoysly requested from the geocoder"""
        # avoid badgering the server with too many requests at once -> leads to http errors
        # this limits the concurrent connections to 15 (default 100)
        connector = aiohttp.TCPConnector(limit=15)

        async with aiohttp.ClientSession(connector=connector) as session:
            tasks = []
            for topo in topos:
                if topo:
                    # if there's a lemmatized toponym, try searching with that. If not, return an empty string
                    url = f"{self.geocoder_url}search"
                    if params:
                    	url_params = {'text': topo, **params}
                    else:
                        url_params = {'text': topo}
                    task = asyncio.ensure_future(self.get_response(session, url, params=url_params))
                    tasks.append(task)
                else:
                    task = asyncio.ensure_future(self.return_none())
                    tasks.append(task)
            # tqdm.gather works as a wrapper for asyncio.gather: it adds a progress bar
            responses = await tqdm.gather(*tasks, desc="Geocoding...")

            return responses

    async def get_response(self, session, url, params=None):
        """Setup one request. If the response code is something other than 200, print the error code."""
        async with session.get(url, params=params) as response:
            if response.status != 200:
                print(url, response.status)
            return await response.json()
        
    async def return_none(self):
        return ""


if __name__ == "__main__":
    geocoder = toponym_coder()

    tgt_path = os.path.join(os.path.dirname(__file__), 'data', 'final.json')
    print(tgt_path)
    with open(tgt_path, 'r', encoding='utf-8') as f:
        tgt_data = json.load(f)
    tgt = [ParsedText(text=item["text"], locations=[Location(ID=str(loc["osm_id"]), name=loc["name"], start_idx=loc["start_idx"], end_idx=loc["end_idx"],  geometry=loc["geometry"]) for loc in item["places"]]) for item in tgt_data]
    tgt = tgt #Select a subset of the target for debugging
    
    # INSERT A LIST OF TOPONYMS HERE AND REPLACE THE EXAMPLE
    topos = [loc.name for parsed_text in tgt for loc in parsed_text.locations]

    # call has to be apended with await, since it's calling an asynchronous function
    # you can pass parameters, which are appended to the search query
    # in the example below, the search space is limited to within Finland (using ISO codes https://en.wikipedia.org/wiki/ISO_3166-1)
    # all parameters all listed here: https://github.com/pelias/documentation/blob/master/search.md
    resp = asyncio.run(geocoder.geocode_toponyms(toponyms=topos))

    # # returns a dictionary of lists, which can be passed to e.g. Pandas as-is to make a df
    tgt_locs = [loc for parsed_text in tgt for loc in parsed_text.locations]
    tgt_topos = [ParsedText(text="", locations=tgt_locs)]
    prd_locs = []
    for idx, tgt_topo in enumerate(tgt_topos[0].locations):
        _gid = str(resp['gid'][idx]) if resp['gid'][idx] is not None else ""
        _name = tgt_topo.name
        _start_idx = tgt_topo.start_idx
        _end_idx = tgt_topo.end_idx
        _coords = resp['coordinates'][idx] if resp['coordinates'][idx] is not None else []
        _type = resp['layer'][idx] if resp['layer'][idx] is not None else ""
        _geometry = {"type": "Point", "coordinates": _coords} if _coords else {"type": "", "coordinates": []}
        location = Location(
            ID=_gid,
            name=_name,
            start_idx=_start_idx,
            end_idx=_end_idx,
            type=_type,
            geometry=_geometry
        )
        prd_locs.append(location)
    prd_topos = [ParsedText(text="", locations=prd_locs)]
            
    eval_client = EvaluatorClient(tgt=tgt_topos, prd=prd_topos, fuzzy_ratio=85)
    metadata = eval_client.evaluate_geocoding()
    eval_client.metadata['model_name'] = "geocoder_pelias"
    metadata_df = pd.DataFrame([eval_client.metadata])
    metadata_df.to_csv("geoparsingEvaluation/data/results/testrun/geocoder_pelias/metadata.csv", index=False)
