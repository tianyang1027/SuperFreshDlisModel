import struct
import pickle
from DlisWrapperSchema import (
    DlisWrapperRequest_1,
    DlisWrapperRequestParameter_1,
    DlisWrapperResponse_1,
    DlisWrapperResponseCode_1
)


def marshal_request(request):
    # Marshal strings as length-prefixed binary data
    data = b""
    data += struct.pack(f"<I{len(request.TraceId)}s", len(request.TraceId), request.TraceId.encode())
    data += struct.pack(f"<I{len(request.TenantId)}s", len(request.TenantId), request.TenantId.encode())
    data += struct.pack(f"<I{len(request.IndexId)}s", len(request.IndexId), request.IndexId.encode())
    
    # Marshal map of InputParameters
    data += struct.pack("<I", len(request.InputParameters))
    for key, value in request.InputParameters.items():
        data += struct.pack(f"<I{len(key)}s", len(key), key.encode())
        marshalled_value = pickle.dumps(value.Value)
        data += struct.pack("<I", len(marshalled_value))
        data += marshalled_value

    # Marshal set of RequestedOutputs
    data += struct.pack("<I", len(request.RequestedOutputs))
    for output in request.RequestedOutputs:
        data += struct.pack(f"<I{len(output)}s", len(output), output.encode())

    return data


def unmarshal_request(data):
    offset = 0

    # Create an empty instance of the request object
    request = DlisWrapperRequest_1()

    # Unmarshal TraceId
    length = struct.unpack_from("<I", data, offset)[0]
    offset += 4
    request.TraceId = data[offset:offset + length].decode()
    offset += length

    # Unmarshal TenantId
    length = struct.unpack_from("<I", data, offset)[0]
    offset += 4
    request.TenantId = data[offset:offset + length].decode()
    offset += length

    # Unmarshal IndexId
    length = struct.unpack_from("<I", data, offset)[0]
    offset += 4
    request.IndexId = data[offset:offset + length].decode()
    offset += length

    # Unmarshal InputParameters
    map_size = struct.unpack_from("<I", data, offset)[0]
    offset += 4
    request.InputParameters = {}
    for _ in range(map_size):
        key_length = struct.unpack_from("<I", data, offset)[0]
        offset += 4
        key = data[offset:offset + key_length].decode()
        offset += key_length

        value_length = struct.unpack_from("<I", data, offset)[0]
        offset += 4
        value = data[offset:offset + value_length]
        request.InputParameters[key] = DlisWrapperRequestParameter_1(pickle.loads(value))
        offset += value_length

    # Unmarshal RequestedOutputs
    set_size = struct.unpack_from("<I", data, offset)[0]
    offset += 4
    request.RequestedOutputs = set()
    for _ in range(set_size):
        output_length = struct.unpack_from("<I", data, offset)[0]
        offset += 4
        output = data[offset:offset + output_length].decode()
        request.RequestedOutputs.add(output)
        offset += output_length

    return request


# ----------------------------------------
# 🚀 Create and Save Instance to File
# ----------------------------------------

def create_and_save_request(file_path):
    # Create an instance of the request
    request = DlisWrapperRequest_1(
        TraceId="ABC123",
        TenantId="Tenant-01",
        IndexId="Index-001",
        InputParameters={
            "param1": DlisWrapperRequestParameter_1(Value=b"Example binary data"),
            "param2": DlisWrapperRequestParameter_1(Value=b"Another example")
        },
        RequestedOutputs={"Output1", "Output2"}
    )

    # Marshal to binary data
    binary_data = marshal_request(request)

    # Write to a binary file
    with open(file_path, "wb") as f:
        f.write(binary_data)
    
    print(f"DLIS Request saved to {file_path}")

# ----------------------------------------
# ✅ Save to a Binary File
# ----------------------------------------

# Set the file path
file_path = "dlis_request.bin"

# Generate and save the request
create_and_save_request(file_path)

# ----------------------------------------
# ✅ Read and Unmarshal
# ----------------------------------------

def read_and_unmarshal(file_path):
    with open(file_path, "rb") as f:
        binary_data = f.read()
    
    # Unmarshal data
    request = unmarshal_request(binary_data)

    # Print values to confirm successful deserialization
    print("\nDeserialized Data:")
    print(f"TraceId: {request.TraceId}")
    print(f"TenantId: {request.TenantId}")
    print(f"IndexId: {request.IndexId}")
    for key, value in request.InputParameters.items():
        print(f"InputParameter[{key}]: {value.Value}")
    print(f"RequestedOutputs: {request.RequestedOutputs}")

# Read and verify
read_and_unmarshal(file_path)
