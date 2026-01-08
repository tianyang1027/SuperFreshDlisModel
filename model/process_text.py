import json
import base64
import zlib
import msgpack

def decode_blob(b64_str: str):
    # 1) Trim whitespace/newlines
    b64 = b64_str.strip()
    # 2) Auto-pad if padding is missing
    b64 += "=" * ((4 - len(b64) % 4) % 4)
    # 3) Base64-decode
    raw = base64.b64decode(b64)
    # 4) Try zlib-decompress (if it was compressed)
    try:
        raw = zlib.decompress(raw)
    except zlib.error:
        pass
    # 5) Unpack MessagePack, leaving binary fields as bytes
    return msgpack.unpackb(raw, strict_map_key=False, raw=True)

input_path = "data.jsonl"      # ← your file, one JSON object per line
fields_to_decode = ["inputCoreFeatures", "webPageFeatures"]

decoded = []
with open(input_path, encoding="utf-8") as f:
    for lineno, line in enumerate(f, 1):
        line = line.strip()
        if not line:
            continue
        # Parse JSON record
        try:
            rec = json.loads(line)
        except json.JSONDecodeError as e:
            print(f"Line {lineno}: JSON error: {e}")
            continue

        # Decode each of the target fields
        for key in fields_to_decode:
            blob = rec.get(key)
            if not blob:
                continue
            try:
                rec[f"{key}_decoded"] = decode_blob(blob)
            except Exception as e:
                print(f"Line {lineno} [{key}]: decode error: {e}")

        decoded.append(rec)

print(f"Decoded {len(decoded)} records.")
# Example: inspect the first record
if decoded:
    import pprint
    pprint.pprint(decoded[0])
