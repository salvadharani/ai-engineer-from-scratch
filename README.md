# AI Engineer From Scratch 🚀

**A complete, hands-on roadmap: zero coding experience → production-grade, job-ready AI engineer.**

No fluff, no endless theory. You build something every single week — ~70% coding, 20% reading, 10% theory. By the end you'll have a GitHub portfolio of deployed AI systems, not a folder of course certificates.

## Who this is for

- Fresh graduates (B.Tech/BE/BSc or any degree) who want an AI engineering job
- Developers switching into AI from other stacks
- Anyone who learns by building, not by watching videos

**Total time:** 8–10 months at 10–15 hrs/week (faster if full-time).
**Total cost:** roughly $30–80 in API credits for the whole course. Everything else is free.

## The path

| Phase | Weeks | What you build |
|---|---|---|
| **0. Python Foundations** | 0 (2–4 wks) | CLI tools, file processors — only if you're new to Python. [Start here](WEEK-00-PYTHON-FOUNDATIONS.md) |
| **1. LLM Foundations** | 1–8 | Token counters, chatbots, prompt frameworks, your first deployed AI app |
| **2. RAG + Agents** | 9–16 | Document Q&A with vector search, tool-using agents, MCP servers, multi-agent pipelines |
| **3. Production / MLOps** | 17–24 | CI/CD, Docker, FastAPI deployment, monitoring, caching, rate limiting |
| **4. Optimization** | 25–30 | Cost engineering (80% reductions), capstone: a full production AI system |
| **5. Senior skills** | 31–34 | Evals in CI, security (prompt injection, PII), LoRA fine-tuning, scaling with Redis/Celery/K8s |
| **6. Specialization + Job prep** | 35–36 | Deep-dive one domain, portfolio polish, interviews. [Job-ready guide](JOB-READY-GUIDE.md) |

## ⚡ Your first 30 minutes (do this NOW)

Momentum beats planning. Before reading anything else, make an AI respond to your code:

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

## How to continue

1. **New to Python?** → [WEEK-00-PYTHON-FOUNDATIONS.md](WEEK-00-PYTHON-FOUNDATIONS.md) (2–4 weeks, then come back)
2. **Know Python basics?** → [00-START-HERE-FIRST.md](00-START-HERE-FIRST.md) (10 min read, then code)
3. **Track everything in [PROGRESS-TRACKER.md](PROGRESS-TRACKER.md)** — check boxes, log your streak, unlock badges. This is what keeps you going at week 6 when motivation dips.
4. Follow one week at a time. The detailed build guides live in [`weeks/`](weeks/), shared code setup in [`projects/`](projects/).

## Rules that make this work

1. **Build every week.** Reading without building is procrastination with extra steps.
2. **Push everything to GitHub.** Your portfolio IS your resume.
3. **Check the box, log the streak.** [PROGRESS-TRACKER.md](PROGRESS-TRACKER.md) after every session — the chain of checked boxes is what gets you through the boring middle weeks.
4. **Post your milestone badges publicly.** Public accountability roughly doubles completion rates — and those posts become your job-search presence for free.
5. **Don't skip evals and security (weeks 31–32).** That's what separates a demo-builder from an engineer someone will hire.
6. **Breadth then depth:** learn 3–4 topics, deep-dive 1, repeat (explained in [03-DEEP-DIVE-COMPLETE-GUIDE.md](03-DEEP-DIVE-COMPLETE-GUIDE.md)).

## FAQ

**Do I need a GPU / math background / a master's degree?** No, no, and no. This path builds on LLM APIs — the skill in demand is *engineering with* models, not training them. (Week 33 covers fine-tuning with free Colab GPUs.)

**Which LLM provider?** Examples use Claude (Anthropic) — swap in any provider; the patterns are identical. Model IDs in `projects/config.py` may drift as new models ship; check the [models page](https://docs.anthropic.com/en/docs/about-claude/models) if a call fails.

**Is this really job-ready?** The curriculum ends where real job requirements are: deployed systems, eval pipelines, monitoring, cost control, security. See [JOB-READY-GUIDE.md](JOB-READY-GUIDE.md) for turning the work into offers.

---

*Built by an engineer who followed this path. PRs and issues welcome.*
