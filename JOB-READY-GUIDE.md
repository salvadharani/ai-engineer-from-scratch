# Job-Ready Guide: From Curriculum to Offer

> Read this at Week 20+, act on it from Week 27 (capstone) onward.

The curriculum makes you *capable*. This guide makes you *hired*. They're different problems.

---

## 1. The portfolio (your real resume)

Recruiters and hiring managers look at GitHub for AI roles. By week 30 you should have:

- **3–4 pinned repos**, each with: a README that opens with a 30-second demo GIF, a "why this exists" paragraph, architecture diagram, and a live deployed link (Railway/Render free tiers).
- **One flagship** (your capstone): a full production system — RAG or agent app with FastAPI backend, evals in CI, monitoring dashboard, cost tracking. This one repo answers 80% of interview questions before they're asked.
- **Green squares matter less than depth.** Three excellent repos beat thirty tutorials.

**Kill these from your GitHub:** forked tutorials you never changed, homework, anything with hardcoded API keys in history.

## 2. The resume line that works

Don't write "Learned LangChain, RAG, vector databases."
Write outcomes: *"Built and deployed a document Q&A system (FastAPI + vector search + Claude) serving X users; added RAGAS eval suite to CI, cutting regression bugs to zero; reduced inference cost 70% via model routing and caching."*

Every project in this curriculum is designed to produce one such line. Collect them as you go — keep a `wins.md`.

## 3. What interviews actually test (LLM engineer roles, 2025–26)

| Round | What they probe | Where the curriculum covered it |
|---|---|---|
| Screening | "Walk me through an LLM app you built" | Your capstone (weeks 27–30) |
| System design | Design a RAG pipeline / agent system; chunking, retrieval, latency, cost trade-offs | Weeks 9–16, 25–26 |
| Coding | Python + API integration, sometimes classic DSA-lite | Weeks 0–8 (+ practice) |
| Production sense | "How do you know it works?" (evals), "What if the model hallucinates?" (guardrails), "It's slow/expensive" (caching, routing) | Weeks 21–26, 31–32 |
| Behavioral | Ownership stories | Your build log |

**The differentiator:** most candidates can call an API. Very few can say "here's my eval suite, here's my monitoring dashboard, here's how I cut costs 80%." Weeks 17–34 exist precisely because that's the hiring bar.

## 4. Job search mechanics

- **Titles to search:** AI Engineer, LLM Engineer, GenAI Engineer, Applied AI Engineer, Solutions Engineer (AI), Forward-Deployed Engineer. Also ML Engineer at product companies (many are LLM-app roles now).
- **Where:** LinkedIn + company career pages, [aijobs.net](https://aijobs.net), YC's Work at a Startup, HN "Who's hiring" monthly threads.
- **Write in public.** One short post per major project (LinkedIn or a blog): what you built, one hard problem, one number. Recruiters search these; it compounds.
- **Referrals beat applications 10:1.** The communities you joined during the course (Discord servers, local meetups) are referral networks — help people, ask questions well, be visible.

## 5. Timing

- **Week 20:** resume draft + LinkedIn updated ("building in public" posts start)
- **Week 27–30:** capstone = interview centerpiece
- **Week 31+:** apply in batches of 10–15/week while finishing senior-skills weeks — interview loops take 4–8 weeks, so the last weeks of study and the first interviews overlap nicely.

Don't wait to "feel ready." You'll interview badly twice and fine the third time — schedule the first two as practice at companies you care less about.
