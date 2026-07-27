# Week 31: LLM Evaluation with RAGAS

> **Goal:** Stop guessing whether your RAG system is good. Build an automated evaluation pipeline using RAGAS that gives you real scores for faithfulness, relevancy, and recall — and catches regressions before users do.

**Budget:** 1 week, 12-15 hours total.

---

## The Evaluation Mental Model

```
Without evaluation (what most people do):
  You: "Does it seem right?"
  User: "The answer was wrong 3 days ago"
  You: "I have no idea when it broke or why"

With RAGAS evaluation:
  Faithfulness:    85% → answer grounded in retrieved docs
  Answer Relevancy: 91% → answer actually addresses the question
  Context Recall:  78% → right docs retrieved 78% of the time

  You: "Context recall dropped from 78% → 52% after adding 40 new docs"
  → Re-tune chunking or retrieval, watch score recover
```

**The 4 RAGAS metrics:**

| Metric | What it measures | Why it matters |
|--------|-----------------|----------------|
| Faithfulness | Is the answer grounded in the retrieved context? | Catches hallucinations |
| Answer Relevancy | Does the answer actually address the question? | Catches off-topic responses |
| Context Precision | Are the retrieved chunks actually relevant? | Catches retrieval noise |
| Context Recall | Did retrieval find all relevant information? | Catches retrieval gaps |

---

## Day 1-2: Install + Build Your Eval Dataset

### Install

```bash
cd ~/ai-engineer-from-scratch/projects
source venv/bin/activate
pip install ragas datasets
```

### Project 31.1: Build a Golden Dataset

**What it is:** 20-50 hand-crafted (question, expected_answer, relevant_document) triples that define "correct" behavior. This is your regression suite.

**File: `projects/week-31/build_eval_dataset.py`**

```python
"""
Build a golden evaluation dataset for your RAG system.
These Q&A pairs define what "correct" looks like.
Run once to generate eval_dataset.json, then use it for all future evaluations.
"""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from pathlib import Path

# Golden dataset: hand-written questions with expected answer keywords
# These are questions you KNOW the answers to from your documents
GOLDEN_DATASET = [
    {
        "question": "What is the refund policy?",
        "ground_truth": "All purchases are eligible for a full refund within 30 days. Contact support with your order ID.",
        "relevant_doc": "policies.md"
    },
    {
        "question": "How long does standard shipping take?",
        "ground_truth": "Standard shipping takes 3-5 business days.",
        "relevant_doc": "policies.md"
    },
    {
        "question": "How do I reset my password?",
        "ground_truth": "Go to Settings > Security > Change Password. You will receive a reset email within 5 minutes.",
        "relevant_doc": "policies.md"
    },
    {
        "question": "What is the cost of express shipping?",
        "ground_truth": "Express shipping is available for $15 and delivers next business day.",
        "relevant_doc": "policies.md"
    },
    # Add 15-45 more questions specific to your domain
    # Rule: only add questions your docs actually answer
]

OUTPUT_PATH = Path("projects/week-31/eval_dataset.json")
OUTPUT_PATH.parent.mkdir(exist_ok=True)

if __name__ == "__main__":
    with open(OUTPUT_PATH, "w") as f:
        json.dump(GOLDEN_DATASET, f, indent=2)
    print(f"Saved {len(GOLDEN_DATASET)} eval cases to {OUTPUT_PATH}")
    print("\nNext: run evaluate_rag.py to score your system against this dataset")
```

**Your task:** Replace the 4 example cases with 20+ questions from documents in your chosen domain. These become your permanent regression suite.

---

## Day 3-5: Run RAGAS Evaluation

### Project 31.2: RAGAS Evaluator

**File: `projects/week-31/evaluate_rag.py`**

```python
"""
Evaluate your RAG system using RAGAS metrics.
Generates scores for: faithfulness, answer_relevancy, context_precision, context_recall.

Run: python week-31/evaluate_rag.py
"""
import sys, os, json, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from pathlib import Path
from config import claude_chat_messages, MODELS
from datasets import Dataset
from ragas import evaluate
from ragas.metrics import (
    faithfulness,
    answer_relevancy,
    context_precision,
    context_recall,
)

EVAL_DATASET_PATH = Path("week-31/eval_dataset.json")


def load_rag_engine():
    """Load your existing RAG engine from week-03."""
    rag_path = Path("week-03/doc_qa_system")
    sys.path.insert(0, str(rag_path))
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "doc_qa_system", rag_path / "doc_qa_system.py"
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.DocumentQASystem()


def build_ragas_dataset(rag_engine, golden_dataset: list) -> Dataset:
    """
    Run each golden question through your RAG system.
    Collect: question, answer, contexts, ground_truth.
    """
    questions = []
    answers = []
    contexts = []
    ground_truths = []

    print(f"Running {len(golden_dataset)} questions through RAG system...")

    for i, case in enumerate(golden_dataset):
        print(f"  [{i+1}/{len(golden_dataset)}] {case['question'][:60]}")
        try:
            result = rag_engine.answer_question(case["question"])
            questions.append(case["question"])
            answers.append(result["answer"])
            # RAGAS expects a list of context strings per question
            contexts.append([chunk["text"] for chunk in result.get("chunks", [])])
            ground_truths.append(case["ground_truth"])
            time.sleep(0.5)  # avoid rate limiting
        except Exception as e:
            print(f"    ERROR: {e} — skipping")

    return Dataset.from_dict({
        "question": questions,
        "answer": answers,
        "contexts": contexts,
        "ground_truth": ground_truths,
    })


def run_evaluation(dataset: Dataset) -> dict:
    """Run RAGAS metrics against the dataset."""
    print("\nRunning RAGAS evaluation (this calls the LLM, takes ~2 min)...")

    result = evaluate(
        dataset,
        metrics=[faithfulness, answer_relevancy, context_precision, context_recall],
    )

    return {
        "faithfulness": round(float(result["faithfulness"]), 3),
        "answer_relevancy": round(float(result["answer_relevancy"]), 3),
        "context_precision": round(float(result["context_precision"]), 3),
        "context_recall": round(float(result["context_recall"]), 3),
        "overall": round(sum([
            result["faithfulness"],
            result["answer_relevancy"],
            result["context_precision"],
            result["context_recall"],
        ]) / 4, 3),
    }


def save_results(scores: dict, n_questions: int):
    """Save scores to JSON for trend tracking."""
    import datetime
    results_path = Path("week-31/eval_results.jsonl")
    entry = {
        "timestamp": datetime.datetime.now().isoformat(),
        "n_questions": n_questions,
        **scores,
    }
    with open(results_path, "a") as f:
        f.write(json.dumps(entry) + "\n")
    print(f"\nResults saved to {results_path}")


def print_scorecard(scores: dict):
    """Print a readable scorecard."""
    thresholds = {
        "faithfulness": 0.80,
        "answer_relevancy": 0.80,
        "context_precision": 0.70,
        "context_recall": 0.70,
    }

    print("\n" + "=" * 50)
    print("RAGAS EVALUATION SCORECARD")
    print("=" * 50)
    for metric, score in scores.items():
        if metric == "overall":
            continue
        threshold = thresholds.get(metric, 0.75)
        status = "PASS" if score >= threshold else "FAIL"
        bar = "█" * int(score * 20) + "░" * (20 - int(score * 20))
        print(f"  {metric:20} {bar} {score:.0%}  [{status}] (target: {threshold:.0%})")
    print(f"\n  Overall:             {scores['overall']:.0%}")
    print("=" * 50)

    # Diagnosis
    if scores.get("faithfulness", 1) < 0.80:
        print("\nDIAGNOSIS: Low faithfulness → LLM is hallucinating beyond the context")
        print("  FIX: Add 'only answer from the provided context' to your system prompt")
    if scores.get("context_recall", 1) < 0.70:
        print("\nDIAGNOSIS: Low context recall → retrieval is missing relevant chunks")
        print("  FIX: Reduce CHUNK_SIZE (try 150-200), increase TOP_K_CHUNKS (try 5)")
    if scores.get("context_precision", 1) < 0.70:
        print("\nDIAGNOSIS: Low context precision → retrieval returning irrelevant chunks")
        print("  FIX: Raise MIN_SIMILARITY_SCORE, or try reranking")
    if scores.get("answer_relevancy", 1) < 0.80:
        print("\nDIAGNOSIS: Low answer relevancy → answers are vague or off-topic")
        print("  FIX: Strengthen your system prompt to be more direct and specific")


if __name__ == "__main__":
    if not EVAL_DATASET_PATH.exists():
        print(f"No eval dataset at {EVAL_DATASET_PATH}")
        print("Run build_eval_dataset.py first.")
        sys.exit(1)

    with open(EVAL_DATASET_PATH) as f:
        golden_dataset = json.load(f)

    rag_engine = load_rag_engine()
    dataset = build_ragas_dataset(rag_engine, golden_dataset)
    scores = run_evaluation(dataset)
    print_scorecard(scores)
    save_results(scores, n_questions=len(golden_dataset))
```

---

## Day 6-7: Regression Testing in CI

### Project 31.3: Eval as a Test

Make evaluation part of your CI pipeline so regressions are caught automatically.

**File: `projects/week-31/test_rag_eval.py`**

```python
"""
Regression test: RAG system must meet minimum RAGAS thresholds.
Run: pytest week-31/test_rag_eval.py -v

Add to GitHub Actions to catch regressions on every push.
"""
import sys, os, json, pytest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from pathlib import Path

# Minimum acceptable scores — adjust after your baseline run
MIN_SCORES = {
    "faithfulness": 0.75,
    "answer_relevancy": 0.75,
    "context_precision": 0.65,
    "context_recall": 0.65,
}

RESULTS_PATH = Path("week-31/eval_results.jsonl")


def get_latest_scores() -> dict | None:
    """Get the most recent eval scores."""
    if not RESULTS_PATH.exists():
        return None
    lines = RESULTS_PATH.read_text().strip().split("\n")
    if not lines:
        return None
    return json.loads(lines[-1])


@pytest.fixture(scope="module")
def latest_scores():
    scores = get_latest_scores()
    if scores is None:
        pytest.skip("No eval results found. Run evaluate_rag.py first.")
    return scores


def test_faithfulness(latest_scores):
    """LLM answers must be grounded in retrieved context."""
    score = latest_scores["faithfulness"]
    assert score >= MIN_SCORES["faithfulness"], (
        f"Faithfulness {score:.0%} below threshold {MIN_SCORES['faithfulness']:.0%}. "
        "LLM may be hallucinating."
    )


def test_answer_relevancy(latest_scores):
    """Answers must directly address the question."""
    score = latest_scores["answer_relevancy"]
    assert score >= MIN_SCORES["answer_relevancy"], (
        f"Answer relevancy {score:.0%} below threshold {MIN_SCORES['answer_relevancy']:.0%}."
    )


def test_context_precision(latest_scores):
    """Retrieval must return relevant chunks."""
    score = latest_scores["context_precision"]
    assert score >= MIN_SCORES["context_precision"], (
        f"Context precision {score:.0%} below threshold {MIN_SCORES['context_precision']:.0%}. "
        "Retrieval returning too much noise."
    )


def test_context_recall(latest_scores):
    """Retrieval must find all relevant information."""
    score = latest_scores["context_recall"]
    assert score >= MIN_SCORES["context_recall"], (
        f"Context recall {score:.0%} below threshold {MIN_SCORES['context_recall']:.0%}. "
        "Retrieval missing relevant chunks."
    )
```

**Add to `.github/workflows/ci.yml`:**

```yaml
  eval:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.11"
      - run: pip install ragas datasets pytest
      - run: python projects/week-31/evaluate_rag.py
      - run: pytest projects/week-31/test_rag_eval.py -v
```

---

## Week 31 Checklist

```
[ ] pip install ragas datasets
[ ] Built golden dataset (20+ Q&A pairs from your real docs)
[ ] Ran evaluate_rag.py — have baseline scores
[ ] All 4 RAGAS metrics above threshold (or understand why they're not)
[ ] Regression test passes: pytest week-31/test_rag_eval.py
[ ] Added eval step to GitHub Actions CI
[ ] Saved baseline scores in eval_results.jsonl (track trends over time)
```

### Your projects folder:
```
projects/week-31/
├── build_eval_dataset.py
├── eval_dataset.json       (your golden 20+ Q&A pairs)
├── evaluate_rag.py
├── eval_results.jsonl      (one entry per run — track trends)
└── test_rag_eval.py        (pytest regression test)
```

### Target Scores
```
Faithfulness:      > 80%   (LLM stays grounded in context)
Answer Relevancy:  > 80%   (answers are on-topic)
Context Precision: > 70%   (retrieval is accurate)
Context Recall:    > 70%   (retrieval is complete)
```

---

## What's Next?

**Week 32:** Security — prompt injection defense, PII scrubbing, output filtering. Make your system safe for production with real users.
