from dataclasses import dataclass
from typing import Literal

# ── Provider type ─────────────────────────────────────────────
Provider = Literal["openai", "groq"]

# ── Per-task temperature config ───────────────────────────────
TASK_TEMPERATURES = {
    "bugs":       0.1,  # Low — you want deterministic, precise bug detection
    "security":   0.1,  # Low — security analysis must be consistent
    "complexity": 0.2,  # Slightly higher — some interpretation needed
    "refactor":   0.4,  # Higher — creative rewriting benefits from variety
}

@dataclass
class ModelConfig:
    """
    A single object that describes everything about a model choice.
    The UI builds this, the chain consumes it. Nothing else needs
    to know about providers, API keys, or temperature logic.
    """
    model_id:    str
    provider:    Provider
    display_name: str
    is_free:     bool
    best_for:    str   # shown as a tooltip in the UI later

# ── Model registry ────────────────────────────────────────────
# Single source of truth — add/remove models here only
MODEL_REGISTRY: list[ModelConfig] = [

    # OpenAI (paid)
    ModelConfig(
        model_id="gpt-4o",
        provider="openai",
        display_name="GPT-4o",
        is_free=False,
        best_for="Highest accuracy, best for complex code"
    ),
    ModelConfig(
        model_id="gpt-4-turbo",
        provider="openai",
        display_name="GPT-4 Turbo",
        is_free=False,
        best_for="Faster than GPT-4o, slightly lower accuracy"
    ),

    # Groq (free)
    ModelConfig(
        model_id="llama-3.3-70b-versatile",
        provider="groq",
        display_name="Llama 3.3 70B",
        is_free=True,
        best_for="Best free model, great all-rounder"
    ),
    ModelConfig(
        model_id="llama-3.1-8b-instant",
        provider="groq",
        display_name="Llama 3.1 8B",
        is_free=True,
        best_for="Fastest responses, good for quick reviews"
    ),
    ModelConfig(
        model_id="openai/gpt-oss-120b",
        provider="groq",
        display_name="GPT-OSS 120B (Groq)",
        is_free=True,
        best_for="Highest quality free model, 120B parameters"
    ),
    ModelConfig(
        model_id="qwen/qwen3-32b",
        provider="groq",
        display_name="Qwen3 32B",
        is_free=True,
        best_for="Strong reasoning and code understanding"
    ),
]

# ── Helpers the UI and chains will use ────────────────────────
def get_config(model_id: str) -> ModelConfig:
    """Look up a ModelConfig by model_id. Raises if not found."""
    for m in MODEL_REGISTRY:
        if m.model_id == model_id:
            return m
    raise ValueError(f"Model '{model_id}' not found in registry.")

def free_models() -> list[ModelConfig]:
    return [m for m in MODEL_REGISTRY if m.is_free]

def paid_models() -> list[ModelConfig]:
    return [m for m in MODEL_REGISTRY if not m.is_free]

def display_names() -> dict[str, str]:
    """Returns {model_id: display_name} for Streamlit dropdowns."""
    return {m.model_id: m.display_name for m in MODEL_REGISTRY}