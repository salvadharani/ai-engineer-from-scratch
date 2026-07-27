# Weeks 13-14: Agentic AI Foundations

> **Goal:** Build AI systems that take actions, not just answer questions. An agent has tools it can call, reasons about what to do next, and loops until the task is complete.

**Budget:** 2 weeks, 20-25 hours. Build progressively — each day adds one concept.

---

## The Agent Mental Model

Before writing code, internalize this:

```
Traditional LLM call:
  User: "What is the weather in Paris?"
  LLM: "I don't have access to real-time data..."
  → One call, no action taken

Agent loop:
  User: "What is the weather in Paris?"
  LLM: "I'll check the weather tool."  → calls get_weather("Paris")
  Tool returns: {"temp": 18, "condition": "cloudy"}
  LLM: "The weather in Paris is 18°C and cloudy."
  → Multiple calls, real action taken
```

**The ReAct pattern (Reason + Act):**
```
Think: "I need to find the weather. I have a get_weather tool."
Act:   call get_weather("Paris")
Observe: {"temp": 18, "condition": "cloudy"}
Think: "I have the answer now."
Respond: "The weather in Paris is 18°C and cloudy."
```

---

## Week 13, Day 1-2 - Study + Calculator Agent (1 tool)

### Study Materials (2 hours)

- [ ] Read: [Anthropic's "Building Effective Agents"](https://www.anthropic.com/research/building-effective-agents) — 1 hour (essential)
- [ ] Read: [ReAct Paper summary](https://react-lm.github.io/) — 30 min
- [ ] Read: [Function Calling Guide](https://docs.anthropic.com/claude/docs/tool-use) — 30 min

---

### Project 13.1: Calculator Agent (1 tool)

**What it does:** An agent with one tool — a calculator. The LLM decides when to use it and interprets the result.

**Why start here:** The simplest possible agent. Once this works, adding more tools is just adding more functions.

**File: `projects/week-13/calculator_agent.py`**

```python
"""
Calculator Agent — simplest possible agent.
One tool: calculate(expression: str) -> float
The LLM decides when to call it and what to do with the result.
"""
import sys, os, json, re
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from config import claude_chat_messages

# ── Tool definition ───────────────────────────────────────────────
def calculate(expression: str) -> str:
    """Safely evaluate a math expression. Returns result or error."""
    # Only allow safe characters
    if not re.match(r'^[\d\s\+\-\*\/\(\)\.\,\%\^]+$', expression.replace('**', '^')):
        return f"Error: unsafe expression"
    try:
        safe_expr = expression.replace('^', '**')
        result = eval(safe_expr, {"__builtins__": {}}, {})
        return str(round(float(result), 6))
    except Exception as e:
        return f"Error: {e}"

TOOL_DESCRIPTION = """You have access to a calculator tool.

To use it, output EXACTLY this format (including the markers):
[TOOL: calculate]
expression: <math expression>
[/TOOL]

After calling the tool, you'll receive the result and can continue reasoning.
Only use the tool when you need to do math. For simple questions, answer directly."""

# ── Agent loop ────────────────────────────────────────────────────
def run_agent(user_query: str, max_steps: int = 5) -> str:
    """Run the agent loop until task is complete or max steps reached."""
    messages = []
    system = TOOL_DESCRIPTION + "\n\nAnswer the user's question."

    # Initial user message
    messages.append({"role": "user", "content": user_query})

    for step in range(max_steps):
        # Ask the LLM what to do next
        response, _ = claude_chat_messages(
            messages,
            system=system,
            max_tokens=300,
            temperature=0.1,
        )

        print(f"\n[Step {step+1}] LLM: {response.strip()}")

        # Check if LLM wants to use a tool
        tool_match = re.search(r'\[TOOL: calculate\]\nexpression: (.+?)\n\[/TOOL\]', response, re.DOTALL)

        if tool_match:
            expression = tool_match.group(1).strip()
            tool_result = calculate(expression)
            print(f"[Tool] calculate({expression!r}) = {tool_result}")

            # Add assistant message + tool result to history
            messages.append({"role": "assistant", "content": response})
            messages.append({"role": "user", "content": f"Calculator result: {tool_result}\n\nNow provide the final answer."})
        else:
            # No tool call — this is the final answer
            return response.strip()

    return "Agent reached max steps without completing."

# ── Test it ───────────────────────────────────────────────────────
if __name__ == "__main__":
    questions = [
        "What is 15% of 847?",
        "A rectangle is 23.5 cm wide and 41.2 cm tall. What is its area?",
        "If I invest $10,000 at 7% annual interest for 10 years, how much will I have? (use compound interest: P*(1+r)^n)",
        "What is the capital of France?",  # No tool needed
    ]

    for q in questions:
        print(f"\n{'='*60}")
        print(f"Question: {q}")
        answer = run_agent(q)
        print(f"\nFinal Answer: {answer}")
```

---

## Week 13, Day 3-4 - Research Agent (search tool)

### Project 13.2: Research Agent

**File: `projects/week-13/research_agent.py`**

```python
"""
Research Agent — adds a document search tool.
Now the agent can look up information before answering.
"""
import sys, os, re
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from config import claude_chat_messages

import chromadb
from sentence_transformers import SentenceTransformer
from pathlib import Path

MODEL = SentenceTransformer("BAAI/bge-small-en-v1.5")

# ── Tools ─────────────────────────────────────────────────────────
def search_docs(query: str, collection: chromadb.Collection, top_k: int = 3) -> str:
    """Search the document collection."""
    emb = MODEL.encode(query).tolist()
    results = collection.query(query_embeddings=[emb], n_results=top_k, include=["documents", "metadatas"])
    if not results["documents"][0]:
        return "No relevant documents found."
    parts = []
    for doc, meta in zip(results["documents"][0], results["metadatas"][0]):
        source = meta.get("source", "unknown")
        parts.append(f"[{source}]: {doc[:300]}")
    return "\n\n".join(parts)

def calculate(expression: str) -> str:
    """Safe math evaluation."""
    try:
        safe = expression.replace('^', '**')
        if not re.match(r'^[\d\s\+\-\*\/\(\)\.\,\%\^]+$', safe):
            return "Error: unsafe"
        return str(round(eval(safe, {"__builtins__": {}}, {}), 4))
    except Exception as e:
        return f"Error: {e}"

TOOLS = {
    "search_docs": search_docs,
    "calculate": calculate,
}

TOOL_DESCRIPTION = """You have two tools:

1. Search documents:
[TOOL: search_docs]
query: <search query>
[/TOOL]

2. Calculate math:
[TOOL: calculate]
expression: <math expression>
[/TOOL]

Use tools when you need information or need to compute something.
Always search before answering factual questions about the documents."""

def run_research_agent(user_query: str, collection: chromadb.Collection, max_steps: int = 6) -> str:
    messages = [{"role": "user", "content": user_query}]
    system = TOOL_DESCRIPTION + "\n\nAnswer using the documents. Cite your sources."

    for step in range(max_steps):
        response, _ = claude_chat_messages(messages, system=system, max_tokens=400, temperature=0.1)
        print(f"\n[Step {step+1}]: {response[:150]}...")

        # Parse tool calls
        tool_called = False
        for tool_name in ["search_docs", "calculate"]:
            pattern = rf'\[TOOL: {tool_name}\]\n(\w+): (.+?)\n\[/TOOL\]'
            match = re.search(pattern, response, re.DOTALL)
            if match:
                param_val = match.group(2).strip()
                if tool_name == "search_docs":
                    result = search_docs(param_val, collection)
                else:
                    result = calculate(param_val)

                print(f"[Tool: {tool_name}({param_val!r})] → {result[:100]}...")
                messages.append({"role": "assistant", "content": response})
                messages.append({"role": "user", "content": f"Tool result:\n{result}\n\nContinue."})
                tool_called = True
                break

        if not tool_called:
            return response.strip()

    return "Max steps reached."
```

---

## Week 13, Day 5-7 - Multi-Tool Data Analyst Agent

### Project 13.3: Data Analyst Agent (Weekend)

**What it does:** Answers questions about CSV data by calling tools: `load_csv`, `query_data`, `compute_stats`, `describe_data`.

**File: `projects/week-13/data_analyst_agent.py`**

```python
"""
Data Analyst Agent
Tools: load_csv, query_data, compute_stats, describe_data
Goal: answer natural language questions about tabular data
"""
import sys, os, re, json
import pandas as pd
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from config import claude_chat_messages

# ── Data store ────────────────────────────────────────────────────
_loaded_data: dict[str, pd.DataFrame] = {}

# ── Tools ─────────────────────────────────────────────────────────
def load_csv(filepath: str) -> str:
    """Load a CSV file into memory."""
    try:
        df = pd.read_csv(filepath)
        _loaded_data[filepath] = df
        return f"Loaded {len(df)} rows, {len(df.columns)} columns: {list(df.columns)}"
    except Exception as e:
        return f"Error: {e}"

def describe_data(filepath: str) -> str:
    """Get summary statistics for loaded data."""
    df = _loaded_data.get(filepath)
    if df is None:
        return f"Error: {filepath} not loaded. Call load_csv first."
    return df.describe().to_string()

def query_data(filepath: str, query: str) -> str:
    """
    Run a pandas query expression on loaded data.
    Example query: "revenue > 1000 and region == 'West'"
    """
    df = _loaded_data.get(filepath)
    if df is None:
        return f"Error: {filepath} not loaded."
    try:
        result = df.query(query)
        return f"{len(result)} rows matched.\n{result.head(5).to_string()}"
    except Exception as e:
        return f"Query error: {e}"

def compute_stats(filepath: str, column: str, operation: str) -> str:
    """
    Compute a statistic on a column.
    operation: sum, mean, max, min, count, median
    """
    df = _loaded_data.get(filepath)
    if df is None:
        return f"Error: not loaded."
    if column not in df.columns:
        return f"Error: column '{column}' not found. Available: {list(df.columns)}"
    ops = {"sum": df[column].sum, "mean": df[column].mean, "max": df[column].max,
           "min": df[column].min, "count": df[column].count, "median": df[column].median}
    if operation not in ops:
        return f"Error: operation must be one of {list(ops.keys())}"
    result = ops[operation]()
    return f"{operation}({column}) = {result}"

TOOL_SPEC = """You are a data analyst. Available tools:

[TOOL: load_csv]
filepath: <path to CSV>
[/TOOL]

[TOOL: describe_data]
filepath: <path to CSV>
[/TOOL]

[TOOL: query_data]
filepath: <path>
query: <pandas query string>
[/TOOL]

[TOOL: compute_stats]
filepath: <path>
column: <column name>
operation: <sum|mean|max|min|count|median>
[/TOOL]

Always load the data first if not already loaded. Show your reasoning."""

AVAILABLE_TOOLS = {
    "load_csv": load_csv,
    "describe_data": describe_data,
    "query_data": query_data,
    "compute_stats": compute_stats,
}

def run_analyst(query: str, max_steps: int = 8) -> str:
    messages = [{"role": "user", "content": query}]
    for step in range(max_steps):
        response, _ = claude_chat_messages(messages, system=TOOL_SPEC, max_tokens=400, temperature=0.1)
        print(f"\n[Step {step+1}]: {response[:200]}...")

        tool_called = False
        for tool_name, tool_fn in AVAILABLE_TOOLS.items():
            pattern = rf'\[TOOL: {tool_name}\](.*?)\[/TOOL\]'
            match = re.search(pattern, response, re.DOTALL)
            if match:
                params_text = match.group(1).strip()
                params = dict(re.findall(r'(\w+): (.+)', params_text))
                result = tool_fn(**params)
                print(f"  [Tool: {tool_name}] → {str(result)[:100]}")
                messages.append({"role": "assistant", "content": response})
                messages.append({"role": "user", "content": f"Result:\n{result}\n\nContinue."})
                tool_called = True
                break

        if not tool_called:
            return response

    return "Max steps reached."


# Create a test CSV and try it
if __name__ == "__main__":
    import tempfile

    # Create sample sales data
    sample_data = pd.DataFrame({
        "month": ["Jan", "Feb", "Mar", "Apr", "May", "Jun"],
        "revenue": [50000, 62000, 58000, 71000, 85000, 92000],
        "region": ["North", "South", "North", "West", "West", "South"],
        "customers": [120, 145, 135, 160, 195, 210],
    })
    with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False, prefix='sales_') as f:
        sample_data.to_csv(f.name, index=False)
        csv_path = f.name

    questions = [
        f"Load {csv_path} and tell me which region had the highest total revenue.",
        f"Using {csv_path}, what was the average revenue per customer in the West region?",
    ]

    for q in questions:
        print(f"\n{'='*60}\nQ: {q}")
        answer = run_analyst(q)
        print(f"\nAnswer: {answer[:300]}")
```

---

## Week 14 - Error Recovery + Production Agent

### Project 13.4: Agent with Error Handling

Key patterns to add to any agent:

```python
# 1. Max tool calls guard
if tool_call_count >= MAX_TOOL_CALLS:
    return "I've used too many tool calls. Here's what I know so far: ..."

# 2. Tool error handling
try:
    result = tool_fn(**params)
except Exception as e:
    result = f"Tool failed: {e}. Try a different approach."

# 3. Stuck detection
if last_3_responses_are_identical(messages):
    return "I seem to be stuck in a loop. Please rephrase your question."

# 4. Logging every decision
agent_log.append({
    "step": step,
    "thought": response[:200],
    "tool": tool_name,
    "tool_params": params,
    "tool_result": result[:200],
    "timestamp": datetime.now().isoformat(),
})
```

---

## Week 14, Day 5-7 - REQUIRED: Rebuild with Native Tool Use

### Project 13.5: Data Analyst Agent, Production Edition

The `[TOOL: x]` regex pattern you used in 13.1-13.4 taught you what's inside the loop —
but it is NOT how production agents are built. Real agents pass structured tool schemas
to the API and get back typed `tool_use` blocks. No regex, no format drift, no parse failures.

**Task:** Rebuild `data_analyst_agent.py` using the API's native tool use.

Pass `tools` to the Messages API and handle `tool_use`/`tool_result` blocks:

```python
# 1. Define tools as JSON schemas (not prompt text)
TOOLS = [{
    "name": "run_query",
    "description": "Run a pandas query against the loaded CSV. Use for any data question.",
    "input_schema": {
        "type": "object",
        "properties": {"query": {"type": "string", "description": "pandas expression, e.g. df['revenue'].sum()"}},
        "required": ["query"],
    },
}]

# 2. Pass tools in the request (extend config.claude_chat_messages with a tools=None param
#    that adds {"tools": tools} to the JSON body when provided)
response = claude_chat_messages(messages, tools=TOOLS, max_tokens=1000)

# 3. The agent loop now branches on stop_reason, not regex:
#    - stop_reason == "tool_use": find the tool_use block, run the tool, append
#      {"role": "user", "content": [{"type": "tool_result", "tool_use_id": block["id"], "content": result}]}
#    - stop_reason == "end_turn": final answer, return it
```

**Success criteria:**
- [ ] Same 4 tools as Project 13.3, defined as JSON schemas
- [ ] Zero regex parsing — loop branches on `stop_reason`
- [ ] Compare side-by-side with 13.3: count parse failures over 20 questions (native should be 0)
- [ ] Keep the 13.4 error-recovery patterns (max steps, tool errors, logging)

**Also study (2 hours):** [Claude Agent SDK](https://platform.claude.com/docs/en/api/agent-sdk/overview) —
it packages this loop (plus retries, context management, MCP client support) so production teams
start from the SDK instead of a raw loop. Skim the docs and map each SDK feature to the piece
of your hand-built loop it replaces. You'll use it for real in Weeks 15-16 and 35-36.

---

## Weeks 13-14 Complete Checklist

- [ ] Understand ReAct pattern (explain it without notes)
- [ ] Built calculator agent (1 tool) — tested with 5+ questions
- [ ] Built research agent (2 tools) — tested with doc searches
- [ ] Built data analyst agent (4 tools) — answers CSV questions
- [ ] Added error recovery (max steps, tool failure, stuck detection)
- [ ] Logged all agent decisions
- [ ] **Rebuilt data analyst agent with native tool use (Project 13.5) — zero regex parsing**
- [ ] Read Claude Agent SDK docs and mapped SDK features to your hand-built loop
- [ ] Pushed code to GitHub

### Your projects folder:
```
projects/week-13/
├── calculator_agent.py
├── research_agent.py
├── data_analyst_agent.py
└── data_analyst_agent_native.py   # Project 13.5 — the production pattern
```

---

## What's Next?

**Week 15-16:** Multi-agent systems — multiple specialized agents working together. You'll build a content creation pipeline where ResearchAgent, WriterAgent, and EditorAgent collaborate.
