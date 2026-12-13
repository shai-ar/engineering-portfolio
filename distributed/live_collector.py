"""Internal UDP receiver for synthetic structured spans; best effort only."""
import json
import re
import socket
from collections import deque

def decode(payload):
    if len(payload)>4096:
        return None
    try:
        record=json.loads(payload)
        if not isinstance(record,dict):
            return None
        if not re.fullmatch(r"[0-9a-f]{32}",record["trace_id"]):
            return None
        if not re.fullmatch(r"[0-9a-f]{16}",record["span_id"]):
            return None
        parent=record["parent_id"]
        if parent is not None and not re.fullmatch(r"[0-9a-f]{16}",parent):
            return None
        if record["name"] not in ("http.request","projection.commit"):
            return None
        if record["status"] not in ("ok","error"):
            return None
        for key in ("start_ns","duration_ns"):
            if type(record[key]) is not int or not 0<=record[key]<2**63:
                return None
        return {key:record[key] for key in ("trace_id","span_id","parent_id","name","status","start_ns","duration_ns")}
    except (ValueError,TypeError,KeyError):
        return None

def run():
    recent=deque(maxlen=4096)
    with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as receiver:
        receiver.bind(("0.0.0.0",4319))
        while True:
            payload,_=receiver.recvfrom(4097)
            record=decode(payload)
            if record is not None:
                recent.append(record)
                print("span="+json.dumps(record,separators=(",",":")),flush=True)

if __name__=="__main__":
    run()
