"""
Owner: isst
Please implement your own ModelImp
"""
import os
import utils
from utils import NamedPath

import io
import torch
import numpy as np
from PIL import Image
from transformers import AutoModelForCausalLM, AutoProcessor
import IU as iua
import DlisWrapper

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
        self.model_dir = os.path.join(os.path.dirname(os.path.realpath(self.model_path)), "model")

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

        print('loading model...')
        self.device = "cuda:0" if torch.cuda.is_available() else "cpu"
        self.torch_dtype = torch.float16 if torch.cuda.is_available() else torch.float32
        print(f'Device: {self.device}, Torch Dtype: {self.torch_dtype}')

        self.model = AutoModelForCausalLM.from_pretrained('microsoft/Florence-2-base-ft', torch_dtype=self.torch_dtype, trust_remote_code=True).to(self.device)
        self.processor = AutoProcessor.from_pretrained("microsoft/Florence-2-base-ft", trust_remote_code=True)
        self.task_prompt = '<OD>'

        ## Threshold setting
        self.block_category_list = ['woman', 'man', 'person', 'arm', 'beard', 'body', 'ear', 'eye', 'face', 'foot', 'hair', 'hand', 'head', 'leg', 'mouth', 'nose', 'female', 'male']
        self.min_bbox_size = 0.005
        self.max_bbox_size = 0.9
        self.hotspot_dist_threshold = 0.05
        self.topk = 5

        # Load your model here
        print('model loaded.')

    ## inference
    def run_example(self, image, text_input=None):
        if text_input is None:
            prompt = self.task_prompt
        else:
            prompt = self.task_prompt + text_input

        inputs = self.processor(text=prompt, images=image, return_tensors="pt").to(self.device, self.torch_dtype)

        generated_ids = self.model.generate(
            input_ids=inputs["input_ids"],
            pixel_values=inputs["pixel_values"],
            max_new_tokens=1024,
            do_sample=False,
            num_beams=3
        )

        generated_text = self.processor.batch_decode(generated_ids, skip_special_tokens=False)[0]
        parsed_answer = self.processor.post_process_generation(generated_text, task="<OD>", image_size=(image.width, image.height))

        return parsed_answer

    def filter_results(self, results, image_area = 1.0):
        filtered_bbox = []
        for idx, (bbox_data, label) in enumerate(zip(results['bboxes'], results['labels'])):
            ## check block list
            is_blocked_category = False
            for word in label.split(' '):
                if word in self.block_category_list:
                    is_blocked_category = True
                    break
            if is_blocked_category:
                continue
            
            ## check bbox size
            bbox_size = (bbox_data[2]-bbox_data[0])*(bbox_data[3]-bbox_data[1])/image_area
            if bbox_size < self.min_bbox_size or bbox_size > self.max_bbox_size:
                continue

            filtered_bbox.append((idx, bbox_size))

        ## topk sorted by area
        topk_bbox = sorted(filtered_bbox, key=lambda x: x[1], reverse=True)[:self.topk]

        ## filtered results
        filtered_results = {'bboxes': [results['bboxes'][idx] for idx, _ in topk_bbox], 'labels': [results['labels'][idx] for idx, _ in topk_bbox]}
        return filtered_results

    # string version of Eval
    # data is a string
    def Eval(self, data):
        # Implement your string evaluation here
        return self.EvalBinary(data)

    # batch string version of Eval
    # data_list is a list of strings
    # response must be a list of strings, where the order is the same as the input,
    # example:
    #   input: ["request1", "request2"]
    #   output: ["response1", "response2"]
    def EvalBatch(self, data_list):
        responses = []
        for i in range(0, len(data_list)):
            responses.append(self.EvalBinary(data_list[i]))
        return responses

    # binary version of Eval
    # data is python class "bytes"
    def EvalBinary(self, input_marshalled):
        # Implement your binary evaluation here
        dlis_input = DlisWrapper.DlisWrapperRequest_1()
        DlisWrapper.Unmarshal(input_marshalled, dlis_input)
        
        print(f"Received input for TraceID={dlis_input.TraceId}")

        input_dict = {inputParameters.key(): inputParameters.data()
                      for inputParameters in dlis_input.InputParameters}
        
        image = Image.open(io.BytesIO(input_dict['ImageStream'].Value)).convert('RGB')
        parsed_answer = self.run_example(image)
        results = parsed_answer[self.task_prompt]
        results = self.filter_results(results, image.width*image.height)

        ## wrap od results
        od_response = iua.ObjectDetectionResponse_2()
        bbox_area = []
        for bbox_data, label in zip(results['bboxes'], results['labels']):

            od_result = iua.ObjectDetectionResult_2()

            bbox = iua.NormalizedRectangle_1()
            bbox.Left, bbox.Top, bbox.Right, bbox.Bottom = bbox_data[0]/image.width, bbox_data[1]/image.height, bbox_data[2]/image.width, bbox_data[3]/image.height
            od_result.BoundingBox = bbox

            area = (bbox.Right-bbox.Left)*(bbox.Bottom-bbox.Top)
            bbox_area.append(area)

            hotspot = iua.NormalizedPoint_1()
            hotspot.x, hotspot.y = (bbox.Left + bbox.Right)/2, (bbox.Top + bbox.Bottom)/2
            od_result.HotSpot = hotspot

            record = iua.CategoryTriggeringRecord_1()
            record.Name = label
            record.Confidence = 1.0
            record.HighPrecisionFlag = True
            record.HighRecallFlag = True 
            od_result.Categories.append(record)

            od_result.TaxonomyVersion = 'FlorenceV2BaseFT'

            od_response.DetectionResults.append(od_result)

        if len(bbox_area)>0:
            bbox_id = np.argmax(bbox_area).item()
            od_response.DetectionResults[bbox_id].DominantObjectFlag = True

        od_response = iua.Marshal(od_response)

        output = DlisWrapper.DlisWrapperResponse_1()
        output.TraceId = dlis_input.TraceId
        output.TenantId = dlis_input.TenantId
        output.IndexId = dlis_input.IndexId
        output.OutputParameters['ObjectDetAnnotations_BondSerialized'] = od_response
        output.ResponseCode = DlisWrapper.DlisWrapperResponseCode_1.Success

        print(f"Finished processing successfully, TraceId={dlis_input.TraceId}")

        return DlisWrapper.Marshal(output)

    # batch binary version of Eval
    # data is a list of python class "bytes"
    # responses must be a list of bytes, where the order is the same as the input
    def EvalBatchBinary(self, data_list):
        responses = []
        for i in range(0, len(data_list)):
            responses.append(self.EvalBinary(data_list[i]))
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

def construct_request_data(image_bytes):
    image_stream = DlisWrapper.DlisWrapperRequestParameter_1()
    image_stream.Value = image_bytes

    dlis_input = DlisWrapper.DlisWrapperRequest_1()
    dlis_input.TraceId = 'traceid_123'
    dlis_input.TenantId = 'tenantid_456'
    dlis_input.IndexId = 'indexid_789'
    dlis_input.InputParameters = {'ImageStream': image_stream}
    # dlis_input.RequestedOutputs = {'ImageUnderstanding.ObjectDetectionResponse_2'}

    dlis_input_marshalled = DlisWrapper.Marshal(dlis_input)
    return dlis_input_marshalled

def deconstruct_response_data(marshalled_response):
    response = DlisWrapper.DlisWrapperResponse_1()
    DlisWrapper.Unmarshal(marshalled_response, response)
    response_dict = {outputParameters.key(): outputParameters.data() for outputParameters in response.OutputParameters}
    od_response = iua.ObjectDetectionResponse_2()
    iua.Unmarshal(response_dict['ObjectDetAnnotations_BondSerialized'], od_response)
    results = []
    for od_result in od_response.DetectionResults:
        hotspot = od_result.HotSpot
        bbox = od_result.BoundingBox
        category_name = od_result.Categories[0].Name
        category_confidence = od_result.Categories[0].Confidence
        area = (bbox.Bottom - bbox.Top) * (bbox.Right - bbox.Left)
        results.append(((hotspot.x, hotspot.y), (bbox.Left, bbox.Top, bbox.Right, bbox.Bottom), category_name, category_confidence, area))
    return results

if __name__ == '__main__':

    model = ModelImp()

    test_image = '/home/dony/data/images/Taylor Swift.JPG' # IMG_5800.jpeg
    with open(test_image, 'rb') as fid:
        image_bytes = fid.read()

    request_data = construct_request_data(image_bytes)   

    response_data = model.EvalBinary(request_data)

    results = deconstruct_response_data(response_data)

    for result in results:
        print(result)   