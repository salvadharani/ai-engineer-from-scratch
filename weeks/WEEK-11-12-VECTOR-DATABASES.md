# Weeks 11-12: Vector Databases & Embeddings

> **Goal:** Understand what's happening inside a vector database — not just how to call the API. Build a semantic search engine and a duplicate detector from scratch.

**Budget:** 2 weeks, 15-18 hours total.

---

## Week 11, Day 1-2 - Study + Semantic Search Engine

### Study Materials (3 hours)

- [ ] Read: [Understanding Embeddings](https://platform.openai.com/docs/guides/embeddings) — 1.5 hours
- [ ] Watch: [Vector Databases Explained](https://www.youtube.com/watch?v=klTvEwg3oJ4) — 1 hour (watch at 1.5x)
- [ ] Skim: [HNSW Algorithm Explained](https://www.pinecone.io/learn/hnsw/) — 30 min

**Core mental models:**

**What is an embedding?**
```
"The cat sat on the mat"  →  [0.12, -0.45, 0.78, ...]  (384 numbers)
"A feline rested on the rug" →  [0.11, -0.43, 0.77, ...]  (similar numbers!)
"The stock market crashed"   →  [-0.89, 0.23, -0.12, ...] (very different numbers)
```
Embeddings capture *meaning*, not keywords. That's why semantic search is different from `grep`.

**What does a vector DB do?**
```
Store: save (embedding, metadata) pairs
Query: given a query embedding, find the N most similar stored embeddings
       using cosine similarity or euclidean distance
Speed: HNSW index makes this O(log n) instead of O(n)
```

**Cosine similarity:**
```python
# 1.0 = identical direction = same meaning
# 0.0 = perpendicular = unrelated
# -1.0 = opposite direction (rare in practice)
similarity = 1 - cosine_distance
```

---

### Project 11.1: Semantic Search Engine

**What it does:** Index 10K+ text items and search them semantically. Returns the most relevant results for any natural language query — even if the exact words don't match.

**File: `projects/week-11/semantic_search.py`**

```python
"""
Semantic Search Engine
- Index: any list of text items + metadata
- Search: natural language query → ranked results
- Supports: filters, pagination, hybrid (semantic + keyword)
"""
import sys, os, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import chromadb
from sentence_transformers import SentenceTransformer
from pathlib import Path
import json

EMBED_MODEL = SentenceTransformer("BAAI/bge-small-en-v1.5")
DB_PATH = Path("data/semantic_search_db")
DB_PATH.mkdir(parents=True, exist_ok=True)


class SemanticSearchEngine:
    def __init__(self, collection_name: str = "search_index"):
        self.client = chromadb.PersistentClient(path=str(DB_PATH))
        self.collection = self.client.get_or_create_collection(
            collection_name,
            metadata={"hnsw:space": "cosine"}
        )
        self.model = EMBED_MODEL

    def index(self, items: list[dict], batch_size: int = 100) -> int:
        """
        Index a list of items.
        Each item: {"id": "...", "text": "...", "metadata": {...}}
        Returns number of items indexed.
        """
        total = 0
        for i in range(0, len(items), batch_size):
            batch = items[i : i + batch_size]
            ids = [str(item["id"]) for item in batch]
            texts = [item["text"] for item in batch]
            metadatas = [item.get("metadata", {}) for item in batch]

            embeddings = self.model.encode(texts).tolist()
            self.collection.upsert(
                ids=ids, embeddings=embeddings,
                documents=texts, metadatas=metadatas
            )
            total += len(batch)
            if (i // batch_size + 1) % 10 == 0:
                print(f"  Indexed {total}/{len(items)}...")

        return total

    def search(self, query: str, top_k: int = 10, filters: dict = None) -> list[dict]:
        """
        Search semantically.
        filters: ChromaDB where clause e.g. {"category": "tech"}
        """
        query_embedding = self.model.encode(query).tolist()
        kwargs = {
            "query_embeddings": [query_embedding],
            "n_results": top_k,
            "include": ["documents", "metadatas", "distances"],
        }
        if filters:
            kwargs["where"] = filters

        results = self.collection.query(**kwargs)

        return [
            {
                "text": doc,
                "metadata": meta,
                "similarity": round(1 - dist, 4),
                "rank": i + 1,
            }
            for i, (doc, meta, dist) in enumerate(zip(
                results["documents"][0],
                results["metadatas"][0],
                results["distances"][0],
            ))
        ]

    def hybrid_search(self, query: str, top_k: int = 10) -> list[dict]:
        """
        Hybrid: combine semantic results + keyword matching.
        Simple implementation: boost items where query words appear in text.
        """
        semantic_results = self.search(query, top_k=top_k * 2)
        query_words = set(query.lower().split())

        for r in semantic_results:
            text_words = set(r["text"].lower().split())
            keyword_overlap = len(query_words & text_words) / len(query_words) if query_words else 0
            # Blend: 70% semantic, 30% keyword
            r["hybrid_score"] = (r["similarity"] * 0.7) + (keyword_overlap * 0.3)

        return sorted(semantic_results, key=lambda x: x["hybrid_score"], reverse=True)[:top_k]

    def count(self) -> int:
        return self.collection.count()


# ── Demo: index Wikipedia-style articles ─────────────────────────
SAMPLE_ARTICLES = [
    {"id": 1, "text": "Python is a high-level programming language known for its clear syntax and readability.", "metadata": {"category": "tech", "topic": "programming"}},
    {"id": 2, "text": "Machine learning is a subset of artificial intelligence that enables systems to learn from data.", "metadata": {"category": "tech", "topic": "ai"}},
    {"id": 3, "text": "The Eiffel Tower is an iron lattice tower located in Paris, built in 1889.", "metadata": {"category": "travel", "topic": "landmarks"}},
    {"id": 4, "text": "Photosynthesis is the process by which plants convert sunlight into food using carbon dioxide and water.", "metadata": {"category": "science", "topic": "biology"}},
    {"id": 5, "text": "Neural networks are computing systems inspired by the biological neural networks in animal brains.", "metadata": {"category": "tech", "topic": "ai"}},
    {"id": 6, "text": "The Amazon rainforest produces 20% of the world's oxygen and houses 10% of all species on Earth.", "metadata": {"category": "science", "topic": "ecology"}},
    {"id": 7, "text": "SQL is a standard language for accessing and manipulating relational databases.", "metadata": {"category": "tech", "topic": "databases"}},
    {"id": 8, "text": "The Great Wall of China stretches over 13,000 miles and was built to protect against invasions.", "metadata": {"category": "travel", "topic": "landmarks"}},
    {"id": 9, "text": "Deep learning uses multiple layers of neural networks to learn representations of data.", "metadata": {"category": "tech", "topic": "ai"}},
    {"id": 10, "text": "Climate change refers to long-term shifts in global temperatures caused by human activities.", "metadata": {"category": "science", "topic": "environment"}},
]

if __name__ == "__main__":
    engine = SemanticSearchEngine("demo")
    n = engine.index(SAMPLE_ARTICLES)
    print(f"Indexed {n} articles. Total in DB: {engine.count()}")

    queries = [
        ("How do computers learn from data?", None),
        ("Famous structures to visit in Europe", None),
        ("AI and neural networks", {"category": "tech"}),  # with filter
    ]

    for query, filters in queries:
        print(f"\nQuery: '{query}'" + (f" | Filter: {filters}" if filters else ""))
        print("-" * 60)
        results = engine.search(query, top_k=3, filters=filters)
        for r in results:
            print(f"  [{r['similarity']:.2%}] {r['text'][:80]}")

    # Compare semantic vs hybrid
    print("\n--- Semantic vs Hybrid comparison ---")
    q = "AI machine learning deep"
    sem = engine.search(q, top_k=3)
    hyb = engine.hybrid_search(q, top_k=3)
    print(f"Semantic top result:  {sem[0]['text'][:60]}")
    print(f"Hybrid top result:    {hyb[0]['text'][:60]}")
```

---

## Week 11-12, Day 3-7 - Duplicate Detection System

### Project 11.2: Near-Duplicate Detector

**What it does:** Finds documents that are near-duplicates — same meaning, different words. Useful for deduplicating knowledge bases, detecting plagiarism, or merging similar tickets.

**File: `projects/week-11/duplicate_detector.py`**

```python
"""
Near-Duplicate Document Detector
Uses cosine similarity between embeddings to find duplicates.
Configurable similarity threshold.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from sentence_transformers import SentenceTransformer
import numpy as np
from itertools import combinations

MODEL = SentenceTransformer("BAAI/bge-small-en-v1.5")

def compute_similarity(emb1: list[float], emb2: list[float]) -> float:
    """Cosine similarity between two embeddings."""
    a, b = np.array(emb1), np.array(emb2)
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))

def find_duplicates(documents: list[dict], threshold: float = 0.90) -> list[dict]:
    """
    Find near-duplicate pairs.
    documents: [{"id": "...", "text": "..."}]
    threshold: similarity above this = duplicate (0.90 = very similar, 0.75 = somewhat similar)
    """
    print(f"Embedding {len(documents)} documents...")
    texts = [d["text"] for d in documents]
    embeddings = MODEL.encode(texts).tolist()

    pairs = []
    for i, j in combinations(range(len(documents)), 2):
        sim = compute_similarity(embeddings[i], embeddings[j])
        if sim >= threshold:
            pairs.append({
                "id_a": documents[i]["id"],
                "id_b": documents[j]["id"],
                "text_a": documents[i]["text"][:100],
                "text_b": documents[j]["text"][:100],
                "similarity": round(sim, 4),
            })

    return sorted(pairs, key=lambda x: x["similarity"], reverse=True)

def cluster_duplicates(documents: list[dict], threshold: float = 0.90) -> list[list[str]]:
    """
    Group duplicates into clusters.
    Each cluster = all documents that are duplicates of each other.
    """
    texts = [d["text"] for d in documents]
    embeddings = MODEL.encode(texts).tolist()

    # Build adjacency
    n = len(documents)
    adj = {i: set() for i in range(n)}
    for i, j in combinations(range(n), 2):
        if compute_similarity(embeddings[i], embeddings[j]) >= threshold:
            adj[i].add(j)
            adj[j].add(i)

    # BFS to find connected components
    visited = set()
    clusters = []
    for start in range(n):
        if start in visited:
            continue
        cluster = []
        queue = [start]
        while queue:
            node = queue.pop(0)
            if node in visited:
                continue
            visited.add(node)
            cluster.append(documents[node]["id"])
            queue.extend(adj[node] - visited)
        if len(cluster) > 1:
            clusters.append(cluster)

    return clusters


# ── Test it ──────────────────────────────────────────────────────
TEST_DOCS = [
    {"id": "a", "text": "How do I reset my password?"},
    {"id": "b", "text": "I forgot my password and need to reset it"},
    {"id": "c", "text": "Password reset instructions needed"},
    {"id": "d", "text": "My order hasn't arrived yet"},
    {"id": "e", "text": "I haven't received my package"},
    {"id": "f", "text": "Where is my shipment?"},
    {"id": "g", "text": "Request for refund on damaged item"},
    {"id": "h", "text": "I want a refund because my product was broken"},
    {"id": "i", "text": "The weather today is sunny and warm"},
]

if __name__ == "__main__":
    print("=== Near-Duplicate Detection ===\n")

    for threshold in [0.85, 0.75, 0.65]:
        pairs = find_duplicates(TEST_DOCS, threshold=threshold)
        print(f"Threshold {threshold}: {len(pairs)} duplicate pairs found")
        for p in pairs:
            print(f"  [{p['similarity']:.2%}] '{p['text_a'][:50]}...' ↔ '{p['text_b'][:50]}...'")
        print()

    clusters = cluster_duplicates(TEST_DOCS, threshold=0.75)
    print(f"=== Clusters at threshold 0.75 ===")
    for i, cluster in enumerate(clusters):
        print(f"Cluster {i+1}: {cluster}")
        for doc_id in cluster:
            text = next(d["text"] for d in TEST_DOCS if d["id"] == doc_id)
            print(f"  - {text}")
```

---

## Week 12 - Deep Dive Questions

After running both projects, answer these:

**1. Similarity threshold tuning:**
- At what threshold do you start getting false positives (non-duplicates flagged)?
- At what threshold do you start missing true duplicates?
- Write your rule: "For [your use case], I use threshold X because..."

**2. Scale math:**
- You have 100K support tickets and want to deduplicate them
- Brute force: N²/2 comparisons = 5 billion similarity calculations — too slow
- How would you make this fast? (Hint: use the vector DB to find approximate nearest neighbors instead)

**3. Hybrid search vs pure semantic:**
- Run the same 5 queries with both methods
- Document 2 cases where hybrid wins and 2 where pure semantic wins
- When does keyword overlap help? When does it hurt?

---

## Weeks 11-12 Complete Checklist

- [ ] Can explain cosine similarity in plain English
- [ ] Built semantic search engine (10+ items indexed)
- [ ] Tested semantic vs keyword vs hybrid search
- [ ] Built duplicate detector with configurable threshold
- [ ] Ran threshold experiment — documented findings
- [ ] Answered all deep dive questions
- [ ] Pushed code to GitHub

### Your projects folder:
```
projects/week-11/
├── semantic_search.py
├── duplicate_detector.py
└── vector_db_notes.md    (your findings + answers to deep dive questions)
```

---

## What's Next?

**Week 13-14:** Build AI agents — systems that can use tools, reason about what to do next, and complete multi-step tasks without human intervention.
