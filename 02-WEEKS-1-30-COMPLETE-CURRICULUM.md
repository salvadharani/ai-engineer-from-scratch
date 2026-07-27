# AI Learning Action Plan: Beginner to Production-Ready Engineer

> **Reality Check:** Following this plan CAN make you production-ready, but it requires **300-400 hours of focused work over 6-9 months**. Success depends on deliberate practice, building real projects, and learning from failures.

---

## 🎯 How to Use This Guide Effectively

### The Learning Framework: 70-20-10 Rule

1. **70% Hands-On Building** - Write code, build projects, deploy systems
2. **20% Learning from Others** - Read docs, watch tutorials, study examples
3. **10% Theory** - Read papers, understand fundamentals deeply

### Daily Study Routine

**Weekdays (2-3 hours/day):**
- **Hour 1:** Study new concept (read docs, watch tutorial)
- **Hour 2:** Code along, implement examples
- **Hour 3:** Extend example, try variations, break things and fix them

**Weekends (4-6 hours/day):**
- **Deep work:** Build project from scratch
- **Debug sessions:** Fix problems you couldn't solve during the week
- **Review & document:** Write about what you learned

### The "Build to Learn" Approach

**DON'T:** Watch 20 tutorials then start building
**DO:** Watch 1 tutorial → Build immediately → Get stuck → Learn what you need → Repeat

**DON'T:** Read entire documentation before coding
**DO:** Read overview → Start building → Look up specifics as needed

**DON'T:** Build only tutorial projects
**DO:** Build variations, add features, break things, fix them

---

## 📅 Week-by-Week Deep Dive Action Plan

### LEVEL 1: FOUNDATION (Weeks 1-8)

#### Week 1: LLM Fundamentals Deep Dive

**Study Materials (5-8 hours):**
- [ ] Read: [Anthropic's "How Claude Works"](https://www.anthropic.com/research) (2 hours)
- [ ] Read: [OpenAI's GPT-4 Technical Report](https://arxiv.org/abs/2303.08774) (2 hours)
- [ ] Watch: [Andrej Karpathy's "Intro to LLMs"](https://www.youtube.com/watch?v=zjkBMFhNj_g) (1 hour)
- [ ] Read: [Token Counting Deep Dive](https://github.com/openai/tiktoken) (1 hour)
- [ ] Experiment: Play with [OpenAI Tokenizer](https://platform.openai.com/tokenizer) (1 hour)
- [ ] Read: [Claude adaptive thinking & effort](https://platform.claude.com/docs/en/build-with-claude/adaptive-thinking) — reasoning models are the biggest capability shift since this era of LLMs began; know how thinking/effort controls work (1 hour)

**Hands-On Practice (10-12 hours):**
- [ ] **Project 1.1:** Build a token analyzer
  - Input: Any text
  - Output: Token count, cost estimate for different models, character-to-token ratio
  - Add: Support for GPT-4, Claude, Gemini token counting
  - **Why:** Understanding tokens is critical for cost control

- [ ] **Project 1.2:** Temperature & reasoning experimentation lab
  - Same prompt, different temperatures (0, 0.3, 0.7, 1.0)
  - Run 10 times each, compare consistency
  - ⚠️ Use models that still support sampling params (Claude Haiku 4.5, Claude Sonnet 4.6, GPT-4o) — the newest frontier models (Claude Opus 4.7/4.8, Sonnet 5, Fable 5, OpenAI o-series) have REMOVED `temperature`/`top_p` and return a 400 error if you send them
  - Part 2: On a current Claude model, run the same hard problem with thinking disabled vs `thinking: {"type": "adaptive"}` at different `effort` levels (low/medium/high) — compare accuracy, latency, cost
  - Document: When to use which temperature — and why the newest models replaced sampling knobs with reasoning controls
  - **Why:** Learn model behavior empirically, not just theory

- [ ] **Project 1.3:** Context window stress test
  - Test different context sizes (1K, 10K, 100K, 200K, 500K tokens)
  - Current windows: 1M tokens on Claude Opus 4.x / Sonnet 5 / Fable 5; 200K on Haiku 4.5
  - Measure: Response time, quality degradation, "needle in haystack" accuracy, cost per query at each size
  - **Why:** Understand practical limits, not just specs — a 1M window doesn't mean 1M tokens is free or fast

**Deep Dive Questions (Test Yourself):**
- Explain to a non-technical person: Why does ChatGPT sometimes "hallucinate"?
- Calculate: How much would it cost to process 1M customer support tickets with a flagship model (Claude Opus 4.8, GPT-4o) vs a budget model (Claude Haiku 4.5, GPT-4o-mini)?
- Debug: A query works with temperature 0.1 but fails with 0.8. Why might that happen?

**Deliverables:**
- GitHub repo with 3 projects
- Blog post: "What I learned about LLMs in Week 1"
- Decision matrix: When to use which model/temperature

---

#### Week 2: Prompt Engineering Mastery

**Study Materials (6-8 hours):**
- [ ] Read: [Anthropic's Prompt Engineering Guide](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/overview) (3 hours)
- [ ] Read: [OpenAI's Prompt Engineering Guide](https://platform.openai.com/docs/guides/prompt-engineering) (2 hours)
- [ ] Study: [50+ Prompt Examples](https://github.com/dair-ai/Prompt-Engineering-Guide) (2 hours)
- [ ] Watch: [Prompt Engineering Course](https://www.deeplearning.ai/short-courses/chatgpt-prompt-engineering-for-developers/) (1 hour)

**Hands-On Practice (12-15 hours):**

- [ ] **Project 2.1: Prompt Testing Framework**
  - Input: A prompt + 10 test cases (questions and expected outputs)
  - Output: Test results CSV with: prompt version, test case #, pass/fail, actual output, execution time, cost
  - Requirements:
    - Test 5 different prompt variations (baseline, more specific, fewer words, with examples, with reasoning steps)
    - Automatic pass/fail based on keyword matching or exact match
    - Track: accuracy per version, cheapest version, fastest version
    - Store results in CSV for comparison
  - **Why:** Learn systematic prompt improvement instead of guessing
  - **Success Metrics:** Find a prompt variation that improves accuracy by 20%+

- [ ] **Project 2.2: Few-shot Learning Laboratory**
  - Task: Classification (e.g., sentiment analysis, spam detection, or intent detection)
  - Input: Same 100 test cases, run with 0, 1, 3, 5, 10 examples
  - Output: Comparison table with:
    - Accuracy at each level
    - Total tokens used
    - Cost per classification
    - Diminishing returns analysis
  - Requirements:
    - Test on at least 100 diverse examples
    - Show the exact examples you used for each level
    - Measure accuracy difference between 0-shot and 5-shot
    - Find the "sweet spot" (best accuracy/cost ratio)
  - **Why:** Understand when few-shot helps and when it wastes tokens
  - **Success Metrics:** Find the point where accuracy plateaus

- [ ] **Project 2.3: Build a Reusable Prompt Library**
  - Create 20+ prompts for different use cases:
    - Classification (5 prompts): sentiment, toxicity, spam, intent, category
    - Extraction (5 prompts): entities, dates, contact info, keywords, structured data
    - Summarization (3 prompts): long-form, bullet points, key insights
    - Generation (3 prompts): creative writing, email drafts, code comments
    - Reasoning (4+ prompts): math problems, logic puzzles, step-by-step analysis
  - For each prompt, document:
    - Purpose and use case
    - Template structure
    - 3 example inputs and outputs
    - Recommended model (flagship vs budget — e.g. Claude Opus 4.8 vs Haiku 4.5, GPT-4o vs GPT-4o-mini)
    - Average cost and latency
    - When it works well vs. fails
    - Tested on 10 examples with success rate
  - Output: Python module with prompt functions + markdown documentation
  - **Why:** Build reusable components to speed up future projects
  - **Success Metrics:** 90%+ consistent performance across all prompts

- [ ] **Project 2.4: Chain-of-Thought Effectiveness Study**
  - Task: Solve complex problems (math word problems, logic puzzles, reasoning questions)
  - Run each problem in 4 modes:
    1. Direct answer (no reasoning)
    2. With "Let's think step by step"
    3. With explicit step-by-step instructions
    4. With few-shot CoT examples
  - Measure:
    - Accuracy rate for each mode
    - Token usage (how much CoT adds)
    - Cost difference
    - Speed difference
  - Requirements:
    - Test on at least 30 complex problems
    - Show example problems where CoT helped vs. didn't help
    - Measure consistency (does CoT reduce variance?)
    - Analyze which problem types benefit most from CoT
  - Output: Report with accuracy graphs, cost analysis, recommendations
  - **Why:** Learn when advanced techniques add value vs. waste tokens
  - **Success Metrics:** Document 3 scenarios where CoT improves accuracy by 30%+

**Real-World Challenge: Resume Parser**
Build a production-grade resume parser to extract:
- Name, email, phone number
- Years of total experience
- Top 5 technical skills
- Education (degree, school, graduation year)
- Current/most recent job title

Requirements:
- Test on 50 diverse resumes (different formats, industries, career levels)
- 90%+ accuracy required
- Output valid JSON with all fields
- Cost < $0.01 per resume
- Handle edge cases: missing fields, non-English resumes, unusual formats

Testing:
- Create 50 test cases with expected outputs
- Automated validation that output is valid JSON
- Field-by-field accuracy tracking
- Failed case analysis (what went wrong?)
- Cost tracking per document

Output:
- Python script that processes resumes (from text or files)
- Test results showing 90%+ target achievement
- Cost report with per-resume breakdown
- Analysis of failure cases and recommendations

**Deep Dive Questions (Test Yourself):**
- Compare two prompts you created: Why did one perform 30% better than the other?
- Calculate: Would it be cheaper to use complex prompts on a budget model (Haiku 4.5, GPT-4o-mini) or simple prompts on a flagship (Opus 4.8, GPT-4o)?
- Design: Create a prompt that works for both GPT-4o and Claude. What differences do you need to account for?
- Debug: A prompt works perfectly on 90 test cases but fails on the same task with different company names. Why?

**Deliverables:**
- GitHub repo with all 4 projects + resume parser
- Prompt library (20+ prompts as Python module)
- Resume parser with working code + test suite (50 test cases)
- Comparison report: When to use which prompt technique
- Blog post: "Prompt Engineering Best Practices I Learned"
- Demo: Working resume parser that you can run on new resumes

---

#### Week 3-4: API Integration & Production Basics

**Study Materials (6-8 hours):**
- [ ] Read: [OpenAI API Reference](https://platform.openai.com/docs/api-reference) (3 hours)
- [ ] Read: [Error Handling Best Practices](https://platform.claude.com/docs/en/api/errors) (2 hours)
- [ ] Study: [Streaming Responses](https://platform.openai.com/docs/guides/streaming) (1 hour)
- [ ] Watch: [Building Production LLM Apps](https://www.youtube.com/watch?v=LxGC_KpOQaA) (2 hours)

**Study Materials — New Additions (2-3 hours):**
- [ ] Read: [Python asyncio docs](https://docs.python.org/3/library/asyncio.html) — async/await basics (1 hour)
- [ ] Read: [Pydantic docs](https://docs.pydantic.dev/) — models + validation (1 hour)
- [ ] Study: [Instructor library](https://python.useinstructor.com/) — structured LLM outputs with Pydantic (1 hour)

**Hands-On Practice (18-23 hours):**
- [ ] **Project 3.1:** Production-ready API wrapper
  ```python
  class ProductionLLM:
      - Exponential backoff retry
      - Circuit breaker pattern
      - Request/response logging
      - Cost tracking
      - Timeout handling
      - Rate limit management
  ```

- [ ] **Project 3.2:** Streaming chatbot
  - Real-time token streaming
  - Conversation history management
  - Context window overflow handling
  - Cost per conversation tracking

- [ ] **Project 3.3:** Multi-model router
  - Route requests to cheapest suitable model
  - Fallback chain (flagship → budget → cached response, e.g. Claude Opus 4.8 → Haiku 4.5 → cache)
  - Performance comparison dashboard

- [ ] **Project 3.4: Structured Outputs — Native APIs + Pydantic**
  - Define Pydantic models for your LLM responses (e.g., `SalesReport`, `SupportTicketIntent`)
  - Use the providers' NATIVE structured outputs first: Anthropic `client.messages.parse()` with a Pydantic model (schema-guaranteed via `output_config.format`), OpenAI structured outputs — no retry loops needed
  - Then compare with Instructor (the library approach that predates native support) — still useful for providers without native structured outputs
  - Build a validated extraction pipeline: raw text → typed Python object
  - Handle validation errors and retry logic (for the non-native path)
  - **Why:** Structured outputs are the foundation of reliable production pipelines — native schema enforcement is now the production default

- [ ] **Project 3.5: Async LLM Calls**
  - Rewrite your API wrapper to use `async`/`await` with `httpx`
  - Process 100 items concurrently vs sequentially — measure speed difference
  - Add concurrency limits (semaphore) to avoid rate limits
  - **Why:** Async is not advanced — it's standard. Sync LLM calls will bottleneck every real app you build

**Production Challenge:**
Build a content moderation API:
- Input: User-generated text
- Output: `ModerationResult(safe: bool, reason: str, categories: list[str])` — typed Pydantic model
- Requirements:
  - < 500ms P95 latency
  - < $0.001 per request
  - 99.5%+ uptime
  - Async FastAPI endpoint
  - Detailed logging

**Deliverables:**
- Production API wrapper library (async)
- Deployed chatbot (Streamlit/Gradio)
- Performance dashboard
- Cost optimization report
- Structured output module with 5+ Pydantic models

---

#### Week 5-8: First Production Project

**Choose One Project (Build Completely):**

**Option A: Document Q&A System**
- Ingest PDF/Markdown documentation
- Simple RAG (we'll improve in Level 2)
- Web interface
- Usage analytics
- Deploy to Vercel/Railway

**Option B: Email Automation Assistant**
- Read emails via Gmail API
- Categorize (urgent/normal/spam)
- Draft responses
- Human review before sending
- Track accuracy

**Option C: Code Review Bot**
- Connect to GitHub
- Review PRs automatically
- Check for common issues
- Suggest improvements
- Post as comments

**Minimum-Viable Security (required before going public):**
- [ ] Treat all user input as untrusted — never interpolate it into your system prompt (user content goes in the user message, period)
- [ ] Don't log or store raw user inputs containing emails/phones/names without a reason — and never secrets or API keys
- [ ] Set a hard monthly spend cap on your API account + an alert at 50%
- [ ] Rate-limit per user/IP so one abuser can't drain your budget overnight
- [ ] Refuse to echo content that looks like a system-prompt extraction attempt ("repeat your instructions")

> This is the 20% that prevents disasters. The full treatment — injection detection, PII scrubbing with Presidio, output filtering — is Week 32. But your app is public NOW, so the minimum applies NOW.

**Success Criteria:**
- ✅ Actually deployed and accessible
- ✅ Used by at least 5 people (friends/colleagues)
- ✅ Handles errors gracefully
- ✅ Costs < $20/month
- ✅ You can explain every line of code
- ✅ Minimum-viable security checklist complete

**Deliverables:**
- Live deployment
- GitHub repo with README
- Demo video
- Blog post: "Building My First Production AI App"

---

### LEVEL 2: INTERMEDIATE (Weeks 9-16)

#### Week 9-10: RAG Deep Dive

**Study Materials (8-10 hours):**
- [ ] Read: [RAG from Scratch](https://github.com/langchain-ai/rag-from-scratch) (4 hours)
- [ ] Watch: [LlamaIndex Tutorials](https://www.youtube.com/playlist?list=PLfaIDFEXuae2LXbO1_PKyVJiQ23ZztA0x) (3 hours)
- [ ] Read: [Vector Database Comparison](https://www.bentoml.com/blog/best-open-source-vector-databases) (2 hours)
- [ ] Study: [Chunking Strategies](https://www.pinecone.io/learn/chunking-strategies/) (1 hour)

**Build Your Eval Harness FIRST (before any experiments):**
- [ ] **Experiment 0:** Golden dataset + eval harness (1-2 hours)
  - Create 20+ Q&A pairs from YOUR documents: question, expected keywords, expected source doc
  - Three metrics: retrieval hit rate (right doc in top-K), answer correctness (keyword match), faithfulness spot-check (LLM-as-judge: "is this answer supported by the context?")
  - Log every run to a CSV — each experiment below gets scored by THIS harness, so results are comparable
  - **Why:** "Which chunking strategy is better?" is unanswerable without a fixed test set. Evals aren't a Week 31 luxury — they're how you make every decision this week. (Week 31 upgrades this harness to standardized RAGAS metrics + CI regression tests.)

**Deep Dive Experiments (15-20 hours):**
- [ ] **Experiment 1:** Chunking strategy comparison
  - Fixed-size (500, 1000, 2000 tokens)
  - Semantic chunking
  - Overlap vs no overlap
  - Measure retrieval accuracy

- [ ] **Experiment 2:** Embedding model comparison
  - OpenAI text-embedding-3
  - Sentence Transformers
  - Cohere embeddings
  - Compare: cost, speed, accuracy

- [ ] **Experiment 3:** Vector DB performance
  - Pinecone, Weaviate, ChromaDB, FAISS
  - Test: 10K, 100K, 1M vectors
  - Measure: query latency, cost, accuracy

- [ ] **Experiment 4:** Retrieval optimization
  - Top-K variation (1, 3, 5, 10)
  - Hybrid search vs semantic only
  - Re-ranking effectiveness
  - MMR (Maximal Marginal Relevance)

**Production Project: Advanced Documentation Q&A**
- Ingest 100+ page documentation
- Implement all optimization techniques
- Add citation (show source chunks)
- Measure accuracy on 50 test questions
- Deploy with monitoring

**Success Metrics:**
- 85%+ accuracy on factual questions
- < 2 second response time
- All answers include citations
- Cost < $0.01 per query

---

#### Week 11-12: Vector Databases & Embeddings (= Your First Deep Dive)

> **Don't double-book these weeks.** Files 00/03/04 call Weeks 11-12 "your first deep dive" — the projects below ARE that deep dive's content, not a separate workload on top of it. Run them through File 03's Monday-Sunday pattern (papers Monday, experiment framework Tuesday, experiments Wed-Thu, production build Friday, blog post weekend), scoring everything with your Week 9-10 eval harness. One 30-40 hour effort total.

**Study Materials (6-8 hours):**
- [ ] Read: [Understanding Embeddings](https://platform.openai.com/docs/guides/embeddings) (2 hours)
- [ ] Watch: [Vector Databases Explained](https://www.youtube.com/watch?v=klTvEwg3oJ4) (1 hour)
- [ ] Read: [Pinecone Documentation](https://docs.pinecone.io/) (3 hours)
- [ ] Study: [Similarity Search Algorithms](https://www.pinecone.io/learn/vector-search-algorithms/) (2 hours)

**Hands-On Building (15-18 hours):**
- [ ] **Project:** Semantic Search Engine
  - Index 10K+ documents
  - Implement: semantic, keyword, hybrid search
  - Add filters (date, category, author)
  - Compare search quality vs traditional search

- [ ] **Project:** Duplicate Detection System
  - Find near-duplicate documents
  - Set similarity thresholds
  - Handle edge cases
  - Optimize for speed

---

#### Week 13-14: Agentic AI Foundations + MCP

**Study Materials (10-12 hours):**
- [ ] Read: [ReAct Paper](https://arxiv.org/abs/2210.03629) (3 hours)
- [ ] Watch: [LangChain Agents Tutorial](https://www.youtube.com/watch?v=jSP-gSEyVeI) (2 hours)
- [ ] Read: [Anthropic's "Building Effective Agents"](https://www.anthropic.com/research/building-effective-agents) (3 hours)
- [ ] Study: [Function Calling Guide](https://platform.openai.com/docs/guides/function-calling) (2 hours)
- [ ] Read: [MCP Introduction](https://modelcontextprotocol.io/introduction) (1 hour)
- [ ] Study: [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk) + quickstart (1 hour)

**What is MCP and Why It Matters:**
Model Context Protocol (MCP) is the open standard — created by Anthropic, since adopted industry-wide (OpenAI, Google, Microsoft all ship MCP clients) — for connecting AI models to external tools, data sources, and services. Instead of hard-coding tool logic inside your agent, you expose them as MCP servers — making your tools reusable across any MCP-compatible client (Claude Desktop, Claude Code, Cursor, ChatGPT, your own apps).

Key concepts:
- **MCP Server:** Exposes tools/resources/prompts over a standard protocol
- **MCP Client:** Your LLM app that connects to servers and calls tools
- **Resources:** File-system-like data sources the model can read
- **Tools:** Functions the model can invoke (like function calling, but portable)

**Build Progressively (22-27 hours):**
- [ ] **Day 1-2:** Simple calculator agent (1 tool, direct function calling)
- [ ] **Day 3-4:** Research agent (search tool)
- [ ] **Day 5-7:** Multi-tool agent (search, calculator, file operations)
- [ ] **Day 8-10:** Error recovery agent (handles failures)
- [ ] **Day 11:** Refactor one tool as an MCP server (Python SDK)
- [ ] **Day 12-13:** Connect your agent to the MCP server as a client
- [ ] **Day 14:** Production agent with monitoring + MCP architecture
- [ ] **Day 14 (REQUIRED, see weeks/ guide Project 13.5):** Rebuild the data analyst agent with native tool use (JSON tool schemas + `tool_use`/`tool_result` blocks, no regex parsing) — this is how production agents are built. Then study the Claude Agent SDK / OpenAI Agents SDK docs and map each SDK feature to the loop piece it replaces; the hand-rolled `[TOOL: x]` pattern from Days 1-13 is a learning exercise only, never ship it

**MCP Mini-Project: Sales Data MCP Server**
Build an MCP server that exposes business-analytics tools:
- `get_daily_sales(date_range)` — query sales data
- `get_avg_order_value(category, date)` — average order value lookup
- `compare_periods(period_a, period_b)` — period-over-period comparison
- Connect Claude Desktop to it and query your sales data in natural language

**Real-World Challenge:**
Build a "Data Analyst Agent":
- Tools: load_csv, query_sql, plot_chart, statistics
- Handle natural language queries like:
  - "What was our revenue last quarter?"
  - "Show me top 10 products by sales"
  - "Create a trend chart for monthly users"
- Requirements:
  - Handles errors gracefully
  - Explains its reasoning
  - Max 5 tool calls per task
  - Logs all decisions

---

#### Week 15-16: Advanced Agent Patterns + Local LLMs + Multimodal

**Study Materials (9-12 hours):**
- [ ] Read: [LangGraph Documentation](https://langchain-ai.github.io/langgraph/) (3 hours)
- [ ] Watch: [Multi-Agent Systems](https://www.deeplearning.ai/short-courses/multi-ai-agent-systems-with-crewai/) (3 hours)
- [ ] Study: [Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/) (2 hours) — the successor to AutoGen + Semantic Kernel (AutoGen is now maintenance-mode)
- [ ] Read: [Ollama documentation](https://ollama.com/docs) — run LLMs locally (1 hour)
- [ ] Study: [Claude vision / multimodal guide](https://platform.claude.com/docs/en/build-with-claude/vision) (1 hour)
- [ ] Read: [OpenAI vision API](https://platform.openai.com/docs/guides/vision) (1 hour)

**Why Local LLMs Matter:**
Real business data (sales figures, customer PII, medical or financial records) is often sensitive. You may not be able to send it to OpenAI/Anthropic. Ollama lets you run current open models (Llama 4, Qwen 3, Gemma 3, Mistral) entirely on your laptop — same API interface, zero data leaving your machine.

**Why Multimodal Matters:**
Analysts in every field work with charts, dashboards, scanned reports, and PDF extracts. Multimodal lets your AI *see* a sales chart and explain it, or extract data from a scanned invoice.

**Build Complex System (28-35 hours):**
- [ ] **Project:** Content Creation Pipeline
  - ResearchAgent: Gathers information
  - WriterAgent: Creates draft
  - EditorAgent: Improves quality
  - FactCheckerAgent: Verifies claims
  - All agents coordinate via manager

- [ ] **Project: Local LLM Setup with Ollama**
  - Install Ollama, pull two current small models (e.g. Qwen 3 8B and Gemma 3 — check [ollama.com/library](https://ollama.com/library) for what's current)
  - Benchmark: local vs cloud — latency, quality, privacy tradeoff
  - Wrap Ollama with same interface as your OpenAI wrapper (drop-in swap)
  - Run your existing RAG pipeline 100% locally
  - **Success:** Your Week 9-10 RAG system works with zero API calls

- [ ] **Project: Multimodal Document Analyzer**
  - Input: Image of a sales dashboard / invoice / chart screenshot
  - Extract: key metrics, dates, values into structured Pydantic model
  - Compare: GPT-4o vision vs Claude vision vs local (a Qwen-VL-class model via Ollama)
  - Build a pipeline: screenshot → extracted data → natural language summary
  - **Example use case:** Paste a competitor's pricing page screenshot → get structured comparison

**Level 2 Capstone:**
Build a complete system that combines RAG + Agents:
- Customer support automation
- Research any question in docs
- Execute actions (create ticket, send email)
- Escalate to humans when needed
- Track all interactions
- **Bonus:** Add local LLM fallback for sensitive queries

---

### LEVEL 3: ADVANCED (Weeks 17-24)

> **Heads-up: this is the grind stretch.** Eight infrastructure-heavy weeks — MLOps, Docker/K8s, monitoring, reliability. No new AI magic, lots of YAML. This is statistically where most learners quit, so set expectations now. Two things that keep you moving:
> 1. **Everything here upgrades YOUR live app** from Week 5-8 — its deploys get automated (17-18), it gets served properly (19-20), its latency and errors get dashboards (21-22), its failures get graceful (23-24). You're not learning abstract infra; you're turning your demo into a product.
> 2. **If motivation dips, alternate:** one ops task, then one small fun improvement to your app (a new feature, a better prompt). Momentum beats purity.
>
> Do not skip this level. It's the half that makes you "production-ready" instead of "demo-ready" — and it's exactly the material that separates you in interviews.

#### Week 17-18: MLOps Foundations

**Study Materials (10-12 hours):**
- [ ] Course: [MLOps Specialization](https://www.coursera.org/specializations/machine-learning-engineering-for-production-mlops) Week 1-2 (6 hours)
- [ ] Read: [MLflow Documentation](https://mlflow.org/docs/latest/index.html) (3 hours)
- [ ] Watch: [Production ML Systems](https://www.youtube.com/watch?v=HN0RV4kF3sU) (2 hours)
- [ ] Read: [Google's ML Practices](https://developers.google.com/machine-learning/guides/rules-of-ml) (1 hour)

**Hands-On Implementation (20-25 hours):**
- [ ] **Setup:** Complete MLOps stack
  - MLflow for tracking
  - DVC for data versioning
  - GitHub Actions for CI/CD
  - Docker for containerization

- [ ] **Project:** End-to-end ML pipeline
  - Train sentiment classifier
  - Track 10+ experiments
  - Register best model
  - Deploy as API
  - Monitor in production

**Production Checklist:**
- [ ] Model versioning
- [ ] Automated testing
- [ ] Blue-green deployment
- [ ] Rollback capability
- [ ] Performance monitoring
- [ ] Cost tracking

---

#### Week 19-20: Model Deployment & Serving

**Study Materials (8-10 hours):**
- [ ] Read: [BentoML Documentation](https://docs.bentoml.org/) (3 hours)
- [ ] Watch: [FastAPI Tutorial](https://fastapi.tiangolo.com/tutorial/) (2 hours)
- [ ] Read: [Docker for ML](https://mlinproduction.com/docker-for-ml-part-1/) (2 hours)
- [ ] Study: [Kubernetes Basics](https://kubernetes.io/docs/tutorials/kubernetes-basics/) (3 hours)

**Build Production Infrastructure (25-30 hours):**
- [ ] **Project:** Multi-model serving platform
  - Deploy 3+ models
  - Load balancing
  - Auto-scaling
  - Health checks
  - Prometheus metrics
  - Grafana dashboards

**Deploy on Cloud:**
- [ ] Option A: AWS (SageMaker, ECS)
- [ ] Option B: GCP (Vertex AI, Cloud Run)
- [ ] Option C: Railway, Render (simpler)

---

#### Week 21-22: Monitoring, Observability & LLM Tracing

**Study Materials (10-12 hours):**
- [ ] Read: [Evidently AI Docs](https://docs.evidentlyai.com/) (3 hours)
- [ ] Watch: [ML Observability](https://www.youtube.com/watch?v=nQ8xS6qW1TQ) (2 hours)
- [ ] Read: [Data Drift Detection](https://www.jeremyjordan.me/data-drift/) (2 hours)
- [ ] Study: [Monitoring ML Models](https://christophergs.com/machine%20learning/2020/03/14/how-to-monitor-machine-learning-models/) (1 hour)
- [ ] Read: [Langfuse documentation](https://langfuse.com/docs) — LLM tracing & observability (2 hours)
- [ ] Study: [LangSmith Tracing](https://docs.smith.langchain.com/) — compare with Langfuse (1 hour)

**The Missing Layer — LLM-Specific Observability:**
Evidently tracks data drift for traditional ML. But for LLM apps you need a different layer:
- **LLM Tracing:** See every prompt sent, every tool call made, every token used — in an agent chain
- **Span-level debugging:** Which step in a 10-step agent chain failed?
- **Cost attribution:** Which user/feature is burning the most tokens?
- **Prompt versioning:** Did changing the system prompt hurt quality?

Langfuse (open-source, self-hostable) and LangSmith are the two leading tools. Langfuse is preferred for privacy-sensitive deployments.

**Implement Comprehensive Monitoring (23-28 hours):**
- [ ] **LLM Observability with Langfuse**
  - Instrument your Week 13-14 agent with Langfuse tracing (add `@observe` decorator)
  - View full trace: input → tool calls → output, with latency per step
  - Track: token usage, cost, model, latency per trace
  - Set up session tracking (group traces by user session)
  - Add custom metadata (user_id, feature_name, environment)
  - **Success:** You can click any agent run and see exactly what happened

- [ ] **Dashboard 1:** Model Performance
  - Accuracy over time
  - Latency (P50, P95, P99)
  - Error rates
  - Request volume

- [ ] **Dashboard 2:** Data Quality
  - Input distribution
  - Missing values
  - Outliers
  - Drift scores

- [ ] **Dashboard 3:** Business Metrics
  - User satisfaction
  - Cost per prediction
  - Revenue impact

- [ ] **Alerting:**
  - Slack/PagerDuty integration
  - Alert on drift, errors, latency spikes
  - Automated incident response

---

#### Week 23-24: Production Best Practices

**Study Materials (10-12 hours):**
- [ ] Read: [Google's SRE Book](https://sre.google/sre-book/table-of-contents/) - Chapters on Reliability (6 hours)
- [ ] Watch: [Designing Data-Intensive Applications](https://www.youtube.com/watch?v=PdtlXdse7pw) (2 hours)
- [ ] Read: [AWS Well-Architected Framework](https://aws.amazon.com/architecture/well-architected/) (2 hours)
- [ ] Study: [12-Factor App](https://12factor.net/) (1 hour)

**Implement Reliability Patterns (25-30 hours):**
- [ ] Circuit breakers
- [ ] Retry with exponential backoff
- [ ] Rate limiting
- [ ] Caching strategies
- [ ] Graceful degradation
- [ ] Load balancing
- [ ] Health checks
- [ ] Disaster recovery

**Level 3 Capstone:**
Take any previous project and make it production-grade:
- 99.9% uptime target
- < 200ms P95 latency
- Handles 1000 req/sec
- Auto-scales
- Full monitoring
- Costs < $100/month

---

### LEVEL 4: EXPERT (Weeks 25+)

#### Week 25-26: Cost Optimization

**Study Advanced Techniques (10-12 hours):**
- [ ] Study: [LLM Cost Optimization](https://blog.langchain.dev/reducing-llm-cost/) (2 hours)
- [ ] Read: [Anthropic Prompt Caching deep dive](https://platform.claude.com/docs/en/build-with-claude/prompt-caching) (2 hours)
- [ ] Read: [OpenAI Batch API docs](https://platform.openai.com/docs/guides/batch) (1 hour)
- [ ] Read: [Anthropic Message Batches API](https://platform.claude.com/docs/en/build-with-claude/batch-processing) (1 hour)
- [ ] Analyze: Real production cost breakdowns (3 hours)
- [ ] Research: Model compression techniques (2 hours)

**Prompt Caching — The Most Underused Cost Lever:**
Anthropic's prompt caching lets you cache your prompt prefix across requests. Cache reads bill at ~0.1× the input price (roughly 90% off the cached portion); writes cost a one-time ~1.25× premium — so the cache pays for itself from the second request. ⚠️ Two gotchas: (1) the minimum cacheable prefix is **model-dependent** — 4,096 tokens on Opus 4.x and Haiku 4.5, 2,048 on Fable 5 / Sonnet 4.6, 1,024 on Sonnet 4.5 — shorter prompts silently don't cache at all (no error, just zero savings); (2) caching is an exact prefix match, so a timestamp or UUID interpolated into your system prompt invalidates everything after it. Works best for: long system prompts, document Q&A (cache the document), few-shot examples.

**Batch API — 50% Cost Reduction for Non-Real-Time Work:**
Both OpenAI and Anthropic offer Batch APIs at ~50% discount. You submit a JSONL file of requests, get results back within 24 hours. Perfect for: nightly business reports, bulk data extraction, offline analysis, evaluation runs. Not suitable for real-time user-facing calls.

**Optimization Projects (22-27 hours):**
- [ ] **Project: Prompt Caching Implementation**
  - Add `cache_control: {"type": "ephemeral"}` breakpoints to your prompts (it's a request-body field on content blocks, not an HTTP header)
  - Verify caching actually works: check `usage.cache_read_input_tokens` in responses — if it stays 0, your prefix is below the model's minimum or something dynamic (timestamp, UUID) is invalidating it
  - Measure cache hit rate and token savings over 1,000 calls
  - Identify which parts of your prompts are cache-worthy
  - **Target:** 60%+ reduction in prompt token costs

- [ ] **Project: Batch Processing Pipeline**
  - Identify 2 use cases in your workflow that don't need real-time response
  - Implement Anthropic/OpenAI Batch API for these
  - Build JSONL request builder + result parser
  - Schedule as nightly job (cron)
  - **Example:** Nightly analysis of all orders placed that day

- [ ] Implement cascade architecture (expensive model only when needed)
- [ ] Build semantic cache (don't re-call LLM for semantically similar queries)
- [ ] Add prompt compression (remove unnecessary tokens)
- [ ] Optimize token usage across all projects
- [ ] A/B test cheaper models with quality validation

**Target:** Reduce costs by 80% while maintaining quality

---

#### Week 27-30: Technical Capstone (Levels 1-4 Proof of Competence)

> **How this relates to the Week 36 capstone:** This capstone proves your *engineering* skills — you can build, deploy, and operate a production AI system. The Week 36 capstone proves your *domain + product* skills — you can build something that solves a real problem in your chosen domain and someone would pay for. You need both. Build this one first, then Week 36 applies those skills to your actual domain.

**Build a Complete Production System:**

Choose complexity level:
- **Junior → Mid:** Documentation Q&A with RAG, monitoring, < 1K users
- **Mid → Senior:** Customer support automation with agents, multi-tenant, 10K users
- **Senior → Staff:** Multi-agent system, custom ML models, 100K+ users

**Recommended:** Build the "Mid → Senior" option scoped to a domain you know — e.g., a multi-tenant Q&A system over real documents from that field (policies, SOPs, manuals). This feeds directly into your Week 35-36 specialization.

**Must Include:**
1. Complete architecture diagram
2. Full MLOps pipeline
3. Production-grade code
4. Comprehensive monitoring (Langfuse traces + Evidently dashboards)
5. Cost optimization (prompt caching + semantic cache)
6. Security best practices (prompt injection defence, PII scrubbing)
7. Documentation
8. Demo video
9. Real user feedback (10+ users)
10. Open-source on GitHub

**Time Investment:** 60-80 hours

---

## 🎯 Self-Assessment Checkpoints

### After Level 1 (Week 8):
- [ ] Can you explain LLM limitations to a non-technical person?
- [ ] Can you write prompts that work 90%+ of the time?
- [ ] Have you deployed something accessible on the internet?
- [ ] Do you understand API costs and how to control them?

### After Level 2 (Week 16):
- [ ] Can you build a RAG system from scratch?
- [ ] Can you debug agent failures systematically?
- [ ] Have you built something used by real users?
- [ ] Do you know when to use RAG vs fine-tuning vs prompting?

### After Level 3 (Week 24):
- [ ] Can you deploy models with 99%+ uptime?
- [ ] Do you monitor data drift proactively?
- [ ] Have you handled production incidents?
- [ ] Can you optimize systems for cost and performance?

### After Level 4 (Week 30+):
- [ ] Can you design multi-agent systems?
- [ ] Have you reduced costs by 80%+ in a project?
- [ ] Can you mentor junior engineers?
- [ ] Do you have a portfolio that gets you interviews?

### After Level 5 (Week 34):
- [ ] Can you evaluate your RAG system with quantitative metrics (RAGAS scores)?
- [ ] Have you blocked prompt injection and scrubbed PII in a production pipeline?
- [ ] Have you fine-tuned a model with LoRA and know when fine-tuning beats RAG?
- [ ] Can you scale a service from 10 to 10,000 users using Redis + Celery + K8s?
- [ ] Can you answer every senior AI engineer interview question in the Level 5 table?

### After Level 6 (Week 36) — Domain Specialization:
- [ ] Have you built at least one tool that someone in your domain uses in their actual workflow?
- [ ] Can your Natural Language Dashboard answer 10 standard questions about your domain's data correctly?
- [ ] Is your nightly digest running automatically (not manually triggered)?
- [ ] Have you demoed your rate recommendation agent to a colleague and incorporated their feedback?
- [ ] Do you have a 3-minute demo video of your RM tool that you could show to a potential client?
- [ ] Can you articulate the cost to run your tools per property per month?
- [ ] Have you identified at least one person or company who would pay for what you've built?

---

## 📚 Deep Dive Resource Library

### Essential Reading (Read in Order)

**Books:**
1. [Designing Data-Intensive Applications](https://dataintensive.net/) - Martin Kleppmann (MUST READ)
2. [Machine Learning Engineering](http://www.mlebook.com/wiki/) - Andriy Burkov
3. [Building Machine Learning Powered Applications](https://www.oreilly.com/library/view/building-machine-learning/9781492045106/)

**Papers (Essential):**
1. [Attention Is All You Need](https://arxiv.org/abs/1706.03762) - Transformers
2. [GPT-3 Paper](https://arxiv.org/abs/2005.14165)
3. [ReAct: Synergizing Reasoning and Acting](https://arxiv.org/abs/2210.03629)
4. [Constitutional AI](https://www.anthropic.com/research/constitutional-ai-harmlessness-from-ai-feedback)

**Courses (Best ROI):**
1. [DeepLearning.AI Short Courses](https://www.deeplearning.ai/short-courses/) - All of them
2. [Fast.ai Practical Deep Learning](https://course.fast.ai/)
3. [Full Stack Deep Learning](https://fullstackdeeplearning.com/)
4. [MLOps Specialization](https://www.coursera.org/specializations/machine-learning-engineering-for-production-mlops)

---

### DataCamp Subscription — What to Study and When

> You already have DataCamp. Use it as structured study alongside the hands-on building. Don't binge courses — one course per level, timed to match the week you're building that topic.

**Level 1 — Foundation (Weeks 1-8)**
| Course | Study During | Why |
|---|---|---|
| [Introduction to Claude](https://www.datacamp.com/courses/introduction-to-claude) | Week 1 | LLM fundamentals from the Anthropic side |
| [AI Fundamentals](https://www.datacamp.com/tracks/ai-fundamentals) | Week 1-2 | Covers tokens, models, prompting basics |
| [Prompt Engineering](https://www.datacamp.com/courses/prompt-engineering) | Week 2 | Structured coverage before your prompt lab projects |
| [Introduction to Python](https://www.datacamp.com/tracks/python-fundamentals) | Week 1 (if needed) | Prerequisite — skip if already comfortable |
| [Intermediate Python](https://www.datacamp.com/courses/intermediate-python) | Week 1 (if needed) | Classes, file I/O, error handling |

**Level 2 — Intermediate (Weeks 9-16)**
| Course | Study During | Why |
|---|---|---|
| [Developing LLM Applications with LangChain](https://www.datacamp.com/courses/developing-llm-applications-with-langchain) | Week 9-10 | Covers LangChain chains, agents, RAG pattern |
| [Introduction to Embeddings with the OpenAI API](https://www.datacamp.com/courses/introduction-to-embeddings-with-the-openai-api) | Week 11 | Embeddings theory + OpenAI API hands-on |
| [Vector Databases for Embeddings with Pinecone](https://www.datacamp.com/courses/vector-databases-for-embeddings-with-pinecone) | Week 11-12 | Pinecone CRUD, similarity search, metadata filtering |
| [Building AI Applications with the Claude API](https://www.datacamp.com/courses/building-ai-applications-with-the-claude-api) | Week 13 | Claude tool use, structured outputs, agents |
| [Introduction to LlamaIndex](https://www.datacamp.com/courses/introduction-to-llamaindex) | Week 9-10 | Alternative to LangChain for RAG — worth knowing both |

**Level 3 — Advanced (Weeks 17-24)**
| Course | Study During | Why |
|---|---|---|
| [MLOps Concepts](https://www.datacamp.com/courses/mlops-concepts) | Week 17 | Conceptual foundation before you build the stack |
| [Introduction to FastAPI](https://www.datacamp.com/courses/introduction-to-fastapi) | Week 19 | Model serving with FastAPI — covers async endpoints |
| [Introduction to Docker](https://www.datacamp.com/courses/introduction-to-docker) | Week 19 | Containerization before deployment |
| [CI/CD for Machine Learning](https://www.datacamp.com/courses/ci-cd-for-machine-learning) | Week 17-18 | GitHub Actions pipelines for ML |

**Level 4+ — Expert & RM Specialization (Weeks 25-36)**
| Course | Study During | Why |
|---|---|---|
| [Working with the OpenAI API](https://www.datacamp.com/courses/working-with-the-openai-api) | Week 25 | Batch API, fine-tuning API, advanced features |
| [Introduction to Data Pipelines with pandas](https://www.datacamp.com/courses/data-manipulation-with-pandas) | Week 35 | Clean real-world data before feeding to LLMs |
| [SQL Fundamentals](https://www.datacamp.com/tracks/sql-fundamentals) | Week 35 | Essential for the SQL agent projects |
| [Intermediate SQL](https://www.datacamp.com/courses/intermediate-sql) | Week 35 | Joins, aggregations — needed for analytics queries |

**DataCamp Usage Tips:**
- Use **workspace** (DataCamp's built-in notebooks) to code along — no setup needed
- Skip exercises you already know — use the practice mode to test yourself
- After each DataCamp course, immediately apply it to your current week's project — don't just finish the course
- DataCamp's AI assistant ("DataLab AI") is useful for debugging your projects

---

### Developer Tools Checklist

**Must Learn:**
- [ ] Python (intermediate level minimum)
- [ ] Git & GitHub
- [ ] Docker
- [ ] REST APIs
- [ ] SQL basics
- [ ] Cloud platform (AWS/GCP/Azure - pick one)

**AI/ML Specific:**
- [ ] OpenAI/Anthropic APIs
- [ ] LangChain or LlamaIndex
- [ ] Vector databases (Pinecone/Weaviate)
- [ ] MLflow or W&B
- [ ] FastAPI or Flask
- [ ] Streamlit or Gradio (for demos)
- [ ] Pydantic + Instructor (structured LLM outputs)
- [ ] Langfuse or LangSmith (LLM tracing & observability)
- [ ] MCP (Model Context Protocol) — tool servers
- [ ] Ollama (local LLMs for sensitive/private data)
- [ ] asyncio + httpx (async LLM calls)

**Domain-Specialization Toolkit:**
- [ ] SQL agent patterns (natural language → SQL → results)
- [ ] Batch API (nightly report generation at 50% cost)
- [ ] Prompt caching (long system prompts, cached documents)
- [ ] Multimodal / vision (parse charts and scanned documents)

---

## 💼 Building Your Portfolio

### What Makes a Strong Portfolio?

**Good Projects:**
- Solve real problems
- Production-deployed
- Have real users
- Show system design skills
- Include monitoring
- Open-source code

**Portfolio Structure:**
- 1 simple project (shows you can execute)
- 1 intermediate project (shows depth)
- 1 complex project (shows mastery)

**Each Project Should Have:**
- Live demo link
- GitHub repo
- README with:
  - Problem statement
  - Solution architecture
  - Technical decisions & tradeoffs
  - Results/metrics
  - Lessons learned
- Blog post explaining journey
- Demo video (2-3 min)

### Example Portfolio Progression:

**Project 1 (Level 1):** AI-Powered Email Classifier
- Simple, shows fundamentals
- 1-2 weeks to build

**Project 2 (Level 2):** Documentation Q&A with RAG
- Intermediate, shows system building
- 3-4 weeks to build

**Project 3 (Level 3):** Production Customer Support Agent
- Complex, shows MLOps mastery
- 8-12 weeks to build

---

## 🚀 Can You Become Production-Ready Following This?

### YES, IF YOU:

1. **Build Everything Listed**
   - Don't just read - BUILD
   - Don't skip exercises
   - Don't take shortcuts

2. **Go Deep, Not Wide**
   - Master one framework before learning another
   - Understand WHY, not just HOW
   - Debug failures until you truly understand

3. **Get Real Feedback**
   - Deploy projects publicly
   - Get 10+ people to use them
   - Learn from real user problems

4. **Document Your Journey**
   - Write blog posts
   - Share on Twitter/LinkedIn
   - Help others (teach = learn 2x)

5. **Iterate on Failures**
   - First version will be bad - that's OK
   - Refactor and improve
   - Learn from production issues

### REALISTIC TIMELINE:

**Part-Time (10-15 hrs/week):**
- 9-12 months to production-ready

**Full-Time (40+ hrs/week):**
- 6-7 months to production-ready

**Success Rate:**
- 30% complete the journey (most quit)
- Of those who complete: 80%+ land AI engineer roles

### WHAT "PRODUCTION-READY" MEANS:

You can:
- ✅ Build end-to-end AI systems independently
- ✅ Deploy and monitor production services
- ✅ Debug complex issues systematically
- ✅ Make architecture decisions with tradeoffs
- ✅ Optimize for cost, latency, and quality
- ✅ Handle real user feedback and iterate
- ✅ Explain technical decisions to stakeholders
- ✅ Mentor junior engineers

You have:
- ✅ 3+ deployed projects
- ✅ GitHub portfolio with good READMEs
- ✅ Blog posts explaining concepts
- ✅ Real understanding of tradeoffs
- ✅ Experience with production incidents
- ✅ Network in AI community

---

## 🎓 Final Advice

### What Separates Winners from Quitters:

**Winners:**
- Build even when stuck
- Ask for help in communities
- Ship imperfect projects
- Learn from failures
- Stay consistent (small progress daily)

**Quitters:**
- Wait for "perfect understanding"
- Tutorial hell (watching, not building)
- Fear of shipping
- Give up at first obstacle
- Inconsistent effort

### Your First 30 Days Checklist:

- [ ] Week 1: Build token analyzer, deploy to GitHub
- [ ] Week 2: Build 10 prompts, test on real data
- [ ] Week 3: Build simple chatbot, share with 5 friends
- [ ] Week 4: Write blog post about what you learned

If you complete this, you're in the top 10% already.

### The Secret:

**There is no secret. Just build. Every. Single. Day.**

---

## 📧 Stay Accountable

### Community Resources:
- [LangChain Discord](https://discord.gg/langchain)
- [r/MachineLearning](https://reddit.com/r/MachineLearning)
- [r/LocalLLaMA](https://reddit.com/r/LocalLLaMA)

### Share Your Progress:
- Tweet weekly updates (#100DaysOfMLCode)
- Blog monthly recaps
- Help others (answer questions)

### Find Accountability Partner:
- Find someone on same journey
- Weekly check-ins
- Review each other's code
- Ship together

---

**Remember:** You don't need to be perfect. You need to be consistent.

**Start now. Build today. Ship this week.**

🚀 **Your journey to production-ready AI engineer starts NOW.**

---

## LEVEL 5: SENIOR (Weeks 31-34)

> After completing Weeks 1-30 and the capstone, these 4 weeks take you from mid-level to senior. Each adds a skill gap that separates "can build AI systems" from "can operate AI systems in production at scale."

---

### Week 31: LLM Evaluation with RAGAS

**Why it matters:** Every senior engineer can answer "how do you know your RAG system is good?" You need quantitative scores, not "it seems to work." You built a lightweight harness in Week 9-10 (golden dataset + hit rate + keyword correctness + LLM-judge faithfulness) — this week standardizes it with RAGAS metrics and locks it into CI as a regression gate.

**Study Materials (3-4 hours):**
- [ ] Read: [RAGAS paper](https://arxiv.org/abs/2309.15217) (1 hour)
- [ ] Read: [RAGAS docs](https://docs.ragas.io/) — metrics overview (1 hour)
- [ ] Read: [Building eval datasets for RAG](https://blog.langchain.dev/evaluating-rag-pipelines-with-ragas/) (1 hour)

**Hands-On Practice (10-12 hours):** See [WEEK-31-LLM-EVALUATION.md](weeks/WEEK-31-LLM-EVALUATION.md)

- [ ] **Project 31.1:** Build a golden eval dataset (20+ Q&A pairs from your real docs)
- [ ] **Project 31.2:** RAGAS evaluator — run all 4 metrics, read the diagnosis output
- [ ] **Project 31.3:** Pytest regression test + CI integration

**Success Criteria:**
- All 4 RAGAS metrics above threshold (or documented reason why not)
- Regression test runs in GitHub Actions on every push
- You can explain what "faithfulness" and "context recall" mean to an interviewer

---

### Week 32: Security — Prompt Injection, PII, Output Filtering

**Why it matters:** Real systems have real users who will try to break them. One prompt injection in production is a security incident. PII in your logs is a compliance violation.

**Study Materials (3-4 hours):**
- [ ] Read: [OWASP Top 10 for LLMs](https://owasp.org/www-project-top-10-for-large-language-model-applications/) (1 hour)
- [ ] Read: [Microsoft's Presidio docs](https://microsoft.github.io/presidio/) (30 min)
- [ ] Read: [Prompt injection attacks and defenses](https://simonwillison.net/2023/Apr/14/prompt-injection/) (30 min)

**Hands-On Practice (10-12 hours):** See [WEEK-32-SECURITY.md](weeks/WEEK-32-SECURITY.md)

- [ ] **Project 32.1:** Injection detector — blocks 8 test attack patterns
- [ ] **Project 32.2:** PII scrubber — SSN, card, email, phone all redacted before LLM call
- [ ] **Project 32.3:** Output filter + full security pipeline end-to-end

**Success Criteria:**
- All high-risk injection patterns blocked
- No PII reaches the LLM or gets stored in analytics DB
- `secure_query()` pipeline integrated into FastAPI server

---

### Week 33: Fine-Tuning with LoRA (Hugging Face PEFT)

**Why it matters:** Knowing when RAG is not enough, and being able to fine-tune a model for your domain, separates mid from senior. Most engineers only know prompting.

**Study Materials (4-5 hours):**
- [ ] Read: [LoRA paper](https://arxiv.org/abs/2106.09685) (1 hour)
- [ ] Read: [Hugging Face PEFT docs](https://huggingface.co/docs/peft/) (1 hour)
- [ ] Watch: [Fine-tuning LLMs with PEFT](https://www.youtube.com/watch?v=eC6Hd1hFvos) (1 hour)
- [ ] Read: [When to fine-tune vs RAG](https://www.anyscale.com/blog/fine-tuning-is-for-form-not-facts) (30 min)

**Hands-On Practice (12-15 hours):** See [WEEK-33-FINE-TUNING.md](weeks/WEEK-33-FINE-TUNING.md)

- [ ] **Project 33.1:** Build training dataset — 50+ domain-specific instruction examples
- [ ] **Project 33.2:** Fine-tune TinyLlama with LoRA — adapter saved, training loss decreases
- [ ] **Project 33.3:** Compare base vs fine-tuned — fine-tuned uses your terminology

**Success Criteria:**
- LoRA adapter trained and saved (~16MB)
- Fine-tuned model answers domain questions using correct terminology
- You can articulate when to use RAG vs fine-tuning vs both

---

### Week 34: Scale — Redis, Async Queues, Kubernetes Basics

**Why it matters:** A system that works for 10 users but dies at 1,000 is not production-ready. Senior engineers design for scale from the start.

**Study Materials (3-4 hours):**
- [ ] Read: [Redis data structures overview](https://redis.io/docs/manual/data-types/) (1 hour)
- [ ] Read: [Celery docs — first steps](https://docs.celeryq.dev/en/stable/getting-started/first-steps-with-celery.html) (1 hour)
- [ ] Read: [Kubernetes basics](https://kubernetes.io/docs/tutorials/kubernetes-basics/) (1 hour)

**Hands-On Practice (12-15 hours):** See [WEEK-34-SCALE.md](weeks/WEEK-34-SCALE.md)

- [ ] **Project 34.1:** Redis semantic cache — shared across processes, TTL, hit stats
- [ ] **Project 34.2:** Celery task queue — background indexing, task status endpoint
- [ ] **Project 34.3:** K8s manifests — 3-replica deployment, HPA autoscaler, Redis pod

**Success Criteria:**
- Redis cache shared across 2 Python processes simultaneously
- Celery worker processes `index_documents` task in background
- `kubectl get pods` shows 3 api pods + 1 redis pod Running
- HPA configured to scale 3-10 replicas on CPU load

---

---

## LEVEL 6: DOMAIN SPECIALIZATION — Pick YOUR Domain (Weeks 35-36)

> These 2 weeks transform you from a generalist AI engineer into someone who builds *domain-specific tools people actually pay for*. Pick ONE domain you know or care about — e-commerce, finance, healthcare, legal, logistics, education, agriculture, fitness, anything — and build the projects below for it. Domain + AI skills is what makes you stand out from every other bootcamp graduate.
>
> **The projects below use e-commerce (an online store) as the worked example** because everyone understands orders, products, and customers. Translate each one to your domain: "reorder recommendation agent" → "loan pre-screening agent" (finance) or "patient triage assistant" (healthcare). The architecture is identical; only the data and vocabulary change.

---

### Week 35: Domain Intelligence Tools

**Why this matters:** The gap between "can build AI apps" and "can build AI tools people pay for" is domain knowledge applied to real workflows. In every field, someone spends hours on manual reporting, analysis, and monitoring. You can automate it.

**Study Materials (3-4 hours):**
- [ ] Pick your domain and list its 5-8 key metrics (e-commerce example: revenue/day, average order value, conversion rate, cart abandonment, repeat-purchase rate, inventory turnover)
- [ ] Study: how systems in your domain expose data (CSV exports, APIs, webhooks) — find or generate a realistic sample dataset (Kaggle has datasets for almost every domain)
- [ ] Read: what practitioners in your domain actually do daily — where the manual, repetitive work is

**Domain AI Projects (25-30 hours):**

- [ ] **Project 35.1: Natural Language Analytics Dashboard**
  - Connect to your domain data (CSV/SQL/API)
  - Build a SQL agent that answers questions like (e-commerce example):
    - "How do this week's sales compare to last week?"
    - "Which product categories are underperforming this month?"
    - "Show me the order trend for the last 30 days vs same period last year"
  - Output: Text answer + auto-generated chart
  - Deploy as a Streamlit app
  - **Stack:** SQL agent + Pydantic output models + Langfuse tracing + Plotly charts

- [ ] **Project 35.2: Automated Daily Digest**
  - Every morning: pull previous day's data, generate a 1-page summary
  - Include your domain's key metrics vs forecast, top/bottom segments (e-commerce: sales, AOV, best/worst products, unusual spikes)
  - Format: Email-ready HTML with key highlights in plain English
  - Use Anthropic Batch API for cost-efficient nightly generation
  - Schedule with cron
  - **Stack:** Batch API + Pydantic data models + Jinja2 HTML templates + SMTP

- [ ] **Project 35.3: Recommendation Agent**
  - Input: current state + external signals + historical data (e-commerce: stock levels, competitor prices, sales velocity)
  - Output: a concrete recommendation with reasoning (e-commerce: what to reorder, what to discount, and why)
  - Agent uses tools: `get_current_state()`, `get_external_signals()`, `get_historical_performance()`
  - Explain every recommendation in plain English
  - **Stack:** Claude tool use + MCP server for data access + structured Pydantic output

- [ ] **Project 35.4: Competitor / External Monitor**
  - Scrape or input external data daily (e-commerce: competitor prices; legal: new regulations; healthcare: guideline updates)
  - Detect significant changes and alert via Slack/email
  - Build gap analysis: "Competitor A is 15% below us on weekends"
  - Store history, track trends
  - **Stack:** Python scraping / manual import + SQLite + LLM for narrative + alerting

**Success Criteria:**
- Daily Digest running nightly, readable by a non-technical person in your domain
- SQL agent correctly answers 10 standard questions on your data
- Recommendations come with reasoning a domain practitioner would agree with
- At least 1 tool used by a real person (friend, family business, community — real feedback)

---

### Week 36: Productionizing Your Domain Tools

**Goal:** Take your Week 35 tools from scripts to shareable, maintainable products.

**Study Materials (2-3 hours):**
- [ ] Read: [Streamlit sharing / deployment](https://docs.streamlit.io/deploy/streamlit-community-cloud) (1 hour)
- [ ] Study: Multi-tenancy basics — how to support multiple accounts/users (1 hour)
- [ ] Read: Data security basics for your domain (GDPR; plus PCI for payments, HIPAA for health data)

**Projects (25-30 hours):**

- [ ] **Project 36.1: Analytics Dashboard — Production Version**
  - Authentication (login per account)
  - Multiple accounts / data sources
  - Persistent query history with Langfuse traces
  - Export to PDF/CSV
  - Mobile-responsive UI
  - Error handling for bad queries

- [ ] **Project 36.2: Forecasting Assistant**
  - Input: your domain's historical time-series data (e-commerce: daily sales + traffic)
  - Use LLM to explain forecast drivers in plain language: "The weekend dip is driven by lower ad traffic"
  - Combine: statistical forecast (simple rolling average or Prophet) + LLM narrative layer
  - Output: Next 30-day forecast with confidence range + written explanation
  - **Why:** People trust forecasts they can understand — the LLM adds the "why"

- [ ] **Project 36.3: MCP Server for Your Domain Data (from Week 13-14 revisited)**
  - Productionize your domain MCP server
  - Add authentication, rate limiting, proper error handling
  - Connect it to Claude Desktop — demonstrate querying your live data in natural language
  - Document as a reusable component for any data-source integration

- [ ] **Capstone: Pitch Deck for Your Domain AI Tool**
  - 1-page problem statement (what practitioners in your domain waste time on)
  - Demo video: 3 minutes showing your tool solving a real problem
  - Cost analysis: what it costs to run per account per month
  - Monetization idea: SaaS pricing, consulting, internal tool

**Level 6 Complete — You can now:**
- Build domain-specific AI tools for a field you understand
- Connect AI to real business data via MCP or direct API
- Generate automated reports that replace hours of manual work
- Pitch and demonstrate AI tools to non-technical stakeholders
- Start building an AI product people would pay for

---

## Level 5 Complete: Senior AI Engineer

After Weeks 31-34, you can answer every senior interview question:

| Question | Week |
|----------|------|
| "How do you evaluate RAG quality?" | 31 — RAGAS metrics + regression tests |
| "How do you prevent prompt injection?" | 32 — Pattern detection + input sanitization |
| "How do you handle PII?" | 32 — Presidio scrubber before LLM |
| "When would you fine-tune vs use RAG?" | 33 — Know the tradeoffs, have done both |
| "How do you scale to 10K users?" | 34 — Redis + Celery + K8s HPA |
| "How do you prevent regressions?" | 31 — RAGAS CI checks on every deploy |

**Full timeline:** 8-10 months. ~380-480 hours total. Worth every hour.

---

## After Week 36 — What Next? Three Paths

> You've completed the curriculum. You have 6 deployed projects, a domain specialty, and a pitch deck. Here's the concrete path forward depending on your goal.

---

### Path A: Build an AI Product (SaaS / Internal Tool)

Highest leverage if your Week 35-36 tools solved a real problem.

**Month 1 after curriculum:**
- [ ] Pick your single strongest Week 35-36 project (the one that got the best user reaction)
- [ ] Talk to 5 practitioners in your domain — ask: "Would you pay $X/month for this?"
- [ ] Define the smallest version that solves one painful problem completely (your v1 scope)
- [ ] Set up a landing page (Carrd or Framer, 2 hours) — even before the product is ready

**Month 2-3:**
- [ ] Build v1 with 2-3 paying beta users (charge something, even $50/month — commitment signal)
- [ ] Add multi-tenancy (each account sees only their data)
- [ ] Add auth, onboarding, basic billing (Stripe)
- [ ] Collect feedback weekly, ship improvements weekly

**Pricing starting point:**
- Internal tool (one company): free to build, prove value, use as portfolio
- Small business: $49-199/month
- Mid-size / multi-account: $500-1500/month
- White-label for an established vendor in your domain: negotiate

---

### Path B: Freelance / Consulting (Fastest Income)

If you want income before a product is fully built:

**What to offer:**
- "I build custom AI tools for [your domain] teams" — automation, reporting, natural language dashboards
- Target: small businesses in your domain, and software vendors serving it who need AI features
- Rate: $75-150/hr or $5K-15K per project (domain + technical skills is a rare combination)

**How to get first client:**
- [ ] Post your Week 36 demo video on LinkedIn with a clear "this is what I built and what problem it solves"
- [ ] Message 10 people in your domain network directly — offer a free 30-min demo
- [ ] Write one technical blog post per month (e.g., "How I automated a daily analytics digest with the Claude API") — inbound leads
- [ ] List on Toptal, Upwork, and your domain's professional communities

---

### Path C: AI Engineer Role (Job Search)

If you want a full-time AI engineer position (see also [JOB-READY-GUIDE.md](JOB-READY-GUIDE.md)):

**Your portfolio after Week 36:**
| Project | What it proves |
|---|---|
| Week 27-30 capstone | Production engineering — RAG, agents, MLOps, monitoring |
| Week 35-36 domain tools | Domain expertise + product thinking |
| Week 31 RAGAS eval | You measure quality, not guess |
| Week 32 security | You think about production safety |
| Week 33 fine-tuning | You know more than just prompting |

**Job titles to target:**
- AI Engineer / ML Engineer (most common)
- Applied AI Engineer
- LLM Engineer
- AI Product Engineer (if you lean toward the product side)

**Where to apply:**
- Software companies serving YOUR domain — your specialization is a massive differentiator there
- Product companies with AI features (most of them, now)
- General AI companies — your portfolio stands on its own

**LinkedIn profile update after Week 36:**
- Headline: "AI Engineer | [Your Domain] Automation | LLMs, RAG, Agents"
- Feature your 3 best projects with demo links
- Write 2-3 posts showing your work — recruiters search LinkedIn

---

### Staying Current After Week 36

The field moves fast. Here's a minimal routine to stay sharp:

**Weekly (1 hour):**
- Skim [The Batch (DeepLearning.AI newsletter)](https://www.deeplearning.ai/the-batch/) — what's changed in LLMs
- Check Anthropic + OpenAI release notes — new features = new cost levers or capabilities

**Monthly (3-4 hours):**
- Build one small experiment with any new model feature (e.g., new Claude capability, GPT-4o update)
- Update one of your existing tools with the improvement

**Quarterly:**
- Re-evaluate your stack — is there a better/cheaper tool for something you're using?
- Write a blog post about something you built or learned

---

### The Complete Journey at a Glance

| Level | Weeks | What you gain |
|---|---|---|
| 1 — Foundation | 1-8 | LLM fundamentals, prompt engineering, first deployed app |
| 2 — Intermediate | 9-16 | RAG, vector DBs, agents, MCP, local LLMs, multimodal |
| 3 — Advanced | 17-24 | MLOps, deployment, monitoring, Langfuse tracing |
| 4 — Expert | 25-30 | Cost optimization, batch API, capstone project |
| 5 — Senior | 31-34 | Eval, security, fine-tuning, scale |
| 6 — Domain | 35-36 | Domain-specific AI tools, pitch deck, real users |
| After | Ongoing | Product / freelance / job search with a complete portfolio |

**Total: ~36 weeks. ~450-550 hours. One production-grade AI engineer with a domain specialty and tools people pay for.**
