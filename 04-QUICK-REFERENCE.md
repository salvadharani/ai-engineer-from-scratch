# Quick Reference - Which File When?

> **Keep this open. Never get lost.**
> **Confused by a WORD (RAG? Docker? evals?) → [GLOSSARY.md](GLOSSARY.md). Confused about WHICH FILE → this page.**

---

## Root Navigation Files (5 files)

### File 00: START-HERE-FIRST.md
**When:** RIGHT NOW (first time here)
**Time:** 10 minutes
**What:** Overview + which file to read next

### File 01: WEEK-1-YOUR-FIRST-WEEK.md
**When:** Day 1-7 (your first week)
**Time:** 2-3 hours per day
**What:** Day-by-day instructions with complete code

### File 02: WEEKS-1-30-COMPLETE-CURRICULUM.md
**When:** Week 2-30 (after Week 1 complete)
**Time:** 10-15 hours per week
**What:** Full curriculum with all projects — topic overview, study materials, project specs

### File 03: DEEP-DIVE-COMPLETE-GUIDE.md
**When:** First at Week 11-12, then every 3-4 topics
**Time:** 30-40 hours per deep dive
**What:** How to master topics deeply (3-week Mon-Sun schedule)

### File 04: QUICK-REFERENCE.md
**When:** Anytime you're lost
**Time:** 2 minutes
**What:** This file - quick lookup

---

## Detailed Week Guides (weeks/ folder)

Each file has day-by-day structure, working code, and checklists.
(Unknown terms in this table are normal — each week teaches its own words, and [GLOSSARY.md](GLOSSARY.md) has them all.)

| File | Weeks | Topics |
|------|-------|--------|
| [WEEK-01-LLM-FUNDAMENTALS.md](weeks/WEEK-01-LLM-FUNDAMENTALS.md) | 1 | Token analyzer, temperature lab, context window test |
| [WEEK-02-PROMPT-ENGINEERING.md](weeks/WEEK-02-PROMPT-ENGINEERING.md) | 2 | Prompt testing framework, few-shot, chain-of-thought, resume parser |
| [WEEK-03-04-API-PRODUCTION.md](weeks/WEEK-03-04-API-PRODUCTION.md) | 3-4 | Production LLM wrapper, streaming chatbot, model router |
| [WEEK-05-08-FIRST-PROJECT.md](weeks/WEEK-05-08-FIRST-PROJECT.md) | 5-8 | Build + deploy your first production AI app |
| [WEEK-09-10-RAG-DEEP-DIVE.md](weeks/WEEK-09-10-RAG-DEEP-DIVE.md) | 9-10 | Chunking experiments, embedding benchmarks, retrieval tuning |
| [WEEK-11-12-VECTOR-DATABASES.md](weeks/WEEK-11-12-VECTOR-DATABASES.md) | 11-12 | Semantic search engine, duplicate detector |
| [WEEK-13-14-AGENTIC-AI.md](weeks/WEEK-13-14-AGENTIC-AI.md) | 13-14 | Calculator agent (ReAct), research agent, data analyst agent |
| [WEEK-15-16-ADVANCED-AGENTS.md](weeks/WEEK-15-16-ADVANCED-AGENTS.md) | 15-16 | Multi-agent pipeline (Researcher→Writer→Editor), parallel agents |
| [WEEK-17-18-MLOPS.md](weeks/WEEK-17-18-MLOPS.md) | 17-18 | MLflow experiment tracking, GitHub Actions CI/CD, Docker |
| [WEEK-19-20-DEPLOYMENT.md](weeks/WEEK-19-20-DEPLOYMENT.md) | 19-20 | FastAPI REST API, load testing, docker-compose, Railway deploy |
| [WEEK-21-22-MONITORING.md](weeks/WEEK-21-22-MONITORING.md) | 21-22 | Monitoring dashboard (Plotly), automated alerts, drift detection |
| [WEEK-23-24-PRODUCTION.md](weeks/WEEK-23-24-PRODUCTION.md) | 23-24 | Semantic cache, rate limiting, graceful degradation, Level 3 capstone |
| [WEEK-25-26-COST-OPTIMIZATION.md](weeks/WEEK-25-26-COST-OPTIMIZATION.md) | 25-26 | Cost audit, prompt compression, cascade router (80% cost reduction) |
| [WEEK-27-30-CAPSTONE.md](weeks/WEEK-27-30-CAPSTONE.md) | 27-30 | Full production AI system — portfolio centerpiece |
| [WEEK-31-LLM-EVALUATION.md](weeks/WEEK-31-LLM-EVALUATION.md) | 31 | RAGAS evaluation, golden dataset, regression testing in CI |
| [WEEK-32-SECURITY.md](weeks/WEEK-32-SECURITY.md) | 32 | Prompt injection defense, PII scrubbing, output filtering |
| [WEEK-33-FINE-TUNING.md](weeks/WEEK-33-FINE-TUNING.md) | 33 | LoRA fine-tuning with Hugging Face PEFT, base vs fine-tuned comparison |
| [WEEK-34-SCALE.md](weeks/WEEK-34-SCALE.md) | 34 | Redis cache, Celery async queues, Kubernetes HPA autoscaling |

**Rule:** Read guides in `weeks/`, write code in `projects/`

---

## 3 Common Situations

### "I just arrived here"
```
1. [✓] Reading this file (good!)
2. [ ] Open: 00-START-HERE-FIRST.md
3. [ ] Read it (10 min)
4. [ ] Follow instructions there
```

### "I don't understand a word/term"
```
1. [ ] Open: GLOSSARY.md
2. [ ] Ctrl+F / Cmd+F the word
3. [ ] Read the one-liner, get back to building
```

### "I finished Week 1"
```
1. [ ] Open: 02-WEEKS-1-30-COMPLETE-CURRICULUM.md
2. [ ] Find Week 2 section
3. [ ] Open the matching weeks/ guide for detailed code
4. [ ] Repeat weekly
```

### "I want to master a topic"
```
1. [ ] Complete Weeks 1-8 first (foundation)
2. [ ] At Week 11-12, open: 03-DEEP-DIVE-COMPLETE-GUIDE.md
3. [ ] Follow 3-week mastery pattern
4. [ ] Return to File 02, continue
```

---

## Daily Use

**Week 1:**
- Read: `01-WEEK-1-YOUR-FIRST-WEEK.md`
- Check daily for next day's instructions

**Weeks 2-30:**
- Read: `02-WEEKS-1-30-COMPLETE-CURRICULUM.md` (topic overview)
- Open matching `weeks/WEEK-XX-*.md` for detailed code

**Deep Dive Weeks:**
- Read: `03-DEEP-DIVE-COMPLETE-GUIDE.md`
- Follow Monday-Sunday schedule

**When Lost:**
- Read: `04-QUICK-REFERENCE.md` (this file)
- Or: `00-START-HERE-FIRST.md`

---

## The Learning Pattern

```
Weeks 1-8: Learn foundation (breadth)
    ↓
Weeks 9-10: Learn RAG basics (breadth)
    ↓
Weeks 11-12: DEEP DIVE RAG (depth) ⭐ First deep dive!
    ↓
Weeks 13-14: Learn Agents basics (breadth)
    ↓
Weeks 15-16: DEEP DIVE Agents (depth) ⭐ Second deep dive!
    ↓
Continue: breadth → depth → breadth → depth
```

**Pattern:** Learn 3-4 topics → Master 1 deeply → Repeat

---

## File Map

| # | File | Purpose | When |
|---|------|---------|------|
| **00** | START-HERE-FIRST.md | Overview + navigation | Day 1, when lost |
| **01** | WEEK-1-YOUR-FIRST-WEEK.md | First week day-by-day | Days 1-7 |
| **02** | WEEKS-1-30-COMPLETE-CURRICULUM.md | Full 30-week plan | Weeks 2-30 |
| **03** | DEEP-DIVE-COMPLETE-GUIDE.md | Mastery system | Week 11+, every 3-4 topics |
| **04** | QUICK-REFERENCE.md | Quick lookup | Anytime |
| — | GLOSSARY.md | Every term in plain English | Anytime a word confuses you |
| — | weeks/ folder | Detailed code guides | Each week, alongside File 02 |

---

## Timeline Reminder

**Week 1:** Foundation basics (File 01 + `weeks/WEEK-01-LLM-FUNDAMENTALS.md`)
**Weeks 2-8:** More foundation (File 02 + matching `weeks/` guide)
**Weeks 9-10:** RAG basics (`weeks/WEEK-09-10-RAG-DEEP-DIVE.md`)
**Weeks 11-12:** RAG deep dive (File 03) ⭐
**Weeks 13-14:** Agents basics (`weeks/WEEK-13-14-AGENTIC-AI.md`)
**Weeks 15-16:** Agents deep dive (File 03) ⭐
**Weeks 17-30:** Continue pattern (Files 02 & 03 + matching `weeks/` guide)
**Weeks 31-34:** Senior level (evaluation, security, fine-tuning, scale)
**Weeks 35-36:** Domain specialization — pick YOUR domain (File 02, Level 6)

**Total:** ~36 weeks / 8-10 months to a domain-specialized senior AI engineer

---

## Never Get Lost

**Lost? Open files in this order:**
1. File 04 (this file) - 2 min
2. File 00 (START-HERE-FIRST.md) - 10 min
3. Follow instructions

**That's it.**

---

**Print this page or bookmark it. The answer is always here.**
