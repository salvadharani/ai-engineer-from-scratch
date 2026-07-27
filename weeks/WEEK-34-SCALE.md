# Week 34: Scale — Redis, Async Queues, Kubernetes Basics

> **Goal:** Take your system from "works for 10 users" to "handles 10,000 concurrent users." Replace SQLite caching with Redis, add async task queues for heavy jobs, and understand Kubernetes well enough to deploy horizontally.

**Budget:** 1 week, 15-20 hours total.

---

## The Scale Mental Model

```
Your current architecture (works to ~100 req/min):
  User → FastAPI → LLM → SQLite cache → User
  Problem: SQLite locks, single process, no async

Scaled architecture (handles 10K+ req/min):
  Users → Load Balancer
               ↓
         [API Server x3]   ← horizontal scaling (Kubernetes)
               ↓
           Redis Cache      ← shared memory across all API pods
               ↓
         Celery Workers     ← async heavy jobs (indexing, batch eval)
               ↓
           LLM API
```

**The three scale levers:**

| Lever | Solves | What you build |
|-------|--------|----------------|
| Redis | Shared cache across processes | Replace SQLite semantic cache |
| Celery | Heavy async jobs, rate-limited work | Background indexing, batch eval |
| Kubernetes | Horizontal scaling, zero-downtime deploys | K8s manifests, HPA config |

---

## Day 1-3: Redis Cache

### Install

```bash
# Install Redis locally
brew install redis
brew services start redis
redis-cli ping  # should return PONG

pip install redis hiredis
```

### Project 34.1: Redis Semantic Cache

Replace the SQLite-backed semantic cache (Week 23) with Redis for shared state across multiple API server instances.

**File: `projects/week-34/redis_cache.py`**

```python
"""
Redis-backed semantic cache.
Drop-in replacement for week-23/semantic_cache.py.
Advantage: shared across multiple API server processes (SQLite can't do this).

Requires: brew install redis && brew services start redis
"""
import sys, os, json, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import numpy as np
import redis
from sentence_transformers import SentenceTransformer
from config import claude_chat

# ── Config ────────────────────────────────────────────────────────
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379")
SIMILARITY_THRESHOLD = 0.92
CACHE_TTL_SECONDS = 60 * 60 * 24  # 24 hours
CACHE_KEY_PREFIX = "sem_cache:"
INDEX_KEY = "sem_cache:index"      # sorted set of all cache keys

MODEL = SentenceTransformer("BAAI/bge-small-en-v1.5")
r = redis.from_url(REDIS_URL, decode_responses=False)


def _encode(text: str) -> np.ndarray:
    return MODEL.encode(text).astype(np.float32)

def _to_bytes(arr: np.ndarray) -> bytes:
    return arr.tobytes()

def _from_bytes(b: bytes) -> np.ndarray:
    return np.frombuffer(b, dtype=np.float32)

def _cosine_sim(a: np.ndarray, b: np.ndarray) -> float:
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-10))


def cache_lookup(query: str) -> tuple[str | None, float]:
    """Check Redis for a semantically similar cached response."""
    query_emb = _encode(query)

    # Get all cache keys
    all_keys = r.smembers(INDEX_KEY)
    if not all_keys:
        return None, 0.0

    best_sim = 0.0
    best_response = None
    best_key = None

    for key in all_keys:
        entry = r.hgetall(key)
        if not entry:
            continue
        cached_emb = _from_bytes(entry[b"embedding"])
        sim = _cosine_sim(query_emb, cached_emb)
        if sim > best_sim:
            best_sim = sim
            best_response = entry[b"response"].decode()
            best_key = key

    if best_sim >= SIMILARITY_THRESHOLD and best_response:
        r.hincrby(best_key, "hit_count", 1)
        return best_response, best_sim

    return None, best_sim


def cache_store(query: str, response: str, tokens_used: int = 0):
    """Store a response in Redis with TTL."""
    key = f"{CACHE_KEY_PREFIX}{hash(query)}"
    query_emb = _encode(query)

    r.hset(key, mapping={
        "query": query,
        "embedding": _to_bytes(query_emb),
        "response": response,
        "tokens_used": tokens_used,
        "hit_count": 0,
        "created_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
    })
    r.expire(key, CACHE_TTL_SECONDS)
    r.sadd(INDEX_KEY, key)


def cache_stats() -> dict:
    """Get cache hit stats from Redis."""
    all_keys = r.smembers(INDEX_KEY)
    total_entries = len(all_keys)
    total_hits = 0
    total_tokens_saved = 0

    for key in all_keys:
        entry = r.hgetall(key)
        if entry:
            hits = int(entry.get(b"hit_count", 0))
            tokens = int(entry.get(b"tokens_used", 0))
            total_hits += hits
            total_tokens_saved += tokens * hits

    return {
        "cached_responses": total_entries,
        "total_cache_hits": total_hits,
        "tokens_saved": total_tokens_saved,
        "cost_saved_usd": (total_tokens_saved / 1_000_000) * 1.00,
        "redis_memory_bytes": r.info("memory")["used_memory"],
    }


def cached_chat(prompt: str, max_tokens: int = 500) -> tuple[str, dict]:
    """Ask with Redis cache. Same interface as week-23 semantic_cache.cached_chat."""
    cached, similarity = cache_lookup(prompt)
    if cached:
        return cached, {"source": "redis_cache", "similarity": similarity, "tokens_used": 0}

    start = time.time()
    answer, tokens = claude_chat(prompt, max_tokens=max_tokens)
    elapsed = time.time() - start
    cache_store(prompt, answer, tokens)

    return answer, {"source": "llm", "tokens_used": tokens, "elapsed": elapsed}


# ── Test it ───────────────────────────────────────────────────────
if __name__ == "__main__":
    # Verify Redis connection
    try:
        r.ping()
        print("Redis connected")
    except redis.ConnectionError:
        print("Redis not running. Start with: brew services start redis")
        exit(1)

    queries = [
        "What is revenue recognition?",
        "Explain revenue recognition",         # near-duplicate
        "What is machine learning?",           # different topic
        "What is revenue recognition?",        # exact repeat
    ]

    print(f"\n{'Query':50} | {'Source':15} | {'Tokens':8}")
    print("-" * 80)
    for q in queries:
        answer, meta = cached_chat(q, max_tokens=50)
        print(f"{q[:50]:50} | {meta['source']:15} | {meta.get('tokens_used', 0):8}")

    print(f"\nCache stats: {json.dumps(cache_stats(), indent=2)}")
```

---

## Day 4-5: Async Task Queue with Celery

### Install

```bash
pip install celery
# Redis is already running — use it as Celery broker too
```

### Project 34.2: Celery Task Queue

**File: `projects/week-34/celery_tasks.py`**

```python
"""
Celery async task queue backed by Redis.
Offload heavy jobs (doc indexing, batch evaluation) to background workers.

Start worker: celery -A week-34.celery_tasks worker --loglevel=info
Submit tasks: python week-34/celery_tasks.py
"""
import sys, os, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from celery import Celery
from celery.utils.log import get_task_logger
from pathlib import Path

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379")

app = Celery(
    "ai_tasks",
    broker=REDIS_URL,
    backend=REDIS_URL,
)

app.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    task_track_started=True,
    result_expires=3600,    # results kept in Redis for 1 hour
    worker_prefetch_multiplier=1,   # process one task at a time per worker
)

logger = get_task_logger(__name__)


@app.task(bind=True, max_retries=3, default_retry_delay=60)
def index_documents(self, docs_dir: str) -> dict:
    """
    Background task: re-index all documents in docs_dir.
    Called when new docs are uploaded — don't block the API response.

    Usage:
        result = index_documents.delay("week-03/doc_qa_system/docs")
        print(result.get(timeout=120))  # wait for result
    """
    try:
        logger.info(f"Starting indexing of {docs_dir}")
        start = time.time()

        # Load the RAG engine
        sys.path.insert(0, "week-03/doc_qa_system")
        from doc_qa_system import DocumentQASystem
        engine = DocumentQASystem(docs_dir=docs_dir)
        engine.index_documents(force=True)

        elapsed = time.time() - start
        result = {
            "status": "success",
            "docs_dir": docs_dir,
            "elapsed_seconds": round(elapsed, 1),
        }
        logger.info(f"Indexing complete: {result}")
        return result

    except Exception as exc:
        logger.error(f"Indexing failed: {exc}")
        raise self.retry(exc=exc)


@app.task(bind=True, max_retries=2)
def run_eval_batch(self, eval_dataset_path: str) -> dict:
    """
    Background task: run RAGAS evaluation and save results.
    Can take 2-5 minutes — never block an API request with this.

    Usage:
        result = run_eval_batch.delay("week-31/eval_dataset.json")
        task_id = result.id
        # Later: check status via /task/{task_id} endpoint
    """
    try:
        logger.info(f"Starting eval batch for {eval_dataset_path}")
        # Import and run your week-31 evaluator
        sys.path.insert(0, "week-31")
        import evaluate_rag
        scores = evaluate_rag.run_full_eval(eval_dataset_path)
        return {"status": "success", "scores": scores}
    except Exception as exc:
        logger.error(f"Eval failed: {exc}")
        raise self.retry(exc=exc)


@app.task
def send_alert(message: str, channel: str = "log") -> dict:
    """
    Background task: send monitoring alert.
    Offload from the alert monitor loop to avoid blocking.
    """
    logger.warning(f"ALERT: {message} (channel={channel})")
    # In production: call Slack webhook, send email, etc.
    return {"status": "sent", "message": message}


# ── FastAPI integration example ───────────────────────────────────
"""
# In your api_server.py:

from celery.result import AsyncResult
from week_34.celery_tasks import index_documents, app as celery_app

@api.post("/reindex")
async def reindex(background: BackgroundTasks):
    task = index_documents.delay("week-03/doc_qa_system/docs")
    return {"task_id": task.id, "status": "queued"}

@api.get("/task/{task_id}")
async def get_task_status(task_id: str):
    result = AsyncResult(task_id, app=celery_app)
    return {
        "task_id": task_id,
        "status": result.status,    # PENDING, STARTED, SUCCESS, FAILURE
        "result": result.result if result.ready() else None,
    }
"""

if __name__ == "__main__":
    print("To start the worker, run:")
    print("  celery -A projects.week-34.celery_tasks worker --loglevel=info -c 2")
    print("\nTo submit a test task:")
    print("  from week_34.celery_tasks import send_alert")
    print("  result = send_alert.delay('Test alert from Celery')")
    print("  print(result.get(timeout=10))")
```

---

## Day 6-7: Kubernetes Basics

### Project 34.3: K8s Manifests for Your AI System

You won't set up a full cluster this week. Goal: understand the concepts and have working manifests ready.

**Install (local cluster for testing):**
```bash
brew install kubectl
brew install minikube
minikube start
```

**File: `projects/week-34/k8s/deployment.yaml`**

```yaml
# Kubernetes Deployment: run 3 copies of your API server
apiVersion: apps/v1
kind: Deployment
metadata:
  name: ai-api
  labels:
    app: ai-api
spec:
  replicas: 3                      # 3 pods = horizontal scaling
  selector:
    matchLabels:
      app: ai-api
  template:
    metadata:
      labels:
        app: ai-api
    spec:
      containers:
        - name: ai-api
          image: your-registry/ai-api:latest
          ports:
            - containerPort: 8000
          env:
            - name: REDIS_URL
              valueFrom:
                secretKeyRef:
                  name: ai-secrets
                  key: redis_url
          resources:
            requests:
              memory: "512Mi"
              cpu: "250m"
            limits:
              memory: "1Gi"
              cpu: "500m"
          livenessProbe:           # restart pod if health check fails
            httpGet:
              path: /health
              port: 8000
            initialDelaySeconds: 30
            periodSeconds: 10
          readinessProbe:          # only send traffic when ready
            httpGet:
              path: /health
              port: 8000
            initialDelaySeconds: 10
            periodSeconds: 5
```

**File: `projects/week-34/k8s/hpa.yaml`**

```yaml
# Horizontal Pod Autoscaler: automatically scale 3-10 pods based on CPU
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: ai-api-hpa
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: ai-api
  minReplicas: 3
  maxReplicas: 10
  metrics:
    - type: Resource
      resource:
        name: cpu
        target:
          type: Utilization
          averageUtilization: 70   # scale up when CPU > 70%
```

**File: `projects/week-34/k8s/service.yaml`**

```yaml
# Service: load balancer in front of the 3 pods
apiVersion: v1
kind: Service
metadata:
  name: ai-api-service
spec:
  selector:
    app: ai-api
  ports:
    - protocol: TCP
      port: 80
      targetPort: 8000
  type: LoadBalancer
```

**File: `projects/week-34/k8s/redis.yaml`**

```yaml
# Redis deployment (single pod for dev — use Redis Cloud for production)
apiVersion: apps/v1
kind: Deployment
metadata:
  name: redis
spec:
  replicas: 1
  selector:
    matchLabels:
      app: redis
  template:
    metadata:
      labels:
        app: redis
    spec:
      containers:
        - name: redis
          image: redis:7-alpine
          ports:
            - containerPort: 6379
          resources:
            requests:
              memory: "128Mi"
            limits:
              memory: "256Mi"
---
apiVersion: v1
kind: Service
metadata:
  name: redis-service
spec:
  selector:
    app: redis
  ports:
    - port: 6379
      targetPort: 6379
```

**Deploy to local minikube:**
```bash
cd projects/week-34/k8s

# Apply all manifests
kubectl apply -f redis.yaml
kubectl apply -f deployment.yaml
kubectl apply -f service.yaml
kubectl apply -f hpa.yaml

# Check status
kubectl get pods          # should show 3 ai-api pods + 1 redis pod
kubectl get hpa           # shows current/target CPU, current/max replicas

# Watch scaling (open a second terminal, generate load)
kubectl get hpa -w

# View logs
kubectl logs -l app=ai-api --tail=50
```

---

## Week 34 Checklist

```
Redis:
[ ] brew install redis && brew services start redis
[ ] redis_cache.py works: PONG, cache hit/miss both work
[ ] Cache shared across two Python processes (test: run two scripts simultaneously)

Celery:
[ ] celery worker starts without errors
[ ] index_documents.delay() submits and completes successfully
[ ] Task status endpoint returns PENDING → STARTED → SUCCESS

Kubernetes:
[ ] minikube start
[ ] kubectl apply -f k8s/ — all 3 pods Running
[ ] kubectl get hpa — shows current metrics
[ ] Can hit /health endpoint via minikube service ai-api-service --url
```

### Your projects folder:
```
projects/week-34/
├── redis_cache.py         (Redis semantic cache)
├── celery_tasks.py        (async task queue)
└── k8s/
    ├── deployment.yaml    (3 replicas)
    ├── service.yaml       (load balancer)
    ├── hpa.yaml           (autoscaler)
    └── redis.yaml         (Redis pod)
```

### When to use each scale pattern
```
Redis cache:    Always (even at small scale — fast, shared, TTL built-in)
Celery:         When any operation takes > 5 seconds (indexing, batch eval, email)
Kubernetes:     When you need > 1 instance OR zero-downtime deploys
HPA:            When load is variable (business hours vs nights/weekends)
```

---

## You Are Now Senior-Level

After completing Weeks 31-34, you can:

- **Evaluate** your AI system quantitatively (RAGAS scores, regression tests)
- **Secure** it against prompt injection, PII leakage, and output filtering
- **Fine-tune** a domain-specific model with LoRA when prompting isn't enough
- **Scale** to thousands of concurrent users with Redis, Celery, and Kubernetes

Combined with Weeks 1-30, your full stack is:

```
Week 01-02  →  LLM fundamentals + prompting
Week 03-08  →  Production API + first deployed app
Week 09-12  →  RAG + vector search
Week 13-16  →  Agents (single + multi)
Week 17-20  →  MLOps + deployment
Week 21-24  →  Monitoring + production hardening
Week 25-26  →  Cost optimization (80% reduction)
Week 27-30  →  Capstone: full production system
Week 31     →  Evaluation (RAGAS — know when it breaks)
Week 32     →  Security (injection, PII, output safety)
Week 33     →  Fine-tuning (LoRA — when RAG isn't enough)
Week 34     →  Scale (Redis, Celery, Kubernetes)
```

**That's a Senior AI/LLM Engineer skill set. Go get hired.**
