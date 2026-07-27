# Weeks 25-26: Cost Optimization

> **Goal:** Reduce your LLM costs by 80% without reducing quality. Through caching, prompt compression, model routing, and batching — make your system 5x more efficient.

**Budget:** 2 weeks, 20-25 hours total.

---

## The Cost Optimization Mental Model

```
Naive approach:
  Every query → Claude Sonnet → $0.003
  10,000 queries/month → $30/month

Optimized approach:
  40% queries → semantic cache  → $0.000
  40% queries → Claude Haiku    → $0.001
  20% queries → Claude Sonnet   → $0.003

  Effective cost: $0.001/query
  10,000 queries/month → $10/month (67% reduction)

With prompt compression + batching: down to $6/month (80% reduction)
```

**The five levers:**

| Lever | Savings | Effort | Quality impact |
|-------|---------|--------|----------------|
| Semantic cache | 30-50% | Low | None (exact cached answers) |
| Model downgrade (sonnet → haiku) | 67% | Low | Small, measurable |
| Prompt compression | 20-40% | Medium | None if done right |
| Batch processing | 30-60% | Medium | None |
| Cascade routing | 50-70% | High | Small on edge cases |

---

## Week 25, Day 1-3 - Measure Before Optimizing

**You can't optimize what you don't measure.** Start here.

### Project 25.1: Cost Audit

**File: `projects/week-25/cost_audit.py`**

```python
"""
Audit your current LLM costs.
Before optimizing, know exactly what you're spending and where.
"""
import sys, os, sqlite3, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from pathlib import Path
from datetime import datetime, timedelta
import statistics

DB_PATH = Path("../week-03/doc_qa_system/data/analytics.db")

# Model INPUT rates per million tokens (Haiku 4.5 / Sonnet 5 / Opus 4.8).
# Output tokens cost ~5x more ($5 / $15 / $25) — split them out if your analytics DB tracks both.
RATES = {
    "haiku":  1.00,
    "sonnet": 3.00,
    "opus":   5.00,
}

def audit_costs(days: int = 30) -> dict:
    """Full cost breakdown for the last N days."""
    if not DB_PATH.exists():
        print(f"No analytics DB at {DB_PATH}. Run some queries first.")
        return {}

    cutoff = (datetime.now() - timedelta(days=days)).isoformat()
    with sqlite3.connect(str(DB_PATH)) as conn:
        rows = conn.execute(
            "SELECT query, tokens_used, confidence, response_time FROM queries WHERE timestamp > ?",
            (cutoff,)
        ).fetchall()

    if not rows:
        print("No queries found in this time window.")
        return {}

    queries = [r[0] for r in rows]
    tokens_list = [r[1] or 0 for r in rows]
    confidences = [r[2] or 0 for r in rows]
    latencies = [r[3] or 0 for r in rows]

    total_tokens = sum(tokens_list)
    total_cost_haiku = (total_tokens / 1_000_000) * RATES["haiku"]
    total_cost_sonnet = (total_tokens / 1_000_000) * RATES["sonnet"]

    # Categorize queries by length (proxy for complexity)
    short = [t for t in tokens_list if t < 800]
    medium = [t for t in tokens_list if 800 <= t < 1500]
    long_tokens = [t for t in tokens_list if t >= 1500]

    report = {
        "period_days": days,
        "total_queries": len(rows),
        "total_tokens": total_tokens,
        "avg_tokens_per_query": total_tokens / len(rows),
        "current_cost_haiku": round(total_cost_haiku, 4),
        "if_using_sonnet": round(total_cost_sonnet, 4),
        "avg_confidence": statistics.mean(confidences),
        "avg_latency_s": statistics.mean(latencies),
        "query_breakdown": {
            "short (<800 tokens)": len(short),
            "medium (800-1500 tokens)": len(medium),
            "long (>1500 tokens)": len(long_tokens),
        },
        "top_5_expensive_queries": sorted(zip(queries, tokens_list), key=lambda x: -x[1])[:5],
    }

    return report

def estimate_savings(report: dict) -> dict:
    """Estimate savings from each optimization technique."""
    tq = report.get("total_queries", 1)
    tt = report.get("total_tokens", 0)
    base_cost = report.get("current_cost_haiku", 0)

    return {
        "semantic_cache_40pct": round(base_cost * 0.40, 4),    # 40% cache hit rate
        "prompt_compression_20pct": round(base_cost * 0.20, 4),
        "batch_10_queries": round(base_cost * 0.30, 4),         # avoid repeated context
        "combined_estimate": round(base_cost * 0.75, 4),        # realistic combined saving
        "new_monthly_cost": round(base_cost * 0.25, 4),
    }

if __name__ == "__main__":
    print("=== Cost Audit ===\n")
    report = audit_costs(days=30)
    if report:
        for k, v in report.items():
            if k != "top_5_expensive_queries":
                print(f"  {k}: {v}")
        print("\nTop 5 most expensive queries:")
        for query, tokens in report["top_5_expensive_queries"]:
            print(f"  {tokens:5} tokens | {query[:60]}")

        print("\n=== Estimated Savings from Optimization ===")
        savings = estimate_savings(report)
        for k, v in savings.items():
            print(f"  {k}: ${v}")
```

---

## Week 25, Day 4-7 - Prompt Compression

### Project 25.2: Prompt Compressor

**What it does:** Removes redundant tokens from your prompt without losing meaning. Works by: removing filler words, abbreviating examples, shortening system prompts.

**File: `projects/week-25/prompt_compressor.py`**

```python
"""
Prompt Compression: reduce token count while preserving accuracy.
Techniques:
1. Remove filler phrases
2. Abbreviate repetitive context
3. Compress few-shot examples
4. Truncate long documents intelligently
"""
import sys, os, re
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from config import claude_chat
import tiktoken

enc = tiktoken.get_encoding("cl100k_base")
count_tokens = lambda text: len(enc.encode(text))

# Filler phrases to remove (these add no information)
FILLER_PHRASES = [
    "Please note that ", "It is worth noting that ", "I would like to",
    "as mentioned above", "as previously stated", "In order to",
    "It is important to note that ", "Please be advised that ",
    "I hope this helps", "Let me know if you have any questions",
    "Feel free to ", "Don't hesitate to ", "With that being said",
]

def remove_filler(text: str) -> str:
    """Remove common filler phrases."""
    for phrase in FILLER_PHRASES:
        text = text.replace(phrase, "")
    # Collapse multiple spaces/newlines
    text = re.sub(r'\n{3,}', '\n\n', text)
    text = re.sub(r'  +', ' ', text)
    return text.strip()

def truncate_context(context: str, max_tokens: int = 1000) -> str:
    """Truncate context to max_tokens, keeping most relevant parts (start + end)."""
    tokens = enc.encode(context)
    if len(tokens) <= max_tokens:
        return context

    # Keep first 60% and last 40% (middle often least relevant)
    keep_start = int(max_tokens * 0.6)
    keep_end = max_tokens - keep_start
    truncated_tokens = tokens[:keep_start] + tokens[-keep_end:]
    return enc.decode(truncated_tokens) + f"\n[{len(tokens) - max_tokens} tokens truncated]"

def compress_prompt(prompt: str, target_reduction: float = 0.2) -> tuple[str, dict]:
    """
    Compress a prompt by target_reduction (e.g., 0.2 = 20% fewer tokens).
    Returns (compressed_prompt, stats).
    """
    original_tokens = count_tokens(prompt)

    # Step 1: Remove filler
    compressed = remove_filler(prompt)

    # Step 2: If still over target, truncate long context blocks
    current_tokens = count_tokens(compressed)
    if current_tokens > original_tokens * (1 - target_reduction):
        # Find the longest paragraph and truncate it
        paragraphs = compressed.split('\n\n')
        longest_idx = max(range(len(paragraphs)), key=lambda i: len(paragraphs[i]))
        max_para_tokens = int(count_tokens(paragraphs[longest_idx]) * 0.7)
        paragraphs[longest_idx] = truncate_context(paragraphs[longest_idx], max_para_tokens)
        compressed = '\n\n'.join(paragraphs)

    final_tokens = count_tokens(compressed)
    reduction = (original_tokens - final_tokens) / original_tokens

    return compressed, {
        "original_tokens": original_tokens,
        "compressed_tokens": final_tokens,
        "reduction": round(reduction, 3),
        "savings_pct": f"{reduction*100:.1f}%",
    }

def test_accuracy(original_prompt: str, compressed_prompt: str, test_input: str) -> dict:
    """Verify compression doesn't hurt accuracy."""
    answer_orig, tok_orig = claude_chat(original_prompt.format(input=test_input), max_tokens=50, temperature=0.0)
    answer_comp, tok_comp = claude_chat(compressed_prompt.format(input=test_input), max_tokens=50, temperature=0.0)

    return {
        "original_answer": answer_orig.strip(),
        "compressed_answer": answer_comp.strip(),
        "answers_match": answer_orig.strip().lower() == answer_comp.strip().lower(),
        "tokens_saved": tok_orig - tok_comp,
    }

# ── Test it ───────────────────────────────────────────────────────
if __name__ == "__main__":
    verbose_prompt = """Please note that you are a helpful assistant. I would like you to carefully
classify the following email text. It is important to note that you should classify it as
either 'spam' or 'not spam'. Please be advised that you should reply with exactly one word only.
With that being said, here is the email text to classify:

Email: {input}"""

    concise_prompt = """Classify as 'spam' or 'not spam'. One word only.
Email: {input}"""

    print("Original prompt:")
    print(f"  Tokens: {count_tokens(verbose_prompt)}")
    print(f"  Text: {verbose_prompt[:100]}...")

    compressed, stats = compress_prompt(verbose_prompt, target_reduction=0.5)
    print(f"\nCompressed prompt:")
    print(f"  Tokens: {stats['compressed_tokens']} (saved {stats['savings_pct']})")
    print(f"  Text: {compressed[:100]}...")

    # Test accuracy
    test = "You've won a million dollars! Click here now!"
    accuracy_check = test_accuracy(verbose_prompt, compressed, test)
    print(f"\nAccuracy check:")
    print(f"  Original answer:   {accuracy_check['original_answer']}")
    print(f"  Compressed answer: {accuracy_check['compressed_answer']}")
    print(f"  Answers match:     {accuracy_check['answers_match']}")
    print(f"  Tokens saved:      {accuracy_check['tokens_saved']}")
```

---

## Week 26 - Cascade Architecture + A/B Testing

### Project 26.1: Model Cascade (Use Cheap Model First)

**File: `projects/week-26/cascade_router.py`**

```python
"""
Cascade architecture:
1. Try cheap model (haiku) first
2. If confidence is low, escalate to sonnet
3. Track escalation rate — target: < 20% escalate to sonnet
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from config import claude_chat

HAIKU_THRESHOLD = 0.7   # confidence threshold to accept haiku answer
ESCALATION_LOG = []

def cascade_answer(prompt: str, max_tokens: int = 200) -> dict:
    """
    Answer using haiku first. Escalate to sonnet if haiku confidence is low.
    Returns answer + cost metadata.
    """
    # Step 1: Ask haiku to answer AND rate its own confidence
    haiku_prompt = f"""{prompt}

After your answer, on a new line write: CONFIDENCE: [0.0-1.0]
(0.0 = I'm guessing, 1.0 = I'm certain)"""

    answer_haiku, tokens_haiku = claude_chat(haiku_prompt, max_tokens=max_tokens + 20, model="haiku")
    cost_haiku = (tokens_haiku / 1_000_000) * 1.00

    # Parse confidence from haiku's self-assessment
    import re
    conf_match = re.search(r'CONFIDENCE:\s*([\d.]+)', answer_haiku)
    haiku_confidence = float(conf_match.group(1)) if conf_match else 0.5
    clean_answer = re.sub(r'\nCONFIDENCE:.*', '', answer_haiku).strip()

    if haiku_confidence >= HAIKU_THRESHOLD:
        ESCALATION_LOG.append({"escalated": False, "haiku_conf": haiku_confidence})
        return {
            "answer": clean_answer,
            "model_used": "haiku",
            "confidence": haiku_confidence,
            "total_cost": cost_haiku,
            "tokens_used": tokens_haiku,
            "escalated": False,
        }

    # Step 2: Escalate to sonnet
    answer_sonnet, tokens_sonnet = claude_chat(prompt, max_tokens=max_tokens, model="sonnet")
    cost_sonnet = (tokens_sonnet / 1_000_000) * 3.00
    total_cost = cost_haiku + cost_sonnet

    ESCALATION_LOG.append({"escalated": True, "haiku_conf": haiku_confidence})

    return {
        "answer": answer_sonnet,
        "model_used": "sonnet",
        "confidence": 0.9,  # assume sonnet is confident
        "total_cost": total_cost,
        "tokens_used": tokens_haiku + tokens_sonnet,
        "escalated": True,
        "haiku_confidence": haiku_confidence,
    }

def escalation_rate() -> dict:
    if not ESCALATION_LOG:
        return {"rate": 0, "total": 0}
    escalated = sum(1 for e in ESCALATION_LOG if e["escalated"])
    return {
        "escalation_rate": escalated / len(ESCALATION_LOG),
        "total_requests": len(ESCALATION_LOG),
        "escalated": escalated,
    }

if __name__ == "__main__":
    test_prompts = [
        "What is 2 + 2?",
        "What is the capital of France?",
        "Explain the philosophical implications of Gödel's incompleteness theorems on the foundations of mathematics.",
        "What does RGB stand for?",
        "Analyze the systemic risk factors that led to the 2008 financial crisis and their parallels to today.",
    ]

    print(f"\n{'Prompt':60} | {'Model':8} | {'Conf':6} | {'Cost':12} | {'Escalated'}")
    print("-" * 100)

    for p in test_prompts:
        result = cascade_answer(p)
        print(f"{p[:60]:60} | {result['model_used']:8} | {result['confidence']:.2f} | ${result['total_cost']:.7f} | {result['escalated']}")

    stats = escalation_rate()
    print(f"\nEscalation rate: {stats['escalation_rate']:.0%} ({stats['escalated']}/{stats['total_requests']})")
    print(f"Target: < 20% escalation")
```

---

## Weeks 25-26 Complete Checklist

- [ ] Ran cost audit — know exactly what you spend and where
- [ ] Implemented semantic cache (from Week 23) — measured cache hit rate
- [ ] Built and tested prompt compressor — verified accuracy unchanged
- [ ] Built cascade router — measured escalation rate
- [ ] Combined all optimizations in one system
- [ ] Measured before/after cost — hit 70%+ reduction target
- [ ] Pushed all code to GitHub

### Your projects folder:
```
projects/week-25/
├── cost_audit.py
└── prompt_compressor.py

projects/week-26/
└── cascade_router.py
```

### Target: Reduce costs by 80% while maintaining quality
```
Before: $X/month
After:  $X*0.20/month
```

---

## What's Next?

**Week 27-30: Capstone Project** — Build a complete, production-grade system from scratch. This is your portfolio centerpiece. It combines everything from all 26 weeks.
