# 🚀 START HERE - Your First Week

> **Most people fail because they overthink. Don't be like them. Follow this guide exactly for your first week.**

---

## Today (Day 1) - 2 hours

### ✅ Setup (30 minutes)

1. **Create accounts:**
   - [ ] [Anthropic Claude](https://console.anthropic.com/) - Get free trial
   - [ ] [GitHub](https://github.com) - For your portfolio

2. **Install tools:**
   ```bash
   # Python 3.11+
   python --version

   # Virtual environment
   python -m venv ai-learning
   source ai-learning/bin/activate  # Mac/Linux
   # OR
   ai-learning\Scripts\activate     # Windows

   # Essential packages
   pip install anthropic httpx python-dotenv tiktoken
   ```

3. **Create project structure:**
   ```bash
   mkdir ai-projects
   cd ai-projects
   git init
   touch .env README.md
   ```

### 🔥 Your First Code (30 minutes)

**File: `token_counter.py`**

```python
import tiktoken

def count_tokens(text, model="claude-haiku-4-5"):
    """Rough token count via tiktoken (OpenAI's tokenizer).
    Only an approximation for Claude — typically undercounts by ~15-20%.
    For exact Claude counts, use Anthropic's messages.count_tokens endpoint."""
    encoding = tiktoken.get_encoding("cl100k_base")
    tokens = encoding.encode(text)
    return len(tokens)

def estimate_cost(text, model="claude-haiku-4-5"):
    """Estimate API cost"""
    tokens = count_tokens(text, model)

    # INPUT prices per token (output tokens cost ~5x more: $5/$15/$25 per 1M)
    costs = {
        "claude-haiku-4-5":  0.001 / 1000,   # $1 / 1M input
        "claude-sonnet-5":   0.003 / 1000,   # $3 / 1M input
        "claude-opus-4-8":   0.005 / 1000,   # $5 / 1M input ($15 was Opus 4.1-era pricing)
    }

    return tokens * costs.get(model, 0.001 / 1000)

# Test it!
text = "This is a test sentence to count tokens."
print(f"Tokens: {count_tokens(text)}")
print(f"Cost: ${estimate_cost(text):.6f}")
```

**Run it:**
```bash
python token_counter.py
```

### 📝 Your First API Call (60 minutes)

**File: `first_llm_call.py`**

```python
from config import claude_chat

def simple_chat(prompt):
    """Your first LLM call"""
    try:
        answer, tokens_used = claude_chat(prompt, max_tokens=100, temperature=0.7)

        print(f"Answer: {answer}")
        print(f"Tokens used: {tokens_used}")

        return answer

    except Exception as e:
        print(f"Error: {e}")
        return None

# Test it!
simple_chat("Explain what a token is in one sentence.")
```

> **You need an Anthropic API key** — create one free at https://console.anthropic.com (new accounts get trial credits).

**Run it:**
```bash
python first_llm_call.py
```

### 🎉 Celebrate!

You just:
- ✅ Set up your environment
- ✅ Counted tokens
- ✅ Made your first API call
- ✅ Wrote production-ready error handling

Push to GitHub:
```bash
git add .
git commit -m "Day 1: First LLM project"
git remote add origin <your-repo-url>
git push -u origin main
```

---

## Day 2 - Temperature Experiments (2 hours)

### 🔬 Build a Temperature Tester

**File: `temperature_test.py`**

```python
from config import claude_chat

def test_temperature(prompt, temperature, runs=3):
    """Test same prompt at different temperatures"""
    results = []
    for i in range(runs):
        answer, _ = claude_chat(prompt, max_tokens=50, temperature=temperature)
        results.append(answer)
    return results

# Note: temperature 0.0–1.0 works on Claude Haiku 4.5 / Sonnet 4.6 / GPT-4o.
# ⚠️ The newest frontier models (Claude Opus 4.7/4.8, Sonnet 5, Fable 5, OpenAI
# o-series) REMOVED temperature and return a 400 error — behavior there is
# steered by prompting and reasoning controls (adaptive thinking + effort).
prompt = "Complete this sentence: The future of AI is"

print("Temperature 0.0 (Deterministic):")
print(test_temperature(prompt, 0.0))

print("\nTemperature 0.7 (Balanced):")
print(test_temperature(prompt, 0.7))

print("\nTemperature 1.0 (Creative):")
print(test_temperature(prompt, 1.0))
```

### 📊 Document Your Findings

Create `temperature_findings.md`:

```markdown
# Temperature Experiment Results

## Question: "Complete this sentence: The future of AI is"

### Temperature 0.0
- Run 1: "...uncertain but consequential. We're at an inflection point where AI capabilities are advancing rapidly, but the actual trajectory depends heavily on choices we make now—about safety research, governance, access, and alignment"
- Run 2: "...uncertain but consequential. We're at an inflection point where AI capabilities are advancing rapidly, but the actual trajectory depends heavily on choices we make now—about safety research, governance, access, and alignment"
- Run 3: "...uncertain but consequential. We're at an inflection point where AI capabilities are advancing rapidly, but the actual trajectory depends heavily on choices we make now—about safety research, governance, access, and alignment"
**Observation:** All 3 runs returned identical word-for-word output. Temperature 0 is fully deterministic — the model always picks the highest-probability next token, so there's zero variation.

### Temperature 0.7
- Run 1: "**uncertain but consequential.** AI will likely become more integrated into daily life—more capable, more specialized, and more embedded in decisions that matter."
- Run 2: "**uncertain but consequential.** That honest answer captures several truths: Uncertain because we genuinely don't know whether AI will be primarily beneficial, harmful, or mixed..."
- Run 3: "...uncertain but consequential. AI will likely become more capable and integrated into daily life, but its trajectory depends heavily on choices we make now about: Safety and alignment..."
**Observation:** Same core theme ("uncertain but consequential") but each run has a different opening structure, phrasing, and follow-up. Good balance — coherent but not repetitive. Best for most everyday use cases.

### Temperature 1.0
- Run 1: "**uncertain but consequential.** AI will likely continue advancing rapidly, becoming more capable and integrated into daily life. But the actual outcome depends heavily on choices we make now..."
- Run 2: "**uncertain but consequential.** Here's why that matters: Uncertain because we genuinely don't know whether AI will mostly augment human capability, concentrate power dangerously, solve major..."
- Run 3: "**uncertain but consequential.** It will likely be shaped by: Technical advances — more capable systems, new architectures, better alignment with human values; Choices we make now..."
**Observation:** More structural variety than 0.7 — different opening formats (bold, bullet lists, "Here's why"). Still coherent. The model explores more layout and framing options at max temperature.

## Conclusion:
When to use:
- Temp 0.0: When you need consistent, reproducible answers — e.g. data extraction, classification, structured output, unit tests. Every run gives the same result.
- Temp 0.7: Default for most tasks — chat, summaries, explanations. Creative enough to feel natural, stable enough to be reliable.
- Temp 1.0: When variety and exploration matter — brainstorming, creative writing, generating multiple distinct options. Risk of slightly less focused output.
```

---

## Day 3 - Prompt Engineering Basics (2 hours)

### 🎯 Build a Prompt Tester

**File: `prompt_variations.py`**

```python
from config import claude_chat

def test_prompt(prompt, test_cases):
    """Test a prompt on multiple inputs"""
    results = []
    for test in test_cases:
        full_prompt = prompt.format(input=test)
        answer, _ = claude_chat(full_prompt, max_tokens=50, temperature=0.1)
        results.append({"input": test, "output": answer})
    return results

# Test: Email classification
prompt_v1 = "Is this email spam? Answer yes or no.\n\nEmail: {input}"

prompt_v2 = """Classify this email as 'spam' or 'not spam'.
Respond with only one word.

Email: {input}"""

test_emails = [
    "You've won $1 million! Click here now!!!",
    "Hi John, can we schedule our meeting for tomorrow?",
    "URGENT: Your account will be closed unless you verify NOW"
]

print("Prompt V1 Results:")
for result in test_prompt(prompt_v1, test_emails):
    print(f"Input: {result['input'][:50]}...")
    print(f"Output: {result['output']}\n")

print("\nPrompt V2 Results:")
for result in test_prompt(prompt_v2, test_emails):
    print(f"Input: {result['input'][:50]}...")
    print(f"Output: {result['output']}\n")
```

### 📝 Exercise:
- Try 5 different prompt variations
- Document which works best
- Understand why

---

## Day 4 - Error Handling (2 hours)

### 🛡️ Production-Ready Calls

**File: `production_llm.py`**

```python
from config import claude_chat
import time

def call_with_retry(prompt, max_retries=3):
    """Call LLM with exponential backoff"""

    for attempt in range(max_retries):
        try:
            answer, _ = claude_chat(prompt, max_tokens=100)
            return answer

        except Exception as e:
            wait_time = 2 ** attempt  # Exponential backoff
            print(f"Attempt {attempt + 1} failed: {e}")

            if attempt < max_retries - 1:
                print(f"Retrying in {wait_time} seconds...")
                time.sleep(wait_time)
            else:
                print("All retries failed")
                return None

# Test it
result = call_with_retry("What is 2+2?")
print(result)
```

---

## Day 5 - Streaming Responses (2 hours)

### 🌊 Real-time Output

**File: `streaming_chat.py`**

```python
from config import client, DEFAULT_MODEL

def streaming_chat(prompt):
    """Stream response token by token using the Anthropic SDK"""
    full_response = ""

    with client.messages.stream(
        model=DEFAULT_MODEL,
        max_tokens=200,
        messages=[{"role": "user", "content": prompt}],
    ) as stream:
        for chunk in stream.text_stream:
            print(chunk, end="", flush=True)
            full_response += chunk

    print()  # New line at end
    return full_response

# Test it
streaming_chat("Write a haiku about coding")
```

---

## Day 6-7 - Weekend Project (6-8 hours)

### 🎯 Build: Simple Chatbot with Memory

**File: `chatbot.py`**

```python
from config import claude_chat_messages

class SimpleChatbot:
    def __init__(self):
        self.conversation_history = []

    def chat(self, user_message):
        """Chat with memory of previous messages"""
        self.conversation_history.append({"role": "user", "content": user_message})

        answer, _ = claude_chat_messages(self.conversation_history, max_tokens=500)

        self.conversation_history.append({"role": "assistant", "content": answer})
        return answer

    def reset(self):
        """Clear conversation history"""
        self.conversation_history = []

# Test it
bot = SimpleChatbot()

print("Chatbot ready! Type 'quit' to exit, 'reset' to start over.\n")

while True:
    user_input = input("You: ")

    if user_input.lower() == 'quit':
        break
    elif user_input.lower() == 'reset':
        bot.reset()
        print("Conversation reset!\n")
        continue

    response = bot.chat(user_input)
    print(f"Bot: {response}\n")
```

### 🎨 Add a UI with Streamlit

**File: `chatbot_ui.py`**

```bash
pip install streamlit
```

```python
import streamlit as st
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from config import claude_chat_messages

st.title("My First AI Chatbot")

# Initialize
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])

# Chat input
if prompt := st.chat_input("What would you like to know?"):
    # Add user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.write(prompt)

    # Get AI response
    with st.chat_message("assistant"):
        assistant_message, _ = claude_chat_messages(st.session_state.messages, max_tokens=500)
        st.write(assistant_message)

    # Add assistant message
    st.session_state.messages.append({"role": "assistant", "content": assistant_message})
```

**Run it:**
```bash
streamlit run chatbot_ui.py
```

---

## ✅ Week 1 Complete Checklist

By end of Week 1, you should have:

- [ ] ✅ Working development environment
- [ ] ✅ Made 20+ successful API calls
- [ ] ✅ Understand tokens and costs
- [ ] ✅ Tested temperature effects
- [ ] ✅ Written 5+ prompt variations
- [ ] ✅ Implemented error handling
- [ ] ✅ Built streaming responses
- [ ] ✅ Created a chatbot with memory
- [ ] ✅ Added a UI with Streamlit
- [ ] ✅ Pushed everything to GitHub

### 📊 Your GitHub Should Look Like:

```
ai-projects/
├── README.md
├── .env (NOT committed!)
├── .gitignore
├── requirements.txt
├── token_counter.py
├── first_llm_call.py
├── temperature_test.py
├── prompt_variations.py
├── production_llm.py
├── streaming_chat.py
├── chatbot.py
└── chatbot_ui.py
```

---

## 🎯 What's Next?

### Week 2 Preview:
- Advanced prompt engineering
- Few-shot learning
- JSON output parsing
- Building a resume parser
- Your first deployed project

### Stay Motivated:

**DO:**
- ✅ Code every day (even 30 min)
- ✅ Push to GitHub daily
- ✅ Share progress on Twitter/LinkedIn
- ✅ Ask questions in communities
- ✅ Help others learning

**DON'T:**
- ❌ Watch 10 tutorials without coding
- ❌ Wait for "perfect understanding"
- ❌ Skip projects because they seem simple
- ❌ Compare yourself to experts
- ❌ Give up when stuck (ask for help!)

---

## 🆘 Stuck? Resources:

**Common Issues:**
- API Key not working? → Check .env file, restart terminal
- Import errors? → Activate virtual environment
- Rate limits? → Wait 60 seconds, try again
- Out of credits? → Add $5-10 at console.anthropic.com and use the haiku model (the full course costs roughly $30-80 total). claude.ai's free plan is useful for manual experimentation only

**Get Help:**
- [Stack Overflow](https://stackoverflow.com/questions/tagged/anthropic)
- [Anthropic Discord](https://discord.gg/anthropic)
- [LangChain Discord](https://discord.gg/langchain)
- [r/learnmachinelearning](https://reddit.com/r/learnmachinelearning)

---

## 🔥 Motivational Truth

**After Week 1:**
- You'll know more than 90% of people who "want to learn AI"
- You'll have a GitHub with real projects
- You'll understand core concepts
- You'll be ready to build real applications

**Most people quit here. Don't be most people.**

**Week 2 starts tomorrow. See you there! 🚀**

---

## 💪 Accountability

Share your progress:
```
✅ Week 1 Complete!
- Built 8 projects
- Made 50+ API calls
- Deployed my first chatbot

Next week: RAG systems and advanced prompting

#100DaysOfAI #BuildInPublic
```

**Remember:** Every expert was once a beginner who didn't quit.

**NOW GO CODE.** ⚡
