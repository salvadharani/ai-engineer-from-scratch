# Weeks 19-20: Model Deployment & Serving

> **Goal:** Your Streamlit app is great for demos. Now learn how to build a proper REST API that other systems can call — with load balancing, health checks, and cloud deployment.

**Budget:** 2 weeks, 25-30 hours total.

---

## The Deployment Mental Model

```
Streamlit (what you have now):
  User → browser → Streamlit UI → LLM → answer
  Good for: demos, internal tools, one user at a time

FastAPI REST API (what you're building now):
  Any client → POST /answer {"query": "..."} → JSON response
  Good for: production, multiple clients, microservices

Why this matters:
  - Your doc QA system can now be called from Slack, Jira, mobile apps
  - Multiple services can share one LLM endpoint
  - You can scale independently of the UI
```

---

## Week 19, Day 1-3 - FastAPI REST API

### Project 19.1: LLM REST API with FastAPI

**Install:**
```bash
pip install fastapi uvicorn pydantic
```

**File: `projects/week-19/api_server.py`**

```python
"""
FastAPI REST API for Document Q&A
Endpoints:
  POST /query          - ask a question
  GET  /health         - health check
  GET  /stats          - usage statistics
  POST /admin/reindex  - force re-index
"""
import sys, os, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from fastapi import FastAPI, HTTPException, Depends, Header
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional
import uvicorn

# ── Pydantic models (request/response schemas) ────────────────────
class QueryRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=500, description="Your question")
    top_k: int = Field(default=3, ge=1, le=10, description="Number of chunks to retrieve")

class QueryResponse(BaseModel):
    answer: str
    sources: list[str]
    confidence: float
    tokens_used: int
    elapsed_seconds: float

class HealthResponse(BaseModel):
    status: str
    docs_indexed: int
    version: str = "1.0.0"

class StatsResponse(BaseModel):
    total_queries: int
    avg_response_time: float
    total_tokens: int
    estimated_cost_usd: float

# ── App setup ─────────────────────────────────────────────────────
app = FastAPI(
    title="Docs Q&A API",
    description="Document Q&A powered by RAG + Claude via the Anthropic API",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Restrict to specific origins in production
    allow_methods=["*"],
    allow_headers=["*"],
)

# Lazy-load QA system (avoids slow startup in tests)
_qa_system = None

def get_qa():
    global _qa_system
    if _qa_system is None:
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../week-03/doc_qa_system"))
        from doc_qa_system import DocumentQASystem
        _qa_system = DocumentQASystem()
        _qa_system.index_documents()
    return _qa_system

# Simple in-memory stats (replace with SQLite for persistence)
_stats = {"total_queries": 0, "total_tokens": 0, "total_time": 0.0}

# ── Auth (simple API key) ─────────────────────────────────────────
API_KEY = os.getenv("API_KEY", "")

def verify_api_key(x_api_key: Optional[str] = Header(None)):
    if API_KEY and x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API key")

# ── Endpoints ─────────────────────────────────────────────────────
@app.get("/health", response_model=HealthResponse)
def health():
    """Health check — always fast, no LLM calls."""
    try:
        qa = get_qa()
        meta = qa.get_index_meta()
        return HealthResponse(status="ok", docs_indexed=meta.get("doc_count", 0))
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Service unavailable: {e}")

@app.post("/query", response_model=QueryResponse, dependencies=[Depends(verify_api_key)])
def query(request: QueryRequest):
    """Ask a question about your documents."""
    qa = get_qa()
    start = time.time()

    result = qa.answer_question(request.query)
    elapsed = time.time() - start

    # Update stats
    _stats["total_queries"] += 1
    _stats["total_tokens"] += result.get("tokens_used", 0)
    _stats["total_time"] += elapsed

    return QueryResponse(
        answer=result["answer"],
        sources=result.get("sources", []),
        confidence=result.get("confidence", 0.0),
        tokens_used=result.get("tokens_used", 0),
        elapsed_seconds=round(elapsed, 3),
    )

@app.get("/stats", response_model=StatsResponse, dependencies=[Depends(verify_api_key)])
def stats():
    """Usage statistics."""
    n = max(_stats["total_queries"], 1)
    return StatsResponse(
        total_queries=_stats["total_queries"],
        avg_response_time=round(_stats["total_time"] / n, 3),
        total_tokens=_stats["total_tokens"],
        estimated_cost_usd=round(_stats["total_tokens"] / 1_000_000 * 1.00, 6),
    )

@app.post("/admin/reindex", dependencies=[Depends(verify_api_key)])
def reindex():
    """Force re-index all documents."""
    qa = get_qa()
    qa.index_documents(force=True)
    meta = qa.get_index_meta()
    return {"status": "ok", "docs_indexed": meta.get("doc_count", 0)}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=False)
```

**Run it:**
```bash
# Start the API
python week-19/api_server.py

# Test it (in another terminal)
curl http://localhost:8000/health
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"query": "What is the TL history table?"}'

# View interactive docs
open http://localhost:8000/docs
```

**The `/docs` page is a free Swagger UI** — interactive documentation where anyone can test your API without writing code.

---

## Week 19, Day 4-5 - Load Testing

### Project 19.2: Measure Your API Under Load

**Install:**
```bash
pip install httpx asyncio
```

**File: `projects/week-19/load_test.py`**

```python
"""
Load test the API: measure throughput, P95 latency, error rate.
"""
import asyncio, httpx, time, statistics

API_URL = "http://localhost:8000"
CONCURRENT_USERS = 5
REQUESTS_PER_USER = 10

QUERIES = [
    "What is the TL history table?",
    "How does revenue recognition work?",
    "What are the pipeline stages?",
    "Explain retrospective calculations",
    "What causes validation errors?",
]

async def send_query(client: httpx.AsyncClient, query: str) -> dict:
    start = time.time()
    try:
        response = await client.post(
            f"{API_URL}/query",
            json={"query": query},
            timeout=30.0,
        )
        elapsed = time.time() - start
        return {"status": response.status_code, "elapsed": elapsed, "error": None}
    except Exception as e:
        return {"status": 0, "elapsed": time.time() - start, "error": str(e)}

async def run_user(user_id: int, results: list):
    async with httpx.AsyncClient() as client:
        for i in range(REQUESTS_PER_USER):
            query = QUERIES[(user_id * REQUESTS_PER_USER + i) % len(QUERIES)]
            result = await send_query(client, query)
            results.append(result)

async def load_test():
    results = []
    start = time.time()

    tasks = [run_user(i, results) for i in range(CONCURRENT_USERS)]
    await asyncio.gather(*tasks)

    total_time = time.time() - start
    errors = [r for r in results if r["error"] or r["status"] != 200]
    successes = [r for r in results if not r["error"] and r["status"] == 200]
    latencies = sorted([r["elapsed"] for r in successes])

    print(f"\nLoad Test Results ({CONCURRENT_USERS} concurrent, {REQUESTS_PER_USER} req each)")
    print(f"{'='*50}")
    print(f"Total requests:  {len(results)}")
    print(f"Success rate:    {len(successes)/len(results)*100:.1f}%")
    print(f"Total time:      {total_time:.1f}s")
    print(f"Throughput:      {len(results)/total_time:.1f} req/s")
    if latencies:
        p50_idx = int(len(latencies) * 0.50)
        p95_idx = int(len(latencies) * 0.95)
        print(f"P50 latency:     {latencies[p50_idx]:.2f}s")
        print(f"P95 latency:     {latencies[p95_idx]:.2f}s")
        print(f"Max latency:     {max(latencies):.2f}s")
    if errors:
        print(f"Errors:          {len(errors)}")
        for e in errors[:3]:
            print(f"  {e}")

if __name__ == "__main__":
    asyncio.run(load_test())
```

---

## Week 19, Day 6-7 - Docker + Docker Compose

### Project 19.3: Multi-Container Setup

**File: `projects/week-19/docker-compose.yml`**

```yaml
version: '3.8'

services:
  # FastAPI backend
  api:
    build:
      context: ../week-03/doc_qa_system
      dockerfile: Dockerfile
    ports:
      - "8000:8000"
    environment:
      - API_KEY=${API_KEY:-}
      - DEBUG=false
    volumes:
      - ./docs:/app/docs:ro    # read-only docs
      - api_data:/app/data     # persistent DB
    command: uvicorn api_server:app --host 0.0.0.0 --port 8000
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3

  # Streamlit UI
  ui:
    build:
      context: ../week-03/doc_qa_system
    ports:
      - "8501:8501"
    environment:
      - APP_PASSWORD=${APP_PASSWORD:-}
    depends_on:
      api:
        condition: service_healthy
    volumes:
      - ./docs:/app/docs:ro
      - api_data:/app/data

volumes:
  api_data:
```

**Run both services:**
```bash
docker-compose up
# API at http://localhost:8000
# UI  at http://localhost:8501
```

---

## Week 20 - Cloud Deployment

### Deploy to Railway (Simplest Cloud Option)

```bash
# 1. Install Railway CLI
npm install -g @railway/cli

# 2. Login
railway login

# 3. From your project folder
cd projects/week-19
railway init       # creates a new project
railway up         # deploys

# 4. Add environment variables
railway variables set API_KEY=your-secret-key

# 5. Get your public URL
railway domain
```

### Environment Variables to Set

```bash
# For the API
API_KEY=your-secret-key-here
DEBUG=false

# For the Streamlit UI
APP_PASSWORD=your-app-password
MAX_QUERIES_PER_HOUR=50
```

### Deployment Checklist

```
Pre-deploy:
[ ] Health check endpoint works
[ ] All secrets in env vars (nothing hardcoded)
[ ] requirements.txt is complete and pinned
[ ] Dockerfile builds without errors
[ ] App starts in < 60 seconds
[ ] Handles 5 concurrent requests without errors

Post-deploy:
[ ] Health check returns 200
[ ] One real query works end-to-end
[ ] Logs are visible (no silent failures)
[ ] Cost estimate is reasonable
[ ] Share URL with 5 people and they can use it
```

---

## Weeks 19-20 Complete Checklist

- [ ] Built FastAPI REST API with `/query`, `/health`, `/stats` endpoints
- [ ] Tested with `curl` and via Swagger UI (`/docs`)
- [ ] Load tested with 5 concurrent users — measured P95 latency
- [ ] Dockerized API with health check
- [ ] Set up docker-compose with API + UI together
- [ ] Deployed to Railway (or equivalent)
- [ ] Public URL shared with 5 people
- [ ] Pushed all code to GitHub

### Your projects folder:
```
projects/week-19/
├── api_server.py
├── load_test.py
├── docker-compose.yml
└── deployment_notes.md   (your public URL + lessons learned)
```

---

## What's Next?

**Week 21-22:** Add monitoring — track model performance, detect data drift, set up alerts when something goes wrong. You'll never fly blind again.
