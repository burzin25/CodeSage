<div align="center">

# ⚗️ CodeSage

### AI-powered code review — bugs, security, complexity, and refactoring in one shot.

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white)
![LangChain](https://img.shields.io/badge/LangChain-0.3.25-1C3C3C?style=flat-square&logo=chainlink&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.45-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)
![Groq](https://img.shields.io/badge/Groq-Free_Models-F55036?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-22c55e?style=flat-square)

Paste any code snippet → get four parallel expert analyses powered by your choice of OpenAI or free Groq-hosted models.

</div>

---

## ✨ Features

| | Feature | Description |
|---|---|---|
| 🐛 | **Bug Detection** | Logic errors, type mismatches, and runtime risks with severity scoring |
| 🔒 | **Security Audit** | SQL injection, hardcoded secrets, and insecure patterns |
| 📈 | **Complexity Analysis** | Big-O time/space complexity and readability score |
| ✂️ | **Refactor Suggestions** | Clean rewrite with a list of specific improvements made |
| ⚡ | **Parallel Execution** | All 4 analyses run simultaneously — ~4× faster than sequential |
| 🔀 | **Model Switching** | Swap between GPT-4o and Llama/Qwen/GPT-OSS with one click |
| 🔍 | **LangSmith Tracing** | Every run traced, tagged by model and language |
| 🛡️ | **Graceful Errors** | API key validation, rate limit detection, model deprecation messages |

---

## 🖥️ Demo

![CodeSage Screenshot](assets/screenshot1.png)

> *Reviewing Python code with Llama 3.3 70B via Groq (free)*

---

## 🚀 Quick Start

> **Prerequisites:** Python 3.10+, a free [Groq API key](https://console.groq.com/keys)

```bash
# 1. Clone & enter the repo
git clone https://github.com/yourusername/codesage.git && cd codesage

# 2. Create a virtual environment
python -m venv venv && .\venv\Scripts\Activate.ps1   # Windows
# python -m venv venv && source venv/bin/activate    # macOS/Linux

# 3. Install dependencies
pip install -r requirements.txt

# 4. Add your keys (see .env setup below)

# 5. Launch
streamlit run app.py
```

---

## 🔑 Environment Setup

Create a `.env` file in the project root:

```env
# Free models — Groq (no credit card needed)
GROQ_API_KEY=gsk_...

# Paid models — OpenAI (optional)
OPENAI_API_KEY=sk-...

# Observability — LangSmith (free tier)
LANGCHAIN_API_KEY=ls__...
LANGCHAIN_TRACING_V2=true
LANGCHAIN_PROJECT=CodeSage
```

Get your keys here:

| Service | Link | Cost |
|---|---|---|
| Groq | [console.groq.com/keys](https://console.groq.com/keys) | Free |
| OpenAI | [platform.openai.com/api-keys](https://platform.openai.com/api-keys) | Paid |
| LangSmith | [smith.langchain.com](https://smith.langchain.com) | Free tier |

---

## 🤖 Supported Models

| Model | Provider | Cost | Best For |
|---|---|---|---|
| `gpt-4o` | OpenAI | 💳 Paid | Highest accuracy |
| `gpt-4-turbo` | OpenAI | 💳 Paid | Faster than GPT-4o |
| `llama-3.3-70b-versatile` | Groq | 🟢 **Free** | Best free all-rounder |
| `llama-3.1-8b-instant` | Groq | 🟢 **Free** | Fastest responses |
| `openai/gpt-oss-120b` | Groq | 🟢 **Free** | Highest quality free |
| `qwen/qwen3-32b` | Groq | 🟢 **Free** | Strong reasoning |

---

## 🏗️ Architecture

```
User Input (code + language)
          │
          ▼
   build_review_chain()
          │
          ▼
┌─────────────────────────────────────┐
│           RunnableParallel          │
│                                     │
│  ┌───────────┐   ┌──────────────┐  │
│  │   Bugs    │   │   Security   │  │
│  │  temp=0.1 │   │  temp=0.1    │  │
│  └───────────┘   └──────────────┘  │
│  ┌───────────┐   ┌──────────────┐  │
│  │Complexity │   │   Refactor   │  │
│  │  temp=0.2 │   │  temp=0.4    │  │
│  └───────────┘   └──────────────┘  │
└─────────────────────────────────────┘
          │
          ▼
   validate_results()
          │
          ▼
   Streamlit UI (tabbed dashboard)
```

Each chain uses a **task-specific temperature** — lower for deterministic analysis (bugs, security), higher for creative rewriting (refactor).

---

## 🔬 How It Works

### Structured JSON Outputs

Each chain returns a typed schema — not raw text — enabling severity badges, metric cards, and structured rendering.

```python
# Example: Bug chain response
{
  "severity": 9,
  "bugs_found": 2,
  "bugs": ["SQL injection on line 3", "Hardcoded password"],
  "suggestion": "Use parameterized queries"
}
```

### Per-Task Temperature Tuning

```python
TASK_TEMPERATURES = {
    "bugs":       0.1,   # deterministic — precision matters
    "security":   0.1,   # deterministic — consistency matters
    "complexity": 0.2,   # slight flexibility for interpretation
    "refactor":   0.4,   # creative rewriting benefits from variety
}
```

### Provider Abstraction

Swapping providers is a single config change — chain logic never changes:

```python
def get_llm(model_id: str, task: str):
    config = get_config(model_id)           # looks up ModelConfig
    temperature = TASK_TEMPERATURES[task]
    if config.provider == "openai":
        return ChatOpenAI(model=config.model_id, temperature=temperature)
    elif config.provider == "groq":
        return ChatGroq(model=config.model_id, temperature=temperature)
```

---

## 📡 LangSmith Observability

Every review is traced in LangSmith with tags and metadata:

```python
config = RunnableConfig(
    run_name="CodeSage Review",
    tags=["codesage", language.lower(), model_id],
    metadata={"language": language, "model_id": model_id, "code_length": len(code)}
)
```

View traces at [smith.langchain.com](https://smith.langchain.com) → Project: `CodeSage`

---

## 🗂️ Project Structure

```
CodeSage/
├── app.py              # Streamlit UI — layout, sidebar, results dashboard
├── chains.py           # Parallel chain engine — model factory, RunnableParallel
├── prompts.py          # Expert prompt templates with structured JSON schemas
├── model_config.py     # Model registry, provider abstraction, temperature config
├── requirements.txt    # Pinned dependencies
├── .env                # API keys (never commit this)
├── .gitignore
└── README.md
```

---

## 🧰 Tech Stack

| Layer | Technology |
|---|---|
| UI | [Streamlit](https://streamlit.io) + [streamlit-ace](https://github.com/okld/streamlit-ace) |
| LLM Orchestration | [LangChain](https://langchain.com) 0.3.x |
| Parallel Execution | `RunnableParallel` (LangChain Core) |
| Free Models | [Groq](https://groq.com) — Llama, Qwen, GPT-OSS |
| Paid Models | [OpenAI](https://openai.com) — GPT-4o, GPT-4 Turbo |
| Observability | [LangSmith](https://smith.langchain.com) |
| Env Management | `python-dotenv` |

---

## 🛣️ Roadmap

- [ ] GitHub URL input — review code directly from a repo link
- [ ] History tab — persist past reviews in session
- [ ] Export as PDF report
- [ ] File upload support (`.py`, `.js`, `.ts`)
- [ ] Line-by-line diff view (original vs refactored)
- [ ] Dockerfile for one-command deployment

---

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.

---

<div align="center">
  Built with ⚗️ &nbsp;
  <a href="https://langchain.com">LangChain</a> ·
  <a href="https://streamlit.io">Streamlit</a> ·
  <a href="https://groq.com">Groq</a>
</div>
