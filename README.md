# Lumen

> An agentic AI coding assistant built by [Alexander Wondwossen](https://github.com/thealxlabs) (TheAlxLabs)

Lumen is a locally-running AI that writes code, runs shell commands, uses git/GitHub, and calls Conductor plugins autonomously. Fine-tuned on Qwen2.5-Coder-7B-Instruct.

---

## Quickstart

```bash
# Install Ollama
brew install ollama

# Pull Lumen
ollama pull thealxlabs/lumen

# Run it
ollama run thealxlabs/lumen "What are you?"
```

---

## What can Lumen do?

- Write, edit, and debug code (Python, TypeScript, Node.js, Bash)
- Run shell commands and verify results
- Use git and GitHub (commits, branches, PRs, Actions, secrets)
- Fix common errors (EADDRINUSE, TypeScript type errors, missing .env)
- Call Conductor plugins as tools
- Control your dev environment step-by-step

---

## Repo Structure

```
lumen/
├── training/
│   ├── train.py                  # QLoRA fine-tuning script
│   ├── generate_dataset_v2.py    # Agentic dataset generator
│   ├── config.yaml               # Training hyperparameters
│   └── requirements.txt          # Python dependencies
├── conductor-plugin/
│   └── lumen.plugin.ts           # Conductor integration
├── inference/
│   ├── Lumen.Modelfile           # Ollama Modelfile
│   └── setup.sh                  # Mac setup script
└── README.md
```

---

## Train Your Own Lumen

### Requirements
- GPU with 16GB+ VRAM (RTX 3090, A100, etc.)
- Python 3.10+
- HuggingFace account

### Steps

```bash
# 1. Clone the repo
git clone https://github.com/thealxlabs/lumen
cd lumen

# 2. Install dependencies
pip install -r training/requirements.txt

# 3. Login to HuggingFace
huggingface-cli login

# 4. Generate dataset
python training/generate_dataset_v2.py --output data/lumen_dataset.jsonl --count 500

# 5. Train
python training/train.py --config training/config.yaml
```

Training takes ~3-4 hours on an RTX 3090. The adapter will be pushed to your HuggingFace account.

---

## Run on Mac with Ollama

```bash
# Download GGUF from HuggingFace
curl -L -o ~/lumen-q4.gguf "https://huggingface.co/alxstuff/Lumen-7b-v2/resolve/main/lumen-q4.gguf"

# Import into Ollama
ollama create lumen -f inference/Lumen.Modelfile

# Run
ollama run lumen "What are you?"
```

Requires 8GB RAM minimum, 16GB recommended.

---

## Conductor Integration

Copy `conductor-plugin/lumen.plugin.ts` into your Conductor plugins directory:

```bash
cp conductor-plugin/lumen.plugin.ts ~/conductor/plugins/
conductor run lumen ping
```

---

## Model Info

| Property | Value |
|---|---|
| Base Model | Qwen/Qwen2.5-Coder-7B-Instruct |
| Fine-tuning | QLoRA (LoRA r=32, alpha=64) |
| Quantization | Q4_K_M (~4.4GB) |
| HuggingFace | [alxstuff/Lumen-7b-v2](https://huggingface.co/alxstuff/Lumen-7b-v2) |
| Ollama | [thealxlabs/lumen](https://ollama.com/thealxlabs/lumen) |

---

## Links

- 🤗 HuggingFace: [alxstuff/Lumen-7b-v2](https://huggingface.co/alxstuff/Lumen-7b-v2)
- 🦙 Ollama: [thealxlabs/lumen](https://ollama.com/thealxlabs/lumen)
- 🐙 GitHub: [thealxlabs](https://github.com/thealxlabs)

---

*Built with ❤️ by Alexander Wondwossen — TheAlxLabs, Toronto, Canada*
