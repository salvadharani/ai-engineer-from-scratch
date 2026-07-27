# Weeks 23-24: Production Best Practices

> **Goal:** Implement the reliability patterns that keep production systems running even when things go wrong. Then take your best project and harden it to production-grade standards.

**Budget:** 2 weeks, 25-30 hours total.

---

## The Production Mental Model

```
Dev environment:
  - Happy path only
  - One user, your laptop
  - "Works on my machine"

Production environment:
  - Users do unexpected things
  - Network calls fail
  - Third-party APIs go down
  - Traffic spikes at 2am
  - You're asleep
  → Must handle all of this gracefully
```

**The 8 reliability patterns you'll implement:**

| Pattern | Problem it solves | When to use |
|---------|------------------|-------------|
| Circuit breaker | Cascading failures | External API calls |
| Retry with backoff | Transient failures | Any network call |
| Rate limiting | Overload | User-facing endpoints |
| Caching | Repeated expensive calls | Same query asked twice |
| Graceful degradation | Dependency down | LLM unavailable |
| Health checks | Deployment verification | Load balancer config |
| Request timeout | Hanging requests | Every external call |
| Structured logging | Debugging in prod | All requests |

---

## Week 23, Day 1-2 - Caching Layer

### Project 23.1: Semantic Cache

**What it does:** If a user asks a question very similar to one already answered, return the cached answer instead of calling the LLM. Reduces cost and latency by 80%+ for repeat questions.

**File: `projects/week-23/semantic_cache.py`**

```python
"""
Semantic Cache for LLM responses.
Stores (query_embedding, response) pairs.
On new query: if similarity to cached query > threshold, return cached response.
"""
import sys, os, time, json, sqlite3
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from config import claude_chat

import numpy as np
from sentence_transformers import SentenceTransformer
from pathlib import Path

MODEL = SentenceTransformer("BAAI/bge-small-en-v1.5")
CACHE_DB = Path("data/semantic_cache.db")
CACHE_DB.parent.mkdir(exist_ok=True)
SIMILARITY_THRESHOLD = 0.92  # very high = only cache near-identical questions

# ── SQLite cache backend ──────────────────────────────────────────
conn = sqlite3.connect(str(CACHE_DB))
conn.execute("""CREATE TABLE IF NOT EXISTS cache (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    query TEXT,
    embedding BLOB,
    response TEXT,
    tokens_saved INTEGER DEFAULT 0,
    hit_count INTEGER DEFAULT 0,
    created_at TEXT
)""")
conn.commit()

def _embedding_to_blob(emb: np.ndarray) -> bytes:
    return emb.astype(np.float32).tobytes()

def _blob_to_embedding(blob: bytes) -> np.ndarray:
    return np.frombuffer(blob, dtype=np.float32)

def cosine_sim(a: np.ndarray, b: np.ndarray) -> float:
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-10))

def cache_lookup(query: str) -> tuple[str | None, float]:
    """Find cached response for a semantically similar query. Returns (response, similarity)."""
    query_emb = MODEL.encode(query)
    rows = conn.execute("SELECT id, embedding, response FROM cache").fetchall()

    best_sim = 0.0
    best_response = None
    best_id = None

    for row_id, emb_blob, response in rows:
        cached_emb = _blob_to_embedding(emb_blob)
        sim = cosine_sim(query_emb, cached_emb)
        if sim > best_sim:
            best_sim = sim
            best_response = response
            best_id = row_id

    if best_sim >= SIMILARITY_THRESHOLD and best_response:
        # Update hit count
        conn.execute("UPDATE cache SET hit_count = hit_count + 1 WHERE id = ?", (best_id,))
        conn.commit()
        return best_response, best_sim

    return None, best_sim

def cache_store(query: str, response: str, tokens_used: int):
    """Store a new response in the cache."""
    query_emb = MODEL.encode(query)
    conn.execute(
        "INSERT INTO cache (query, embedding, response, tokens_saved, created_at) VALUES (?,?,?,?,?)",
        (query, _embedding_to_blob(query_emb), response, tokens_used, time.strftime("%Y-%m-%dT%H:%M:%S"))
    )
    conn.commit()

def cache_stats() -> dict:
    row = conn.execute("""
        SELECT COUNT(*), SUM(hit_count), SUM(tokens_saved * hit_count)
        FROM cache
    """).fetchone()
    return {
        "cached_responses": row[0] or 0,
        "total_cache_hits": row[1] or 0,
        "tokens_saved": row[2] or 0,
        "cost_saved_usd": (row[2] or 0) / 1_000_000 * 1.00,
    }

# ── Cached LLM wrapper ────────────────────────────────────────────
def cached_chat(prompt: str, max_tokens: int = 500) -> tuple[str, dict]:
    """Ask a question — check cache first, then LLM if needed."""
    cached_response, similarity = cache_lookup(prompt)

    if cached_response:
        return cached_response, {
            "source": "cache",
            "similarity": similarity,
            "tokens_used": 0,
            "cost": 0.0,
        }

    # Cache miss — call LLM
    start = time.time()
    answer, tokens = claude_chat(prompt, max_tokens=max_tokens)
    elapsed = time.time() - start

    cache_store(prompt, answer, tokens)

    return answer, {
        "source": "llm",
        "tokens_used": tokens,
        "cost": (tokens / 1_000_000) * 1.00,
        "elapsed": elapsed,
    }


# ── Test it ───────────────────────────────────────────────────────
if __name__ == "__main__":
    test_queries = [
        "What is revenue recognition?",
        "Explain revenue recognition",           # near-duplicate of above
        "How does revenue recognition work?",    # near-duplicate
        "What is machine learning?",             # different topic
        "What is revenue recognition?",          # exact repeat
    ]

    print(f"\n{'Query':50} | {'Source':8} | {'Tokens':8} | {'Similarity'}")
    print("-" * 85)

    for q in test_queries:
        answer, meta = cached_chat(q, max_tokens=50)
        sim_str = f"{meta.get('similarity', 0):.2%}" if meta.get('source') == 'cache' else "N/A (miss)"
        print(f"{q[:50]:50} | {meta['source']:8} | {meta.get('tokens_used', 0):8} | {sim_str}")

    print(f"\nCache Stats: {json.dumps(cache_stats(), indent=2)}")
```

---

## Week 23, Day 3-4 - Rate Limiting + Request Validation

### Project 23.2: Production Middleware

**File: `projects/week-23/production_middleware.py`**

```python
"""
Production middleware patterns:
- Rate limiting (per API key or IP)
- Request validation
- Structured logging
- Request ID for tracing
"""
import time, uuid, json, logging
from collections import defaultdict
from datetime import datetime
from functools import wraps

# ── Structured logging ────────────────────────────────────────────
logging.basicConfig(
    format='{"ts":"%(asctime)s","level":"%(levelname)s","msg":"%(message)s"}',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

def log_request(request_id: str, endpoint: str, user_id: str, **kwargs):
    logger.info(json.dumps({
        "request_id": request_id,
        "endpoint": endpoint,
        "user_id": user_id,
        **kwargs
    }))

# ── Rate limiter ──────────────────────────────────────────────────
class RateLimiter:
    def __init__(self, max_requests: int, window_seconds: int = 3600):
        self.max_requests = max_requests
        self.window = window_seconds
        self._counts: dict[str, list[float]] = defaultdict(list)

    def is_allowed(self, key: str) -> tuple[bool, dict]:
        """Check if key is within rate limit. Returns (allowed, info)."""
        now = time.time()
        timestamps = self._counts[key]

        # Remove timestamps outside window
        self._counts[key] = [t for t in timestamps if now - t < self.window]
        count = len(self._counts[key])

        if count >= self.max_requests:
            reset_in = int(self.window - (now - self._counts[key][0]))
            return False, {"count": count, "limit": self.max_requests, "reset_in_seconds": reset_in}

        self._counts[key].append(now)
        return True, {"count": count + 1, "limit": self.max_requests}

    def reset(self, key: str):
        self._counts.pop(key, None)


# ── Graceful degradation ──────────────────────────────────────────
class GracefulDegradation:
    """Return a fallback response when the LLM is unavailable."""

    FALLBACK_RESPONSES = {
        "default": "I'm temporarily unable to process your request. Please try again in a moment.",
        "rag": "The Q&A system is temporarily unavailable. Please check back shortly or contact support.",
        "classification": "Unable to classify at this time. Please retry.",
    }

    @classmethod
    def fallback(cls, context: str = "default") -> dict:
        return {
            "answer": cls.FALLBACK_RESPONSES.get(context, cls.FALLBACK_RESPONSES["default"]),
            "sources": [],
            "confidence": 0.0,
            "tokens_used": 0,
            "degraded": True,
        }

    @classmethod
    def with_fallback(cls, fn, context: str = "default", max_retries: int = 2):
        """Call fn with retries; return degraded response if all fail."""
        for attempt in range(max_retries):
            try:
                return fn(), False  # (result, is_degraded)
            except Exception as e:
                logger.warning(f"Attempt {attempt+1} failed: {e}")
                if attempt < max_retries - 1:
                    time.sleep(2 ** attempt)
        return cls.fallback(context), True


# ── Request processing pipeline ───────────────────────────────────
rate_limiter = RateLimiter(max_requests=20, window_seconds=3600)

def process_request(user_id: str, query: str, answer_fn) -> dict:
    """Full request processing with logging, rate limiting, and degradation."""
    request_id = str(uuid.uuid4())[:8]
    start = time.time()

    # 1. Rate limiting
    allowed, rate_info = rate_limiter.is_allowed(user_id)
    if not allowed:
        log_request(request_id, "query", user_id, status="rate_limited", **rate_info)
        return {
            "error": f"Rate limit exceeded. Resets in {rate_info['reset_in_seconds']}s",
            "request_id": request_id,
        }

    # 2. Input validation
    query = query.strip()[:500]
    if not query:
        return {"error": "Query cannot be empty", "request_id": request_id}

    # 3. Execute with graceful degradation
    result, is_degraded = GracefulDegradation.with_fallback(
        lambda: answer_fn(query), context="rag"
    )

    elapsed = time.time() - start

    # 4. Structured logging
    log_request(
        request_id, "query", user_id,
        query_len=len(query),
        elapsed_ms=round(elapsed * 1000),
        tokens=result.get("tokens_used", 0),
        confidence=result.get("confidence", 0),
        degraded=is_degraded,
        status="ok" if not is_degraded else "degraded",
    )

    result["request_id"] = request_id
    return result


# ── Quick test ────────────────────────────────────────────────────
if __name__ == "__main__":
    def mock_answer(query):
        time.sleep(0.1)
        return {"answer": f"Answer to: {query}", "confidence": 0.8, "tokens_used": 50, "sources": []}

    print("Testing rate limiter (20 requests/hour)...")
    for i in range(22):
        result = process_request("user123", f"Question {i}?", mock_answer)
        status = "OK" if "answer" in result else "BLOCKED"
        print(f"  Request {i+1}: {status} | {result.get('error', '')[:50]}")
```

---

## Week 24 - Level 3 Capstone

### Take Any Previous Project to Production-Grade

Pick your best project (recommendation: the Doc Q&A system) and apply all 8 reliability patterns:

**Hardening Checklist:**

```
Reliability:
[ ] Circuit breaker for LLM API calls
[ ] Retry with exponential backoff (max 3 retries)
[ ] Timeout on every external call (30s max)
[ ] Graceful degradation (return helpful message when LLM down)

Performance:
[ ] Semantic cache for repeated queries (target: 30%+ cache hit rate)
[ ] Response time < 2s P95 (measure with load_test.py)
[ ] Health check returns in < 100ms always

Security:
[ ] Rate limiting per user session
[ ] Input validation (length, characters)
[ ] No secrets in code (env vars only)
[ ] API key required for admin endpoints

Observability:
[ ] Structured JSON logs for every request
[ ] MLflow experiment tracking
[ ] Monitoring dashboard deployed
[ ] Alert monitor running

Operations:
[ ] Dockerfile builds successfully
[ ] docker-compose.yml for local dev
[ ] GitHub Actions: tests pass on push
[ ] README with: architecture, how to run, env vars
```

**Success Metrics (from curriculum):**
- 99.9% uptime (test by killing and restarting 10 times)
- < 200ms P95 latency for cached responses
- < 2s P95 latency for LLM responses
- Semantic cache hit rate > 30% after warm-up
- All 8 reliability patterns implemented and tested

---

## Level 3 Assessment

After Weeks 17-24, you should be able to:

- [ ] Deploy a model API with Docker to the cloud
- [ ] Track experiments with MLflow and find the best config
- [ ] Monitor production systems with dashboards + alerts
- [ ] Detect when model quality degrades proactively
- [ ] Handle production incidents (your alert fires, you find and fix the issue)

---

## What's Next?

**Level 4, Week 25-26:** Cost optimization — reduce API costs by 80% while maintaining quality through caching, prompt compression, and smart model routing.
