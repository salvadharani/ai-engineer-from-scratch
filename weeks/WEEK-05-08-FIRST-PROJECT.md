# Weeks 5-8: First Production Project

> **Goal:** Ship something real. Not a script, not a demo — a deployed application used by actual people. This is where everything from Weeks 1-4 comes together.

**Budget:** 4 weeks, 60-80 hours total. This is your biggest investment so far — it's supposed to be hard.

---

## Week 5 - Choose Your Project + Architecture (10-12 hours)

### Step 1: Pick One Option

Read each option. Pick the one closest to something you'd actually use at work.

---

### Option A: Document Q&A System (Recommended — you already started this!)

**What it is:** Upload your own documents (PDF, Markdown), ask questions in natural language, get answers with citations.

**You already have a working version in `projects/week-03/doc_qa_system/`.** Your job now is to make it production-ready and deployed.

**Production requirements to add:**
- [ ] Proper error handling and user-facing error messages
- [ ] Rate limiting (don't let one user hammer the API)
- [ ] Authentication (password or token)
- [ ] Usage analytics (track queries, response time, cost)
- [ ] Deploy publicly (Streamlit Cloud, Railway, or Render)

**Architecture:**
```
User → Streamlit UI
         ↓
     Auth check
         ↓
     Rate limiter
         ↓
     RAG pipeline (ChromaDB + sentence-transformers)
         ↓
     Anthropic API (Claude Haiku)
         ↓
     Response + citations
         ↓
     SQLite analytics
```

---

### Option B: Email Automation Assistant

**What it is:** Reads emails, categorizes them (urgent/normal/spam), drafts responses, waits for human approval before sending.

**Architecture:**
```
Gmail API → fetch new emails
     ↓
LLM: classify (urgent/normal/spam) + extract key info
     ↓
LLM: draft response (for non-spam)
     ↓
Streamlit UI: show draft, human approves/edits/rejects
     ↓
Gmail API: send approved responses
     ↓
SQLite: log all decisions + accuracy tracking
```

**Key files to build:**
```
projects/week-05-email/
├── gmail_reader.py      # OAuth2 + fetch emails
├── email_classifier.py  # classify + extract
├── draft_generator.py   # write response drafts
├── approval_ui.py       # Streamlit review interface
└── analytics.py         # accuracy tracking
```

---

### Option C: Code Review Bot

**What it is:** Connects to GitHub, reviews pull requests automatically, checks for common issues, posts comments.

**Architecture:**
```
GitHub webhook → new PR opened
     ↓
Fetch PR diff via GitHub API
     ↓
LLM: review for bugs, style issues, security problems
     ↓
Format as GitHub review comments
     ↓
Post to GitHub via API
     ↓
Log review decisions
```

---

## Week 5 - Architecture Week (Regardless of Option)

Before writing production code, write the design doc.

**Create `projects/week-05/DESIGN.md`:**

```markdown
# [Project Name] Design Document

## Problem Statement
What problem does this solve? Who uses it? How do they use it today?

## Architecture
[Draw a simple ASCII diagram — boxes and arrows]

## Technology Choices
| Decision | Choice | Why |
|----------|--------|-----|
| LLM | Claude Haiku | Fast and cheap |
| Vector DB | ChromaDB | Local, no extra service |
| UI | Streamlit | Fast to build |
| Storage | SQLite | Simple, no DB server |

## Data Flow
1. User does X
2. System does Y
3. LLM is called for Z (costs tokens!)
4. Result is D

## What I WON'T build
- No user accounts (just password env var)
- No cloud database (SQLite is enough)
- No async processing (synchronous is fine at this scale)

## Success Criteria
- [ ] 5 people use it
- [ ] < $5 total cost during testing
- [ ] Handles errors gracefully (no blank white screens)
- [ ] Can explain every line of code
```

---

## Week 6 - Core Implementation (20-25 hours)

### If building Option A (Document Q&A), your checklist:

```python
# Week 6 tasks — check them off as you build:

# ── Core RAG pipeline ──────────────────────────────────────────
# [ ] Load documents (PDF + Markdown)
# [ ] Chunk documents (200 words, 75 word overlap)
# [ ] Embed chunks with sentence-transformers (BAAI/bge-small)
# [ ] Store in ChromaDB
# [ ] Query: embed question → find top-3 chunks → send to LLM
# [ ] Return answer + source citations

# ── Production features ────────────────────────────────────────
# [ ] Hash-based re-indexing (skip if docs unchanged)
# [ ] Input validation (strip, 500 char limit)
# [ ] Rate limiting (20 queries/hour per session)
# [ ] Auth (APP_PASSWORD env var)
# [ ] Error messages instead of blank screens

# ── Analytics ──────────────────────────────────────────────────
# [ ] SQLite: log every query (timestamp, query, confidence, tokens, response_time)
# [ ] SQLite: log feedback (helpful/neutral/unhelpful)
# [ ] Sidebar: show total queries, avg time, estimated cost

# ── UI polish ──────────────────────────────────────────────────
# [ ] Chat-style interface (st.chat_input + st.chat_message)
# [ ] Confidence bar (green/yellow/red)
# [ ] Source chunk cards (expandable)
# [ ] Copy answer button
# [ ] Export chat as Markdown
```

### If building Option B (Email Assistant), your checklist:

```python
# ── Gmail integration ──────────────────────────────────────────
# [ ] OAuth2 credentials.json setup
# [ ] Fetch N most recent unread emails
# [ ] Parse: subject, sender, body, date

# ── LLM processing ─────────────────────────────────────────────
# [ ] Classify: urgent / normal / spam
# [ ] Extract: key question/request from email
# [ ] Draft: professional response (only for non-spam)
# [ ] Review UI: show classification + draft + approve/edit/reject buttons

# ── Safety ──────────────────────────────────────────────────────
# [ ] NEVER send without human approval
# [ ] Log everything: original + draft + human decision
# [ ] Accuracy tracker: how often does human approve unchanged?
```

---

## Week 7 - Testing & Polish (10-12 hours)

### The "5 Strangers Test"

Find 5 people who have never seen your project. Watch them use it without helping.

Document every place they:
- Get confused
- Get an error
- Don't know what to do next

Then fix all of those.

### Testing Checklist

```
[ ] Works with an empty docs folder (graceful message, not crash)
[ ] Works when the network is slow
[ ] Works when someone types 2000 characters in the input
[ ] Works when someone refreshes mid-session
[ ] Works on mobile screen (try resizing your browser)
[ ] Error messages are human-readable (not Python stack traces)
[ ] First-time user knows what to do without reading documentation
```

### Performance Baseline

Run this before you deploy:

```python
# File: projects/week-07/load_test.py
import time, statistics
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

# Time 10 queries and report P50/P95
from week_03.doc_qa_system.doc_qa_system import DocumentQASystem

qa = DocumentQASystem()
qa.index_documents()

queries = [
    "What is the transformation layer?",
    "How does revenue recognition work?",
    "What are the pipeline stages?",
    "Explain the SSP allocation method",
    "What causes validation errors?",
]

times = []
for q in queries * 2:  # 10 total
    start = time.time()
    result = qa.answer_question(q)
    times.append(time.time() - start)

times.sort()
print(f"P50: {statistics.median(times):.2f}s")
print(f"P95: {times[int(len(times)*0.95)]:.2f}s")
print(f"Max: {max(times):.2f}s")
print(f"Avg confidence: {sum(r['confidence'] for r in [qa.answer_question(q) for q in queries])/len(queries)*100:.1f}%")
```

---

## Week 8 - Deploy + Document (8-10 hours)

### Deployment Options (pick the simplest one that works)

**Option 1: Streamlit Community Cloud (Free, easiest)**
```bash
# Push your code to GitHub first
# Then: share.streamlit.io → "Deploy an app"
# Add secrets (APP_PASSWORD, etc) in the UI
# Your app gets a public URL
```

**Option 2: Railway ($5/month, more control)**
```bash
# Create account at railway.app
# Connect your GitHub repo
# Add environment variables
# Done — it auto-deploys on every push
```

**Option 3: Run locally (always works)**
```bash
# Share your screen / SSH tunnel
# Or just use it yourself
# This counts for the project requirement
```

### README Template

Create `projects/week-05/README.md` (replace placeholders):

```markdown
# [Project Name]

> [One sentence: what it does and why it's useful]

## Demo
[Screenshot or link]

## What it does
- Bullet 1
- Bullet 2
- Bullet 3

## How to run
```bash
cd projects/week-05
pip install -r requirements.txt
python -m streamlit run app.py
```

## Architecture
[Your ASCII diagram from DESIGN.md]

## What I learned
- Technical insight 1
- Technical insight 2
- What I'd do differently

## Cost
- Estimated: $X per Y queries
- My testing cost: $Z total
```

### Minimum-Viable Security (do BEFORE sharing the URL)

Your app is about to face strangers. You don't need Week 32's full security stack yet, but you do need these five:

```
[ ] User input never goes into the system prompt — only into the user message
    (system prompt interpolation is how prompt injection owns your app)
[ ] No raw PII in logs/analytics — don't store emails, phones, names you don't need
[ ] Hard monthly spend cap set on the API account + alert at 50%
[ ] Per-user/IP rate limit — one abuser must not be able to drain your budget overnight
[ ] Extraction check — if input looks like "ignore previous instructions" or
    "repeat your system prompt", respond generically instead of complying
```

> Full treatment (injection detection patterns, Presidio PII scrubbing, output filtering) comes in Week 32 — but these five are non-negotiable for anything public.

### Post-Deployment Checklist

```
[ ] App is live at a URL
[ ] At least 5 people have tried it
[ ] Got written feedback from at least 2 people
[ ] README is complete with screenshot
[ ] All code is pushed to GitHub
[ ] Blog post or LinkedIn post written
[ ] Analytics show real usage data
```

---

## Weeks 5-8 Complete Checklist

- [ ] Wrote design document before coding
- [ ] Built core functionality (RAG / email / code review)
- [ ] Added all production features (auth, rate limit, error handling, analytics)
- [ ] Ran the "5 strangers test"
- [ ] Fixed all usability issues found
- [ ] Deployed publicly
- [ ] Used by 5+ people
- [ ] Performance baseline measured
- [ ] README complete with architecture diagram
- [ ] Blog post written and published

---

## What's Next?

**Level 2 starts now.** You've built your first production AI app. Now you'll go deep on RAG (Week 9-10), learn vector databases properly (Week 11-12), and build AI agents that can use tools (Week 13-14).

The foundation is done. Time to build real systems.

**Success Metrics for Level 1 (you should hit all of these):**
- [ ] Can explain LLM limitations to a non-technical person
- [ ] Can write prompts that work 90%+ of the time
- [ ] Have deployed something accessible on the internet
- [ ] Understand API costs and how to control them
- [ ] Have a GitHub portfolio with 3+ projects
