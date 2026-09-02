import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import requests
from fuzzywuzzy import fuzz
from typing import List, Dict
from haversine import haversine, Unit
from shapely.geometry import MultiPolygon, Polygon, Point
import numpy as np
from tqdm import tqdm
import time
import json

from src.utilities.models import ParsedText
from services.utilities.models import Location

class EvaluatorClient:
    def __init__(self, tgt: List[ParsedText], prd: List[ParsedText] = None, host="localhost", port="12000", endpoint="ner", 
                 endpoint_params: Dict = None, fuzzy_ratio=90):
        self.tgt = tgt
        self.prd = prd
        self.host, self.port, self.endpoint = host, port, endpoint
        self.fuzzy_ratio = fuzzy_ratio
        self.endpoint_params = endpoint_params
        self.metadata = {}

    def store_metadata(self, path_to_metadata_json):
        ''' Store the metadata of the evaluation in a JSON file. '''
        with open(path_to_metadata_json, "w", encoding="utf-8") as f:
            json.dump(self.metadata, f, indent=4)
        
        return 0

    def evaluate_toponym_recognition(self, key="text") -> List[ParsedText]:
        '''
        Evaluate the toponym recognition performance of the NER model / approach.
        :return: List of ParsedText objects with predicted locations.
        '''
        if self.prd is None:
            parsedTexts, self.metadata = self._run_endpoint(key=key)

        self.metrics = self._precision_recall_f1()
        if self.metadata is None:
            self.metadata = {}
        self.metadata.update(self.metrics)

        return self.metadata

    def evaluate_geocoding(self, key="text") -> List[ParsedText]:
        '''
        Evaluate the geocoding performance of the geocoding model / approach.
        :return: List of ParsedText objects with predicted locations.
        '''
        self.metadata = {}
        if self.prd is None:
            parsedTexts, self.metadata = self._run_endpoint(key=key)

        self.metrics = self._geocoding_metrics()
        self.metadata.update(self.metrics)

        return self.metadata

    def evaluate_geoparsing(self, key="text") -> List[ParsedText]:
        '''
        Evaluate the geoparsing performance of the combined NER and geocoding model.
        :return: List of ParsedText objects with predicted locations.
        '''
        if self.prd is None:
            parsedTexts, self.metadata = self._run_endpoint(key=key)

        metrics_geotagging = self._precision_recall_f1()
        metrics_geocoding = self._geocoding_metrics()
        self.metadata.update(metrics_geotagging)
        self.metadata.update(metrics_geocoding)

        return self.metadata

    def _run_endpoint(self, key="text") -> List[ParsedText]:
        url = f"http://{self.host}:{self.port}/{self.endpoint}"
        headers = {"Content-Type": "application/json"}
        params = {}
        body = {}
        parsedTexts = []

        self.metadata = {}
        start_time = time.time()
        for idx, item in tqdm(enumerate(self.tgt), total=len(self.tgt)):
            time.sleep(1)  # Sleep for 0.25 second to avoid overwhelming the services
            
            if key == "text":
                params = {"text": getattr(item, key, "")}
            elif key == "places" or key == "locations":
                toponyms = [
                    {
                        "ID": loc.ID,
                        "name": loc.name,
                        "start_idx": loc.start_idx,
                        "end_idx": loc.end_idx,
                        "county": loc.county,
                        "state": loc.state,
                        "country": loc.country,
                        "continent": loc.continent,
                        "type": loc.type,
                        "confidence_score": loc.confidence_score,
                        "geometry": loc.geometry,
                    }
                    for loc in getattr(item, key, [])
                ]
                body = toponyms
            if self.endpoint_params:
                params.update(self.endpoint_params)
            if "api_keys" in self.endpoint_params:
                time.sleep(3)
                api_keys = self.endpoint_params["api_keys"]
                api_key = api_keys[(idx // 100) % len(api_keys)]
                params["api_key"] = api_key
            try:
                response = requests.post(url, headers=headers, params=params, json=body, timeout=120)
                if response.status_code != 200:
                    parsedTexts.append(ParsedText(text=getattr(item, "text", ""), locations=[]))
                    print(f"Error with item number {idx}: {response.status_code} - {response.text}")
                    continue
                # Assuming the response.json() directly contains a list of location dictionaries
                parsedTexts.append(ParsedText(text=getattr(item, "text", ""), locations=response.json()))
            except requests.exceptions.RequestException as e:
                parsedTexts.append(ParsedText(text=getattr(item, "text", ""), locations=[]))
                print(f"Request exception with item number {idx}: {e}")
                break
            except Exception as e:
                parsedTexts.append(ParsedText(text=getattr(item, "text", ""), locations=[]))
                print(f"Exception with item number {idx}: {e}")
                continue
        
        self.prd = parsedTexts
        self.metadata["total_time"] = time.time() - start_time
        self.metadata["avg_time_per_item"] = self.metadata["total_time"] / len(self.tgt) if len(self.tgt) > 0 else 0
        self.metadata["num_items"] = len(self.tgt)
        self.metadata["host"] = self.host
        self.metadata["port"] = self.port
        self.metadata["endpoint"] = self.endpoint
        self.metadata["fuzzy_ratio"] = self.fuzzy_ratio
        self.metadata["seed"] = self.endpoint_params.get("options", {}).get("seed", None) if self.endpoint_params and self.endpoint_params.get("options") else None

        return parsedTexts, self.metadata

    def _find_TP_FP_FN(self):
        '''
        Find true positives, false positives, and false negatives between self.tgt and self.prd.
        true_positives (TP) = Number of correctly extracted entities
        false_positives (FP) = Number of incorrectly extracted entities
        false_negatives (FN) = Number of missed Entities

        :return: Three lists: (locs_TP, locs_FN, locs_FP)
        '''
        if self.tgt is None or self.prd is None:
            raise ValueError("Both target and predicted ParsedText lists must be provided before calculating mean error distance.")

        # Check that tgt and prd have same length
        if len(self.tgt) != len(self.prd):
            raise ValueError("The target and predicted ParsedText lists must have the same length. Otherwise newsitems might be mismatched.")

        # Sort self.tgt and self.prd by start_idx to ensure consistent ordering
        self.tgt = [ParsedText(text=item.text, locations=sorted(item.locations, key=lambda loc: loc.start_idx)) for item in self.tgt]
        self.prd = [ParsedText(text=item.text, locations=sorted(item.locations, key=lambda loc: loc.start_idx)) for item in self.prd]

        distances = []
        locs_TP_list, locs_FN_list, locs_FP_list = [], [], []
        # 1. Match prd and tgt locations by their names and indices
        for tgt, prd in zip(self.tgt, self.prd):
            if tgt.text != prd.text:
                raise ValueError("The target and predicted ParsedText lists must have the same texts in the same order. Otherwise newsitems might be mismatched.")
            tgt_locs = [loc for loc in tgt.locations]
            prd_locs = [loc for loc in prd.locations]

            # Exact match locations by their names and indices
            locs_TP, locs_FN, locs_FP = [], [], []
            for tgt_loc in tgt_locs:
                match_found = False
                for prd_loc in prd_locs:
                    # Match locations by Index and name
                    if (tgt_loc.name == prd_loc.name and
                        tgt_loc.start_idx == prd_loc.start_idx and
                        tgt_loc.end_idx == prd_loc.end_idx):
                        locs_TP.append((tgt_loc, prd_loc))
                        match_found = True
                        # Remove the matched predicted location to prevent duplicate matching
                        prd_locs.remove(prd_loc)
                        break
                    # If fuzzy-ratio-threshold is set retry matching names with fuzzy metric
                    fuzzy_ratio_value = fuzz.ratio(tgt_loc.name.replace(" ", "").lower(), prd_loc.name.replace(" ", "").lower())
                    if (self.fuzzy_ratio and 
                        fuzzy_ratio_value >= self.fuzzy_ratio):
                        locs_TP.append((tgt_loc, prd_loc))
                        match_found = True
                        # Remove the matched predicted location to prevent duplicate matching
                        prd_locs.remove(prd_loc)
                        break
                if not match_found:
                    locs_FN.append(tgt_loc)
            locs_FP.extend(prd_locs)

            locs_TP_list.extend(locs_TP)
            locs_FN_list.extend(locs_FN)
            locs_FP_list.extend(locs_FP)
        
        return locs_TP_list, locs_FN_list, locs_FP_list
        
    def _precision_recall_f1(self) -> Dict:
        '''
        Calculate the precision of the location names of the incidents extracted from the newsitem
        true_positives (TP) = Number of correctly extracted entities
        false_positives (FP) = Number of incorrectly extracted entities
        false_negatives (FN) = Number of missed Entities

        precision = TP / (TP + FP)
        recall = TP / (TP + FN)
        f1 = 2 * (precision * recall) / (precision + recall)

        :param fuzzy_ratio: Minimum fuzzy match ratio to consider a match. Default is 90. Set to 0 to disable fuzzy matching.
        '''
        locs_TP_list, locs_FN_list, locs_FP_list = self._find_TP_FP_FN()

        true_positives = len(locs_TP_list)
        false_positives = len(locs_FP_list)
        false_negatives = len(locs_FN_list)

        if true_positives == 0:
            precision = recall = f1 = 0.0
        else:   
            precision = true_positives / (true_positives + false_positives)
            recall = true_positives / (true_positives + false_negatives)
            f1 = 2 * (precision * recall) / (precision + recall)

        return {"precision": precision, "recall": recall, "f1": f1, 
                "TP": true_positives, "FP": false_positives, "FN": false_negatives,
                "num_tgt_locations": sum(len(item.locations) for item in self.tgt),
                "num_prd_locations": sum(len(item.locations) for item in self.prd),
                "locs_TP": [loc for loc in locs_TP_list], 
                "locs_FN": [loc for loc in locs_FN_list], 
                "locs_FP": [loc for loc in locs_FP_list]}

    def _geocoding_metrics(self, ACC_thresholds=[161, 81, 41, 21, 11, 1]) -> Dict:
        # Check that tgt and prd have same length
        if len(self.tgt) != len(self.prd):
            raise ValueError("The target and predicted ParsedText lists must have the same length. Otherwise items might be mismatched.")
        
        # 1. Match tgt-locations to prd-locations
        tgt_locs = []
        for item in self.tgt:
            for loc in item.locations:
                tgt_locs.append(loc)
        prd_locs = []
        for item in self.prd:
            for loc in item.locations:
                prd_locs.append(loc)

        # Check that tgt_locs and prd_locs have same length
        if len(tgt_locs) != len(prd_locs):
            raise ValueError("The target and predicted Location lists must have the same length. Otherwise newsitems might be mismatched.")

        total_poly_count, contained_poly_count = 0, 0
        distances = []
        for tgt_loc, prd_loc in zip(tgt_locs, prd_locs):
            # Handle Polygons by computing their centroid
            tgt_point = self._get_centroid(tgt_loc.geometry)
            prd_point = self._get_centroid(prd_loc.geometry)
            if tgt_point is None or prd_point is None:
                continue
            
            tgt_poly = Polygon(tgt_loc.geometry["coordinates"][0]) if tgt_loc.geometry["type"] == "Polygon" else None

            # Calculate distance between target and predicted location
            distance = haversine((tgt_point.y, tgt_point.x), (prd_point.y, prd_point.x), unit=Unit.KILOMETERS)
            distances.append(distance)

            # If the target location is a polygon, check if the predicted point is within the polygon
            if tgt_poly:
                total_poly_count += 1 
                if tgt_poly.contains(prd_point):
                    contained_poly_count += 1. 

        # 3. Calculate metrics
        metrics = {}
        # Calculate mean and median distance
        metrics["num_of_prd_locs"] = len(prd_locs)
        metrics["num_of_tgt_locs"] = len(tgt_locs) # Length tgt_locs should match length prd_locs and length distances
        metrics["num_of_distances"] = len(distances)
        metrics["mean_distance_km"] = np.mean(distances) if distances else None 
        metrics["median_distance_km"] = np.median(distances) if distances else None

        # Calculate ACC@Xkm metric
        for threshold in ACC_thresholds:
            metrics[f"ACC_{threshold}km"] = np.sum(np.array(distances) <= threshold) / len(distances) if distances else None
        
        # Calculate AUC metric
        if distances: 
            metrics["AUC"] = self._auc_geocoding(distances, invert=True)

        # Calculate ACC@BBOX metric
        metrics["ACC_BBOX"] = contained_poly_count / total_poly_count if total_poly_count > 0 else None
        metrics["total_polygons"] = total_poly_count
        metrics["contained_polygons"] = contained_poly_count

        return metrics


    def _geoparsing_metrics(self, ACC_thresholds=[161, 81, 41, 21, 11, 1]) -> Dict:
        '''
        Calculate the mean error distance between the predicted and target locations.
        The distance is calculated as the Euclidean distance between the coordinates of the locations.

        :params fuzzy_ratio_threshold: Set this parameter to 0 to not use fuzzy-matching

        :return: Mean error distance in meters.
        '''
        # 1. Find TP, FP, FN locations
        locs_TP_list, locs_FN_list, locs_FP_list = self._find_TP_FP_FN()

        # TODO: Add Precision, Recall, F1-Score to output.

        if not locs_TP_list:
            print("No true positives found. Cannot compute geocoding metrics.")
            return {"error": "No true positives to compute geocoding metrics."}

        distances = []
        total_poly_count, contained_poly_count = 0, 0
        # 2. Calculate distances for matched locations
        for tgt_loc, prd_loc in locs_TP_list:
            # Handle Polygons by computing their centroid
            tgt_point = self._get_centroid(tgt_loc.geometry)
            prd_point = self._get_centroid(prd_loc.geometry)
            if tgt_point is None or prd_point is None:
                continue
            
            tgt_poly = Polygon(tgt_loc.geometry["coordinates"][0]) if tgt_loc.geometry["type"] == "Polygon" else None

            # Calculate distance between target and predicted location
            distance = haversine((tgt_point.y, tgt_point.x), (prd_point.y, prd_point.x), unit=Unit.KILOMETERS)
            distances.append(distance)

            # If the target location is a polygon, check if the predicted point is within the polygon
            if tgt_poly:
                total_poly_count += 1 # TODO: Fix total poly count, as this only counts the TP polys and not all polys in the dataset
                if tgt_poly.contains(prd_point):
                    contained_poly_count += 1 

        # 3. Calculate metrics
        metrics = {}
        # Calculate mean and median distance
        metrics["num_of_successfully_resolved_toponyms"] = len(locs_TP_list) # This should match the number of computed distances. 
        metrics["num_of_computed_distance"] = len(distances) # Formerly valid geoms
        metrics["mean_distance_km"] = np.mean(distances) if distances else None 
        metrics["median_distance_km"] = np.median(distances) if distances else None

        # Calculate ACC@Xkm metric
        for threshold in ACC_thresholds:
            metrics[f"ACC_{threshold}km"] = np.sum(np.array(distances) <= threshold) / len(distances) if distances else None
        
        # Calculate AUC metric
        if distances: 
            metrics["AUC"] = self._auc_geocoding(distances, invert=True)

        # Calculate ACC@BBOX metric
        metrics["ACC_BBOX"] = contained_poly_count / total_poly_count if total_poly_count > 0 else None
        metrics["total_polygons"] = total_poly_count
        metrics["contained_polygons"] = contained_poly_count

        return metrics

    def _fuzzy_match(self, list_of_strings1, list_of_strings2, fuzzy_ratio):
        """
        Fuzzy match two lists of strings and return the indices of matched strings. 
        The strings of list_of_strings2 are removed from the second list once matched.

        :param list_of_strings1: First list of strings to match.
        :param list_of_strings2: Second list of strings to match.
        :param fuzzy_ratio: Minimum fuzzy match ratio to consider a match.
        :return: Two lists of indices, one for each input list, indicating which strings matched.   
        """
        matches_list1 = []
        matches_list2 = []
        for idx1, str1 in enumerate(list_of_strings1):
            str1 = str1.replace(" ", "").lower()
            for idx2, str2 in enumerate(list_of_strings2):
                str2 = str2.replace(" ", "").lower()

                ratio = fuzz.ratio(str1, str2)
                if ratio >= fuzzy_ratio:
                    matches_list1.append(idx1)
                    matches_list2.append(idx2)
                    list_of_strings2.pop(idx2)
                    break
        return matches_list1, matches_list2
    
    def _auc_geocoding(self, errors_km, invert=True):
        """
        Compute the AUC geocoding metric.

        Parameters
        ----------
        errors_km : 1D array-like
            Point-wise geocoding errors (great-circle distances) in kilometers.
        invert : bool, default True
            If True, return 1 - normalized_area so that higher = better.
            If False, return the normalized area itself.

        Returns
        -------
        score : float
            The metric in [0, 1] (after clipping); higher is better if invert=True.
        """
        errors = np.asarray(errors_km, dtype=float)
        # The paper integrates ln(x). Guard against 0 and cap at the theoretical max.
        # (20039 km ≈ half Earth’s circumference — the worst-possible great-circle error.)
        errors = np.clip(errors, 1.0, 20039.0)   # floor at 1 km so ln(x) ≥ 0; cap at 20039
        y = np.log(errors) # y-axis = natural log of the error distances
        area = np.trapezoid(y, dx=1.0) # Trapezoid rule over equally spaced samples (dx=1 along the sample index)
        n = len(errors) # number of samples
        denom = n * np.log(20039.0) # Maximum possible area (log(20039) is the log of the Earth's diameter in km)
        norm_area = 0.0 if denom == 0 else float(area / denom) # normalize to [0, 1]
        norm_area = min(max(norm_area, 0.0), 1.0) # ensure the value is between 0 and 1

        return 1.0 - norm_area if invert else norm_area

    def _get_centroid(self, geometry):
        if geometry["type"] == "Point":
            return Point(geometry["coordinates"])
        elif geometry["type"] == "Polygon":
            return Polygon(geometry["coordinates"][0]).centroid
        elif geometry["type"] == "MultiPolygon":
            return MultiPolygon([Polygon(poly) for poly in geometry["coordinates"]]).centroid
        elif geometry["type"] == "LineString":
            return Point(geometry["coordinates"][0])  # Use the first point of the LineString
        elif geometry["type"] == "MultiLineString":
            return Point(geometry["coordinates"][0][0])  # Use the first point of the first LineString
        else:
            return None

