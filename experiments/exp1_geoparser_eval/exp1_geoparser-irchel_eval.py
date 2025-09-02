import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

import pandas as pd
import requests
from fuzzywuzzy import fuzz

class EvaluatorClient:
    def __init__(self, eval_df, ents_col="places", host="localhost", port="12000", endpoint="ner", fuzzy_ratio=90):
        self.eval_df = eval_df
        self.ents_col = ents_col
        self.host = host
        self.port = port
        self.endpoint = endpoint
        self.fuzzy_ratio = fuzzy_ratio
    
    def run_ner(self, text_col="text"):
        url = f"http://{self.host}:{self.port}/{self.endpoint}"
        headers = {"Content-Type": "application/json"}
        results = []
        for _, row in self.eval_df.iterrows():
            data = {"text": row[text_col]}
            response = requests.post(url, headers=headers, params=data)
            if response.status_code != 200:
                print(f"Error: {response.status_code} - {response.text}")
                continue
            results.append({"text": row[text_col], "entities": response.json()})
        
        results_df = pd.DataFrame(results, columns=["text", "entities"])
        return results_df
    
    def evaluate_ner(self, text_col="text"):
        results_df = self.run_ner(text_col=text_col)
        ner_precision = self.ner_precision(results_df)
        ner_recall = self.ner_recall(results_df)
        ner_f1 = self.ner_f1()
        return ner_f1

    def ner_precision(self, results_df):
        '''
        Calculate the precision of the Geotagging step based on the evaluation DataFrame and results DataFrame.
        true_positives (TP) = Number of entities that are correctly tagged as locations.
        false_positives (FP) = Number of entities that are incorrectly tagged as locations.
        precision = TP / (TP + FP)

        :param results_df: DataFrame containing the results from the Geotagging step.
        :return: Dictionary with precision, true positives, and false positives.
        '''
        metric_df = pd.DataFrame({
            "text": self.eval_df["text"].reset_index(drop=True),
            "eval_ents": self.eval_df[self.ents_col].reset_index(drop=True),
            "pred_ents": results_df["entities"].reset_index(drop=True)
        })
        eval_col = "eval_ents"
        pred_col = "pred_ents"

        true_positive = 0
        false_positive = 0

        for idx, row in metric_df.iterrows():
            eval_ents = row[eval_col]
            pred_ents = row[pred_col]
            # Ensure entities are lists of dicts with 'start_idx' and 'end_idx' keys
            eval_ents_set = set((ent["name"], ent['start_idx'], ent['end_idx']) for ent in eval_ents)
            pred_ents_set = set((ent["name"], ent['start_idx'], ent['end_idx']) for ent in pred_ents)
            
            intersect_ents = eval_ents_set & pred_ents_set
            locs_FP = pred_ents_set - eval_ents_set
            locs_FP = list(locs_FP)
            locs_FN = eval_ents_set - pred_ents_set

            # Fuzzy match entities that do not have matching start and end indices (e.g. "the Northern Territories" vs "Northern Territories")
            if self.fuzzy_ratio != 0 and len(locs_FP) > 0 and len(locs_FN) > 0:
                loc_names_FP = [loc_FP[0] for loc_FP in locs_FP]
                loc_names_FN = [loc_FN[0] for loc_FN in locs_FN]

                loc_idxs_FP, loc_idxs_FN = self.fuzzy_match(loc_names_FP, loc_names_FN, self.fuzzy_ratio)

                fuzzy_matches_FP = [locs_FP[idx_fuzz] for idx_fuzz in loc_idxs_FP]
                for loc_FP in fuzzy_matches_FP:
                    intersect_ents.add(loc_FP)
                    locs_FP.remove(loc_FP)            

            true_positive += len(intersect_ents)
            false_positive += len(locs_FP)
        
        if true_positive + false_positive == 0:
            return 0.0
        
        ner_precision = true_positive / (true_positive + false_positive)
        self.ner_precision = ner_precision
        self.ner_TP = true_positive
        self.ner_FP = false_positive
        return {
            "ner_precision": ner_precision,
            "ner_TP": true_positive,
            "ner_FP": false_positive
        }
    
    def ner_recall(self, results_df):
        '''
        Calculate the recall of the Geotagging step based on the evaluation DataFrame and results DataFrame.
        true_positives (TP) = Number of entities that are correctly tagged as locations.
        false_negatives (FN) = Number of entities that are incorrectly tagged as non-locations.
        false_positives (FP) = Number of entities that are incorrectly tagged as locations.
        recall = TP / (TP + FN)

        :param results_df: DataFrame containing the results from the Geotagging step.
        :return: Dictionary with recall, true positives, and false negatives.
        '''
        metric_df = pd.DataFrame({
            "text": self.eval_df["text"].reset_index(drop=True),
            "eval_ents": self.eval_df[self.ents_col].reset_index(drop=True),
            "pred_ents": results_df["entities"].reset_index(drop=True)
        })
        eval_col = "eval_ents"
        pred_col = "pred_ents"

        true_positive = 0
        false_negative = 0

        for idx, row in metric_df.iterrows():
            eval_ents = row[eval_col]
            pred_ents = row[pred_col]
            # Ensure entities are lists of dicts with 'start_idx' and 'end_idx' keys
            eval_ents_set = set((ent["name"], ent['start_idx'], ent['end_idx']) for ent in eval_ents)
            pred_ents_set = set((ent["name"], ent['start_idx'], ent['end_idx']) for ent in pred_ents)
            
            intersect_ents = eval_ents_set & pred_ents_set
            locs_FN = eval_ents_set - pred_ents_set
            locs_FN = list(locs_FN)
            locs_FP = pred_ents_set - eval_ents_set
            locs_FP = list(locs_FP)

            # Fuzzy match entities that do not have matching start and end indices (e.g. "the Northern Territories" vs "Northern Territories")
            if self.fuzzy_ratio != 0 and len(locs_FN) > 0 and len(locs_FP) > 0:
                loc_names_FN = [loc_FN[0] for loc_FN in locs_FN]
                loc_names_FP = [loc_pred[0] for loc_pred in locs_FP]

                loc_idxs_FN, loc_idxs_FP = self.fuzzy_match(loc_names_FN, loc_names_FP, self.fuzzy_ratio)

                fuzzy_matches_FN = [locs_FN[idx_fuzz] for idx_fuzz in loc_idxs_FN]
                for loc_FN in fuzzy_matches_FN:
                    intersect_ents.add(loc_FN)
                    locs_FN.remove(loc_FN)

            true_positive += len(intersect_ents)
            false_negative += len(locs_FN)

        if true_positive + false_negative == 0:
            return 0.0
        
        ner_recall = true_positive / (true_positive + false_negative)
        self.ner_recall = ner_recall
        self.ner_TP = true_positive
        self.ner_FN = false_negative
        return {
            "ner_recall": ner_recall,
            "ner_TP": true_positive,
            "ner_FN": false_negative
        }
    
    def ner_f1(self):
        '''
        Calculate the F1 score of the Geotagging step based on the precision and recall.
        F1 score = 2 * (precision * recall) / (precision + recall)

        :return: Dictionary with F1 score, precision, and recall.
        '''
        if not hasattr(self, 'ner_precision') or not hasattr(self, 'ner_recall'):
            raise ValueError("Precision and recall must be calculated before F1 score.")
        
        f1_score = 2 * (self.ner_precision * self.ner_recall) / (self.ner_precision + self.ner_recall)
        return {
            "f1_score": f1_score,
            "precision": self.ner_precision,
            "recall": self.ner_recall
        }

    def fuzzy_match(self, list_of_strings1, list_of_strings2, fuzzy_ratio):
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


if __name__ == "__main__":
    eval_jsonpath = "experiments/exp1_geoparser_eval/data/eval_dataset.json"
    eval_df = pd.read_json(eval_jsonpath)
    sample_df = eval_df.iloc[:100]  # Sample first 10 rows for testing

    evaluatorClient = EvaluatorClient(sample_df, port="12001", endpoint="ollama_location_extraction")
    # results_df = evaluatorClient.run_ner(text_col="text")
    # print(results_df["entities"].head())
    metrics = evaluatorClient.evaluate_ner()
    print(metrics)