import os, secrets, json
from fastapi import FastAPI, Header, HTTPException, Request
from pydantic import BaseModel, Field
import psycopg
import httpx

app=FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
def db():
    return psycopg.connect(os.environ["DATABASE_URL"],connect_timeout=5)
def tenant(auth):
    if secrets.compare_digest(os.environ["TOKEN_A"], os.environ["TOKEN_B"]):
        raise HTTPException(503,"invalid identity configuration")
    for name in ("a","b"):
        token=os.environ["TOKEN_"+name.upper()]
        if len(token)>=32 and secrets.compare_digest(auth or "", "Bearer "+token):
            return name
    raise HTTPException(401,"unauthorized")
class Order(BaseModel):
    id: str=Field(min_length=1,max_length=128)
    amount: int=Field(gt=0,le=10**12,strict=True)
@app.get("/health")
def health():
    with db() as c:
        c.execute("SELECT 1")
    return {"ok":True}
@app.post("/orders")
def submit(order:Order,request:Request,authorization:str=Header(default="")):
    t=tenant(authorization)
    with db() as c:
        row=c.execute("INSERT INTO orders VALUES (%s,%s,%s) ON CONFLICT DO NOTHING RETURNING id",(t,order.id,order.amount)).fetchone()
        if row:
            c.execute("INSERT INTO outbox(tenant,id,trace_id,parent_span_id) VALUES (%s,%s,%s,%s)",(t,order.id,request.state.trace_id,request.state.span_id))
        elif c.execute("SELECT amount FROM orders WHERE tenant=%s AND id=%s",(t,order.id)).fetchone()[0]!=order.amount:
            raise HTTPException(409,"conflicting replay")
    return {"created":bool(row)}
@app.get("/report")
def report(authorization:str=Header(default="")):
    t=tenant(authorization)
    with db() as c:
        row=c.execute("SELECT count(*),count(p.id),coalesce(sum(p.amount),0) FROM orders o LEFT JOIN processed p ON o.tenant=p.tenant AND o.id=p.id WHERE o.tenant=%s",(t,)).fetchone()
    return dict(orders=row[0],processed=row[1],revenue_minor=int(row[2]))
@app.post("/investigate")
def investigate(authorization:str=Header(default="")):
    evidence=report(authorization)
    try:
        with httpx.Client(timeout=60,trust_env=False) as client:
            response=client.post("http://ollama:11434/api/chat",json={"model":os.environ["MODEL"],"stream":False,"messages":[{"role":"system","content":"Summarize synthetic reconciliation counts. No actions or tools."},{"role":"user","content":json.dumps(evidence)}],"options":{"num_predict":128}})
            response.raise_for_status()
            summary=response.json()["message"]["content"]
            if not isinstance(summary,str) or not summary.strip():
                raise ValueError("invalid model response")
            summary=summary[:2000]
    except (httpx.HTTPError,KeyError,ValueError,TypeError):
        raise HTTPException(503,"model unavailable") from None
    return {"evidence":evidence,"advisory":summary,"action_authorized":False}

from fastapi.responses import PlainTextResponse
from distributed.telemetry import metrics, observe
app.middleware("http")(observe)
@app.get("/metrics",response_class=PlainTextResponse)
def metrics_endpoint(authorization:str=Header(default="")):
    token=os.environ.get('METRICS_TOKEN','')
    if len(token)<32 or any(secrets.compare_digest(token,os.environ.get(key,'')) for key in ('TOKEN_A','TOKEN_B')):
        raise HTTPException(503,'metrics unavailable')
    if not secrets.compare_digest(authorization,'Bearer '+token):
        raise HTTPException(401,'unauthorized')
    return metrics.render()
