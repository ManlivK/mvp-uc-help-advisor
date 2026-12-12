"""Anonymous counters only: no text, no IDs, no timestamps per user. Stored in a small local file."""
import json
import os
import threading
from pathlib import Path

STATS_FILE = Path(os.environ.get("UC_STATS_FILE", Path(__file__).resolve().parent.parent / ".stats.json"))
KEYS = [
    "answers_given", "rec_diy", "rec_local_person", "rec_urban_company", "rec_cannot_help", "follow_up_asked",
    "plan_b_shown", "checklist_used", "helpful", "felt_pushy",
    "inspection_shown", "inspection_clicks", "guarantees_views", "home_plan_downloads",
]
_lock = threading.Lock()


def read() -> dict:
    try:
        data = json.loads(STATS_FILE.read_text())
    except (FileNotFoundError, ValueError):
        data = {}
    return {k: int(data.get(k, 0)) for k in KEYS}


def bump(*keys: str) -> None:
    with _lock:
        data = read()
        for k in keys:
            if k in data:
                data[k] += 1
        try:
            STATS_FILE.write_text(json.dumps(data))
        except OSError:
            pass  # counting must never break the app
