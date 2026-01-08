"""
Owner: isst
Please implement your own ModelImp
"""
import os
import utils
from utils import NamedPath
import pickle
import onnxruntime as ort
import numpy as np
import json
from io import BytesIO
import Multimedia_Dlis_DlisWrapper as DlisWrapper
import struct
from selection_features import get_selection_features
from urlml import URLProcessor
#from dlis_model_opt.optimization import OaasWrapper
import time

import fasttext
import blingfire
from ctypes import c_int
from functools import lru_cache
from concurrent.futures import ThreadPoolExecutor, as_completed
import sys
import re
import random
import onnxruntime as ort

# During Docker runtime using multi gpu and vLLM engine, DLIS the 'CUDA_VISIBLE_DEVICES' to the physical UUID.
# In the Ray framework(vLLM), get_gpu_ids() function need to obtain the integer GPU ID.
# Here, you can convert the physical UUID to GPU index id.
# Default CUDA_VISIBLE_DEVICES=GPU-84eded04-9db2-f942-f978-4aec528160a3,GPU-38c11551-0dda-da40-817c-705c2c1c6848"
# Result CUDA_VISIBLE_DEVICES="0,1"
#
# cuda_devices_env = os.getenv("CUDA_VISIBLE_DEVICES","") 
# if cuda_devices_env:
#     devices_uuids = cuda_devices_env.split(',')
#     cuda_devices_index_ids = [str(index) for index in range(len(devices_uuids))]
#     cuda_devices_index_ids_env = ','.join(cuda_devices_index_ids)
#     os.environ["CUDA_VISIBLE_DEVICES"] = cuda_devices_index_ids_env

class ModelImp:
    # self.model_path is "Model Path" specified when deploying the model (i.e. <path1>/run.sh)
    #
    # self.model_dir is directory where model is located under "Model Path" (i.e. <path1>/model/)
    #
    # self.data_path is the "Model Data Path" specified when deploying the model (i.e. <path2>/data.txt)
    #   If it was not specified during deployment, it will be none
    #
    # self.data_dir is the directory containing the file specified in data_path (i.e. <path2>)
    #
    # To access files in /model, use self.model_dir
    # To access files in the data folder, use self.data_dir
    def  __init__(self):
        self.model_path = utils.get_model_path()
        self.model_dir = os.path.join(os.path.dirname(os.path.realpath(self.model_path)), "oaas_models")
        self.data_path = utils.get_data_path()
        self.data_dir = None
        if self.data_path is not None:
            self.data_dir = os.path.dirname(os.path.realpath(self.data_path))
        self.initial_dyanmic_data_paths = utils.get_initial_dynamic_data_paths()
        self.initial_dynamic_data_dirs = utils.get_named_directories(self.initial_dyanmic_data_paths)           

        print("Model Path: {model_path}".format(model_path=self.model_path))
        print("Model Dir: {model_dir}".format(model_dir=self.model_dir))
        print("Data Path: {data_path}".format(data_path=self.data_path))
        print("Data Dir: {data_dir}".format(data_dir=self.data_dir))
        if self.initial_dyanmic_data_paths is not None:
           for namedpath in self.initial_dynamic_data_dirs:
              print("Updatable data labled {name} is initially in {directory}".format(name= namedpath.name, directory=namedpath.path))

        print('loading models...')
        # Load your model here
        print('loading page selection model')
        self.session = ort.InferenceSession(self.model_dir + "/sf_page_selection.onnx")
        #self.session = OaasWrapper("/model/oaas_models/sf_page_selection.onnx")
        print('loading urlml model')
        print(self.model_dir + "/../other_models/uri250k.bin", self.model_dir + "/../other_models/clickpredictor_dm2_wg5_bkt80m.bin")
        self.urlml_model = URLProcessor(self.model_dir + "/../other_models/uri250k.bin", self.model_dir + "/../other_models/clickpredictor_dm2_wg5_bkt80m.bin")

        #self.urlml_model = URLProcessor("/model/other_models/uri250k.bin", "/model/other_models/clickpredictor_dm2_wg5_bkt80m.bin")

        print('models loaded.')
 
    # string version of Eval
    # data is a string
    def Eval(self, data):
        try:
            # Read the .tsv file
            lines = data.splitlines()

            # Convert each line into a separate batch input
            batch_values = [list(map(float, line.split('\t'))) for line in lines]

            # Convert the batch data to the required format (assuming each line is 214 features)
            input_data = np.array(batch_values, dtype=np.float32)
            batch_size, num_features = input_data.shape

            # Reshape to match the model's expected input shape, assuming the model takes (batch_size, 214)
            input_data = input_data.reshape(batch_size, num_features)

            # Create the inputs dictionary expected by the ONNX model
            inputs = {"float_input": input_data}

            # Run the model inference
            outputs = self.session.run(inputs, None)

            # Assuming the output of interest is at outputs[1] and the score is the second value in the batch
            scores = [output[1] for output in outputs[1]]

            # Create a JSON response with the results and status
            response = {
                "status": "success_tsv",
                "input_type": "other",
                "scores": scores  # Returning scores as a list for batch
            }
        except Exception as e:
            response = {
                "status": "error",
                "message": str(e)
            }  
        return response
        
    def split_field(self, value: str) -> list:
        """
        Splits header field value only on <sep>.
        - If value is None, returns [].
        - If value is a list, returns as-is.
        - If value is a string and contains <sep>, splits on <sep>.
        - If value is a string and does not contain <sep>, returns [value].
        - For other types, converts to string and applies above logic.
        - Always trims whitespace.
        """
        if value is None:
            return []
        if isinstance(value, list):
            return value

        if not value:
            return []
        if '<sep>' in value:
            parts = [v.strip() for v in value.split('<sep>')]
            return [p for p in parts if p]
        else:
            return [value]


    # batch string version of Eval
    # data_list is a list of strings
    # response must be a list of strings, where the order is the same as the input,
    # example:
    #   input: ["request1", "request2"]
    #   output: ["response1", "response2"]
    def EvalBatch(self, data_list):
        responses = []
        for i in range(0, len(data_list)):
            responses.append("EvalBatch: {0}".format(data_list[i]))
        return responses
    # Helper function to split binary data into batches
    def EvalBatch(self, data_list):
        responses = []
        for i in range(0, len(data_list)):
            responses.append("EvalBatch: {0}".format(data_list[i]))
        return responses
    # Helper function to split binary data into batches
    def EvalBinary(self, data):
        #t0 = time.time()
        dlis_input = DlisWrapper.DlisWrapperRequest_1()
        trace_id = None
        #timing_info = {}

        #timing_info['initialize'] = time.time() - t0
        #t1 = time.time()

        try:
            DlisWrapper.Unmarshal(data, dlis_input)
            trace_id = dlis_input.TraceId    # ← saved here
        except Exception:
            trace_id = "deserialize_error"

        response = DlisWrapper.DlisWrapperResponse_1()
        response.OutputParameters['SelectionScore'] = struct.pack('<H', int(0))
        responseCode = DlisWrapper.DlisWrapperResponseCode_1.Unknown

        #timing_info['unmarshal'] = time.time() - t1

        try:    
            #t2 = time.time()
            input_dict = {inputParameters.key(): inputParameters.data()
                        for inputParameters in dlis_input.InputParameters}
            headers_bytes = input_dict['headers'].Value
            
            headers_json = headers_bytes.decode('utf-8')
            headers_dict = json.loads(headers_json)
            surl = input_dict['sUrl'].Value.decode('utf-8')

            #timing_info['input_parsing'] = time.time() - t2
            #t3 = time.time()
                    
            for key, value in headers_dict.items():
                if not isinstance(value, list):
                    headers_dict[key] = self.split_field(value)

            #timing_info['headers_split'] = time.time() - t3

            #t4 = time.time()

            urlmlscore = self.urlml_model.process_single_uri(surl)
            
            #timing_info['urlml'] = time.time() - t4
            #t5 = time.time()

            (feature_vector, by_pass_page_selection) = get_selection_features(surl, headers_dict, urlmlscore)
            
            #timing_info['feature_extraction_wo_urlml'] = time.time() - t5
            #t6 = time.time()

            # Convert list of batch inputs into a single NumPy array
            input_data = feature_vector.reshape(1, 214)  # Shape: (num_batches, 214)
            # Create the inputs dictionary expected by the ONNX model
            inputs = {"float_input": input_data}
            #np.savez('/model/oaas_models/sample_data.npz', **inputs)
            
            #timing_info['constrcut_model_input'] = time.time() - t6
            #t7 = time.time()
            
            # Run the model inference
            outputs = self.session.run(None, inputs)
            
            # Assuming the output of interest is at outputs[1] and the score is the second value for each batch
            scores = [output[1] for output in outputs[1]]
            response.OutputParameters['SelectionScore'] = struct.pack('<H', int(scores[0]*65535))
            responseCode = DlisWrapper.DlisWrapperResponseCode_1.Success            
            #timing_info['model_inference'] = time.time() - t7

        except json.JSONDecodeError:
            # malformed JSON in headers
            responseCode = DlisWrapper.DlisWrapperResponseCode_1.InvalidInput
        except KeyError:
            # missing expected inputParameters
            responseCode = DlisWrapper.DlisWrapperResponseCode_1.Failure
        except TimeoutError:
            # any timeout you detect or raise
            responseCode = DlisWrapper.DlisWrapperResponseCode_1.Timeout
        except struct.error:
            # packing issue
            responseCode = DlisWrapperResponseCode_1.Failure
        except Exception:
            # catch‐all for anything else
            responseCode = DlisWrapper.DlisWrapperResponseCode_1.Unknown

        finally:

            #t8 = time.time()

            response.TraceId = trace_id
            response.ResponseCode = responseCode
            responsedata = DlisWrapper.Marshal(response)

            #timing_info['final_serialization'] = time.time() - t8

            #url_length = len(surl)
            #input_size_bytes = len(data)
            #headers_bytes = len(headers_bytes) # in bytes
            #headers_dict_len = len(headers_dict)  # number of keys

            #timing_str = ",".join(
            #    f"{step}={round(duration * 1000, 3)}ms"
            #    for step, duration in timing_info.items()
            #)
            #timing_str += (
            #    f",url_length={url_length}"
            #    f",input_size={input_size_bytes}B"
            #    f",headers_bytes_size={headers_bytes}B"
            #    f",headers_dict_len={headers_dict_len}"
            #)

            #response.IndexId = timing_str
            #responsedata = DlisWrapper.Marshal(response)
            
            #this step is to marshal the time info collected into the final result, if we remove the time collection part after debugging, we don't need to marshal again.
            #response.IndexId = timing_str
            #responsedata = DlisWrapper.Marshal(response)
            
            return responsedata

    def deserialize_batch(self, data):
        try:
            # Attempt to deserialize the next batch from the binary data
            batch = pickle.loads(data)
            
            # Check if batch shape is correct
            if batch.shape != (214,):
                raise ValueError("Invalid batch shape. Expected (214,), got {}".format(batch.shape))
            
            # Remove the serialized batch from the original data
            serialized_batch = pickle.dumps(batch)
            remaining_data = data[len(serialized_batch):]

            return batch, remaining_data
        except Exception as e:
            raise ValueError(f"Error in deserializing batch: {e}")

    
    # batch binary version of Eval
    # data is a list of python class "bytes"
    # responses must be a list of bytes, where the order is the same as the input
    def EvalBatchBinary(self, data_list):
        responses = []
        for i in range(0, len(data_list)):
            responses.append(data_list[i])
        return responses
        
    # If your model expects data updates, this method will be called when a fresh data
    # set has been downloaded to the machine.  Each path represents a whole directory
    # worth of downloaded data (same convention as the static ModelDataPath fetched in the Init()).
    def OnDataUpdate(self, updated_paths):
        print('Got a fresh set of updated data')
        updated_dirs = utils.get_named_directories(updated_paths)
        for namedpath in updated_dirs:
              print("Updated data labled {name} is loaded in {directory}".format(name= namedpath.name, directory=namedpath.path))

        # Load and swap in your updated data here.
