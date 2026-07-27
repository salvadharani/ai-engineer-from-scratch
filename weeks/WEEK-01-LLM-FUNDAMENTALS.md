# Week 1: LLM Fundamentals Deep Dive

> **This is the "deep dive" version of Week 1.** It goes further than the quick-start guide — you'll understand *why* things work, not just *how* to use them. Budget 15-20 hours total.

---

## Day 1 - Study + Token Analyzer (3-4 hours)

### Study Materials (2 hours)

Work through these in order — they build on each other:

- [ ] Watch: [Andrej Karpathy's "Intro to LLMs"](https://www.youtube.com/watch?v=zjkBMFhNj_g) — 1 hour, best intro that exists
- [ ] Read: [Token Counting with tiktoken](https://github.com/openai/tiktoken) — 30 min
- [ ] Experiment: Open the [OpenAI Tokenizer](https://platform.openai.com/tokenizer) and paste in 5 different texts — 30 min

**Key concepts to understand before coding:**
- A token is roughly 4 characters or 0.75 words in English
- LLMs don't see words — they see token IDs (numbers)
- You pay per token (input + output), not per word or character
- Context window = max tokens you can send+receive in one call

---

### Project 1.1: Token Analyzer (1-2 hours)

**What it does:** Takes any text and tells you exactly how many tokens it uses, what it costs across models, and the character-to-token ratio.

**Why build this:** You'll use token counting in every project you ever build. Understanding cost control starts here.

**File: `projects/week-01/token_analyzer.py`**

```python
import tiktoken

# Model shortcuts (see config.py)
# INPUT prices per 1M tokens. Output tokens cost ~5x more ($5 / $15 / $25).
MODEL_COSTS = {
    "haiku":  1.00 / 1_000_000,   # Claude Haiku 4.5:  $1 / 1M input
    "sonnet": 3.00 / 1_000_000,   # Claude Sonnet 5:   $3 / 1M input
    "opus":   5.00 / 1_000_000,   # Claude Opus 4.8:   $5 / 1M input ($25 output; the old $15 figure was Opus 4.1-era input pricing)
}

def count_tokens(text: str) -> int:
    """Rough token count via tiktoken (OpenAI's tokenizer).
    Only an approximation for Claude — typically undercounts by ~15-20%.
    For exact Claude counts, use Anthropic's messages.count_tokens endpoint."""
    encoding = tiktoken.get_encoding("cl100k_base")
    return len(encoding.encode(text))

def analyze_text(text: str) -> dict:
    """Full token analysis: count, cost per model, ratios"""
    token_count = count_tokens(text)
    char_count = len(text)
    word_count = len(text.split())

    costs = {
        model: token_count * cost_per_token
        for model, cost_per_token in MODEL_COSTS.items()
    }

    return {
        "tokens": token_count,
        "characters": char_count,
        "words": word_count,
        "chars_per_token": round(char_count / token_count, 2) if token_count else 0,
        "words_per_token": round(word_count / token_count, 2) if token_count else 0,
        "costs": costs,
    }

def print_analysis(text: str, label: str = ""):
    """Pretty print token analysis"""
    result = analyze_text(text)
    print(f"\n{'='*50}")
    if label:
        print(f"Text: {label}")
    print(f"  Tokens:      {result['tokens']:,}")
    print(f"  Characters:  {result['characters']:,}")
    print(f"  Words:       {result['words']:,}")
    print(f"  Chars/token: {result['chars_per_token']}")
    print(f"  Words/token: {result['words_per_token']}")
    print(f"\n  Cost estimates (input tokens only):")
    for model, cost in result["costs"].items():
        print(f"    {model:8s}: ${cost:.6f}")
    print(f"{'='*50}")

# ── Test it ──────────────────────────────────────
if __name__ == "__main__":
    examples = {
        "Short sentence":       "What is a token?",
        "Paragraph":            "Large language models work by predicting the next token in a sequence. They are trained on massive datasets of text and learn statistical patterns that allow them to generate coherent, contextually relevant responses.",
        "Code snippet":         "def count_tokens(text):\n    encoding = tiktoken.get_encoding('cl100k_base')\n    return len(encoding.encode(text))",
        "Repeated word":        "the " * 100,
        "Numbers":              " ".join(str(i) for i in range(100)),
    }

    for label, text in examples.items():
        print_analysis(text, label)

    # Scale test: what does 1M customer support tickets cost?
    avg_ticket_tokens = count_tokens(
        "Customer: My order hasn't arrived after 2 weeks. "
        "Agent: I'm sorry to hear that. Let me look up your order..."
    )
    print(f"\n--- Scale test ---")
    print(f"Avg support ticket: {avg_ticket_tokens} tokens")
    for model, cost_per_token in MODEL_COSTS.items():
        total = 1_000_000 * avg_ticket_tokens * cost_per_token
        print(f"1M tickets on {model}: ${total:,.2f}")
```

**Run it:**
```bash
cd projects/week-01
pip install tiktoken
python token_analyzer.py
```

**What to notice:**
- English text: ~4 chars per token, ~0.75 words per token
- Code tends to have fewer chars per token (special chars each become a token)
- Numbers tokenize expensively — "100000" is multiple tokens

---

## Day 2 - Temperature Experimentation Lab (2-3 hours)

### Project 1.2: Temperature Lab

**What it does:** Runs the same prompt at 4 temperatures, 10 times each, and shows you the variance.

**Why build this:** Most people just use temperature 0.7 without understanding it. After this you'll know *exactly* when to use each value.

> ⚠️ **2026 note:** Run this lab on models that still accept `temperature` — the proxy's `haiku` or `sonnet` (Claude Haiku 4.5 / Sonnet 4.6). The newest frontier models (Claude Opus 4.7/4.8, Sonnet 5, Fable 5, OpenAI o-series) have **removed** `temperature`/`top_p` entirely and return a 400 error if you send them — sampling knobs were replaced by reasoning controls (adaptive thinking + `effort`). That shift is itself a Week 1 lesson: behavior on frontier models is steered by prompting and effort levels, not temperature.

**File: `projects/week-01/temperature_lab.py`**

```python
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from config import claude_chat
import statistics

def run_temperature_test(prompt: str, temperature: float, runs: int = 5) -> list[str]:
    """Run the same prompt N times at a given temperature"""
    results = []
    for i in range(runs):
        answer, tokens = claude_chat(prompt, max_tokens=80, temperature=temperature)
        results.append(answer.strip())
        print(f"  Run {i+1}: {answer.strip()[:80]}...")
    return results

def measure_variance(results: list[str]) -> dict:
    """Measure how different the outputs are from each other"""
    unique_count = len(set(results))
    lengths = [len(r) for r in results]
    return {
        "unique_outputs": unique_count,
        "avg_length": statistics.mean(lengths),
        "length_variance": statistics.stdev(lengths) if len(lengths) > 1 else 0,
    }

def full_temperature_experiment(prompt: str, runs: int = 5):
    """Run and compare across all 4 key temperatures"""
    temperatures = [0.0, 0.3, 0.7, 1.0]

    print(f"\nPrompt: {prompt}")
    print("="*60)

    all_results = {}
    for temp in temperatures:
        print(f"\nTemperature {temp}:")
        results = run_temperature_test(prompt, temp, runs)
        stats = measure_variance(results)
        all_results[temp] = {"results": results, "stats": stats}

        print(f"  -> Unique outputs: {stats['unique_outputs']}/{runs}")
        print(f"  -> Avg length: {stats['avg_length']:.0f} chars")
        print(f"  -> Length variance: {stats['length_variance']:.1f}")

    return all_results


if __name__ == "__main__":
    # Test 1: Factual question — temperature should NOT matter
    print("\n### TEST 1: Factual question ###")
    full_temperature_experiment("What is the capital of France? Answer in one word.", runs=3)

    # Test 2: Creative — temperature SHOULD matter
    print("\n\n### TEST 2: Creative prompt ###")
    full_temperature_experiment("Complete this sentence in one line: The future of AI is", runs=5)

    # Test 3: Code — should use low temperature
    print("\n\n### TEST 3: Code generation ###")
    full_temperature_experiment("Write a Python one-liner to reverse a string.", runs=3)
```

**Run it:**
```bash
python temperature_lab.py
```

**Document your findings in `temperature_findings.md`:**
```markdown
# Temperature Experiment Results

## My Findings

### Temperature 0.0
- Use when: ____
- Observed: ____

### Temperature 0.3
- Use when: ____
- Observed: ____

### Temperature 0.7
- Use when: ____
- Observed: ____

### Temperature 1.0
- Use when: ____
- Observed: ____

## My Rule of Thumb
- 0.0: data extraction, classification, code generation (reproducible)
- 0.3: factual Q&A, summaries (some variation ok)
- 0.7: chat, explanations (default)
- 1.0: brainstorming, creative writing (max variety)
```

---

## Day 3 - Context Window Stress Test (2-3 hours)

### Project 1.3: Context Window Lab

**What it does:** Tests how the model behaves as context grows — response time, quality, and the classic "needle in a haystack" accuracy test.

**Why build this:** Context window ≠ working memory. The model degrades as context fills up. You need to *measure* this, not just trust the spec.

**File: `projects/week-01/context_window_test.py`**

```python
import sys, os, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from config import claude_chat, count_tokens_approx

def make_filler_text(target_tokens: int) -> str:
    """Generate filler text to reach a target token count"""
    sentence = "The quick brown fox jumps over the lazy dog. "
    tokens_per_sentence = 10  # approx
    sentences_needed = target_tokens // tokens_per_sentence
    return sentence * sentences_needed

def needle_in_haystack_test(needle_position: str, context_tokens: int) -> dict:
    """
    Hide a secret fact in a large context and see if the model finds it.
    needle_position: 'start' | 'middle' | 'end'
    """
    secret = "The secret code is ZEBRA-42."
    filler = make_filler_text(context_tokens)
    half = len(filler) // 2

    if needle_position == "start":
        context = f"{secret}\n\n{filler}"
    elif needle_position == "middle":
        context = f"{filler[:half]}\n\n{secret}\n\n{filler[half:]}"
    else:  # end
        context = f"{filler}\n\n{secret}"

    prompt = f"""{context}

Based on the above text, what is the secret code mentioned? Answer with just the code."""

    start = time.time()
    answer, tokens_used = claude_chat(prompt, max_tokens=50, temperature=0.0)
    elapsed = time.time() - start

    found = "ZEBRA-42" in answer
    return {
        "context_tokens": context_tokens,
        "needle_position": needle_position,
        "found": found,
        "answer": answer.strip(),
        "response_time": round(elapsed, 2),
        "tokens_used": tokens_used,
    }

def response_time_vs_context():
    """Measure how response time scales with context size"""
    sizes = [500, 1_000, 5_000, 10_000]
    print("\n--- Response Time vs Context Size ---")
    print(f"{'Context':>10} | {'Time':>6} | {'Tokens':>8}")
    print("-" * 35)

    for size in sizes:
        context = make_filler_text(size)
        prompt = f"{context}\n\nSummarize the above in one sentence."
        start = time.time()
        _, tokens_used = claude_chat(prompt, max_tokens=50, temperature=0.0)
        elapsed = time.time() - start
        print(f"{size:>10,} | {elapsed:>5.2f}s | {tokens_used:>8,}")


if __name__ == "__main__":
    # Test 1: Response time scaling
    response_time_vs_context()

    # Test 2: Needle in haystack
    print("\n--- Needle in Haystack Test ---")
    print(f"{'Context':>10} | {'Position':>8} | {'Found':>6} | {'Time':>6}")
    print("-" * 45)

    for ctx_size in [1_000, 5_000]:
        for position in ["start", "middle", "end"]:
            result = needle_in_haystack_test(position, ctx_size)
            found_str = "YES" if result["found"] else "NO"
            print(f"{result['context_tokens']:>10,} | {position:>8} | {found_str:>6} | {result['response_time']:>5.2f}s")
```

**Run it:**
```bash
python context_window_test.py
```

**What to notice:**
- Response time grows roughly linearly with context size
- Needle-in-haystack accuracy often drops for items in the middle of long contexts
- "Lost in the middle" is a real and documented LLM limitation

---

## Day 4 - Deep Dive Questions (1-2 hours)

These are not exercises — they're questions you should be able to answer by now. Write your answers down.

**1. Why does ChatGPT "hallucinate"?**
Hint: Think about what the model is actually doing (predicting the next token based on probability, not retrieving facts from a database).

**2. Calculate the real cost at scale:**
- You have 1 million customer support tickets per month
- Average ticket: 200 tokens input + 150 tokens output = 350 tokens total
- Using haiku at $1/1M input tokens (simplification — output tokens are actually $5/1M on Haiku 4.5; for extra credit, price the 200 input and 150 output tokens separately)
- What's your monthly cost?

```python
tickets = 1_000_000
tokens_per_ticket = 350
cost_per_million = 1.00

monthly_cost = (tickets * tokens_per_ticket / 1_000_000) * cost_per_million
print(f"Monthly cost: ${monthly_cost:.2f}")  # What does this print?
```

**3. Debug this scenario:**
A query works perfectly at temperature 0.1 but produces wrong answers at 0.8. What are the two most likely causes?

**4. Context window math:**
Claude Haiku has a 200K token context window. If the average English page is ~250 words (≈333 tokens), how many pages of text can you fit in one call?

---

## Day 5 - Review + Write Your Blog Post (1-2 hours)

### Document What You Learned

Create `week-01-learnings.md` in your project folder. Force yourself to explain each concept in plain English:

```markdown
# Week 1 Learnings: LLM Fundamentals

## What is a token?
[Your explanation in 2-3 sentences]

## Why does temperature matter?
[Your explanation with examples from your experiments]

## What surprised me about the context window test?
[What you actually measured]

## My temperature cheat sheet
| Temperature | When I use it | Example use case |
|-------------|---------------|------------------|
| 0.0         |               |                  |
| 0.3         |               |                  |
| 0.7         |               |                  |
| 1.0         |               |                  |

## Token cost mental model
To estimate cost: (tokens / 1,000,000) * model_rate_per_million
Example: 500 tokens on haiku = (500 / 1,000,000) * $1.00 = $0.0005

## Things I want to explore more
1.
2.
3.
```

---

## Day 6-7 - Weekend Challenge (4-6 hours)

### Stretch Project: Multi-Model Comparison Dashboard

Build a Streamlit app that runs the same prompt through haiku, sonnet, and opus (via the Anthropic API) and shows a side-by-side comparison.

> ⚠️ If the proxy's `opus`/`sonnet` map to Opus 4.7+/Sonnet 5, drop the `temperature=0.7` argument from those calls — it's removed on those models and returns a 400.

**File: `projects/week-01/model_comparison.py`**

```python
import streamlit as st
import sys, os, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from config import claude_chat

st.title("Model Comparison: Haiku vs Sonnet vs Opus")
st.caption("Runs the same prompt on all 3 Claude models via the Anthropic API")

prompt = st.text_area("Enter your prompt:", "Explain recursion like I'm 10 years old.", height=100)
max_tokens = st.slider("Max tokens per response:", 50, 500, 150)

if st.button("Compare All Models", type="primary"):
    models = ["haiku", "sonnet", "opus"]
    cols = st.columns(3)

    for i, model in enumerate(models):
        with cols[i]:
            st.markdown(f"**{model.upper()}**")
            with st.spinner(f"Calling {model}..."):
                start = time.time()
                answer, tokens_used = claude_chat(
                    prompt, max_tokens=max_tokens, temperature=0.7, model=model
                )
                elapsed = time.time() - start

            st.write(answer)
            st.caption(f"{elapsed:.2f}s | {tokens_used:,} tokens")
```

**Run it:**
```bash
streamlit run model_comparison.py
```

---

## Week 1 Complete Checklist

By end of Week 1, you should have:

- [ ] Watched Karpathy's Intro to LLMs
- [ ] Built and run the token analyzer
- [ ] Run the temperature experiment on 3+ different prompt types
- [ ] Documented your temperature cheat sheet
- [ ] Run the context window / needle-in-haystack test
- [ ] Can answer all 4 deep dive questions without looking them up
- [ ] Written `week-01-learnings.md`
- [ ] (Stretch) Built the model comparison Streamlit app
- [ ] Pushed everything to GitHub

### Your GitHub should look like:

```
projects/week-01/
├── token_analyzer.py
├── temperature_lab.py
├── temperature_findings.md
├── context_window_test.py
├── week-01-learnings.md
└── model_comparison.py   (stretch)
```

---

## What's Next?

### Week 2: Prompt Engineering Mastery

- Prompt testing framework (automated pass/fail across 10 test cases)
- Few-shot learning laboratory (0-shot vs 1-shot vs 5-shot accuracy)
- Build a reusable prompt library (20+ prompts)
- Chain-of-thought effectiveness study
- Weekend project: Resume parser with 90%+ accuracy

---

## Stuck? Quick Reference

**Common issues:**

| Problem | Fix |
|---------|-----|
| `ModuleNotFoundError: tiktoken` | `pip install tiktoken` |
| API call fails | Check ANTHROPIC_API_KEY is set and has credits |
| Response is slow | Normal — first call loads the model; subsequent calls are faster |
| Temperature isn't changing output | Use a creative prompt, not a factual one |
| Context window test hangs | Reduce `sizes` list to `[500, 1000]` for quick testing |

**The key insight from Week 1:**

Tokens are the unit of everything — cost, speed, context limits. Every design decision you make in an AI system eventually comes back to: *"how many tokens does this use, and is that worth it?"*

**Week 2 starts now. Go build.**
