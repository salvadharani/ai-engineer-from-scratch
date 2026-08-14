# START HERE — Complete AI Learning Path

> **New here? Read this file top to bottom (10 minutes). It assumes you know NOTHING. Then follow the instructions at the end.**

---

## What is what (read this even if you skip everything else)

- **AI** = software that does tasks that normally need human thinking.
- **LLM** = the kind of AI this course is about — models like ChatGPT, Claude, and Gemini that read and write text.
- **AI Engineer** = the job you're training for: someone who **builds apps on top of LLMs**. You don't build the model itself — you use it, like a web developer uses a database they didn't build.
- Every other term you'll ever hit in this course — RAG, agents, Docker, evals, all of it — is explained in one page: **[GLOSSARY.md](GLOSSARY.md)**. Keep it open in a tab. Confused by a word = look it up = keep moving.

**The whole course in one line:**

> Learn Python → talk to an LLM from your code → build AI apps → put them online → get hired.

## What you need

- A normal laptop (no GPU, no special hardware)
- 10–15 hours per week for 8–10 months
- Roughly $30–80 total for API credits (everything else is free)
- **Not needed:** math, a CS degree, prior AI knowledge

## What This Is

A complete, production-ready AI engineering curriculum:
- **Absolute beginner → production-ready engineer**
- **8–10 months** (6 if full-time)
- **All content in 4 numbered files + detailed weekly guides** (super simple)

---

## ⚠️ First checkpoint: can you write Python?

Be honest — can you write a Python function using a loop, a dictionary, and try/except **without looking anything up**?

- **No / What's Python?** → Do [WEEK-00-PYTHON-FOUNDATIONS.md](WEEK-00-PYTHON-FOUNDATIONS.md) first (2–4 weeks). It's designed for people who have never coded. Then come back here.
- **Yes** → Continue below.

---

## The 4 Files You Need (In Order)

### 1. **01-WEEK-1-YOUR-FIRST-WEEK.md** - START HERE
**What:** Your first 7 days, day-by-day with complete code
**When:** Read this TODAY, code for 2 hours
**Time:** 2-3 hours per day for 7 days

### 2. **02-WEEKS-1-30-COMPLETE-CURRICULUM.md** - YOUR ROADMAP
**What:** Complete 30-week curriculum with ALL projects and content
**When:** Start this on Day 8 (after Week 1 complete)
**Time:** 10-15 hours per week for 30 weeks

### 3. **03-DEEP-DIVE-COMPLETE-GUIDE.md** - GO DEEPER
**What:** How to master topics deeply (not just learn them)
**When:** First deep dive at Week 11-12 (after building foundation)
**Time:** 30-40 hours per deep dive topic

### 4. **04-QUICK-REFERENCE.md** - QUICK LOOKUP
**What:** One-page "which file when" guide
**When:** Anytime you're lost or need quick reference
**Time:** 2 minutes

**Plus, always open in a tab:** [GLOSSARY.md](GLOSSARY.md) — every term in plain English.

---

## Your Action Plan RIGHT NOW

### If you just arrived:
```
1. [✓] You're reading this file (good!)
2. [ ] Honest Python check above — Week 0 first if needed
3. [ ] Open: 01-WEEK-1-YOUR-FIRST-WEEK.md
4. [ ] Read Day 1 section (5 minutes)
5. [ ] Code for 2 hours
6. [ ] Return tomorrow for Day 2
```

### After Week 1 complete:
```
1. [ ] Open: 02-WEEKS-1-30-COMPLETE-CURRICULUM.md
2. [ ] Go to Week 2 section
3. [ ] Follow study materials + projects (detailed code guides live in the `weeks/` folder)
4. [ ] Repeat weekly
```

### Want to master a topic deeply:
```
1. [ ] Complete Weeks 1-8 first (build foundation)
2. [ ] At Week 11-12, open: 03-DEEP-DIVE-COMPLETE-GUIDE.md
3. [ ] Pick your first deep dive topic (RAG recommended)
4. [ ] Follow the 3-week mastery pattern
5. [ ] Return to curriculum, repeat pattern
```

---

## The Learning Pattern (IMPORTANT)

**WRONG APPROACH:**
```
Complete all 30 weeks → Then do deep dives
❌ NO! Don't wait until the end!
```

**RIGHT APPROACH:**
```
Weeks 1-8: Learn breadth (foundation)
   ↓
Weeks 9-10: Learn RAG basics (breadth)
   ↓
Weeks 11-12: DEEP DIVE on RAG (depth) ⭐ First deep dive!
   ↓
Weeks 13-14: Learn Agents basics (breadth)
   ↓
Weeks 15-16: DEEP DIVE on Agents (depth) ⭐ Second deep dive!
   ↓
Continue: breadth → depth → breadth → depth
```

**Pattern:** Learn 3-4 topics (breadth) → Master 1 topic deeply (depth) → Repeat

*(RAG = making the AI answer from your documents. Agents = making the AI do things, not just chat. Full explanations: [GLOSSARY.md](GLOSSARY.md).)*

---

## Success Metrics

### After 1 Month:
- [ ] Made 100+ LLM API calls
- [ ] Built 5+ small projects
- [ ] Understand tokens, prompts, temperature
- [ ] Have GitHub with code

### After 3 Months:
- [ ] Built complete RAG system
- [ ] Created agentic AI with tools
- [ ] Deployed 2+ projects publicly
- [ ] Have users giving feedback

### After 6 Months:
- [ ] Full MLOps pipeline deployed
- [ ] Production system with monitoring
- [ ] 3+ projects in portfolio
- [ ] Ready for AI engineer interviews

### After 9 Months:
- [ ] Multi-agent systems built
- [ ] Optimized costs by 80%+
- [ ] Capstone project deployed
- [ ] **Production-ready engineer!**

---

## Essential Resources (Bookmark These)

### Documentation:
- [Anthropic Claude Docs](https://platform.claude.com/docs)
- [LangChain Docs](https://python.langchain.com/docs)

### Courses (FREE):
- [DeepLearning.AI Short Courses](https://www.deeplearning.ai/short-courses/)
- [Fast.ai Practical Deep Learning](https://course.fast.ai/)

### Communities:
- [LangChain Discord](https://discord.gg/langchain)
- [r/MachineLearning](https://reddit.com/r/MachineLearning)

---

## Quick Start Commands

*(If these mean nothing to you yet — Week 0 teaches all of them. Nothing here is skippable knowledge; it's all taught.)*

### Setup Environment:
```bash
# Create project folder
mkdir ai-learning-journey
cd ai-learning-journey

# Virtual environment
python -m venv venv
source venv/bin/activate  # Mac/Linux
# venv\Scripts\activate   # Windows

# Install essentials
pip install anthropic httpx python-dotenv tiktoken streamlit
```

### Get API Keys:
1. [Anthropic](https://console.anthropic.com/) - Free trial
   > **Note:** All projects use this key via `projects/config.py`.
   > An API key is a secret password that lets your code talk to the AI — details in the [Glossary](GLOSSARY.md).

---

## Common Questions

### "I don't know Python well"
**Answer:** Do [Week 0](WEEK-00-PYTHON-FOUNDATIONS.md). You only need basics, and it teaches them from zero:
- Variables, functions, loops
- Lists, dictionaries
- Try/except, imports

### "I don't understand the words everyone uses"
**Answer:** Nobody did at the start. [GLOSSARY.md](GLOSSARY.md) has every term in plain English. Look it up, keep building.

### "API costs too much"
**Answer:**
- Anthropic: Free trial available
- Use `claude-haiku-4-5` (cheapest and fastest)
- Use `claude-haiku-*` models while learning — they're ~10x cheaper
- Total cost if using personal key for full curriculum: $50-100

### "I don't have time"
**Answer:**
- Part-time: 10 hours/week = 9-12 months
- Full-time: 40 hours/week = 6 months
- Even 30 min/day = progress

### "Which file do I read first?"
**Answer:** You just read it! Now open **01-WEEK-1-YOUR-FIRST-WEEK.md**

---

## Your Next Step (Do This NOW)

```
1. Close this file
2. Open: 01-WEEK-1-YOUR-FIRST-WEEK.md
   (Can't write Python yet? WEEK-00-PYTHON-FOUNDATIONS.md instead)
3. Read Day 1 section (5 minutes)
4. Code for 2 hours
5. Celebrate! You've started!
```

**Remember:** "The best time to start was 6 months ago. The second best time is now."

---

**Ready? Open File 01 and let's code!**
