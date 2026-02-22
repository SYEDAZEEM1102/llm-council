"""Configuration for the LLM Council backend."""

import os
from pathlib import Path

from dotenv import load_dotenv

# Load .env from project root
_env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(_env_path)

OPENROUTER_API_KEY: str = os.environ.get("OPENROUTER_API_KEY", "")
OPENROUTER_BASE_URL: str = "https://openrouter.ai/api/v1/chat/completions"

DEFAULT_MODELS: list[str] = [
    m.strip()
    for m in os.environ.get(
        "COUNCIL_MODELS",
        "anthropic/claude-sonnet-4-20250514,google/gemini-2.5-flash,openai/gpt-4.1,x-ai/grok-3,deepseek/deepseek-r1",
    ).split(",")
]

CHAIRMAN_MODEL: str = os.environ.get(
    "COUNCIL_CHAIRMAN", "anthropic/claude-sonnet-4-20250514"
)

DATA_DIR: Path = Path(__file__).resolve().parent.parent / "data" / "conversations"
DATA_DIR.mkdir(parents=True, exist_ok=True)

# Timeouts (seconds)
REQUEST_TIMEOUT: float = float(os.environ.get("COUNCIL_TIMEOUT", "120"))
MAX_RETRIES: int = int(os.environ.get("COUNCIL_MAX_RETRIES", "2"))
