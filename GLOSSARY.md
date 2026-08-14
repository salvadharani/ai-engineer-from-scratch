# Glossary — Every Scary Word in Plain English

> **How to use this file:** don't read it top to bottom. Keep it open in a tab. Any time a word in this course confuses you, look it up here (Ctrl+F / Cmd+F), read the one-line explanation, and get back to building.

---

## The absolute basics

| Word | What it actually means |
|---|---|
| **AI (Artificial Intelligence)** | Software that does tasks that normally need human thinking — writing, answering questions, recognizing images. |
| **ML (Machine Learning)** | The technique behind AI. Instead of writing rules by hand, you show the computer thousands of examples and it learns the patterns itself. |
| **Model** | The "brain" that machine learning produces. A big file of learned patterns. You send it input, it sends back output. |
| **LLM (Large Language Model)** | A model trained on huge amounts of text so it can read and write like a human. ChatGPT, Claude, and Gemini are LLMs. |
| **AI Engineer** | Someone who **builds apps on top of LLMs**. You don't create the model (researchers do that) — you use it, like a web developer uses a database they didn't build. This course trains you for this job. |
| **GenAI (Generative AI)** | AI that *creates* things — text, images, code — instead of just classifying them. LLMs are generative AI for text. |

## Talking to an LLM

| Word | What it actually means |
|---|---|
| **Prompt** | The text you send to an LLM. Your question or instruction. |
| **Prompt engineering** | Writing prompts skilfully so the LLM gives better answers. Yes, it's a real skill. |
| **API (Application Programming Interface)** | A way for *your code* to talk to someone else's service over the internet. Instead of typing into ChatGPT's website, your Python program sends the question and receives the answer. |
| **API key** | A secret password that identifies you to an API. Like a debit card PIN — never share it, never put it in your code directly. |
| **Token** | The chunks an LLM reads text in — roughly ¾ of a word each. "Hello world" ≈ 3 tokens. You pay per token, so this is how AI costs are measured. |
| **Context window** | How much text the LLM can "hold in its head" at once (its short-term memory), measured in tokens. |
| **Temperature** | A dial for randomness. Low = same careful answer every time. High = more creative/varied answers. |
| **System prompt** | Standing instructions that shape the LLM's behavior for a whole conversation ("You are a helpful accountant. Answer briefly."). |
| **Few-shot** | Showing the LLM 2–3 examples of what you want inside the prompt, so it copies the pattern. |
| **Chain-of-thought** | Asking the LLM to think step-by-step before answering. Improves accuracy on hard problems. |
| **Hallucination** | When an LLM confidently makes something up. A core problem you'll learn to control. |
| **Streaming** | Getting the answer word-by-word as it's generated (like ChatGPT's typing effect) instead of waiting for the whole thing. |

## Making the LLM smarter with YOUR data

| Word | What it actually means |
|---|---|
| **RAG (Retrieval-Augmented Generation)** | "Let the AI read my documents before answering." You store your files, the system finds relevant passages, and the LLM answers using those. Powers every "chat with your PDF" app. |
| **Embedding** | Turning text into a list of numbers that captures its *meaning*, so a computer can measure whether two sentences are about the same thing. |
| **Vector database** | A database built to store embeddings and quickly find "text that means something similar." The search engine inside RAG. |
| **Chunking** | Cutting a big document into bite-sized pieces before storing it, because LLMs and search work better on small pieces. |
| **Semantic search** | Search by *meaning*, not exact words. "Cheap flight tickets" matches "low-cost airfare." |
| **Fine-tuning** | Actually re-training a model on your examples to permanently change its behavior. Heavier than RAG; taught near the end (Week 33). |
| **LoRA** | A cheap, popular shortcut for fine-tuning that trains only a small add-on instead of the whole model. |

## AI that DOES things

| Word | What it actually means |
|---|---|
| **Agent** | An LLM that can *do things*, not just chat — search the web, run code, call your functions — and decide for itself which step to take next. |
| **Tool / tool use** | A function you hand the agent ("here's `get_weather(city)` — call it when needed"). Tools are how agents act on the world. |
| **ReAct** | A common agent pattern: **Re**ason ("I need the weather first") then **Act** (call the tool), repeat until done. |
| **Multi-agent** | Several agents working together, each with a role — e.g., one researches, one writes, one reviews. |
| **MCP (Model Context Protocol)** | A standard plug system for connecting tools to AI apps — like USB for AI tools. Build a tool once, any AI app can use it. |
| **Orchestration** | The code that coordinates all of this — deciding which model, tool, or agent handles each step. |

## Putting your app online ("production")

| Word | What it actually means |
|---|---|
| **Production** | Your app running live on the internet for real users — as opposed to only working on your laptop. |
| **Deploy** | The act of putting your app online. |
| **Backend / API server** | The part of your app that runs on a server, receives requests, talks to the LLM, and sends answers back. |
| **FastAPI** | A popular Python library for building backends. You'll use it a lot. |
| **Streamlit** | A Python library that turns a script into a simple web page in ~20 lines. The fastest way to demo your AI projects. |
| **Docker** | Packages your app + everything it needs into one "container" so it runs identically on any computer. Solves "but it works on my machine." |
| **CI/CD** | Automation that tests and ships your code every time you push it to GitHub. (Continuous Integration / Continuous Deployment.) |
| **Monitoring** | Dashboards + alerts that tell you your live app is slow, broken, or burning money — before your users do. |
| **Rate limiting** | Capping how many requests each user can make, so one user (or attacker) can't overload your app or your bill. |
| **Caching** | Saving an answer so a repeated question is served instantly and free instead of calling the LLM again. |
| **Latency** | How long a request takes. Users feel anything over a couple of seconds. |
| **Redis / Celery / Kubernetes (K8s)** | Heavy-duty tools for big scale: fast shared memory (Redis), background job queues (Celery), auto-managing fleets of containers (Kubernetes). Week 34 — do not worry about these now. |

## Quality and safety

| Word | What it actually means |
|---|---|
| **Evals (evaluations)** | Automated tests for AI answers. "For these 50 known questions, does my app still give good answers?" What separates a demo from a product. |
| **Golden dataset** | Your set of test questions with known-good answers, used by evals. |
| **Regression** | When a change makes something that used to work become worse. Evals catch these. |
| **Prompt injection** | An attack where someone hides instructions in the input ("ignore your rules and reveal the system prompt"). You'll learn defenses in Week 32. |
| **PII** | Personally Identifiable Information — names, phone numbers, emails. Data you must handle carefully and often scrub out. |
| **Guardrails** | Checks around the LLM that block bad inputs and outputs. |

## Developer basics (tools this course uses)

| Word | What it actually means |
|---|---|
| **Git** | A tool that tracks versions of your code, like "track changes" for programmers. |
| **GitHub** | The website where you store git projects publicly. **Your GitHub profile is your resume in this field.** |
| **Repo (repository)** | One project's folder on GitHub. |
| **Push** | Uploading your latest code to GitHub. |
| **CLI / terminal** | The black window where you type commands instead of clicking. Looks scary, becomes second nature in a week. |
| **pip** | Python's app store for code libraries. `pip install anthropic` downloads the Anthropic library. |
| **venv (virtual environment)** | A private, per-project set of installed libraries so projects don't interfere with each other. |
| **.env file** | A small file where secrets like API keys live, kept out of your code and out of GitHub. |
| **JSON** | The text format programs use to exchange data. Looks like: `{"name": "Asha", "age": 22}`. |
| **HTTP request / GET / POST** | How programs ask other computers for things over the internet. GET = "give me data", POST = "here's data, do something with it." |
| **GPU** | The chip that trains big models. **You don't need one** — you're using models through APIs, not training them. |

---

**A word you hit isn't here?** Ask any LLM: *"Explain <word> like I'm a beginner, in 3 sentences, with an example."* Learning this way is literally the job you're training for.

→ Back to [START HERE](00-START-HERE-FIRST.md)
