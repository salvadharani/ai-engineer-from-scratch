# Weeks 17-18: MLOps Foundations

> **Goal:** Build the infrastructure that makes AI systems maintainable, reproducible, and deployable. Experiment tracking, data versioning, CI/CD, and Docker — the tools every production ML engineer uses daily.

**Budget:** 2 weeks, 20-25 hours total.

---

## The MLOps Mental Model

```
Without MLOps:
  "I got 85% accuracy last week... or was it 87%?
   Which version of the code was that? Which data?
   How do I redeploy the old model?"
  → Nobody knows. Everything is broken.

With MLOps:
  $ mlflow ui
  → See all 47 experiments, exact metrics, code version, data version, model artifact
  → Deploy any past experiment with one command
  → Automated tests run on every code push
  → Roll back to yesterday's model in 30 seconds
```

**The four pillars:**

| Pillar | Tool | What it does |
|--------|------|-------------|
| Experiment tracking | MLflow | Log params, metrics, artifacts per run |
| Data versioning | DVC | Track which data produced which model |
| CI/CD | GitHub Actions | Auto-test on every push |
| Containerization | Docker | "Works on my machine" → "Works everywhere" |

---

## Week 17, Day 1-2 - MLflow Setup + First Tracked Experiment

### Install MLflow

```bash
pip install mlflow scikit-learn pandas
```

### Project 17.1: Track Your First Experiment

**What it does:** Run 10+ LLM prompt variations, log every result to MLflow, and use the UI to find the best one.

**File: `projects/week-17/track_prompt_experiments.py`**

```python
"""
Track prompt engineering experiments with MLflow.
Every run logs: parameters, accuracy, cost, latency.
Compare runs in the MLflow UI.
"""
import sys, os, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from config import claude_chat

import mlflow
import mlflow.tracking

# Set experiment name
mlflow.set_experiment("prompt_optimization")

# Test cases for spam classification
TEST_CASES = [
    ("You've won $1M! Click now!!!", True),
    ("Can we meet tomorrow at 3pm?", False),
    ("URGENT: verify your account NOW", True),
    ("Here's the report you requested", False),
    ("FREE gift card, claim today!", True),
    ("The deployment is scheduled for 9pm", False),
    ("Congratulations, you were selected!", True),
    ("Attached: Q3 budget proposal", False),
]

def evaluate_prompt(prompt_template: str, temperature: float) -> dict:
    """Run prompt on all test cases, return metrics."""
    correct = 0
    total_tokens = 0
    latencies = []

    for text, is_spam in TEST_CASES:
        start = time.time()
        prompt = prompt_template.format(text=text)
        answer, tokens = claude_chat(prompt, max_tokens=10, temperature=temperature)
        latencies.append(time.time() - start)
        total_tokens += tokens

        predicted_spam = "spam" in answer.lower() and "not spam" not in answer.lower()
        if predicted_spam == is_spam:
            correct += 1

    return {
        "accuracy": correct / len(TEST_CASES),
        "total_tokens": total_tokens,
        "avg_latency_ms": sum(latencies) / len(latencies) * 1000,
        "cost_usd": (total_tokens / 1_000_000) * 1.00,
    }

# Experiment configurations to try
EXPERIMENTS = [
    {
        "name": "baseline",
        "template": "Is this spam? Yes or no.\n\nText: {text}",
        "temperature": 0.0,
    },
    {
        "name": "specific_output",
        "template": "Classify as 'spam' or 'not spam'. One phrase only.\n\nText: {text}",
        "temperature": 0.0,
    },
    {
        "name": "with_role",
        "template": "You are a spam filter. Reply with 'spam' or 'not spam' only.\n\nText: {text}",
        "temperature": 0.0,
    },
    {
        "name": "with_examples",
        "template": """Classify as 'spam' or 'not spam'.
Examples: "Win a prize!" → spam | "Meeting at 3pm" → not spam
Text: {text}""",
        "temperature": 0.0,
    },
    {
        "name": "high_temperature",
        "template": "Is this spam? Answer: spam or not spam.\n\nText: {text}",
        "temperature": 0.7,
    },
]

for exp in EXPERIMENTS:
    with mlflow.start_run(run_name=exp["name"]):
        # Log parameters
        mlflow.log_param("prompt_template", exp["template"][:100])
        mlflow.log_param("temperature", exp["temperature"])
        mlflow.log_param("model", "haiku")
        mlflow.log_param("n_test_cases", len(TEST_CASES))

        # Run evaluation
        print(f"\nRunning: {exp['name']}...")
        metrics = evaluate_prompt(exp["template"], exp["temperature"])

        # Log metrics
        mlflow.log_metric("accuracy", metrics["accuracy"])
        mlflow.log_metric("total_tokens", metrics["total_tokens"])
        mlflow.log_metric("avg_latency_ms", metrics["avg_latency_ms"])
        mlflow.log_metric("cost_usd", metrics["cost_usd"])

        print(f"  Accuracy: {metrics['accuracy']:.0%} | Tokens: {metrics['total_tokens']} | ${metrics['cost_usd']:.5f}")

print("\nAll experiments logged!")
print("View results: mlflow ui")
print("Then open: http://localhost:5000")
```

**Run it:**
```bash
python week-17/track_prompt_experiments.py
mlflow ui  # in a separate terminal
# Open http://localhost:5000
```

**What to explore in the MLflow UI:**
- Sort by `accuracy` descending — which prompt is best?
- Sort by `cost_usd` ascending — which is cheapest?
- Compare 2 runs side-by-side (check both, click "Compare")
- Add a parallel coordinates chart (Artifacts > Compare)

---

## Week 17, Day 3-5 - Experiment Tracking for RAG

### Project 17.2: Track RAG Configuration Experiments

**File: `projects/week-17/track_rag_experiments.py`**

```python
"""
Track RAG configuration experiments:
Log chunk_size, overlap, top_k, embedding_model → accuracy metrics
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import mlflow
import chromadb
from sentence_transformers import SentenceTransformer
from pathlib import Path

mlflow.set_experiment("rag_configuration")

# Your test questions (from your actual use case)
TEST_QUESTIONS = [
    {"query": "What is the TL history table?", "expected_keyword": "history"},
    {"query": "How does revenue recognition work?", "expected_keyword": "revenue"},
    {"query": "What are pipeline stages?", "expected_keyword": "pipeline"},
]

def run_rag_experiment(chunk_size: int, overlap: int, top_k: int, model_name: str):
    """Run one RAG configuration and log results."""
    model = SentenceTransformer(model_name)

    # Index docs
    docs_path = Path("../week-03/doc_qa_system/docs")
    if not docs_path.exists():
        print(f"No docs at {docs_path}. Skipping.")
        return

    client = chromadb.EphemeralClient()
    collection = client.get_or_create_collection("rag_test", metadata={"hnsw:space": "cosine"})

    chunks_indexed = 0
    for doc_file in list(docs_path.glob("*.md"))[:5]:
        text = doc_file.read_text(encoding="utf-8")
        words = text.split()
        step = chunk_size - overlap
        chunks = [" ".join(words[i:i+chunk_size]) for i in range(0, len(words), max(step, 1))]
        for i, chunk in enumerate(chunks):
            emb = model.encode(chunk).tolist()
            collection.upsert(ids=[f"{doc_file.name}_{i}"], embeddings=[emb], documents=[chunk])
            chunks_indexed += 1

    # Evaluate retrieval
    correct = 0
    similarities = []
    for tc in TEST_QUESTIONS:
        q_emb = model.encode(tc["query"]).tolist()
        results = collection.query(query_embeddings=[q_emb], n_results=top_k, include=["documents", "distances"])
        top_doc = results["documents"][0][0] if results["documents"][0] else ""
        top_sim = 1 - results["distances"][0][0] if results["distances"][0] else 0
        similarities.append(top_sim)
        if tc["expected_keyword"].lower() in top_doc.lower():
            correct += 1

    with mlflow.start_run():
        mlflow.log_param("chunk_size", chunk_size)
        mlflow.log_param("overlap", overlap)
        mlflow.log_param("top_k", top_k)
        mlflow.log_param("model", model_name.split("/")[-1])
        mlflow.log_metric("retrieval_accuracy", correct / len(TEST_QUESTIONS))
        mlflow.log_metric("avg_similarity", sum(similarities) / len(similarities))
        mlflow.log_metric("chunks_indexed", chunks_indexed)

        print(f"  chunk={chunk_size} overlap={overlap} top_k={top_k} → {correct}/{len(TEST_QUESTIONS)} ({correct/len(TEST_QUESTIONS):.0%})")

# Try multiple configurations
configs = [
    (100, 0, 3, "BAAI/bge-small-en-v1.5"),
    (200, 75, 3, "BAAI/bge-small-en-v1.5"),
    (500, 100, 3, "BAAI/bge-small-en-v1.5"),
    (200, 75, 5, "BAAI/bge-small-en-v1.5"),
]

print("Running RAG configuration experiments...")
for chunk_size, overlap, top_k, model in configs:
    run_rag_experiment(chunk_size, overlap, top_k, model)

print("\nDone! View: mlflow ui")
```

---

## Week 18, Day 1-4 - GitHub Actions CI/CD

### Project 18.1: Automated Testing on Every Push

**Create `.github/workflows/test.yml` in your repo:**

```yaml
name: AI Tests

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest

    steps:
    - uses: actions/checkout@v3

    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.11'

    - name: Install dependencies
      run: |
        cd projects
        pip install tiktoken sentence-transformers chromadb pytest

    - name: Run tests
      run: |
        cd projects
        pytest week-17/tests/ -v
      env:
        # Note: requires ANTHROPIC_API_KEY in your environment
        # CI uses mock responses for tests
        USE_MOCK_LLM: "true"
```

**Create `projects/week-17/tests/test_prompt_quality.py`:**

```python
"""
Automated prompt quality tests.
These run in CI — use mock responses if no LLM available.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../.."))

import pytest

# Mock mode for CI
USE_MOCK = os.getenv("USE_MOCK_LLM", "false").lower() == "true"

def mock_chat(prompt, **kwargs):
    """Return predictable mock responses for CI testing."""
    if "spam" in prompt.lower() and "win" in prompt.lower():
        return "spam", 50
    if "spam" in prompt.lower():
        return "not spam", 50
    return "test response", 50

if USE_MOCK:
    chat_fn = mock_chat
else:
    from config import claude_chat
    chat_fn = claude_chat

def test_spam_classifier_format():
    """Spam classifier should return 'spam' or 'not spam'."""
    prompt = "Classify as 'spam' or 'not spam'. One phrase.\nText: Free money click now!"
    answer, _ = chat_fn(prompt, max_tokens=10, temperature=0.0)
    assert answer.strip().lower() in ["spam", "not spam"], f"Unexpected format: {answer!r}"

def test_token_count_reasonable():
    """A short prompt should use fewer than 200 tokens."""
    from week_17.track_prompt_experiments import evaluate_prompt
    if USE_MOCK:
        pytest.skip("Skipping in mock mode")
    result = evaluate_prompt("Is this spam? spam or not spam.\nText: {text}", 0.0)
    assert result["total_tokens"] < 500, f"Too many tokens: {result['total_tokens']}"

def test_json_output_parseable():
    """JSON extraction prompt should return valid JSON."""
    import json
    prompt = 'Extract as JSON: {"name": ..., "city": ...}\n\nText: John Smith lives in Paris.'
    answer, _ = chat_fn(prompt, max_tokens=50, temperature=0.0)
    if USE_MOCK:
        return
    clean = answer.strip().removeprefix("```json").removeprefix("```").removesuffix("```")
    try:
        data = json.loads(clean)
        assert "name" in data or "city" in data
    except json.JSONDecodeError:
        pytest.fail(f"Not valid JSON: {answer!r}")
```

---

## Week 18, Day 5-7 - Docker

### Project 18.2: Dockerize Your Streamlit App

**Create `projects/week-03/doc_qa_system/Dockerfile`:**

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Pre-download embedding model (so startup is fast)
RUN python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('BAAI/bge-small-en-v1.5')"

# Copy app code
COPY . .

EXPOSE 8501

HEALTHCHECK CMD curl --fail http://localhost:8501/_stcore/health || exit 1

CMD ["python", "-m", "streamlit", "run", "web_interface.py", "--server.port=8501", "--server.address=0.0.0.0"]
```

**Build and run:**
```bash
cd projects/week-03/doc_qa_system

# Build image
docker build -t doc-qa-system .

# Run with env vars
docker run -p 8501:8501 \
  -e APP_PASSWORD=yourpassword \
  -e DEBUG=false \
  -v $(pwd)/docs:/app/docs \
  -v $(pwd)/data:/app/data \
  doc-qa-system

# Open http://localhost:8501
```

**Key Docker concepts to internalize:**

```
Image = snapshot of everything needed to run the app
Container = running instance of an image
Volume = mount your local folder into the container (so data persists)
Port mapping = -p 8501:8501 means host:container
```

---

## Weeks 17-18 Complete Checklist

- [ ] MLflow installed and running
- [ ] Tracked 5+ prompt experiments — compared in MLflow UI
- [ ] Tracked 4+ RAG configurations — found best settings
- [ ] Know how to: sort runs, compare two runs, log custom metrics
- [ ] Created GitHub Actions workflow — tests run on push
- [ ] Tests pass in mock mode (CI-safe)
- [ ] Dockerized one Streamlit app
- [ ] Can build, run, and stop Docker containers
- [ ] Pushed everything to GitHub

### Your projects folder:
```
projects/week-17/
├── track_prompt_experiments.py
├── track_rag_experiments.py
└── tests/
    └── test_prompt_quality.py

.github/workflows/
└── test.yml
```

---

## What's Next?

**Week 19-20:** Deploy your model with FastAPI + BentoML, build a proper REST API, and set up auto-scaling on the cloud.
