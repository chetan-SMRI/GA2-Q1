from fastapi import FastAPI, Request, Query
from fastapi.responses import JSONResponse, Response
import time
import uuid

app = FastAPI()

EMAIL = "24f2008500@ds.study.iitm.ac.in"
ALLOWED_ORIGIN = "https://dash-rddrku.example.com"


@app.middleware("http")
async def add_headers_and_cors(request: Request, call_next):
    start = time.time()
    request_id = str(uuid.uuid4())

    origin = request.headers.get("origin")

    # Handle CORS preflight manually
    if request.method == "OPTIONS":
        response = Response(status_code=204)

        if origin == ALLOWED_ORIGIN:
            response.headers["Access-Control-Allow-Origin"] = ALLOWED_ORIGIN
            response.headers["Access-Control-Allow-Methods"] = "GET, OPTIONS"
            response.headers["Access-Control-Allow-Headers"] = "Content-Type"

        process_time = time.time() - start
        response.headers["X-Request-ID"] = request_id
        response.headers["X-Process-Time"] = f"{process_time:.6f}"
        return response

    response = await call_next(request)

    # Add CORS only for allowed origin
    if origin == ALLOWED_ORIGIN:
        response.headers["Access-Control-Allow-Origin"] = ALLOWED_ORIGIN

    process_time = time.time() - start
    response.headers["X-Request-ID"] = request_id
    response.headers["X-Process-Time"] = f"{process_time:.6f}"

    return response


@app.get("/")
def home():
    return {"message": "Stats API is running"}


@app.get("/stats")
def stats(values: str = Query(...)):
    nums = [int(x.strip()) for x in values.split(",") if x.strip()]

    count = len(nums)
    total = sum(nums)

    return {
        "email": EMAIL,
        "count": count,
        "sum": total,
        "min": min(nums),
        "max": max(nums),
        "mean": total / count
    }
