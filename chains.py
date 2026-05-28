from langchain_openai import ChatOpenAI
from langchain_groq import ChatGroq
from langchain_core.output_parsers import StrOutputParser, JsonOutputParser
from prompts import (bug_prompt, security_prompt, complexity_prompt,
                     refactor_improvements_prompt, refactor_code_prompt)
from langchain_core.runnables import RunnableParallel, RunnableLambda
from langchain_core.utils.json import parse_json_markdown
from langchain_core.runnables import RunnableConfig
from model_config import get_config, TASK_TEMPERATURES

import re
import json

# ── Available models ──────────────────────────────────────────
# Source: https://console.groq.com/docs/models (verified May 2026)

OPENAI_MODELS = [
    "gpt-4o",
    "gpt-4-turbo",
]

GROQ_MODELS = [
    "llama-3.3-70b-versatile",   # Best quality free model (production)
    "llama-3.1-8b-instant",      # Fastest, lightest (production)
    "openai/gpt-oss-120b",       # OpenAI open-weight on Groq (production)
    "qwen/qwen3-32b",            # Alibaba Qwen3 32B (preview)
    "meta-llama/llama-4-scout-17b-16e-instruct",  # Llama 4 Scout (preview)
]

ALL_MODELS = OPENAI_MODELS + GROQ_MODELS


# ── Model factory ─────────────────────────────────────────────
def get_llm(model_id: str, task: str):
    """
    Builds the right LLM with the right temperature for the task.
    All model knowledge lives in model_config — chains.py just asks.
    """
    config = get_config(model_id)
    temperature = TASK_TEMPERATURES.get(task, 0.2)

    if config.provider == "openai":
        return ChatOpenAI(model=config.model_id, temperature=temperature)
    elif config.provider == "groq":
        return ChatGroq(model=config.model_id, temperature=temperature)



# ── Safe JSON parser ──────────────────────────────────────────
def _make_safe_parser(section: str):
    def parse(text: str) -> dict:
        try:
            return parse_json_markdown(text)
        except Exception:
            return {
                "error": f"'{section}' returned malformed JSON.",
                "raw": text,
                "severity": 0,
            }
    return StrOutputParser() | RunnableLambda(parse)


# ── Chain builder ─────────────────────────────────────────────
def build_review_chain(model_id: str):
    parser     = JsonOutputParser()
    str_parser = StrOutputParser()

    bug_chain        = bug_prompt                    | get_llm(model_id, "bugs")       | parser
    security_chain   = security_prompt               | get_llm(model_id, "security")   | parser
    complexity_chain = complexity_prompt             | get_llm(model_id, "complexity") | parser

    # Refactor split into two parallel calls — no more code-in-JSON
    improvements_chain = refactor_improvements_prompt | get_llm(model_id, "refactor") | parser
    code_chain         = refactor_code_prompt         | get_llm(model_id, "refactor") | str_parser

    refactor_chain = RunnableParallel({
        "improvements": improvements_chain,
        "code":         code_chain,
    })

    # Merge the two refactor results into one dict
    def merge_refactor(x):
        return {
            "improvements_made": x["improvements"].get("improvements_made", []),
            "refactored_code":   x["code"].strip()
        }

    full_refactor_chain = refactor_chain | merge_refactor

    return RunnableParallel({
        "bugs":       bug_chain,
        "security":   security_chain,
        "complexity": complexity_chain,
        "refactor":   full_refactor_chain,
    })

def parse_refactor_safely(raw: str) -> dict:
    """
    Attempts multiple strategies to extract refactor output.
    Models struggle with code nested inside JSON strings.
    """
    # Strategy 1 — normal parse (works most of the time)
    try:
        return json.loads(raw)
    except Exception:
        pass

    # Strategy 2 — extract fields with regex as last resort
    try:
        improvements = re.findall(r'"([^"]+)"', 
                        re.search(r'"improvements_made"\s*:\s*\[([^\]]+)\]', 
                        raw).group(1))
        code_match = re.search(r'"refactored_code"\s*:\s*"([\s\S]+?)"\s*\}', raw)
        refactored = code_match.group(1).encode().decode('unicode_escape') \
                     if code_match else "Could not extract refactored code."
        return {
            "improvements_made": improvements,
            "refactored_code": refactored
        }
    except Exception:
        pass

    # Strategy 3 — return raw so it's never silently lost
    return {
        "improvements_made": ["Parser could not extract improvements"],
        "refactored_code": raw
    }

# ── Safe result validator ─────────────────────────────────────
def validate_results(result: dict) -> dict:
    expected = {
        "bugs":       ["severity", "bugs", "suggestion"],
        "security":   ["severity", "vulnerabilities", "suggestion"],
        "complexity": ["severity", "time_complexity", "space_complexity"],
        "refactor":   ["improvements_made", "refactored_code"],
    }
    validated = {}
    for section, required_fields in expected.items():
        section_data = result.get(section, {})
        if isinstance(section_data, dict) and all(
            f in section_data for f in required_fields
        ):
            validated[section] = section_data
        else:
            validated[section] = {
                "error": f"'{section}' did not return a valid response.",
                "raw": str(section_data),
                "severity": 0,
            }
    return validated


# ── Main entry point ──────────────────────────────────────────


def run_review(code: str, language: str, model_id: str) -> dict:
    chain = build_review_chain(model_id)

    # RunnableConfig adds metadata to every LangSmith trace
    config = RunnableConfig(
        run_name="CodeSage Review",
        tags=["codesage", language.lower(), model_id],
        metadata={
            "language":  language,
            "model_id":  model_id,
            "code_length": len(code),
        }
    )

    raw_result = chain.invoke(
        {"code": code, "language": language},
        config=config
    )

    return validate_results(raw_result)