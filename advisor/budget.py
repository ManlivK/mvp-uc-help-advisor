"""Tiny spend tracker. Stores only a running dollar total in a local file - nothing about users."""
import json
import os
import threading
from pathlib import Path

SPEND_FILE = Path(os.environ.get("UC_SPEND_FILE", Path(__file__).resolve().parent.parent / ".spend.json"))
BUDGET_USD = 0.45
SESSION_QUESTION_LIMIT = 10

# Claude Haiku 5.5 list prices (prompts under 100K tokens), USD per token.
PRICE_IN = 0.10 / 1_000_000
PRICE_OUT = 0.50 / 1_000_000

_lock = threading.Lock()


def cost_of(input_tokens: int, output_tokens: int) -> float:
    return input_tokens * PRICE_IN + output_tokens * PRICE_OUT


def total_spent() -> float:
    try:
        return float(json.loads(SPEND_FILE.read_text())["total_usd"])
    except (FileNotFoundError, ValueError, KeyError):
        return 0.0


def budget_left() -> bool:
    return total_spent() < BUDGET_USD


def add_spend(usd: float) -> float:
    with _lock:
        total = total_spent() + usd
        SPEND_FILE.write_text(json.dumps({"total_usd": round(total, 6)}))
        return total
