"""Local smoke test. No cluster or Docker required."""
from pathlib import Path
import os, sys, subprocess, tempfile, shutil, time, urllib.request, urllib.error, json, socket
with tempfile.TemporaryDirectory() as work:
    for code in ("api.py","export.py","load.py"):
        shutil.copy(Path(__file__).with_name(code),work)
    for version,label in [("v1","virginica"),("v2","versicolor")]:
        subprocess.run([sys.executable,"export.py",version],cwd=work,check=True)
        with socket.socket() as sock:
            sock.bind(("127.0.0.1",0))
            port=sock.getsockname()[1]
        url="http://127.0.0.1:"+str(port)
        with tempfile.TemporaryFile() as trace:
            proc=subprocess.Popen([sys.executable,"-m","uvicorn","api:app","--port",str(port),"--no-access-log"],cwd=work,stdout=trace,env=dict(os.environ,SHOW_SPANS="1"))
            try:
                for _ in range(60):
                    if proc.poll() is not None: raise RuntimeError("API exited")
                    try:
                        urllib.request.urlopen(url+"/ready",timeout=1).close()
                        break
                    except OSError:time.sleep(.2)
                def call(row):
                    req=urllib.request.Request(url+"/predict",data=json.dumps({"measurements":row}).encode(),headers={"Content-Type":"application/json"})
                    return json.load(urllib.request.urlopen(req,timeout=5))
                assert call([6.1,3,4.9,1.8])["species"]==label
                try:
                    call([1])
                    raise AssertionError("accepted invalid request")
                except urllib.error.HTTPError as err: assert err.code==422
                subprocess.run([sys.executable,"load.py","--url",url+"/predict","--requests","40","--workers","8"],cwd=work,check=True)
                assert b"iris_predictions_total" in urllib.request.urlopen(url+"/metrics").read()
                trace.seek(0)
                assert b"iris.predict" in trace.read()
            finally:
                proc.terminate()
                proc.wait(timeout=10)
