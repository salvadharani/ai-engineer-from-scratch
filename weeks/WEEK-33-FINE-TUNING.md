# Week 33: Fine-Tuning with LoRA (Hugging Face PEFT)

> **Goal:** Understand when fine-tuning beats prompting. Train a domain-adapted model using LoRA so it uses your company's terminology and format natively — without retraining the full model.

**Budget:** 1 week, 15-20 hours total. Requires a Mac with Apple Silicon (M1/M2/M3) or access to a GPU (Google Colab free tier works).

---

## The Fine-Tuning Mental Model

```
Prompting (what you've been doing):
  "You are a product expert for your chosen domain. Here is context. Answer in this format..."
  → Model guesses what you mean every single time
  → Works well when context is clear
  → Fails when the model has never seen your terminology

Fine-tuning:
  Training examples: "Q: What is <YourProduct>? A: <YourProduct> is..."
  → Model learns your terminology as part of its weights
  → Answers in your format by default (no prompt engineering needed)
  → Smaller model can outperform larger model on your domain

When to use each:
  Prompting + RAG  → retrieval-heavy tasks (most of what you've built)
  Fine-tuning      → tasks with consistent format, specialized vocabulary, high volume
```

**LoRA vs Full Fine-Tuning:**

| | Full Fine-Tuning | LoRA |
|--|-----------------|------|
| Updates | All weights (~7B params) | Small adapter matrices (~0.1% of params) |
| Memory | 56GB+ (GPU) | 6-8GB (M2 Mac works) |
| Time | Hours–Days | 30 minutes–2 hours |
| Cost | $50-500 | Free (local) |
| Quality | Best | 95% as good for domain tasks |

**Use LoRA. Always.**

---

## Day 1-2: Setup + Understand Your Data

### Install

```bash
cd ~/ai-engineer-from-scratch/projects
source venv/bin/activate
pip install transformers peft datasets accelerate bitsandbytes trl
```

> Note: On Apple Silicon, `bitsandbytes` may not fully work. Use `pip install bitsandbytes --prefer-binary` or run on Colab for quantization.

### Project 33.1: Build Your Training Dataset

**What format:** Alpaca-style instruction tuning — the most common format for LLM fine-tuning.

```json
{
  "instruction": "What is revenue recognition?",
  "input": "",
  "output": "Revenue recognition is the accounting principle that determines when and how revenue is recorded..."
}
```

**File: `projects/week-33/build_training_data.py`**

```python
"""
Build instruction-tuning training data from your documents.
Two sources:
  1. Manual Q&A pairs (high quality, ~20 examples)
  2. Auto-generated from docs using Claude (bulk, ~100 examples)

Output: training_data.jsonl (one JSON per line)
"""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from pathlib import Path
from config import claude_chat

OUTPUT_PATH = Path("week-33/training_data.jsonl")
OUTPUT_PATH.parent.mkdir(exist_ok=True)

# ── Manual high-quality examples ──────────────────────────────────
MANUAL_EXAMPLES = [
    {
        "instruction": "What is deferred revenue?",
        "input": "",
        "output": "Deferred revenue is cash received for services not yet delivered — a liability until earned.",
    },
    {
        "instruction": "What is the difference between deferred revenue and recognized revenue?",
        "input": "",
        "output": "Deferred revenue is cash received for services not yet delivered — it's a liability on the balance sheet. Recognized revenue is earned revenue that has been matched to delivered services — it flows to the income statement. Accounting systems track both and automate the transition from deferred to recognized based on delivery milestones."
    },
    # Add 18+ more high-quality domain-specific examples here
    # The more specific to your terminology, the better the fine-tune
]


def generate_from_doc(doc_text: str, doc_name: str, n_examples: int = 5) -> list[dict]:
    """
    Use Claude to generate training examples from a document.
    Returns list of {instruction, input, output} dicts.
    """
    prompt = f"""You are creating training data for fine-tuning a language model on technical documentation.

Given this document excerpt, generate {n_examples} question-answer pairs that someone might ask about this content.

Requirements:
- Questions should be practical and specific (not generic)
- Answers should be complete and accurate based ONLY on the document
- Format each pair as JSON with keys: "instruction", "input" (usually empty), "output"
- Output ONLY a JSON array, no other text

Document ({doc_name}):
{doc_text[:3000]}

JSON array:"""

    response, _ = claude_chat(prompt, max_tokens=2000)

    try:
        # Parse JSON from response
        import re
        json_match = re.search(r'\[.*\]', response, re.DOTALL)
        if json_match:
            examples = json.loads(json_match.group())
            # Validate structure
            return [e for e in examples
                    if isinstance(e, dict)
                    and "instruction" in e
                    and "output" in e]
    except json.JSONDecodeError:
        print(f"  Failed to parse JSON for {doc_name}")
    return []


def build_dataset():
    """Build training dataset from manual examples + auto-generated."""
    all_examples = list(MANUAL_EXAMPLES)

    # Auto-generate from your docs folder
    docs_dir = Path("week-03/doc_qa_system/docs")
    if docs_dir.exists():
        for doc_path in docs_dir.glob("*.md"):
            print(f"Generating examples from {doc_path.name}...")
            doc_text = doc_path.read_text()
            generated = generate_from_doc(doc_text, doc_path.name, n_examples=5)
            all_examples.extend(generated)
            print(f"  Generated {len(generated)} examples")

    # Write as JSONL
    with open(OUTPUT_PATH, "w") as f:
        for example in all_examples:
            f.write(json.dumps(example) + "\n")

    print(f"\nTotal: {len(all_examples)} training examples saved to {OUTPUT_PATH}")
    print("Min recommended: 50 examples. More is better.")
    return all_examples


if __name__ == "__main__":
    examples = build_dataset()
    print("\nSample:")
    print(json.dumps(examples[0], indent=2))
```

---

## Day 3-5: Fine-Tune with LoRA

### Project 33.2: LoRA Fine-Tuning Script

**File: `projects/week-33/finetune_lora.py`**

```python
"""
Fine-tune a small model with LoRA using Hugging Face PEFT.
Base model: TinyLlama (1.1B) — fits on M2 Mac with 8GB RAM.
For better results: use Mistral-7B on Colab T4 GPU.

Run: python week-33/finetune_lora.py
Time: ~30 min on M2 Mac, ~15 min on Colab T4
"""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from pathlib import Path
from datasets import Dataset
from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer,
    TrainingArguments,
)
from peft import LoraConfig, TaskType, get_peft_model
from trl import SFTTrainer

# ── Config ────────────────────────────────────────────────────────
BASE_MODEL = "TinyLlama/TinyLlama-1.1B-Chat-v1.0"   # 1.1B, fits anywhere
# For better quality (needs GPU with 16GB+ VRAM):
# BASE_MODEL = "mistralai/Mistral-7B-Instruct-v0.3"

DATA_PATH = Path("week-33/training_data.jsonl")
OUTPUT_DIR = Path("week-33/lora_adapter")

LORA_CONFIG = LoraConfig(
    task_type=TaskType.CAUSAL_LM,
    r=16,               # rank — higher = more capacity, more memory
    lora_alpha=32,      # scaling factor (rule of thumb: 2x rank)
    lora_dropout=0.1,
    target_modules=["q_proj", "v_proj"],  # which layers to adapt
)

TRAINING_ARGS = TrainingArguments(
    output_dir=str(OUTPUT_DIR),
    num_train_epochs=3,
    per_device_train_batch_size=2,
    gradient_accumulation_steps=4,   # effective batch = 2*4 = 8
    learning_rate=2e-4,
    warmup_ratio=0.03,
    lr_scheduler_type="cosine",
    logging_steps=10,
    save_strategy="epoch",
    fp16=False,          # set True if using CUDA GPU
    # bf16=True,         # use this on M2 Mac (MPS)
    report_to="none",    # set to "mlflow" if you want MLflow tracking
)


def load_dataset() -> Dataset:
    """Load and format training data."""
    examples = []
    with open(DATA_PATH) as f:
        for line in f:
            ex = json.loads(line.strip())
            # Format as instruction-following prompt
            prompt = f"### Instruction:\n{ex['instruction']}\n"
            if ex.get("input"):
                prompt += f"\n### Input:\n{ex['input']}\n"
            prompt += f"\n### Response:\n{ex['output']}"
            examples.append({"text": prompt})

    dataset = Dataset.from_list(examples)
    print(f"Loaded {len(dataset)} training examples")
    return dataset


def train():
    print(f"Loading base model: {BASE_MODEL}")
    tokenizer = AutoTokenizer.from_pretrained(BASE_MODEL)
    tokenizer.pad_token = tokenizer.eos_token

    model = AutoModelForCausalLM.from_pretrained(
        BASE_MODEL,
        torch_dtype="auto",
        device_map="auto",
    )

    # Apply LoRA
    model = get_peft_model(model, LORA_CONFIG)
    model.print_trainable_parameters()
    # Output: trainable params: ~4M || all params: 1.1B || trainable%: 0.37%

    dataset = load_dataset()

    trainer = SFTTrainer(
        model=model,
        tokenizer=tokenizer,
        train_dataset=dataset,
        dataset_text_field="text",
        max_seq_length=512,
        args=TRAINING_ARGS,
    )

    print("\nStarting training...")
    trainer.train()

    # Save just the LoRA adapter (not the full model — it's tiny: ~16MB)
    model.save_pretrained(str(OUTPUT_DIR))
    tokenizer.save_pretrained(str(OUTPUT_DIR))
    print(f"\nLoRA adapter saved to {OUTPUT_DIR}")
    print(f"Size: {sum(f.stat().st_size for f in OUTPUT_DIR.rglob('*') if f.is_file()) / 1e6:.1f} MB")


if __name__ == "__main__":
    train()
```

---

## Day 6-7: Evaluate + Compare

### Project 33.3: Compare Base vs Fine-Tuned

**File: `projects/week-33/compare_models.py`**

```python
"""
Compare base model vs LoRA fine-tuned model on domain questions.
Shows: does fine-tuning actually help for your use case?
"""
import sys
sys.path.insert(0, "..")

from pathlib import Path
from transformers import AutoModelForCausalLM, AutoTokenizer, pipeline
from peft import PeftModel

BASE_MODEL = "TinyLlama/TinyLlama-1.1B-Chat-v1.0"
ADAPTER_PATH = Path("week-33/lora_adapter")

TEST_QUESTIONS = [
    "What is deferred revenue?",
    "What is the difference between deferred and recognized revenue?",
    "How does ASC 606 affect revenue recognition?",
    "What is a performance obligation?",
    "How are contract modifications accounted for?",
]


def load_pipeline(use_lora: bool):
    tokenizer = AutoTokenizer.from_pretrained(BASE_MODEL)
    model = AutoModelForCausalLM.from_pretrained(BASE_MODEL, torch_dtype="auto", device_map="auto")

    if use_lora and ADAPTER_PATH.exists():
        model = PeftModel.from_pretrained(model, str(ADAPTER_PATH))
        model = model.merge_and_unload()   # merge adapter into base for inference speed

    return pipeline("text-generation", model=model, tokenizer=tokenizer,
                    max_new_tokens=200, do_sample=False)


def format_prompt(question: str) -> str:
    return f"### Instruction:\n{question}\n\n### Response:\n"


if __name__ == "__main__":
    print("Loading base model...")
    base_pipe = load_pipeline(use_lora=False)

    print("Loading fine-tuned model...")
    ft_pipe = load_pipeline(use_lora=True)

    print("\n" + "=" * 80)
    for q in TEST_QUESTIONS:
        prompt = format_prompt(q)
        base_out = base_pipe(prompt)[0]["generated_text"].split("### Response:\n")[-1].strip()
        ft_out = ft_pipe(prompt)[0]["generated_text"].split("### Response:\n")[-1].strip()

        print(f"\nQ: {q}")
        print(f"\n  [BASE]  {base_out[:200]}")
        print(f"\n  [FINETUNED] {ft_out[:200]}")
        print("-" * 80)
```

---

## Week 33 Checklist

```
[ ] pip install transformers peft datasets accelerate trl
[ ] Built training dataset (50+ domain-specific Q&A pairs)
[ ] Ran finetune_lora.py — LoRA adapter saved to week-33/lora_adapter/
[ ] Training loss decreased (logged every 10 steps)
[ ] compare_models.py run — fine-tuned answers use your terminology
[ ] Understand the tradeoff: fine-tuned model vs RAG
[ ] Pushed adapter + training data to GitHub (adapter is only ~16MB)
```

### Your projects folder:
```
projects/week-33/
├── build_training_data.py
├── training_data.jsonl      (50+ examples)
├── finetune_lora.py
├── compare_models.py
└── lora_adapter/            (~16MB LoRA weights)
    ├── adapter_config.json
    └── adapter_model.bin
```

### Fine-Tune vs RAG Decision Guide
```
Use RAG when:
  - Knowledge changes frequently (new docs, policies)
  - You need source citations
  - You don't have 50+ training examples

Use Fine-Tuning when:
  - Specialized vocabulary the base model doesn't know
  - Consistent output format required (JSON schema, code style)
  - High volume + need to use smaller/cheaper model
  - You have 100+ clean training examples

Use Both when:
  - Fine-tune for format/style, RAG for knowledge retrieval
  - This is the production-grade pattern at scale
```

---

## What's Next?

**Week 34:** Scale — Redis caching, async task queues with Celery, and Kubernetes basics for when your system needs to handle thousands of concurrent users.
