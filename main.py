from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware

import uuid
import time

EMAIL = "24f3002795@ds.study.iitm.ac.in"

RATE_LIMIT = 12
WINDOW = 10

ALLOWED_ORIGINS = [
    "https://app-bze793.example.com",

    # Needed for the exam page
    "https://exam.sanand.workers.dev",
    "https://tds.s-anand.net",
]

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_methods=["*"],
    allow_headers=["*"],
)

client_requests = {}


# ------------------------
# Request Context Middleware
# ------------------------

@app.middleware("http")
async def request_context(request: Request, call_next):

    rid = request.headers.get("X-Request-ID")

    if not rid:
        rid = str(uuid.uuid4())

    request.state.request_id = rid

    response = await call_next(request)

    response.headers["X-Request-ID"] = rid

    return response


# ------------------------
# Rate Limiter Middleware
# ------------------------

@app.middleware("http")
async def rate_limit(request: Request, call_next):

    client = request.headers.get("X-Client-Id", "default")

    now = time.time()

    if client not in client_requests:
        client_requests[client] = []

    client_requests[client] = [
        t for t in client_requests[client]
        if now - t < WINDOW
    ]

    if len(client_requests[client]) >= RATE_LIMIT:

        return JSONResponse(
            status_code=429,
            content={
                "detail": "Rate limit exceeded"
            }
        )

    client_requests[client].append(now)

    return await call_next(request)


# ------------------------
# Endpoint
# ------------------------

@app.get("/ping")
def ping(request: Request):

    return {
        "email": EMAIL,
        "request_id": request.state.request_id
    }