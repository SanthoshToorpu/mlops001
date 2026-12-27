"""Local classroom demo. No public ingress, customer payloads or credentials."""
import json, os, socket, time, uuid
from contextlib import asynccontextmanager
import joblib
from fastapi import FastAPI, Response
from pydantic import BaseModel, Field, FiniteFloat
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import ConsoleSpanExporter, SimpleSpanProcessor
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor

provider = TracerProvider()
if os.getenv("SHOW_SPANS") == "1":
    provider.add_span_processor(SimpleSpanProcessor(ConsoleSpanExporter()))
trace.set_tracer_provider(provider)
tracer = trace.get_tracer("iris")
pod = socket.gethostname()
count = Counter("iris_predictions", "Successful predictions", ["version"])
latency = Histogram("iris_inference_seconds", "Model call only")
bundle = None

@asynccontextmanager
async def lifespan(app):
    global bundle
    v, model, names = joblib.load("iris.joblib")
    model.predict([[6.1, 3.0, 4.9, 1.8]])
    bundle = v, model, names
    yield
    bundle = None

app = FastAPI(lifespan=lifespan)
FastAPIInstrumentor.instrument_app(app, excluded_urls="live,ready,metrics")

class Flower(BaseModel):
    measurements: list[FiniteFloat] = Field(min_length=4, max_length=4)

@app.get("/live")
def live():
    return {"alive": True}

@app.get("/ready")
def ready():
    return Response(status_code=200 if bundle else 503)

@app.get("/metrics")
def metrics():
    return Response(generate_latest(), headers={"Content-Type": CONTENT_TYPE_LATEST})

@app.post("/predict")
def predict(flower: Flower):
    version, model, names = bundle
    request_id = uuid.uuid4().hex
    with tracer.start_as_current_span("iris.predict") as span:
        span.set_attribute("model.version", version)
        span.set_attribute("request.id", request_id)
        with latency.time():
            species = names[int(model.predict([flower.measurements])[0])]
        count.labels(version).inc()
        result = dict(species=species, version=version, pod=pod, request_id=request_id)
        # Synthetic Iris results only. Operational log, not a durable audit ledger.
        print(json.dumps(dict(result, time=time.time(), trace_id=format(
            span.get_span_context().trace_id, "032x"))), flush=True)
        return result
