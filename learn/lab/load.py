"""Small closed-loop test driver for a lab endpoint you control."""
import argparse, json, math, time, urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
p = argparse.ArgumentParser()
p.add_argument("--url", default="http://localhost:8080/predict")
p.add_argument("--requests", type=int, default=200)
p.add_argument("--workers", type=int, default=8)
a = p.parse_args()
if not (1 <= a.workers <= 32 and 1 <= a.requests <= 10000):
    p.error("Use 1–32 workers and 1–10000 requests")
def send(_):
    start = time.perf_counter()
    try:
        req = urllib.request.Request(a.url, data=b'{"measurements":[6.1,3.0,4.9,1.8]}',
                                     headers={"Content-Type":"application/json"})
        with urllib.request.urlopen(req, timeout=5) as response:
            result = json.load(response)
        return time.perf_counter()-start, (result["pod"],result["version"],result["species"])
    except Exception as e:
        return None, str(e)
start = time.perf_counter()
with ThreadPoolExecutor(max_workers=a.workers) as pool:
    records = list(pool.map(send, range(a.requests)))
elapsed = time.perf_counter()-start
times = sorted(t for t,_ in records if t is not None)
print(Counter(k for _,k in records))
print("errors",len(records)-len(times),"successful requests/s",round(len(times)/elapsed,1))
if times:
    print("success p95 ms",round(times[math.ceil(.95*len(times))-1]*1000,2))
if len(times)!=len(records):
    raise SystemExit(1)
