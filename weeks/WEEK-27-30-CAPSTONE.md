# Weeks 27-30: Capstone Project

> **Goal:** Build one complete, production-grade AI system that demonstrates everything you've learned in 26 weeks. This is your portfolio centerpiece — the project you show in interviews.

**Budget:** 4 weeks, 60-80 hours total. The biggest investment you've made. Worth it.

---

## Choose Your Complexity Level

Pick the one that matches where you want to be in 6 months:

### Level A: Documentation Q&A System (Junior → Mid)
**What it is:** A polished, deployed version of your doc Q&A system.
- RAG pipeline with all optimizations
- Authentication + rate limiting
- Monitoring dashboard
- < 1,000 users
- Full test suite
- **You've mostly built this already** — now make it portfolio-worthy

### Level B: Customer Support Automation (Mid → Senior)
**What it is:** Multi-tenant support bot combining RAG + Agents.
- Searches knowledge base (RAG)
- Takes actions (create ticket, escalate)
- Handles multiple "companies" (multi-tenant)
- 10K users, auto-scales
- Full MLOps pipeline

### Level C: Multi-Agent Research System (Senior → Staff)
**What it is:** Agents that can autonomously research, analyze, and synthesize information.
- Multiple specialized agents
- Custom ML models alongside LLM calls
- 100K+ users
- A/B testing framework
- Full cost optimization suite

**This guide focuses on Level B** (most practical, shows full-stack AI engineering).

---

## Week 27: Architecture + Setup

### Design First

Before writing a single line of code, document your design.

**Create `projects/week-27/CAPSTONE_DESIGN.md`:**

```markdown
# Capstone: [Your Project Name]

## Problem
[1 paragraph: what problem, for whom, current solution and why it's bad]

## Solution
[1 paragraph: what your system does differently]

## Architecture
```
[User/Client]
     │
[FastAPI REST API]
     ├── Auth middleware
     ├── Rate limiter
     └── Semantic cache
          │
     ┌────┴────┐
 [RAG Engine] [Agent Engine]
     │              │
 [ChromaDB]    [Tool calls]
     │              │
 [Embeddings]  [create_ticket, etc.]
          │
    [Anthropic API → Claude]
          │
    [SQLite Analytics]
          │
    [MLflow Tracking]
```

## Tech Stack
| Component | Choice | Why |
|-----------|--------|-----|
| LLM | Claude Haiku/Sonnet | Fast and affordable |
| Embeddings | BAAI/bge-small-en-v1.5 | Best speed/accuracy for this domain |
| Vector DB | ChromaDB | Local, no extra service |
| REST API | FastAPI | Auto-docs, fast, typed |
| UI | Streamlit | Fast to build and ship |
| Storage | SQLite | No DB server needed at this scale |
| Tracking | MLflow | Free, local, good UI |
| Deployment | Railway / Docker | Simple, cheap |

## Success Criteria
- [ ] Accuracy > 85% on 50 test questions
- [ ] P95 latency < 2s (< 200ms cached)
- [ ] Semantic cache hit rate > 30%
- [ ] Monitoring dashboard deployed
- [ ] Test suite with 20+ tests, all passing
- [ ] README with live demo link
- [ ] Used by 10+ real people
- [ ] Total cost < $20/month
```

---

## Week 28: Core Implementation

### Project Structure

```
projects/capstone/
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── README.md
├── .env.example
│
├── config.py              # All settings
├── api_server.py          # FastAPI endpoints
├── rag_engine.py          # Document Q&A (from Week 9-10)
├── agent_engine.py        # Tool-using agent (from Week 13-14)
├── analytics.py           # SQLite logging (from Week 3)
├── cache.py               # Semantic cache (from Week 23)
├── monitor.py             # Alert monitor (from Week 21)
│
├── ui/
│   ├── chat_interface.py  # Streamlit chat
│   └── dashboard.py       # Monitoring dashboard
│
├── tests/
│   ├── test_rag.py
│   ├── test_agent.py
│   └── test_api.py
│
└── docs/                  # Your domain documents
```

### Week 28 Checklist
```
Day 1-2: Core RAG + Agent engines (reuse from previous weeks)
Day 3:   FastAPI server with all endpoints
Day 4:   Semantic cache integrated
Day 5:   Analytics + MLflow tracking
Day 6-7: Streamlit UI (chat + monitoring dashboard)
```

---

## Week 29: Testing + Polish

### Build Your Test Suite

**File: `projects/capstone/tests/test_rag.py`**

```python
"""
RAG engine test suite.
Tests: accuracy, latency, confidence, edge cases.
Run: pytest tests/ -v
"""
import sys, os, time, pytest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

# Use a small test document set for fast tests
TEST_DOCS = {
    "policies.md": """
# Refund Policy
All purchases are eligible for a full refund within 30 days.
Contact support@company.com with your order ID.

# Shipping Policy
Standard shipping takes 3-5 business days.
Express shipping available for $15, delivers next business day.

# Password Reset
Go to Settings > Security > Change Password.
You'll receive a reset email within 5 minutes.
""",
}

ACCURACY_TEST_CASES = [
    {"query": "How do I get a refund?", "expected_keywords": ["30 days", "refund"]},
    {"query": "How long does shipping take?", "expected_keywords": ["3-5", "business days"]},
    {"query": "How do I reset my password?", "expected_keywords": ["Settings", "Security"]},
    {"query": "What is the express shipping cost?", "expected_keywords": ["$15"]},
]

@pytest.fixture(scope="module")
def rag_engine():
    """Create a RAG engine with test documents."""
    from rag_engine import RAGEngine
    engine = RAGEngine()
    engine.index_documents_from_dict(TEST_DOCS)
    return engine

def test_rag_accuracy(rag_engine):
    """RAG should answer test questions correctly (≥75%)."""
    correct = 0
    for case in ACCURACY_TEST_CASES:
        result = rag_engine.answer(case["query"])
        answer_lower = result["answer"].lower()
        for keyword in case["expected_keywords"]:
            if keyword.lower() in answer_lower:
                correct += 1
                break

    accuracy = correct / len(ACCURACY_TEST_CASES)
    assert accuracy >= 0.75, f"Accuracy {accuracy:.0%} below threshold 75%"

def test_rag_latency(rag_engine):
    """RAG answer should complete in < 10 seconds."""
    start = time.time()
    rag_engine.answer("How do I get a refund?")
    elapsed = time.time() - start
    assert elapsed < 10.0, f"Too slow: {elapsed:.1f}s"

def test_rag_confidence(rag_engine):
    """Relevant queries should have confidence > 0.5."""
    result = rag_engine.answer("What is the refund policy?")
    assert result["confidence"] > 0.5, f"Low confidence: {result['confidence']:.2f}"

def test_rag_empty_query(rag_engine):
    """Empty query should not crash."""
    result = rag_engine.answer("")
    assert "answer" in result

def test_rag_very_long_query(rag_engine):
    """Very long query should be handled gracefully."""
    long_query = "refund " * 100
    result = rag_engine.answer(long_query)
    assert "answer" in result

def test_rag_unrelated_query(rag_engine):
    """Unrelated query should return honest 'I don't know' response."""
    result = rag_engine.answer("What is quantum entanglement?")
    # Either low confidence or an honest 'can't find' response
    assert result["confidence"] < 0.7 or "not" in result["answer"].lower()
```

**File: `projects/capstone/tests/test_api.py`**

```python
"""
FastAPI endpoint tests.
Run with: pytest tests/test_api.py -v
"""
import pytest
from fastapi.testclient import TestClient
from api_server import app

client = TestClient(app)

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert "docs_indexed" in data

def test_query_valid():
    response = client.post("/query", json={"query": "How do I get a refund?"})
    assert response.status_code == 200
    data = response.json()
    assert "answer" in data
    assert "confidence" in data
    assert "elapsed_seconds" in data

def test_query_empty():
    response = client.post("/query", json={"query": ""})
    assert response.status_code == 422  # Pydantic validation error

def test_query_too_long():
    response = client.post("/query", json={"query": "x" * 501})
    assert response.status_code == 422

def test_stats():
    response = client.get("/stats")
    assert response.status_code == 200
    data = response.json()
    assert "total_queries" in data
```

---

## Week 30: Deploy + Document + Demo

### Deployment Steps

```bash
# 1. Final testing
pytest tests/ -v --tb=short
# All tests must pass

# 2. Build Docker image
docker build -t capstone .
docker run -p 8000:8000 -p 8501:8501 capstone
# Test manually before deploying

# 3. Deploy to Railway
railway login
railway init
railway up
railway domain  # get your public URL

# 4. Set production env vars
railway variables set APP_PASSWORD=... API_KEY=... DEBUG=false

# 5. Smoke test production
curl https://your-app.railway.app/health
```

### README Template for GitHub

```markdown
# [Project Name]

> [One sentence description]

**[Live Demo](https://your-app.railway.app)** |
**[API Docs](https://your-app.railway.app/docs)**

## What it does
- [Bullet 1]
- [Bullet 2]
- [Bullet 3]

## Architecture
[Your ASCII diagram from DESIGN.md]

## Stack
- LLM: Claude Haiku via the Anthropic API
- Embeddings: BAAI/bge-small-en-v1.5 (local, free)
- Vector DB: ChromaDB
- API: FastAPI
- UI: Streamlit
- Monitoring: MLflow + custom dashboard

## Performance
| Metric | Value |
|--------|-------|
| Accuracy | X% on 50 test questions |
| P95 Latency (cached) | Xms |
| P95 Latency (LLM) | Xs |
| Cache hit rate | X% |
| Est. cost | $X/month at Y queries/day |

## How to Run Locally
```bash
git clone ...
cd capstone
pip install -r requirements.txt
python -m streamlit run ui/chat_interface.py
```

## What I Learned
1. [Most important technical lesson]
2. [Most surprising finding]
3. [What I'd do differently]

## Test Results
```bash
pytest tests/ -v
# XX tests passed in Xs
```
```

### Final Presentation Checklist

```
Code:
[ ] All tests pass: pytest tests/ -v
[ ] No secrets in code (git grep -r "password\|api_key" -- *.py)
[ ] README is complete with screenshot
[ ] requirements.txt is complete
[ ] Dockerfile builds and runs

Deployment:
[ ] App is live at a public URL
[ ] Health check returns 200
[ ] One complete query works end-to-end

Portfolio:
[ ] LinkedIn post written ("I built...")
[ ] GitHub repo has 50+ stars (ask friends to star!)
[ ] Can demo in 5 minutes without reading notes
[ ] Can answer "How does it work?" at any level of depth
```

---

## Level 4 Complete: You Are Production-Ready

After 30 weeks, you can:

- [ ] Design and build a complete AI system from scratch
- [ ] Choose the right model, chunking, and retrieval strategy
- [ ] Build agents that take real actions
- [ ] Track experiments and find the optimal configuration
- [ ] Deploy with Docker to the cloud
- [ ] Monitor production with dashboards and alerts
- [ ] Optimize costs by 80% while maintaining quality
- [ ] Write tests that prove your system works
- [ ] Have a GitHub portfolio that shows all of the above

**The finish line isn't Week 30. It's when someone says "we need an AI engineer" and you say "I'll take it."**

---

## Your Portfolio (After 30 Weeks)

| # | Project | Level | Shows |
|---|---------|-------|-------|
| 1 | Token Analyzer | Beginner | LLM fundamentals |
| 2 | Resume Parser | Beginner | Prompting + JSON output |
| 3 | Doc Q&A System (v1) | Intermediate | RAG basics |
| 4 | Semantic Search Engine | Intermediate | Vector databases |
| 5 | Data Analyst Agent | Intermediate | Agentic AI |
| 6 | Content Creation Pipeline | Intermediate | Multi-agent |
| 7 | Capstone System | Advanced | Full production stack |

**7 public GitHub repos. Every one deployable. Every one testable. That's how you get hired.**
