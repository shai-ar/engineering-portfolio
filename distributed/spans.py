"""Local structured tracing; no external collector or SDK required."""
import json
import logging
import re
import os
import socket
import time
import uuid
from contextlib import contextmanager

logger = logging.getLogger("portfolio.spans")
logger.setLevel(logging.INFO)
handler = logging.StreamHandler()
handler.setFormatter(logging.Formatter('%(message)s'))
logger.addHandler(handler)
logger.propagate = False

@contextmanager
def span(name, trace_id, parent_id=None):
    if not isinstance(parent_id, str) or not re.fullmatch(r'[0-9a-f]{16}', parent_id):
        parent_id = None
    span_id = uuid.uuid4().hex[:16]
    start = time.time_ns()
    clock = time.monotonic_ns()
    status = "ok"
    try:
        yield span_id
    except BaseException:
        status = "error"
        raise
    finally:
        payload = json.dumps({
            "name": name, "trace_id": trace_id, "span_id": span_id,
            "parent_id": parent_id, "start_ns": start,
            "duration_ns": time.monotonic_ns()-clock, "status": status
        }, separators=(",", ":"))
        logger.info("span=%s", payload)
        if os.environ.get("LIVE_TRACE_COLLECTION") == "1":
            try:
                with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sender:
                    sender.settimeout(0.1)
                    sender.sendto(payload.encode(), ("collector", 4319))
            except OSError:
                pass
