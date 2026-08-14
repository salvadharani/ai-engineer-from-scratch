# Week 0: Python Foundations (2–4 weeks)

> **Who needs this:** you've never coded, or you know another language but not Python.
> **Who can skip:** you can write a Python function with a loop, a dictionary, and try/except without looking anything up. Go straight to [00-START-HERE-FIRST.md](00-START-HERE-FIRST.md).

The rest of this course assumes working Python. Not expert Python — *working* Python. This module gets you there the same way the rest of the course works: by building.

**Never coded at all?** Perfect — that's exactly who this page is for. Every programmer alive started exactly where you are. And whenever a word confuses you (terminal? pip? venv?), it's explained in plain English in the [Glossary](GLOSSARY.md).

---

## Setup (Day 1, 1 hour)

1. Install Python 3.11+ from [python.org](https://www.python.org/downloads/) (check "Add to PATH" on Windows)
2. Install [VS Code](https://code.visualstudio.com/) + its Python extension
3. Verify:
```bash
python3 --version   # or `python --version` on Windows
```
4. Create a [GitHub](https://github.com) account — you'll push everything you build, starting today.

---

## The one resource you need

**[Python for Everybody (py4e)](https://www.py4e.com/)** — free, beginner-first, by Dr. Chuck (University of Michigan). Videos + free book + auto-graded exercises.

Alternative if you prefer reading: **[Automate the Boring Stuff with Python](https://automatetheboringstuff.com/)** — free online, extremely practical.

Use ONE of them. Collecting resources is procrastination.

---

## Week-by-week plan (10–15 hrs/week)

### Week 0.1 — Basics
**Learn:** variables, types (int/float/str/bool), if/else, loops (`for`, `while`), functions.
**py4e chapters 1–5.**

**Build: `guess_the_number.py`**
- Computer picks a random number 1–100, you guess, it says higher/lower, counts your attempts.
- Stretch: add "play again?" and track the best score across rounds.

### Week 0.2 — Data structures
**Learn:** lists, dictionaries, tuples, sets, string methods, list comprehensions.
**py4e chapters 6–10.**

**Build: `expense_tracker.py`**
- Menu-driven CLI: add expense (amount + category + date), list all, total by category.
- Store expenses as a list of dictionaries. Stretch: save/load to a JSON file.

### Week 0.3 — Files, errors, and libraries
**Learn:** reading/writing files, `try/except`, `import`, installing packages with `pip`, virtual environments.
**py4e chapters 11–13 + the [venv guide](https://docs.python.org/3/library/venv.html).**

**Build: `log_analyzer.py`**
- Read a text log file, count lines by keyword ("ERROR", "WARNING"), print a summary report, handle the file-not-found case gracefully.
- Stretch: accept the filename as a command-line argument (`sys.argv`), write the report to a new file.

### Week 0.4 — APIs and JSON (the bridge to Week 1)
**Learn:** what an HTTP API is, GET/POST, JSON, the `requests` library, reading API docs.

**Build: `weather_cli.py`**
- Call a free API ([open-meteo.com](https://open-meteo.com/) needs no key), parse the JSON, print a formatted forecast for a city the user types.
- This is EXACTLY the skill Week 1 uses — an LLM API call is just this with a different URL.

---

## Exit test (be honest)

You're ready for Week 1 when you can do ALL of these without looking anything up:

- [ ] Write a function that takes a list of dicts and returns the ones matching a condition
- [ ] Read a file, transform its lines, and write results to another file
- [ ] Wrap a risky call in try/except and handle the failure sensibly
- [ ] Create a venv, `pip install` a package, and import it
- [ ] Make a `requests.get()` call and pull a value out of the JSON response
- [ ] Push a project to GitHub (`git add . && git commit && git push`)

All checked? → [00-START-HERE-FIRST.md](00-START-HERE-FIRST.md). See you in Week 1. 🚀

**Stuck somewhere?** Paste your code and the error into claude.ai or ChatGPT and ask it to explain (not just fix) the problem. Learning to debug with an AI assistant is itself a core AI-engineer skill.
