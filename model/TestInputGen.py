import Multimedia_Dlis_DlisWrapper as mod

# Create an instance of DlisWrapperRequestParameter_1
param1 = mod.DlisWrapperRequestParameter_1()
param2 = mod.DlisWrapperRequestParameter_1()
request = mod.DlisWrapperRequest_1()

# Set the required blob field "Value" (as a bytes object)
param1.Value = b"example binary data1"
param2.Value = b"example binary data2"

request.TraceId = "TraceId123"
request.TenantId = "TenantId456"
request.IndexId ="IndexId789"
request.InputParameters['header1'] = param1
request.InputParameters['header2'] = param2
# Serialize the instance to binary data
data = mod.Serialize(request)

# Create a new instance and deserialize the data into it
new_param = mod.DlisWrapperRequest_1()
mod.Deserialize(data, new_param)

# Print the value (should output: b'example binary data')
print(new_param.TraceId)
print(new_param.TenantId)
print(new_param.IndexId)
print(new_param.InputParameters['header1'].Value)
print(new_param.InputParameters['header2'].Value)


responseCode = mod.DlisWrapperResponseCode_1()
response = mod.DlisWrapperResponse_1()

responseCode = mod.DlisWrapperResponseCode_1.Success
response.TraceId = "TraceId321"
response.TenantId = "TenantId654"
response.IndexId = "IndexId987"
response.OutputParameters['output1'] = b"example binary data3"
response.ResponseCode = responseCode

print(response.TraceId)
print(response.TenantId)
print(response.IndexId)
print(response.OutputParameters['output1'])
print(response.ResponseCode)