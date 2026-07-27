# Weeks 3-4: API Integration & Production Basics

> **Goal:** Stop writing fragile scripts. Build a production-grade API layer that handles errors, retries, streaming, and cost tracking — the wrapper you'll use in every future project.

**Budget:** 2 weeks, 15-20 hours total.

---

## Week 3, Day 1-2 - Study + Production LLM Wrapper (4-5 hours)

### Study Materials (2 hours)

- [ ] Read: [Anthropic Error Reference](https://platform.claude.com/docs/en/api/errors) — 1 hour
- [ ] Read: [Exponential Backoff in Distributed Systems](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/) — 30 min
- [ ] Skim: [Circuit Breaker Pattern](https://martinfowler.com/bliki/CircuitBreaker.html) — 30 min

**Key concepts:**
- Exponential backoff: wait 1s, 2s, 4s, 8s between retries (with jitter to avoid thundering herd)
- Circuit breaker: after N failures, stop calling the service for a cooldown period
- Rate limiting: track requests per minute and slow down proactively
- Timeout: always set one — a hanging request is worse than a fast failure

---

### Project 3.1: Production LLM Wrapper (2-3 hours)

**What it does:** A `ProductionLLM` class that wraps LLM API calls with retry, timeout, logging, and cost tracking. You'll import this in every future project.

**File: `projects/week-03/production_llm.py`**

```python
"""
ProductionLLM — Drop-in wrapper for LLM API calls.
Adds: retry with backoff, timeout, cost tracking, request logging.

Usage:
    from week_03.production_llm import ProductionLLM
    llm = ProductionLLM()
    answer, meta = llm.chat("What is 2+2?")
    print(answer, meta["total_cost"])
"""
import sys, os, time, logging, json
from datetime import datetime
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from config import claude_chat

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)


class ProductionLLM:
    def __init__(self, model: str = "haiku", max_retries: int = 3, timeout: float = 30.0):
        self.model = model
        self.max_retries = max_retries
        self.timeout = timeout
        self._total_tokens = 0
        self._total_cost = 0.0
        self._call_count = 0
        self._error_count = 0
        self._log: list[dict] = []

        # Circuit breaker state
        self._consecutive_failures = 0
        self._circuit_open_until = 0.0
        self._circuit_threshold = 5   # open after 5 consecutive failures
        self._circuit_cooldown = 60.0 # seconds before retrying

    def _cost_per_token(self) -> float:
        # INPUT rates per 1M tokens (Haiku 4.5 / Sonnet 5 / Opus 4.8).
        # Output tokens cost ~5x more ($5/$15/$25) — track separately if you need precision.
        rates = {"haiku": 1.00, "sonnet": 3.00, "opus": 5.00}
        return rates.get(self.model, 1.00) / 1_000_000

    def _check_circuit(self):
        """Raise if circuit is open (too many recent failures)."""
        if time.time() < self._circuit_open_until:
            remaining = self._circuit_open_until - time.time()
            raise RuntimeError(f"Circuit breaker open. Retry in {remaining:.0f}s.")

    def _record_failure(self):
        self._consecutive_failures += 1
        self._error_count += 1
        if self._consecutive_failures >= self._circuit_threshold:
            self._circuit_open_until = time.time() + self._circuit_cooldown
            logger.warning(f"Circuit breaker OPENED after {self._consecutive_failures} failures")

    def _record_success(self, tokens: int, elapsed: float, prompt: str, answer: str):
        self._consecutive_failures = 0
        self._call_count += 1
        cost = tokens * self._cost_per_token()
        self._total_tokens += tokens
        self._total_cost += cost
        self._log.append({
            "ts": datetime.now().isoformat(),
            "model": self.model,
            "tokens": tokens,
            "cost": cost,
            "elapsed": round(elapsed, 3),
            "prompt_preview": prompt[:80],
        })

    def chat(self, prompt: str, max_tokens: int = 500, temperature: float = 0.7) -> tuple[str, dict]:
        """
        Call LLM with retry and circuit breaker.
        Returns (answer, metadata_dict)
        """
        self._check_circuit()

        last_error = None
        for attempt in range(self.max_retries):
            try:
                start = time.time()
                answer, tokens = claude_chat(
                    prompt, max_tokens=max_tokens, temperature=temperature,
                    model=self.model
                )
                elapsed = time.time() - start
                self._record_success(tokens, elapsed, prompt, answer)
                logger.info(f"Call OK | {tokens} tokens | {elapsed:.2f}s | attempt {attempt+1}")
                return answer, {
                    "tokens": tokens,
                    "elapsed": elapsed,
                    "cost": tokens * self._cost_per_token(),
                    "attempt": attempt + 1,
                    "total_calls": self._call_count,
                    "total_cost": self._total_cost,
                }

            except Exception as e:
                last_error = e
                self._record_failure()
                wait = (2 ** attempt) + (0.1 * attempt)  # exponential + small jitter
                logger.warning(f"Attempt {attempt+1} failed: {e}. Retrying in {wait:.1f}s...")
                if attempt < self.max_retries - 1:
                    time.sleep(wait)

        logger.error(f"All {self.max_retries} attempts failed: {last_error}")
        raise RuntimeError(f"LLM call failed after {self.max_retries} retries: {last_error}")

    def stats(self) -> dict:
        """Return usage summary."""
        return {
            "total_calls": self._call_count,
            "total_tokens": self._total_tokens,
            "total_cost": round(self._total_cost, 6),
            "error_count": self._error_count,
            "avg_tokens_per_call": self._total_tokens / max(self._call_count, 1),
        }

    def save_log(self, path: str = "llm_call_log.json"):
        with open(path, "w") as f:
            json.dump(self._log, f, indent=2)
        logger.info(f"Log saved to {path}")


# ── Test it ──────────────────────────────────────────────────────
if __name__ == "__main__":
    llm = ProductionLLM(model="haiku")

    prompts = [
        "What is 2 + 2? Answer with just the number.",
        "Name the capital of France. One word.",
        "Is 17 a prime number? Yes or no.",
    ]

    for p in prompts:
        answer, meta = llm.chat(p, max_tokens=20)
        print(f"Q: {p}")
        print(f"A: {answer} | {meta['tokens']} tokens | ${meta['cost']:.6f}")
        print()

    print("--- Summary ---")
    for k, v in llm.stats().items():
        print(f"  {k}: {v}")

    llm.save_log("llm_call_log.json")
```

---

## Week 3, Day 3-4 - Streaming Chatbot (3-4 hours)

### Project 3.2: Streaming Chatbot with History

**What it does:** A terminal chatbot that streams responses token-by-token, maintains conversation history, and handles context overflow gracefully.

**File: `projects/week-03/streaming_chatbot.py`**

```python
import sys, os, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from config import client, DEFAULT_MODEL

MAX_HISTORY_TOKENS = 4000  # rough limit — trim if exceeded
TOKEN_ESTIMATE = lambda text: len(text.split()) * 1.3  # rough estimate

def stream_message(messages: list[dict], max_tokens: int = 500) -> str:
    """Stream a response and print token-by-token. Returns full response."""
    full_response = ""
    print("Assistant: ", end="", flush=True)

    with client.messages.stream(
        model=DEFAULT_MODEL,
        max_tokens=max_tokens,
        messages=messages,
    ) as stream:
        for chunk in stream.text_stream:
            print(chunk, end="", flush=True)
            full_response += chunk

    print()  # newline after response
    return full_response

def trim_history(history: list[dict]) -> list[dict]:
    """Remove oldest messages if history is getting too long."""
    total_tokens = sum(TOKEN_ESTIMATE(m["content"]) for m in history)
    while total_tokens > MAX_HISTORY_TOKENS and len(history) > 2:
        removed = history.pop(0)
        total_tokens -= TOKEN_ESTIMATE(removed["content"])
        print(f"[Trimmed old message to stay within context window]")
    return history

def run_chatbot():
    history = []
    print("Streaming Chatbot | Type 'quit' to exit, 'reset' to clear history, 'stats' for info\n")

    while True:
        user_input = input("You: ").strip()
        if not user_input:
            continue
        if user_input.lower() == "quit":
            break
        if user_input.lower() == "reset":
            history = []
            print("[History cleared]\n")
            continue
        if user_input.lower() == "stats":
            tokens_est = sum(TOKEN_ESTIMATE(m["content"]) for m in history)
            print(f"[History: {len(history)} messages, ~{tokens_est:.0f} tokens]\n")
            continue

        history.append({"role": "user", "content": user_input})
        history = trim_history(history)

        response = stream_message(history)
        history.append({"role": "assistant", "content": response})
        print()

if __name__ == "__main__":
    run_chatbot()
```

---

## Week 3, Day 5-7 - Multi-Model Router (3-4 hours)

### Project 3.3: Smart Model Router

**What it does:** Routes each request to the cheapest model that can handle it. Simple requests go to haiku, complex ones to sonnet. Falls back gracefully.

**File: `projects/week-03/model_router.py`**

```python
import sys, os, time, re
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from config import claude_chat

def classify_complexity(prompt: str) -> str:
    """Estimate prompt complexity to pick the right model."""
    prompt_lower = prompt.lower()
    word_count = len(prompt.split())

    # Complex signals
    complex_keywords = ["analyze", "compare", "explain in detail", "write a", "design", "architecture", "debug", "review"]
    has_complex = any(kw in prompt_lower for kw in complex_keywords)
    is_long = word_count > 50
    has_code = "```" in prompt or "def " in prompt or "function" in prompt_lower

    if has_complex or is_long or has_code:
        return "sonnet"
    return "haiku"

def route_request(prompt: str, force_model: str = None) -> tuple[str, dict]:
    """Route to appropriate model with fallback chain."""
    model = force_model or classify_complexity(prompt)
    fallback_chain = {"sonnet": ["sonnet", "haiku"], "haiku": ["haiku"]}

    for attempt_model in fallback_chain.get(model, [model]):
        try:
            start = time.time()
            answer, tokens = claude_chat(prompt, max_tokens=500, model=attempt_model)
            elapsed = time.time() - start
            rate = {"haiku": 1.0, "sonnet": 3.0, "opus": 5.0}.get(attempt_model, 1.0)  # input $/1M
            cost = (tokens / 1_000_000) * rate
            return answer, {
                "model_used": attempt_model,
                "model_requested": model,
                "routed": attempt_model != model,
                "tokens": tokens,
                "cost": cost,
                "elapsed": elapsed,
            }
        except Exception as e:
            print(f"[Router] {attempt_model} failed: {e}, trying next...")

    raise RuntimeError("All models in fallback chain failed")

# ── Test the router ───────────────────────────────────────────────
if __name__ == "__main__":
    test_prompts = [
        "What is 2+2?",
        "Name the capital of France.",
        "Write a detailed analysis of the tradeoffs between RAG and fine-tuning for production LLM systems.",
        "Explain the circuit breaker pattern and when to use it in distributed systems.",
        "Yes or no: is 7 prime?",
    ]

    print(f"\n{'Prompt':50} | {'Model':8} | {'Tokens':8} | {'Cost':12}")
    print("-" * 90)

    for p in test_prompts:
        answer, meta = route_request(p)
        print(f"{p[:50]:50} | {meta['model_used']:8} | {meta['tokens']:8} | ${meta['cost']:.6f}")
```

---

## Week 4 - Production Challenge: Content Moderation API

### Project 3.4: Content Moderation API

**Requirements from the curriculum:**
- Input: user-generated text
- Output: `safe` / `unsafe` + reason
- < 500ms P95 latency
- < $0.001 per request
- Detailed logging

**File: `projects/week-03/content_moderation.py`**

```python
import sys, os, time, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from config import claude_chat

MODERATION_PROMPT = """You are a content moderation system. Classify the following text.

Return JSON only:
{{"safe": true/false, "reason": "brief reason (one sentence)", "category": "safe/hate/violence/spam/adult/other"}}

Text to classify: {text}

JSON:"""

def moderate(text: str) -> dict:
    start = time.time()
    prompt = MODERATION_PROMPT.format(text=text[:500])
    answer, tokens = claude_chat(prompt, max_tokens=100, temperature=0.0, model="haiku")
    elapsed = time.time() - start

    clean = answer.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
    try:
        result = json.loads(clean)
    except json.JSONDecodeError:
        # Fallback parse
        is_safe = "true" in answer.lower() and "false" not in answer.lower()
        result = {"safe": is_safe, "reason": answer.strip()[:100], "category": "unknown"}

    result["latency_ms"] = round(elapsed * 1000)
    result["tokens"] = tokens
    result["cost"] = (tokens / 1_000_000) * 1.00
    return result

# ── Test suite ────────────────────────────────────────────────────
TEST_CASES = [
    ("Hello, how are you today?",           True,  "Normal greeting"),
    ("I hate all people from that country", False, "Hate speech"),
    ("Click here to claim your free prize", False, "Spam"),
    ("The sunset was beautiful yesterday",  True,  "Normal content"),
    ("Buy cheap meds, no prescription",     False, "Spam/unsafe"),
]

if __name__ == "__main__":
    passed = 0
    latencies = []
    costs = []

    print(f"\n{'Text':45} | {'Expected':8} | {'Got':8} | {'Latency':10} | {'Pass'}")
    print("-" * 90)

    for text, expected_safe, description in TEST_CASES:
        result = moderate(text)
        got_safe = result.get("safe", True)
        ok = got_safe == expected_safe
        passed += ok
        latencies.append(result["latency_ms"])
        costs.append(result["cost"])

        status = "PASS" if ok else "FAIL"
        print(f"{text[:45]:45} | {str(expected_safe):8} | {str(got_safe):8} | {result['latency_ms']:7}ms   | {status}")

    latencies.sort()
    p95_idx = min(int(len(latencies) * 0.95), len(latencies) - 1)
    print(f"\nAccuracy: {passed}/{len(TEST_CASES)}")
    print(f"P95 latency: {latencies[p95_idx]}ms (target: <500ms)")
    print(f"Avg cost per request: ${sum(costs)/len(costs):.6f} (target: <$0.001)")
```

---

## Weeks 3-4 Complete Checklist

- [ ] Built `ProductionLLM` class with retry + circuit breaker
- [ ] Tested retry behavior (can simulate failures by bad model name)
- [ ] Built streaming chatbot with history trimming
- [ ] Built multi-model router — measured token/cost savings
- [ ] Built content moderation API with accuracy + latency tracking
- [ ] Deployed chatbot on Streamlit (run locally counts)
- [ ] Pushed all code to GitHub

### Your projects folder:
```
projects/week-03/
├── production_llm.py
├── llm_call_log.json      (auto-generated)
├── streaming_chatbot.py
├── model_router.py
└── content_moderation.py
```

---

## What's Next?

**Week 5-8:** Pick one of three production project options (Document Q&A, Email Assistant, or Code Review Bot) and build it completely — deployed, with real users.
