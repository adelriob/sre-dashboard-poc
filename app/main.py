import random
import time

from fastapi import FastAPI, HTTPException, Request, Response
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest

app = FastAPI(title="Payments Service PoC", version="1.0.0")

REQUESTS_TOTAL = Counter(
    "http_requests_total",
    "Total HTTP requests",
    ["method", "endpoint", "status"],
)

REQUEST_DURATION_SECONDS = Histogram(
    "http_request_duration_seconds",
    "HTTP request duration in seconds",
    ["method", "endpoint", "status"],
    buckets=(0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5),
)


@app.middleware("http")
async def metrics_middleware(request: Request, call_next):
    start = time.perf_counter()
    method = request.method
    endpoint = request.url.path
    status_code = "500"

    try:
        response = await call_next(request)
        status_code = str(response.status_code)
        return response
    except Exception:
        status_code = "500"
        raise
    finally:
        elapsed = time.perf_counter() - start
        REQUESTS_TOTAL.labels(method=method, endpoint=endpoint, status=status_code).inc()
        REQUEST_DURATION_SECONDS.labels(
            method=method,
            endpoint=endpoint,
            status=status_code,
        ).observe(elapsed)


@app.post("/pay")
async def pay():
    outcome = random.random()

    if outcome < 0.01:
        time.sleep(1.15)
        raise HTTPException(status_code=504, detail="Payment timeout")

    if outcome < 0.06:
        latency = random.uniform(0.05, 0.5)
        time.sleep(latency)
        raise HTTPException(status_code=500, detail="Payment processing error")

    latency = random.uniform(0.05, 0.5)
    time.sleep(latency)
    return {"status": "approved", "processing_ms": round(latency * 1000, 2)}


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.get("/metrics")
async def metrics():
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=8000)