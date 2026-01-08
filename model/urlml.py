import os
import fasttext
import blingfire
from ctypes import c_int
import numpy as np
from functools import lru_cache
from concurrent.futures import ThreadPoolExecutor, as_completed

class URLProcessor:
    def __init__(self, uri_model_path="/mnt/c/Users/huangxingli/projects/SF2025/SFModel/model/uri250k.bin", ft_model_path="/mnt/c/Users/huangxingli/projects/SF2025/SFModel/model/clickpredictor_dm2_wg5_bkt80m.bin"):
        
        self.uri_model = None
        self.ft_model = None
        self.initialize_models(uri_model_path, ft_model_path)
    
    def initialize_models(self, uri_model_path="uri250k.bin", ft_model_path="clickpredictor_dm2_wg5_bkt80m.bin"):
        print("loading")
        print(uri_model_path)
        print(ft_model_path)
        self.uri_model = blingfire.load_model(uri_model_path)
        self.ft_model = fasttext.load_model(ft_model_path)
        return self.uri_model is not None and self.ft_model is not None
    
    @staticmethod
    @lru_cache(maxsize=10000)
    def get_cached_prediction(ids_text):
        
        # This needs to be a static method since we're using lru_cache
        # and it needs to reference the class instance's ft_model
        result = URLProcessor._ft_model.predict(ids_text, 2)
        try:
            idx = result[0].index("__label__1")
            return result[1][idx]
        
        except ValueError:
            return 0
         
            
    # Class-level variable to support the static cached prediction method
    _ft_model = None
    
    def process_single_uri(self, uri, max_tokens=1024):
        
        if not uri or not self.uri_model or not self.ft_model:
            return None
        
        # Get token IDs directly
        ids = blingfire.text_to_ids(self.uri_model, uri, len(uri), max_tokens)
        if len(ids) == 0:
            return None
            
        # Use numpy for faster filtering and joining
        filtered_ids = np.array([id for id in ids if id != 0], dtype=np.int32)
        if len(filtered_ids) == 0:
            return None
            
        # Convert to string more efficiently
        ids_text = " ".join(str(id) for id in filtered_ids)
        # Update class variable before calling the cached method
        URLProcessor._ft_model = self.ft_model
        
        # Get cached prediction
        return self.get_cached_prediction(ids_text)

    def process_batch(self, uris, batch_size=100, max_workers=8):
        
        if not self.uri_model or not self.ft_model:
            self.initialize_models()
        
        results = []
        
        # Process in batches with thread pool
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = {executor.submit(self.process_single_uri, uri): uri for uri in uris}
            for future in as_completed(futures):
                uri = futures[future]
                try:
                    result = future.result()
                    results.append((uri, result))
                except Exception as exc:
                    results.append((uri, None))
        
        return results
    