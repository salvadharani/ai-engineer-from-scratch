"""
Shared config for all projects in this course.
All scripts import from here instead of duplicating API setup.

Setup (one time):
    pip install anthropic python-dotenv
    cp .env.example .env      # then paste your key from console.anthropic.com

Usage:
    from config import claude_chat, claude_chat_messages, client, MODELS
"""

import os
from dotenv import load_dotenv
from anthropic import Anthropic

load_dotenv()

if not os.getenv("ANTHROPIC_API_KEY"):
    raise RuntimeError(
        "ANTHROPIC_API_KEY not set. Copy .env.example to .env and add your key "
        "from https://console.anthropic.com/settings/keys"
    )

client = Anthropic()  # reads ANTHROPIC_API_KEY from the environment

# Model shortcuts — haiku is the default while learning (cheapest + fastest).
# Check https://docs.anthropic.com/en/docs/about-claude/models for the latest IDs.
MODELS = {
    "haiku":  "claude-haiku-4-5",   # Fast + cheap (default)
    "sonnet": "claude-sonnet-4-5",  # Balanced
    "opus":   "claude-opus-4-5",    # Most powerful
}
DEFAULT_MODEL = MODELS["haiku"]


def count_tokens_approx(text: str) -> int:
    """Rough token estimate (~1.3 tokens per word). Good enough for budgeting."""
    return int(len(text.split()) * 1.3)


def claude_chat(prompt, model=DEFAULT_MODEL, max_tokens=100, temperature=0.7, system=None):
    """
    Send a single message to Claude.

    Returns:
        (answer: str, tokens_used: int)
    """
    kwargs = dict(
        model=model,
        max_tokens=max_tokens,
        temperature=temperature,
        messages=[{"role": "user", "content": prompt}],
    )
    if system:
        kwargs["system"] = system
    response = client.messages.create(**kwargs)

    answer = next((b.text for b in response.content if b.type == "text"), "")
    return answer, response.usage.input_tokens + response.usage.output_tokens


def claude_chat_messages(messages, model=DEFAULT_MODEL, max_tokens=500, temperature=0.7,
                         system=None, tools=None, raw=False):
    """
    Send a full conversation (list of messages) to Claude.
    Used for chatbots that maintain conversation history.

    messages format: [{"role": "user", "content": "..."}, {"role": "assistant", "content": "..."}, ...]

    system: optional system prompt string
    tools: optional list of tool schemas (native tool use — see Week 13-14 Project 13.5)
    raw: if True, return the full response object (needed to read stop_reason /
         tool_use blocks in agent loops) instead of (answer, tokens)

    Returns:
        (answer: str, tokens_used: int), or the full response object if raw=True
    """
    kwargs = dict(
        model=model,
        max_tokens=max_tokens,
        temperature=temperature,
        messages=messages,
    )
    if system:
        kwargs["system"] = system
    if tools:
        kwargs["tools"] = tools
    response = client.messages.create(**kwargs)

    if raw:
        return response

    answer = next((b.text for b in response.content if b.type == "text"), "")
    return answer, response.usage.input_tokens + response.usage.output_tokens
