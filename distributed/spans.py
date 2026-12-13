"""Local structured tracing; no external collector or SDK required."""
import json
import logging
import re
import time
import uuid
from contextlib import contextmanager

logger = logging.getLogger("portfolio.spans")
logger.setLevel(logging.INFO)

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
        logger.info("span=%s", json.dumps({
            "name": name, "trace_id": trace_id, "span_id": span_id,
            "parent_id": parent_id, "start_ns": start,
            "duration_ns": time.monotonic_ns()-clock, "status": status
        }, separators=(",", ":")))
