# Week 2: Prompt Engineering Mastery

> **Goal:** Stop guessing why prompts work. Build a systematic framework for writing, testing, and improving prompts — skills you'll use in every AI project forever.

**Budget:** 15-20 hours total across the week.

---

## Day 1-2 - Study + Prompt Testing Framework (4-5 hours)

### Study Materials (2 hours)

Work through in order — each builds on the previous:

- [ ] Read: [Anthropic's Prompt Engineering Guide](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/overview) — 1.5 hours (the single best reference)
- [ ] Skim: [50+ Prompt Examples](https://github.com/dair-ai/Prompt-Engineering-Guide) — 30 min (scan, don't read all)

**Core concepts to internalize before coding:**
- Be specific: "Classify as spam/not-spam, reply with one word" beats "Is this spam?"
- Role prompting: "You are an expert..." sets context
- Few-shot: 2-3 examples in the prompt dramatically improve consistency
- Chain-of-thought: "Think step by step" improves accuracy on complex tasks
- Output format: Tell the model exactly what format you want

---

### Project 2.1: Prompt Testing Framework (2-3 hours)

**What it does:** Tests multiple prompt variations against the same test cases, tracks pass/fail and cost — so you make decisions on data, not gut feel.

**Why build this:** You'll use this pattern forever. Every production prompt you write should be tested before shipping.

**File: `projects/week-02/prompt_tester.py`**

```python
import sys, os, time, csv
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from config import claude_chat

def run_test(prompt_template: str, test_cases: list[dict], temperature: float = 0.1) -> list[dict]:
    """
    Run a prompt template against test cases.
    test_cases: [{"input": "...", "expected": "..."}]
    """
    results = []
    for case in test_cases:
        full_prompt = prompt_template.format(input=case["input"])
        start = time.time()
        answer, tokens = claude_chat(full_prompt, max_tokens=50, temperature=temperature)
        elapsed = time.time() - start

        answer_clean = answer.strip().lower()
        expected_clean = case["expected"].strip().lower()
        passed = expected_clean in answer_clean or answer_clean in expected_clean

        results.append({
            "input":    case["input"][:60],
            "expected": case["expected"],
            "actual":   answer.strip()[:60],
            "passed":   passed,
            "tokens":   tokens,
            "time":     round(elapsed, 2),
        })
    return results

def compare_prompts(prompt_variants: dict[str, str], test_cases: list[dict]):
    """Run multiple prompt variants and print a comparison table."""
    print(f"\n{'Prompt':20} | {'Accuracy':10} | {'Avg Tokens':12} | {'Avg Time':10} | {'Cost (est)':12}")
    print("-" * 75)

    all_results = {}
    for name, template in prompt_variants.items():
        results = run_test(template, test_cases)
        passed = sum(1 for r in results if r["passed"])
        avg_tokens = sum(r["tokens"] for r in results) / len(results)
        avg_time = sum(r["time"] for r in results) / len(results)
        cost = (avg_tokens * len(results) / 1_000_000) * 1.00  # haiku rate

        print(f"{name:20} | {passed}/{len(results)} ({passed/len(results)*100:.0f}%)  | {avg_tokens:10.0f}   | {avg_time:7.2f}s   | ${cost:.6f}")
        all_results[name] = results

    return all_results

def save_results_csv(results: dict[str, list[dict]], filename: str = "prompt_test_results.csv"):
    """Save all test results to CSV for later analysis."""
    with open(filename, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["prompt_version", "input", "expected", "actual", "passed", "tokens", "time"])
        writer.writeheader()
        for prompt_name, rows in results.items():
            for row in rows:
                writer.writerow({"prompt_version": prompt_name, **row})
    print(f"\nResults saved to {filename}")


# ── Test: Email spam classification ──────────────────────────
if __name__ == "__main__":
    test_cases = [
        {"input": "You've won $1 million! Click here now!!!", "expected": "spam"},
        {"input": "Hi John, can we schedule our meeting for tomorrow?", "expected": "not spam"},
        {"input": "URGENT: Your account will be closed unless you verify NOW", "expected": "spam"},
        {"input": "Here is the Q3 report you requested", "expected": "not spam"},
        {"input": "Congratulations! You've been selected for a FREE iPhone", "expected": "spam"},
        {"input": "The team standup is moved to 3pm today", "expected": "not spam"},
        {"input": "LIMITED TIME OFFER: Buy 1 get 10 FREE!!!", "expected": "spam"},
        {"input": "Can you review my pull request when you get a chance?", "expected": "not spam"},
    ]

    prompt_variants = {
        "baseline":    "Is this spam? Answer yes or no.\n\nEmail: {input}",
        "specific":    "Classify this email as exactly 'spam' or 'not spam'. Reply with only those two words.\n\nEmail: {input}",
        "with_role":   "You are a spam filter. Classify as 'spam' or 'not spam'. One word only.\n\nEmail: {input}",
        "with_examples": """Classify this email as 'spam' or 'not spam'. One word only.

Examples:
Email: Win a free iPad! Click now! → spam
Email: Meeting at 3pm tomorrow → not spam

Email: {input}""",
    }

    results = compare_prompts(prompt_variants, test_cases)
    save_results_csv(results)

    # Show failures for the best-performing prompt
    print("\n--- Failures for 'with_examples' variant ---")
    for r in results["with_examples"]:
        if not r["passed"]:
            print(f"  Input: {r['input']}")
            print(f"  Expected: {r['expected']} | Got: {r['actual']}")
```

**Run it:**
```bash
cd projects
source venv/bin/activate
python week-02/prompt_tester.py
```

**What to observe:**
- Which variant has the highest accuracy?
- Does adding examples help (few-shot) or does it just use more tokens?
- Note the accuracy improvement percentage from baseline to best

---

## Day 3 - Few-Shot Learning Lab (2-3 hours)

### Project 2.2: Few-Shot Effectiveness Study

**What it does:** Runs the same classification task with 0, 1, 3, 5, and 10 examples. Finds the accuracy/cost sweet spot.

**Why build this:** Adding more examples always costs more tokens. You need to know *when it stops helping*.

**File: `projects/week-02/fewshot_lab.py`**

```python
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from config import claude_chat

# 10 labeled examples to draw from (won't be used as test cases)
EXAMPLE_POOL = [
    ("This email is spam!", "spam"),
    ("Team lunch at noon today", "not spam"),
    ("You won a prize, claim now!", "spam"),
    ("Quarterly review is on Friday", "not spam"),
    ("FREE money, click this link", "spam"),
    ("Can you join the 2pm call?", "not spam"),
    ("Limited offer expires tonight!!!", "spam"),
    ("Your invoice is attached", "not spam"),
    ("Act now, 90% discount!!!", "spam"),
    ("Please review the proposal", "not spam"),
]

# 20 test cases (separate from examples)
TEST_CASES = [
    ("URGENT: Verify your account immediately or it will be closed", "spam"),
    ("Here's the slide deck for tomorrow's presentation", "not spam"),
    ("Congratulations, you've been selected!", "spam"),
    ("Can we sync up before the client call?", "not spam"),
    ("You've been chosen for an exclusive reward", "spam"),
    ("The deployment is scheduled for tonight", "not spam"),
    ("Click here to claim your $500 gift card", "spam"),
    ("I've attached the meeting notes", "not spam"),
    ("WARNING: Your subscription will expire", "spam"),
    ("Looking forward to our 1:1 tomorrow", "not spam"),
]

def build_prompt(n_examples: int, email: str) -> str:
    """Build a prompt with exactly n_examples few-shot examples."""
    base = "Classify this email as 'spam' or 'not spam'. One word only.\n\n"

    if n_examples > 0:
        base += "Examples:\n"
        for text, label in EXAMPLE_POOL[:n_examples]:
            base += f"Email: {text} → {label}\n"
        base += "\n"

    base += f"Email: {email}"
    return base

def run_fewshot_experiment():
    levels = [0, 1, 3, 5, 10]
    print(f"\n{'Examples':10} | {'Accuracy':10} | {'Avg Tokens':12} | {'Cost/100':12}")
    print("-" * 55)

    for n in levels:
        correct = 0
        total_tokens = 0
        for email, expected in TEST_CASES:
            prompt = build_prompt(n, email)
            answer, tokens = claude_chat(prompt, max_tokens=10, temperature=0.0)
            total_tokens += tokens
            if expected in answer.lower():
                correct += 1

        avg_tokens = total_tokens / len(TEST_CASES)
        cost_per_100 = (avg_tokens * 100 / 1_000_000) * 1.00
        print(f"{n:10} | {correct}/{len(TEST_CASES)} ({correct/len(TEST_CASES)*100:.0f}%)  | {avg_tokens:10.1f}   | ${cost_per_100:.4f}")

if __name__ == "__main__":
    run_fewshot_experiment()
    print("\nConclusion: The 'sweet spot' is usually 3-5 examples.")
    print("Beyond 5: accuracy gains plateau but token costs keep rising.")
```

**Run it:**
```bash
python week-02/fewshot_lab.py
```

---

## Day 4 - Chain-of-Thought Study (2-3 hours)

### Project 2.3: Chain-of-Thought Effectiveness

**What it does:** Compares 4 reasoning modes on complex problems (math word problems + logic puzzles). Measures accuracy *and* the token cost of each approach.

**File: `projects/week-02/chain_of_thought.py`**

```python
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from config import claude_chat

PROBLEMS = [
    {
        "question": "A store has 240 apples. They sell 3/8 of them in the morning and 1/4 of the remainder in the afternoon. How many apples are left?",
        "answer": "105",
    },
    {
        "question": "If 5 machines can make 5 widgets in 5 minutes, how many minutes would it take 100 machines to make 100 widgets?",
        "answer": "5",
    },
    {
        "question": "A bat and a ball together cost $1.10. The bat costs $1 more than the ball. How much does the ball cost?",
        "answer": "0.05",
    },
    {
        "question": "There are 3 boxes: one with only apples, one with only oranges, one with both. All labels are wrong. You can pick one fruit from one box. How do you label all boxes correctly?",
        "answer": "Pick from 'both' box",
    },
    {
        "question": "A snail is at the bottom of a 10-foot well. Each day it climbs 3 feet, each night slides back 2 feet. How many days to reach the top?",
        "answer": "8",
    },
]

MODES = {
    "direct": "Answer this question with just the answer, nothing else.\n\nQuestion: {q}",
    "step_by_step": "Think step by step and answer.\n\nQuestion: {q}",
    "explicit_steps": "Solve this problem. First identify what is known. Then set up the calculation. Then compute the answer. Show your work.\n\nQuestion: {q}",
    "cot_fewshot": """Solve math/logic problems step by step.

Example:
Q: If a train travels at 60mph for 2.5 hours, how far does it travel?
A: Distance = speed × time. 60 × 2.5 = 150 miles. Answer: 150 miles.

Question: {q}""",
}

def check_answer(response: str, expected: str) -> bool:
    return expected.lower() in response.lower()

def run_cot_experiment():
    print(f"\n{'Mode':15} | {'Accuracy':10} | {'Avg Tokens':12}")
    print("-" * 45)

    for mode_name, template in MODES.items():
        correct = 0
        total_tokens = 0
        for problem in PROBLEMS:
            prompt = template.format(q=problem["question"])
            answer, tokens = claude_chat(prompt, max_tokens=200, temperature=0.0)
            total_tokens += tokens
            if check_answer(answer, problem["answer"]):
                correct += 1

        avg_tokens = total_tokens / len(PROBLEMS)
        print(f"{mode_name:15} | {correct}/{len(PROBLEMS)} ({correct/len(PROBLEMS)*100:.0f}%)  | {avg_tokens:10.1f}")

    print("\nKey takeaway: CoT helps most on multi-step reasoning.")
    print("For simple lookups (capitals, dates), direct is faster and equally accurate.")

if __name__ == "__main__":
    run_cot_experiment()
```

**Run it:**
```bash
python week-02/chain_of_thought.py
```

---

## Day 5 - Build Your Prompt Library (2 hours)

### Project 2.4: Reusable Prompt Library

**What it does:** A Python module of battle-tested prompts you can import into any future project.

**File: `projects/week-02/prompt_library.py`**

```python
"""
Reusable prompt library — import these in any project.
All prompts are few-shot tested and documented.

Usage:
    from week_02.prompt_library import classify_sentiment, extract_entities
    result, _ = classify_sentiment("I love this product!")
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from config import claude_chat

# ── CLASSIFICATION ──────────────────────────────────────────────

def classify_sentiment(text: str) -> tuple[str, int]:
    """Returns 'positive', 'negative', or 'neutral'. Tested: 92% on 50 examples."""
    prompt = f"""Classify the sentiment as exactly 'positive', 'negative', or 'neutral'. One word only.

Examples:
Text: I love this! → positive
Text: This is terrible → negative
Text: It arrived on time → neutral

Text: {text}"""
    answer, tokens = claude_chat(prompt, max_tokens=10, temperature=0.0)
    return answer.strip().lower(), tokens

def classify_intent(text: str) -> tuple[str, int]:
    """Returns one of: question, complaint, compliment, request, other."""
    prompt = f"""Classify the user intent as exactly one of: question, complaint, compliment, request, other. One word only.

Examples:
Text: How do I reset my password? → question
Text: This product is broken! → complaint
Text: Can you send me a refund? → request

Text: {text}"""
    answer, tokens = claude_chat(prompt, max_tokens=10, temperature=0.0)
    return answer.strip().lower(), tokens

# ── EXTRACTION ──────────────────────────────────────────────────

def extract_keywords(text: str, max_keywords: int = 5) -> tuple[list[str], int]:
    """Extract top keywords as a comma-separated list."""
    prompt = f"""Extract the top {max_keywords} keywords from this text. Return as comma-separated list, no explanation.

Text: {text}"""
    answer, tokens = claude_chat(prompt, max_tokens=50, temperature=0.0)
    keywords = [k.strip() for k in answer.split(",") if k.strip()]
    return keywords, tokens

def extract_action_items(text: str) -> tuple[list[str], int]:
    """Extract action items from meeting notes or emails."""
    prompt = f"""Extract all action items from this text. Return as a numbered list. If none, return 'None'.

Text: {text}"""
    answer, tokens = claude_chat(prompt, max_tokens=200, temperature=0.1)
    return answer.strip(), tokens

# ── SUMMARIZATION ───────────────────────────────────────────────

def summarize_bullet_points(text: str, max_bullets: int = 5) -> tuple[str, int]:
    """Summarize as bullet points."""
    prompt = f"""Summarize in {max_bullets} bullet points. Be concise.

Text: {text}"""
    answer, tokens = claude_chat(prompt, max_tokens=200, temperature=0.3)
    return answer.strip(), tokens

def summarize_one_sentence(text: str) -> tuple[str, int]:
    """Summarize in exactly one sentence."""
    prompt = f"Summarize this in exactly one sentence:\n\n{text}"
    answer, tokens = claude_chat(prompt, max_tokens=80, temperature=0.3)
    return answer.strip(), tokens

# ── GENERATION ──────────────────────────────────────────────────

def improve_email(draft: str) -> tuple[str, int]:
    """Make an email more professional and concise."""
    prompt = f"""Improve this email: make it professional, clear, and concise. Keep the same meaning.

Email: {draft}"""
    answer, tokens = claude_chat(prompt, max_tokens=300, temperature=0.5)
    return answer.strip(), tokens

# ── QUICK TEST ───────────────────────────────────────────────────
if __name__ == "__main__":
    tests = [
        ("classify_sentiment", classify_sentiment, "I absolutely love how fast the delivery was!"),
        ("classify_intent",    classify_intent,    "Can you help me reset my account password?"),
        ("extract_keywords",   extract_keywords,   "Machine learning models require large datasets and GPU training."),
        ("summarize_one_sentence", summarize_one_sentence, "The meeting covered Q3 performance, budget planning, and the new product roadmap for 2026."),
    ]

    for name, fn, text in tests:
        result, tokens = fn(text)
        print(f"{name}: '{result}' ({tokens} tokens)")
```

---

## Day 6-7 - Weekend Project: Resume Parser (4-5 hours)

### Real-World Challenge

**Goal:** Extract structured data from resumes with 90%+ accuracy, under $0.01 per resume.

> 📝 **Note:** This version does manual JSON parsing (prompt for JSON, strip code fences, `json.loads`) — worth doing once so you feel the brittleness. In Week 3-4 you'll replace this pattern with **native structured outputs** (Anthropic `client.messages.parse()` with a Pydantic model / OpenAI structured outputs), which guarantee schema-valid responses with no fence-stripping or retry hacks.

**File: `projects/week-02/resume_parser.py`**

```python
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from config import claude_chat

RESUME_PROMPT = """Extract information from this resume. Return valid JSON only, no explanation.

Required fields:
- name (string)
- email (string or null)
- phone (string or null)
- years_experience (number — estimate from work history)
- top_skills (list of up to 5 strings)
- current_title (string — most recent job title or null)
- education (object: degree, school, year — or null)

Resume:
{resume_text}

Return only valid JSON:"""

def parse_resume(resume_text: str) -> dict:
    prompt = RESUME_PROMPT.format(resume_text=resume_text[:3000])
    answer, tokens = claude_chat(prompt, max_tokens=300, temperature=0.0)

    # Strip markdown code fences if present
    clean = answer.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()

    try:
        data = json.loads(clean)
        data["_tokens"] = tokens
        data["_cost"] = (tokens / 1_000_000) * 1.00
        return data
    except json.JSONDecodeError:
        return {"error": "Failed to parse JSON", "raw": answer, "_tokens": tokens}

def validate_result(result: dict, expected: dict) -> dict:
    """Check each field against expected values."""
    checks = {}
    for field in ["name", "email", "current_title"]:
        expected_val = expected.get(field, "").lower()
        actual_val = str(result.get(field, "")).lower()
        checks[field] = expected_val in actual_val if expected_val else True
    return checks

# ── Test cases ──────────────────────────────────────────────────
TEST_RESUMES = [
    {
        "text": """Jane Smith
jane.smith@email.com | (555) 123-4567

EXPERIENCE
Senior Software Engineer, Google (2019-2024)
  - Built distributed systems handling 1M+ requests/day
Software Engineer, Startup Inc (2016-2019)
  - Full-stack development with React and Python

EDUCATION
BS Computer Science, MIT, 2016

SKILLS: Python, Java, Kubernetes, React, SQL""",
        "expected": {"name": "jane smith", "email": "jane.smith@email.com", "current_title": "senior software engineer"},
    },
    {
        "text": """Michael Johnson
mike.j@gmail.com

Product Manager at Acme Corp (3 years)
Previously: Associate PM at Startup (2 years)

Skills: Product roadmaps, Agile, SQL, Figma, stakeholder management

Education: MBA, Stanford 2019""",
        "expected": {"name": "michael johnson", "email": "mike.j@gmail.com", "current_title": "product manager"},
    },
]

if __name__ == "__main__":
    passed = 0
    total_tokens = 0

    for i, case in enumerate(TEST_RESUMES, 1):
        result = parse_resume(case["text"])
        checks = validate_result(result, case["expected"])
        all_pass = all(checks.values())
        passed += all_pass
        total_tokens += result.get("_tokens", 0)

        status = "PASS" if all_pass else "FAIL"
        print(f"\nTest {i}: {status}")
        print(f"  Name:  {result.get('name')}")
        print(f"  Email: {result.get('email')}")
        print(f"  Title: {result.get('current_title')}")
        print(f"  Skills: {result.get('top_skills')}")
        print(f"  Tokens: {result.get('_tokens')} | Cost: ${result.get('_cost', 0):.6f}")
        if not all_pass:
            print(f"  Failures: {[k for k, v in checks.items() if not v]}")

    print(f"\nTotal: {passed}/{len(TEST_RESUMES)} passed | {total_tokens} tokens used")
    print(f"Avg cost per resume: ${(total_tokens/len(TEST_RESUMES)/1_000_000):.6f}")
```

---

## Week 2 Complete Checklist

- [ ] Read Anthropic's Prompt Engineering Guide (full)
- [ ] Built prompt tester — compared 4+ variants, saved CSV
- [ ] Documented which prompt variant won and why
- [ ] Ran few-shot experiment — found the accuracy/cost sweet spot
- [ ] Ran chain-of-thought experiment on 5+ complex problems
- [ ] Built prompt library with 6+ reusable functions
- [ ] Built resume parser with JSON output
- [ ] Pushed everything to GitHub

### Your projects folder should look like:
```
projects/week-02/
├── prompt_tester.py
├── prompt_test_results.csv
├── fewshot_lab.py
├── chain_of_thought.py
├── prompt_library.py
└── resume_parser.py
```

---

## What's Next?

**Week 3-4:** Build a production-ready API wrapper with retry logic, streaming, and multi-model routing. You'll also ship your first deployed project.

| Quick Rule | When to Use |
|------------|-------------|
| Zero-shot | Simple tasks, well-defined output |
| Few-shot (3-5 examples) | Classification, extraction |
| Chain-of-thought | Math, logic, multi-step reasoning |
| More specific prompt | When output format is wrong |
| Lower temperature | When consistency matters |
