"""Low-cardinality HTTP metrics and generated request correlation IDs."""
import logging
import time
import uuid
import re
from distributed.spans import span

def valid_trace(value):
    return isinstance(value,str) and re.fullmatch(r'[0-9a-f]{32}',value) is not None

from threading import Lock

class Metrics:
    def __init__(self):
        self.lock=Lock()
        self.counts={}
        self.seconds={}
    def record(self,method,route,status,elapsed):
        key=(method if method in ('GET','POST') else 'OTHER',route if route in ('/health','/orders','/report','/investigate','/metrics') else 'other',str(status//100)+'xx')
        with self.lock:
            self.counts[key]=self.counts.get(key,0)+1
            self.seconds[key]=self.seconds.get(key,0)+elapsed
    def render(self):
        lines=['# TYPE portfolio_http_requests_total counter','# TYPE portfolio_http_duration_seconds_total counter']
        with self.lock:
            for key,count in sorted(self.counts.items()):
                labels='method="%s",route="%s",status="%s"'%key
                lines.append('portfolio_http_requests_total{'+labels+'} '+str(count))
                lines.append('portfolio_http_duration_seconds_total{'+labels+'} '+str(self.seconds[key]))
        return '\n'.join(lines)+'\n'

metrics=Metrics()
logger=logging.getLogger('portfolio.http')
async def observe(request,call_next):
    request_id=uuid.uuid4().hex
    request.state.trace_id=request_id
    start=time.monotonic()
    status=500
    try:
        with span('http.request',request_id) as root:
            request.state.span_id=root
            response=await call_next(request)
        status=response.status_code
        response.headers['X-Request-ID']=request_id
        return response
    finally:
        elapsed=time.monotonic()-start
        metrics.record(request.method,request.url.path,status,elapsed)
        logger.info('request_id=%s status=%s duration_seconds=%.6f',request_id,status,elapsed)
