# Weeks 9-10: RAG Deep Dive

> **Goal:** Stop using RAG as a black box. Understand every knob — chunking strategy, embedding model, retrieval settings — and measure the impact of each. Build a RAG system that hits 85%+ accuracy.

**Budget:** 2 weeks, 15-20 hours total. Heavy on experiments — you're a scientist this week.

---

## Week 9, Day 1-2 - Study + Chunking Strategy Comparison

### Study Materials (3-4 hours)

- [ ] Read: [RAG from Scratch](https://github.com/langchain-ai/rag-from-scratch) — 2 hours (skim the code, focus on concepts)
- [ ] Read: [Chunking Strategies](https://www.pinecone.io/learn/chunking-strategies/) — 1 hour
- [ ] Skim: [Vector Database Comparison](https://www.bentoml.com/blog/best-open-source-vector-databases) — 30 min

**Key questions this week answers:**
- What chunk size gives the best retrieval?
- Does overlap help?
- Which embedding model is best for your domain?
- Is top-3 retrieval better than top-5?

---

### Experiment 0: Build Your Eval Harness FIRST (1-2 hours)

**Do this before any other experiment.** Every experiment this week ends with "...so which config was better?" — and you can't answer that without a fixed test set and repeatable metrics. This small harness is the referee for everything that follows. Week 31 upgrades it to standardized RAGAS metrics with CI regression gates; the discipline starts now.

**File: `projects/week-09/golden_dataset.json`** — 20+ Q&A pairs from YOUR documents:

```json
[
  {
    "question": "What is the refund policy for cancelled bookings?",
    "expected_keywords": ["48 hours", "full refund"],
    "expected_source": "policies.md"
  },
  {
    "question": "How is RevPAR calculated?",
    "expected_keywords": ["revenue", "available rooms"],
    "expected_source": "metrics-guide.md"
  }
]
```

Rules for a good golden dataset:
- Write questions a real user would ask — not questions reverse-engineered from document sentences
- Mix difficulty: easy lookups, answers spanning multiple chunks, and 2-3 questions your docs *can't* answer (the system should say "I don't know", not hallucinate)
- Keep it FIXED for the whole week — changing the test set mid-experiment invalidates every comparison

**File: `projects/week-09/rag_eval.py`**

```python
"""
Minimal RAG eval harness — the referee for every Week 9-10 experiment.
Three metrics:
  1. retrieval_hit_rate  — did the right doc appear in top-K?
  2. answer_correctness  — do the expected keywords appear in the answer?
  3. faithfulness        — LLM-as-judge: is the answer supported by the context?
"""
import sys, os, json, csv
from datetime import datetime
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from config import claude_chat

def load_golden(path: str = "golden_dataset.json") -> list[dict]:
    with open(path) as f:
        return json.load(f)

def judge_faithfulness(question: str, context: str, answer: str) -> bool:
    """LLM-as-judge: is every claim in the answer supported by the context?"""
    prompt = f"""Context:
{context}

Question: {question}
Answer: {answer}

Is every factual claim in the Answer directly supported by the Context?
Reply with exactly 'yes' or 'no'."""
    verdict, _ = claude_chat(prompt, max_tokens=5, temperature=0.0)
    return verdict.strip().lower().startswith("yes")

def run_eval(retrieve_fn, answer_fn, config_name: str,
             golden_path: str = "golden_dataset.json") -> dict:
    """
    retrieve_fn(question) -> list of {"text": ..., "source": ...}
    answer_fn(question, chunks) -> answer string
    """
    golden = load_golden(golden_path)
    hits, correct, faithful = 0, 0, 0

    for case in golden:
        chunks = retrieve_fn(case["question"])
        sources = [c["source"] for c in chunks]
        if any(case["expected_source"] in s for s in sources):
            hits += 1

        context = "\n\n".join(c["text"] for c in chunks)
        answer = answer_fn(case["question"], chunks)
        if all(kw.lower() in answer.lower() for kw in case["expected_keywords"]):
            correct += 1
        if judge_faithfulness(case["question"], context, answer):
            faithful += 1

    n = len(golden)
    scores = {
        "config": config_name,
        "retrieval_hit_rate": round(hits / n, 3),
        "answer_correctness": round(correct / n, 3),
        "faithfulness": round(faithful / n, 3),
        "n_cases": n,
        "timestamp": datetime.now().isoformat(timespec="seconds"),
    }

    # Append to history so configs are comparable across the whole week
    write_header = not os.path.exists("eval_history.csv")
    with open("eval_history.csv", "a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(scores.keys()))
        if write_header:
            writer.writeheader()
        writer.writerow(scores)

    print(f"{config_name}: hit_rate={scores['retrieval_hit_rate']:.0%} "
          f"correctness={scores['answer_correctness']:.0%} "
          f"faithfulness={scores['faithfulness']:.0%}")
    return scores
```

**How to use it all week:** every experiment below wraps its configuration in a `retrieve_fn` and calls `run_eval(retrieve_fn, answer_fn, "500-words-overlap")`. By Friday, `eval_history.csv` is a leaderboard of every configuration you tried — that CSV *is* your findings document. The per-experiment keyword checks in the code below still work standalone, but route your final comparisons through this harness so the numbers are apples-to-apples.

---

### Experiment 1: Chunking Strategy Comparison

**What it does:** Indexes the same documents with different chunk sizes and measures retrieval accuracy on test questions.

**File: `projects/week-09/chunking_experiment.py`**

```python
"""
Compare chunking strategies:
- Fixed-size: 100, 200, 500, 1000 words
- With/without overlap
Measure: retrieval accuracy + index size
"""
import sys, os, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from config import claude_chat

import chromadb
from sentence_transformers import SentenceTransformer
from pathlib import Path

EMBEDDING_MODEL = SentenceTransformer("BAAI/bge-small-en-v1.5")

def chunk_text_fixed(text: str, chunk_size: int, overlap: int = 0) -> list[str]:
    """Split text into fixed-size word chunks with optional overlap."""
    words = text.split()
    chunks = []
    step = chunk_size - overlap
    for i in range(0, len(words), step):
        chunk = " ".join(words[i : i + chunk_size])
        if chunk:
            chunks.append(chunk)
    return chunks

def build_index(documents: dict[str, str], chunk_size: int, overlap: int, collection_name: str) -> tuple[chromadb.Collection, int]:
    """Index documents with given chunk settings. Returns collection + chunk count."""
    client = chromadb.EphemeralClient()
    collection = client.get_or_create_collection(collection_name, metadata={"hnsw:space": "cosine"})

    total_chunks = 0
    for filename, content in documents.items():
        chunks = chunk_text_fixed(content, chunk_size, overlap)
        for i, chunk in enumerate(chunks):
            embedding = EMBEDDING_MODEL.encode(chunk).tolist()
            collection.upsert(
                ids=[f"{filename}_{i}"],
                embeddings=[embedding],
                documents=[chunk],
                metadatas=[{"source": filename, "chunk_idx": i}],
            )
        total_chunks += len(chunks)

    return collection, total_chunks

def retrieve(collection: chromadb.Collection, query: str, top_k: int = 3) -> list[dict]:
    embedding = EMBEDDING_MODEL.encode(query).tolist()
    results = collection.query(query_embeddings=[embedding], n_results=top_k, include=["documents", "metadatas", "distances"])
    return [
        {"text": doc, "source": meta["source"], "similarity": 1 - dist}
        for doc, meta, dist in zip(results["documents"][0], results["metadatas"][0], results["distances"][0])
    ]

def eval_retrieval(collection: chromadb.Collection, test_cases: list[dict]) -> float:
    """
    Evaluate retrieval: does the right document appear in top-3 results?
    test_cases: [{"query": "...", "expected_source": "filename.md"}]
    """
    correct = 0
    for case in test_cases:
        results = retrieve(collection, case["query"])
        sources = [r["source"] for r in results]
        if any(case["expected_source"] in s for s in sources):
            correct += 1
    return correct / len(test_cases)

def run_chunking_experiment(documents: dict[str, str], test_cases: list[dict]):
    """Run all chunking strategies and report accuracy + index size."""
    configs = [
        (100,  0,  "100-no-overlap"),
        (200,  0,  "200-no-overlap"),
        (200,  75, "200-with-overlap"),
        (500,  0,  "500-no-overlap"),
        (500, 100, "500-with-overlap"),
        (1000, 0,  "1000-no-overlap"),
    ]

    print(f"\n{'Config':20} | {'Accuracy':10} | {'Chunks':8} | {'Avg Similarity':15}")
    print("-" * 65)

    for chunk_size, overlap, name in configs:
        collection, n_chunks = build_index(documents, chunk_size, overlap, f"exp_{name}")
        accuracy = eval_retrieval(collection, test_cases)

        # Avg similarity for first test case
        results = retrieve(collection, test_cases[0]["query"])
        avg_sim = sum(r["similarity"] for r in results) / len(results) if results else 0

        print(f"{name:20} | {accuracy*100:7.0f}%   | {n_chunks:8} | {avg_sim:13.2%}")


# ── Plug in your own documents and test cases ────────────────────
if __name__ == "__main__":
    # Load your actual docs
    docs_path = Path("../week-03/doc_qa_system/docs")
    documents = {}
    if docs_path.exists():
        for f in list(docs_path.glob("*.md"))[:5]:  # first 5 docs
            documents[f.name] = f.read_text(encoding="utf-8")

    if not documents:
        # Fallback: synthetic docs
        documents = {
            "intro.md": "Machine learning is a subset of AI. " * 200,
            "advanced.md": "Deep learning uses neural networks with many layers. " * 200,
        }

    # Test cases: queries where we know which doc should match
    test_cases = [
        {"query": "What is machine learning?", "expected_source": "intro"},
        {"query": "How do neural networks work?", "expected_source": "advanced"},
    ]

    run_chunking_experiment(documents, test_cases)
    print("\nConclusion: Note which chunk size gives best accuracy for YOUR docs.")
    print("Rule of thumb: 200-500 words with 20-30% overlap works well for most docs.")
```

---

## Week 9, Day 3-5 - Embedding Model Comparison

### Experiment 2: Embedding Model Benchmark

**What it does:** Tests 3 embedding models on your actual documents. Measures speed, accuracy, and cost (all free/local).

**File: `projects/week-09/embedding_comparison.py`**

```python
"""
Compare embedding models:
- all-MiniLM-L6-v2      (87MB, fast, decent accuracy)
- BAAI/bge-small-en-v1.5 (133MB, fast, better accuracy)
- all-mpnet-base-v2     (420MB, slower, high accuracy)

Metric: retrieval accuracy on domain-specific queries
"""
import time
from sentence_transformers import SentenceTransformer
import chromadb
from pathlib import Path

MODELS_TO_TEST = [
    "all-MiniLM-L6-v2",
    "BAAI/bge-small-en-v1.5",
    "all-mpnet-base-v2",
]

def benchmark_model(model_name: str, documents: dict[str, str], test_cases: list[dict]) -> dict:
    print(f"\nLoading {model_name}...")
    load_start = time.time()
    model = SentenceTransformer(model_name)
    load_time = time.time() - load_start

    # Index documents
    client = chromadb.EphemeralClient()
    collection = client.get_or_create_collection("test", metadata={"hnsw:space": "cosine"})

    index_start = time.time()
    for fname, content in documents.items():
        words = content.split()
        chunks = [" ".join(words[i:i+200]) for i in range(0, len(words), 150)]
        for i, chunk in enumerate(chunks):
            emb = model.encode(chunk).tolist()
            collection.upsert(ids=[f"{fname}_{i}"], embeddings=[emb], documents=[chunk])
    index_time = time.time() - index_start

    # Query benchmark
    query_times = []
    correct = 0
    confidences = []

    for case in test_cases:
        q_start = time.time()
        q_emb = model.encode(case["query"]).tolist()
        results = collection.query(query_embeddings=[q_emb], n_results=3, include=["documents", "distances"])
        q_time = time.time() - q_start
        query_times.append(q_time)

        confidence = 1 - results["distances"][0][0] if results["distances"][0] else 0
        confidences.append(confidence)

        # Check if expected text appears in top result
        top_result = results["documents"][0][0] if results["documents"][0] else ""
        if case.get("expected_keyword", "").lower() in top_result.lower():
            correct += 1

    return {
        "model": model_name,
        "load_time": load_time,
        "index_time": index_time,
        "avg_query_ms": sum(query_times) / len(query_times) * 1000,
        "accuracy": correct / len(test_cases) if test_cases else 0,
        "avg_confidence": sum(confidences) / len(confidences) if confidences else 0,
    }

if __name__ == "__main__":
    # Load your docs
    docs_path = Path("../week-03/doc_qa_system/docs")
    documents = {}
    if docs_path.exists():
        for f in list(docs_path.glob("*.md"))[:10]:
            documents[f.name] = f.read_text(encoding="utf-8")

    if not documents:
        documents = {"test.md": ("The sky is blue. " * 100 + "Water is wet. " * 100)}

    test_cases = [
        {"query": "What color is the sky?", "expected_keyword": "blue"},
        {"query": "What is the state of water?", "expected_keyword": "wet"},
    ]

    results = []
    for model_name in MODELS_TO_TEST:
        try:
            r = benchmark_model(model_name, documents, test_cases)
            results.append(r)
        except Exception as e:
            print(f"Skipping {model_name}: {e}")

    print(f"\n{'Model':30} | {'Load':6} | {'Query ms':9} | {'Accuracy':10} | {'Avg Conf'}")
    print("-" * 75)
    for r in results:
        print(f"{r['model']:30} | {r['load_time']:4.1f}s | {r['avg_query_ms']:7.1f}ms | {r['accuracy']*100:7.0f}%   | {r['avg_confidence']:.2%}")
```

---

## Week 9-10, Day 6-10 - Retrieval Optimization

### Experiment 3: Top-K and Re-ranking

**File: `projects/week-09/retrieval_optimization.py`**

```python
"""
Test different retrieval configurations:
- Top-K: 1, 3, 5, 10
- With/without re-ranking
- MMR (Maximal Marginal Relevance) to reduce redundancy
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from config import claude_chat

import chromadb
from sentence_transformers import SentenceTransformer, CrossEncoder
from pathlib import Path

EMBEDDER = SentenceTransformer("BAAI/bge-small-en-v1.5")

def retrieve_topk(collection, query: str, k: int) -> list[dict]:
    emb = EMBEDDER.encode(query).tolist()
    results = collection.query(query_embeddings=[emb], n_results=k, include=["documents", "distances"])
    return [
        {"text": doc, "similarity": 1 - dist}
        for doc, dist in zip(results["documents"][0], results["distances"][0])
    ]

def rerank(chunks: list[dict], query: str) -> list[dict]:
    """Use cross-encoder for more accurate relevance scoring."""
    try:
        reranker = CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2")
        pairs = [(query, c["text"]) for c in chunks]
        scores = reranker.predict(pairs)
        for chunk, score in zip(chunks, scores):
            chunk["rerank_score"] = float(score)
        return sorted(chunks, key=lambda x: x["rerank_score"], reverse=True)
    except Exception:
        return chunks  # fallback if cross-encoder not available

def eval_with_llm(collection, query: str, expected_keywords: list[str], top_k: int, use_rerank: bool) -> dict:
    """Retrieve chunks, optionally rerank, generate answer, check if expected info is present."""
    chunks = retrieve_topk(collection, query, top_k)
    if use_rerank:
        chunks = rerank(chunks[:top_k], query)

    context = "\n\n".join(c["text"] for c in chunks[:3])
    prompt = f"Context:\n{context}\n\nQuestion: {query}\n\nAnswer briefly:"
    answer, tokens = claude_chat(prompt, max_tokens=100, temperature=0.0)

    found = sum(1 for kw in expected_keywords if kw.lower() in answer.lower())
    return {
        "top_k": top_k,
        "rerank": use_rerank,
        "keywords_found": found,
        "total_keywords": len(expected_keywords),
        "tokens": tokens,
        "top_similarity": chunks[0]["similarity"] if chunks else 0,
    }


# ── Run experiment ────────────────────────────────────────────────
print("Build your collection first, then call eval_with_llm with different top_k values.")
print("Compare accuracy vs token cost tradeoff.")
print("\nKey findings to document:")
print("  - Does top_k=5 improve accuracy over top_k=3?")
print("  - Does reranking help? How much does it slow things down?")
print("  - What's the token cost of sending 10 chunks vs 3?")
```

---

## Week 10 - Production RAG System

### Project: Advanced Doc Q&A with All Optimizations

Apply all the lessons from Week 9 experiments to your existing doc Q&A system.

**Upgrade checklist for your existing system:**

```python
# From your experiments, apply the best settings:

# 1. Chunk size — use whatever won in Experiment 1
CHUNK_SIZE = 200    # adjust based on your findings
CHUNK_OVERLAP = 75

# 2. Embedding model — use whatever won in Experiment 2
EMBEDDING_MODEL = "BAAI/bge-small-en-v1.5"  # or the winner

# 3. Top-K — use whatever won in Experiment 3
TOP_K_CHUNKS = 3  # adjust based on your findings

# 4. Add citations in answer
ANSWER_PROMPT = """Answer the question using only the provided context.
After your answer, list the sources you used.

Context:
{context}

Question: {query}

Answer (include [Source: filename] citations):"""

# 5. Add a test suite — 20 questions with known answers
TEST_SUITE = [
    {"query": "...", "expected_keywords": ["...", "..."], "source_doc": "..."},
    # ... 19 more
]

# Run nightly: python test_rag.py and alert if accuracy drops below 80%
```

**Success metrics (from curriculum):**
- 85%+ accuracy on 50 test questions
- < 2 second response time (measure with your load_test.py from Week 7)
- All answers include source citations
- Cost < $0.01 per query

---

## Weeks 9-10 Complete Checklist

- [ ] Built golden dataset (20+ Q&A pairs) + eval harness BEFORE running experiments
- [ ] Ran chunking experiment — documented best chunk size for your docs
- [ ] Ran embedding model benchmark — documented winner + why
- [ ] Ran top-K experiment — found optimal K
- [ ] Upgraded your production RAG system with best settings
- [ ] Added citation support (sources shown with every answer)
- [ ] Built and ran a 20-question test suite
- [ ] Hit 85%+ accuracy on test suite
- [ ] P95 response time < 2 seconds
- [ ] Pushed all experiments + upgraded system to GitHub

### Your projects folder:
```
projects/week-09/
├── golden_dataset.json      (20+ Q&A pairs — build FIRST)
├── rag_eval.py              (the shared eval harness)
├── eval_history.csv         (auto-generated — your config leaderboard)
├── chunking_experiment.py
├── embedding_comparison.py
├── retrieval_optimization.py
└── chunking_results.md      (your documented findings)
```

---

## What's Next?

**Week 11-12:** Go deeper on vector databases — build a semantic search engine from scratch, learn HNSW indexing, and build a duplicate detection system.
