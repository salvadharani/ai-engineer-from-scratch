# Weeks 15-16: Advanced Agent Patterns

> **Goal:** Build multi-agent systems where specialized agents collaborate. Learn when to use single agents vs multi-agent pipelines, and build the Level 2 capstone.

**Budget:** 2 weeks, 25-30 hours total.

---

## Week 15, Day 1-3 - Multi-Agent Foundations

### The Multi-Agent Mental Model

```
Single Agent (Week 13-14):
  User → Agent → Tools → Answer
  Good for: focused tasks, one domain

Multi-Agent Pipeline (this week):
  User → Orchestrator
           ├→ ResearchAgent  → research results
           ├→ WriterAgent    → draft content
           ├→ EditorAgent    → improved draft
           └→ FactChecker    → verified content
  Good for: complex workflows, quality checks, parallel work
```

**When to use multi-agent vs single agent:**
| Use single agent | Use multi-agent |
|------------------|-----------------|
| Task needs 1-3 tools | Task has distinct phases |
| One clear goal | Requires quality review |
| Latency matters | Parallelism helps |
| Simple workflow | Different specializations needed |

---

### Project 15.1: Content Creation Pipeline

**What it does:** User provides a topic. Four agents work in sequence: Research → Write → Edit → Fact Check. Each agent has a specific role and only does its job.

**File: `projects/week-15/content_pipeline.py`**

```python
"""
Content Creation Pipeline
Agents: Researcher → Writer → Editor → FactChecker
Each agent is a specialized LLM call with a focused system prompt.
"""
import sys, os, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from config import claude_chat

from dataclasses import dataclass, field
from typing import Optional

@dataclass
class PipelineState:
    topic: str
    research: str = ""
    draft: str = ""
    edited_draft: str = ""
    fact_check: str = ""
    is_approved: bool = False
    steps_log: list[dict] = field(default_factory=list)
    total_tokens: int = 0

    def log_step(self, agent: str, output: str, tokens: int):
        self.steps_log.append({"agent": agent, "output_preview": output[:200], "tokens": tokens})
        self.total_tokens += tokens

# ── Specialized agents ────────────────────────────────────────────

def research_agent(topic: str) -> tuple[str, int]:
    """Gather key facts and talking points about the topic."""
    prompt = f"""You are a research agent. Your ONLY job is to gather facts.

Topic: {topic}

Provide:
1. 5 key facts about this topic
2. 3 important statistics (estimate if needed, note as estimated)
3. 2-3 key concepts to explain

Be factual and specific. No opinions. No writing — just research notes."""

    return claude_chat(prompt, max_tokens=400, temperature=0.3)

def writer_agent(topic: str, research: str) -> tuple[str, int]:
    """Write a first draft using the research."""
    prompt = f"""You are a writer. Your ONLY job is to write a clear first draft.

Topic: {topic}

Research notes:
{research}

Write a 3-paragraph article (150-200 words total):
- Paragraph 1: Introduction + key concept
- Paragraph 2: Main points with facts
- Paragraph 3: Conclusion/takeaway

Write clearly for a general audience. Use the research facts."""

    return claude_chat(prompt, max_tokens=500, temperature=0.7)

def editor_agent(draft: str) -> tuple[str, int]:
    """Improve the draft: clarity, flow, conciseness."""
    prompt = f"""You are an editor. Your ONLY job is to improve this draft.

Original draft:
{draft}

Improve it:
1. Fix any unclear sentences
2. Improve flow between paragraphs
3. Make it more engaging (without changing facts)
4. Keep the same length (150-200 words)

Return the improved version only (no commentary)."""

    return claude_chat(prompt, max_tokens=500, temperature=0.5)

def fact_checker_agent(topic: str, article: str, research: str) -> tuple[str, int]:
    """Verify claims in the article against the research."""
    prompt = f"""You are a fact checker. Check this article against the research notes.

Topic: {topic}

Research notes:
{research}

Article to check:
{article}

For each claim in the article:
- Mark as: VERIFIED / UNSUPPORTED / INCORRECT
- Note any claims not backed by the research

Output format:
FACT CHECK REPORT:
[list each claim with status]

VERDICT: APPROVED / NEEDS REVISION
REASON: [one sentence]"""

    return claude_chat(prompt, max_tokens=400, temperature=0.1)

# ── Pipeline orchestrator ─────────────────────────────────────────

def run_content_pipeline(topic: str, verbose: bool = True) -> PipelineState:
    """Run all agents in sequence and return the final state."""
    state = PipelineState(topic=topic)

    def step(name: str, fn, *args):
        if verbose:
            print(f"\n[{name}] Running...")
        start = time.time()
        result, tokens = fn(*args)
        elapsed = time.time() - start
        state.log_step(name, result, tokens)
        if verbose:
            print(f"[{name}] Done in {elapsed:.1f}s | {tokens} tokens")
        return result

    # Run pipeline
    state.research       = step("Researcher",   research_agent, topic)
    state.draft          = step("Writer",        writer_agent, topic, state.research)
    state.edited_draft   = step("Editor",        editor_agent, state.draft)
    state.fact_check     = step("FactChecker",   fact_checker_agent, topic, state.edited_draft, state.research)

    state.is_approved = "APPROVED" in state.fact_check.upper()

    if verbose:
        print(f"\n{'='*60}")
        print(f"Pipeline complete | {state.total_tokens} total tokens | Approved: {state.is_approved}")

    return state

# ── Test it ───────────────────────────────────────────────────────
if __name__ == "__main__":
    topic = "The benefits of RAG (Retrieval Augmented Generation) for enterprise AI"
    state = run_content_pipeline(topic)

    print(f"\n{'='*60}")
    print("FINAL ARTICLE:")
    print(state.edited_draft)

    print(f"\nFACT CHECK:")
    print(state.fact_check)

    print(f"\nPIPELINE SUMMARY:")
    for step in state.steps_log:
        print(f"  {step['agent']:15} | {step['tokens']:5} tokens | {step['output_preview'][:60]}...")
    print(f"  Total: {state.total_tokens} tokens | ${state.total_tokens/1_000_000:.6f}")
```

---

## Week 15, Day 4-7 - Parallel Agent Execution

### Project 15.2: Parallel Agents

**What it does:** Run multiple agents simultaneously for independent tasks, then merge results. Faster than sequential for tasks that don't depend on each other.

**File: `projects/week-15/parallel_agents.py`**

```python
"""
Parallel agent execution using threading.
Use when agents are independent (don't need each other's output).
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from config import claude_chat

import threading, time
from concurrent.futures import ThreadPoolExecutor, as_completed

def run_agent_task(task_id: str, prompt: str, max_tokens: int = 300) -> dict:
    """Run one agent task. Returns result dict."""
    start = time.time()
    answer, tokens = claude_chat(prompt, max_tokens=max_tokens, temperature=0.3)
    return {
        "task_id": task_id,
        "result": answer,
        "tokens": tokens,
        "elapsed": time.time() - start,
    }

def run_parallel_agents(tasks: dict[str, str], max_workers: int = 3) -> dict[str, dict]:
    """
    Run multiple agent tasks in parallel.
    tasks: {task_id: prompt}
    Returns: {task_id: result_dict}
    """
    results = {}
    start = time.time()

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {
            executor.submit(run_agent_task, tid, prompt): tid
            for tid, prompt in tasks.items()
        }
        for future in as_completed(futures):
            tid = futures[future]
            results[tid] = future.result()
            print(f"  [{tid}] done in {results[tid]['elapsed']:.1f}s")

    total_elapsed = time.time() - start
    sequential_estimate = sum(r["elapsed"] for r in results.values())
    print(f"\nParallel: {total_elapsed:.1f}s | Sequential would be ~{sequential_estimate:.1f}s")
    print(f"Speedup: {sequential_estimate/total_elapsed:.1f}x")

    return results

# ── Demo: market research with parallel agents ────────────────────
if __name__ == "__main__":
    company = "Acme Analytics (a B2B SaaS analytics product)"

    tasks = {
        "market_size":     f"In 2 sentences, estimate the market size for {company}",
        "competitors":     f"List the top 3 competitors for {company}, one per line",
        "key_features":    f"List 4 key features users expect from {company}, one per line",
        "pricing_model":   f"Describe in 2 sentences the typical pricing model for {company}",
    }

    print(f"Running {len(tasks)} agent tasks in parallel...")
    results = run_parallel_agents(tasks, max_workers=4)

    print(f"\n{'='*60}")
    print("MARKET RESEARCH REPORT:")
    for task_id, r in results.items():
        print(f"\n{task_id.upper().replace('_', ' ')}:")
        print(f"  {r['result']}")
```

---

## Week 16 - Level 2 Capstone: Customer Support Automation

### Capstone: RAG + Agents Together

**What it does:** A customer support bot that:
1. Searches your documentation (RAG) to find relevant answers
2. Can take actions: create_ticket, escalate_to_human, send_email
3. Tracks all interactions
4. Escalates when confidence is low

**File: `projects/week-16/support_bot.py`**

```python
"""
Customer Support Bot — Level 2 Capstone
Combines: RAG (document search) + Agent (tools) + Analytics
"""
import sys, os, re, json
from datetime import datetime
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from config import claude_chat_messages

import chromadb, sqlite3
from sentence_transformers import SentenceTransformer
from pathlib import Path

# ── Setup ─────────────────────────────────────────────────────────
EMBED_MODEL = SentenceTransformer("BAAI/bge-small-en-v1.5")
DB_PATH = "support_bot_data"
Path(DB_PATH).mkdir(exist_ok=True)

# SQLite for ticket tracking
conn = sqlite3.connect(f"{DB_PATH}/tickets.db")
conn.execute("""CREATE TABLE IF NOT EXISTS tickets (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at TEXT, user_query TEXT, bot_response TEXT,
    action_taken TEXT, escalated INTEGER, confidence REAL
)""")

# ChromaDB for docs
chroma = chromadb.PersistentClient(path=DB_PATH)
docs_collection = chroma.get_or_create_collection("support_docs", metadata={"hnsw:space": "cosine"})

# ── Tools ─────────────────────────────────────────────────────────
def search_knowledge_base(query: str) -> str:
    emb = EMBED_MODEL.encode(query).tolist()
    results = docs_collection.query(query_embeddings=[emb], n_results=3, include=["documents", "distances"])
    if not results["documents"][0]:
        return "No relevant documentation found."
    parts = []
    for doc, dist in zip(results["documents"][0], results["distances"][0]):
        sim = 1 - dist
        parts.append(f"[Confidence: {sim:.0%}] {doc[:300]}")
    return "\n\n".join(parts)

def create_ticket(user_query: str, priority: str = "normal") -> str:
    ts = datetime.now().isoformat()
    ticket_id = f"TKT-{int(datetime.now().timestamp())}"
    conn.execute("INSERT INTO tickets (created_at, user_query, action_taken) VALUES (?,?,?)",
                 (ts, user_query, f"ticket_created:{ticket_id}"))
    conn.commit()
    return f"Ticket {ticket_id} created (priority: {priority}). A support agent will respond within 24 hours."

def escalate_to_human(reason: str) -> str:
    return f"Escalating to human agent: {reason}. Please wait — a support specialist will join shortly."

TOOL_SPEC = """You are a customer support agent. Be helpful, professional, and concise.

Available tools:
[TOOL: search_knowledge_base]
query: <what to search for>
[/TOOL]

[TOOL: create_ticket]
query: <user's issue>
priority: <low|normal|high>
[/TOOL]

[TOOL: escalate_to_human]
reason: <why escalating>
[/TOOL]

Rules:
1. ALWAYS search the knowledge base first
2. If the KB has a clear answer (confidence > 70%), answer from it
3. If confidence is low (< 50%), create a ticket or escalate
4. For complex billing/legal issues, escalate
5. Keep answers concise — under 3 sentences"""

def run_support_bot(user_message: str) -> dict:
    messages = [{"role": "user", "content": user_message}]
    response_data = {"query": user_message, "response": "", "action": None, "escalated": False}

    for step in range(5):
        response, tokens = claude_chat_messages(messages, system=TOOL_SPEC, max_tokens=400, temperature=0.2)

        # Check for tool calls
        tool_called = False
        for tool_name in ["search_knowledge_base", "create_ticket", "escalate_to_human"]:
            pattern = rf'\[TOOL: {tool_name}\](.*?)\[/TOOL\]'
            match = re.search(pattern, response, re.DOTALL)
            if match:
                params = dict(re.findall(r'(\w+): (.+)', match.group(1)))
                if tool_name == "search_knowledge_base":
                    result = search_knowledge_base(params.get("query", user_message))
                elif tool_name == "create_ticket":
                    result = create_ticket(params.get("query", user_message), params.get("priority", "normal"))
                    response_data["action"] = f"ticket_created"
                elif tool_name == "escalate_to_human":
                    result = escalate_to_human(params.get("reason", ""))
                    response_data["escalated"] = True

                messages.append({"role": "assistant", "content": response})
                messages.append({"role": "user", "content": f"Tool result: {result}\n\nNow respond to the user."})
                tool_called = True
                break

        if not tool_called:
            response_data["response"] = response
            return response_data

    response_data["response"] = "I wasn't able to resolve this automatically. Creating a support ticket..."
    return response_data

if __name__ == "__main__":
    # Index some test docs first
    test_docs = [
        "To reset your password: go to Settings > Security > Change Password. Enter your current password and a new one.",
        "Refund policy: We offer full refunds within 30 days of purchase. Contact support@company.com with your order ID.",
        "The Acme data pipeline runs nightly at 2 AM UTC. If it fails, check the logs at Admin > Pipeline > Recent Runs.",
    ]
    for i, doc in enumerate(test_docs):
        emb = EMBED_MODEL.encode(doc).tolist()
        docs_collection.upsert(ids=[str(i)], embeddings=[emb], documents=[doc])

    questions = [
        "How do I reset my password?",
        "I want a refund for my purchase last week",
        "The pipeline failed this morning, what do I check?",
        "How do I configure the advanced enterprise SSO integration with our LDAP system and map 40 custom attributes?",
    ]

    for q in questions:
        print(f"\nUser: {q}")
        result = run_support_bot(q)
        print(f"Bot:  {result['response'][:200]}")
        if result['action']:
            print(f"      [Action: {result['action']}]")
        if result['escalated']:
            print(f"      [ESCALATED TO HUMAN]")
```

---

## Level 2 Complete Checklist

After Weeks 9-16, you should be able to:

- [ ] Build a RAG system from scratch (no frameworks)
- [ ] Debug agent failures systematically (check logs, step through tool calls)
- [ ] Have built something used by real users
- [ ] Know when to use RAG vs fine-tuning vs just prompting
- [ ] Have a GitHub portfolio with 6+ projects

### All deliverables from Weeks 9-16:
```
projects/
├── week-09/  chunking_experiment, embedding_comparison, retrieval_optimization
├── week-11/  semantic_search, duplicate_detector
├── week-13/  calculator_agent, research_agent, data_analyst_agent
├── week-15/  content_pipeline, parallel_agents
└── week-16/  support_bot (capstone)
```

---

## What's Next?

**Level 3 starts at Week 17.** You'll learn MLOps — how to track experiments, version models, set up CI/CD, and monitor production systems. This is what separates "AI hobbyist" from "AI engineer."
