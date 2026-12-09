import os,time,uuid,json
from concurrent.futures import ThreadPoolExecutor
import httpx
base="http://127.0.0.1:8000"
a={"Authorization":"Bearer "+os.environ["TOKEN_A"]}
b={"Authorization":"Bearer "+os.environ["TOKEN_B"]}
with httpx.Client(timeout=5) as c:
    for _ in range(60):
        try:
            if c.get(base+"/health").status_code==200: break
        except httpx.HTTPError: pass
        time.sleep(1)
    assert c.get(base+"/report").status_code==401
    before=c.get(base+"/report",headers=a).json()
    other=c.get(base+"/report",headers=b).json()
    key=uuid.uuid4().hex
    payload={"id":key,"amount":25}
    assert c.post(base+"/orders",headers=a,json=payload).json()["created"]
    assert not c.post(base+"/orders",headers=a,json=payload).json()["created"]
    assert c.post(base+"/orders",headers=a,json=dict(payload,amount=26)).status_code==409
    def send(i):
        start=time.perf_counter()
        r=httpx.post(base+"/orders",headers=a,json={"id":key+str(i),"amount":25},timeout=10)
        r.raise_for_status()
        return (time.perf_counter()-start)*1000
    start=time.perf_counter()
    with ThreadPoolExecutor(max_workers=8) as pool:
        timings=sorted(pool.map(send,range(40)))
    elapsed=time.perf_counter()-start
    for _ in range(120):
        after=c.get(base+"/report",headers=a).json()
        if after["processed"]==before["processed"]+41: break
        time.sleep(.5)
    assert after["orders"]==before["orders"]+41
    assert after["processed"]==before["processed"]+41
    assert after["revenue_minor"]==before["revenue_minor"]+1025
    assert c.get(base+"/report",headers=b).json()==other
    print(json.dumps({"requests":40,"concurrency":8,"p95_ms":timings[37],"submission_rps":40/elapsed,"report":after}))
    if os.getenv("LIVE_MODEL")=="1":
        r=c.post(base+"/investigate",headers=a,timeout=90)
        r.raise_for_status()
        assert r.json()["action_authorized"] is False
        assert r.json()["advisory"]
