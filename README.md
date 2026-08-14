# AI Engineer From Scratch 🚀

**Zero coding experience → job-ready AI engineer. One clear path, everything free or nearly free.**

Never coded? Don't know what "AI engineer" even means? **You are exactly who this is for.** This page explains everything in plain English — and any word that confuses you, ever, is explained in the [Glossary](GLOSSARY.md).

---

## First: what is what (60 seconds)

- **AI** — software that does tasks that normally need human thinking.
- **Machine Learning (ML)** — the technique behind AI: show the computer examples, it learns the patterns.
- **LLM (Large Language Model)** — an ML model trained on huge amounts of text. ChatGPT, Claude, and Gemini are LLMs.
- **AI Engineer (the job this course trains you for)** — someone who **builds apps on top of LLMs**. You don't create the model — researchers do that. You *use* it, the way a web developer uses a database they didn't build. This is the highest-demand, most fresher-friendly AI role, and it needs **no math, no GPU, no master's degree**.

**The whole journey in one line:**

> Learn Python → learn to talk to an LLM from your code → build apps that use AI → put them on the internet → show them to employers → get hired.

That's it. Everything below is just that line, broken into weeks.

## Who this is for

- Fresh graduates (any degree) who want an AI engineering job
- People switching careers, including from non-tech backgrounds
- Developers moving into AI from other stacks
- Anyone who learns by **building**, not by watching videos

**Total time:** 8–10 months at 10–15 hrs/week (faster if full-time).
**Total cost:** roughly $30–80 in API credits across the whole course. Everything else is free.

## The path

Plain-English version of each phase — no prior knowledge assumed:

| Phase | Weeks | In plain English | What you build |
|---|---|---|---|
| **0. Python** | 2–4 wks (only if new to coding) | Learn just enough Python to build things | Small command-line tools. [Start here](WEEK-00-PYTHON-FOUNDATIONS.md) |
| **1. LLM Foundations** | 1–8 | Make an AI respond to *your code*, and learn to instruct it well | Chatbots, prompt tools, your first AI app on the internet |
| **2. RAG + Agents** | 9–16 | Make the AI answer from *your documents* (RAG), then make it *do things* — search, run tools, act on its own (agents) | "Chat with your PDF", a research agent, a team of agents working together |
| **3. Production** | 17–24 | Make your apps reliable enough for real users | Your app packaged (Docker), served properly (FastAPI), tested and monitored |
| **4. Optimization** | 25–30 | Make it fast and cheap, then build your masterpiece | Cost cuts up to 80%, plus a capstone project — your portfolio centerpiece |
| **5. Senior skills** | 31–34 | The skills that make employers trust you | Automated answer-quality tests (evals), security, fine-tuning, scaling |
| **6. Job prep** | 35–36 | Turn the work into offers | Portfolio polish, one domain deep-dive, interviews. [Job-ready guide](JOB-READY-GUIDE.md) |

Every scary word above (RAG, Docker, evals, fine-tuning…) is in the [Glossary](GLOSSARY.md) in plain English.

## Where do I start?

**Pick your door:**

1. **"I've never written code."** → Start with [Week 0: Python Foundations](WEEK-00-PYTHON-FOUNDATIONS.md) (2–4 weeks). Then come back — the rest will make sense.
2. **"I know Python basics."** → Read [START-HERE](00-START-HERE-FIRST.md) (10 minutes), then do the 30-minute quick start below.
3. **"I'm lost / confused by a word."** → [Quick Reference](04-QUICK-REFERENCE.md) tells you which file to open; the [Glossary](GLOSSARY.md) explains any term.

## ⚡ Your first 30 minutes (if you know Python basics)

Momentum beats planning. Make an AI respond to your code today:

```bash
# 1. Get the course (click "Use this template" on GitHub first → your own copy)
git clone https://github.com/<your-username>/ai-engineer-from-scratch.git
cd ai-engineer-from-scratch/projects

# 2. Set up (5 min)
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # paste your key from console.anthropic.com into .env

# 3. Talk to Claude from YOUR code (the magic moment)
python3 -c "
from config import claude_chat
answer, tokens = claude_chat('I just made my first API call. Hype me up in 2 sentences.')
print(answer)"
```

That's it — you're officially building with AI. 🚀 Unlock your first badge in [PROGRESS-TRACKER.md](PROGRESS-TRACKER.md).

**If those commands look alien** — that's normal, not a sign you can't do this. It just means you start at [Week 0](WEEK-00-PYTHON-FOUNDATIONS.md), where each of them is taught.

## Rules that make this work

1. **One resource at a time.** Hoarding courses is how people stay stuck. This course tells you exactly one thing to do each week — do it.
2. **Build every week.** Reading without building is procrastination with extra steps.
3. **Push everything to GitHub.** Your portfolio IS your resume as a fresher.
4. **Check the box, log the streak.** [PROGRESS-TRACKER.md](PROGRESS-TRACKER.md) after every session — the chain of checked boxes carries you through the boring middle weeks.
5. **Stuck for more than 30 minutes? Ask an LLM to explain (not just fix) it.** Debugging with an AI assistant is itself a core AI-engineer skill.
6. **Don't skip evals and security (weeks 31–32).** That's what separates a demo-builder from an engineer someone will hire.

## FAQ

**Do I need a GPU / math background / a computer science degree?** No, no, and no. This path builds on LLM APIs — the skill in demand is *engineering with* models, not training them. A normal laptop is enough.

**I've truly never coded. Can I do this?** Yes — that's what Week 0 is for. Thousands of people go from zero to employed developers every year; the only real filter is showing up consistently for months.

**Which LLM provider?** Examples use Claude (Anthropic) — swap in any provider; the patterns are identical. Model IDs in `projects/config.py` may drift as new models ship; check the [models page](https://docs.anthropic.com/en/docs/about-claude/models) if a call fails.

**Is this really job-ready?** The curriculum ends where real job requirements are: deployed systems, eval pipelines, monitoring, cost control, security. See [JOB-READY-GUIDE.md](JOB-READY-GUIDE.md) for turning the work into offers.

**What jobs can I apply for after this?** AI Engineer (junior), GenAI Developer, Python Developer (AI team), and similar roles that build with LLMs.

---

*Built by an engineer who followed this path. PRs and issues welcome.*
