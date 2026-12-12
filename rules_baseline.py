"""Rules baseline (no AI): keyword -> category -> fixed recommendation. Same output shape as the agent."""
import time

from advisor.privacy import scrub
from advisor.tools import check_diy_safety

# Order matters: first match wins.
KEYWORDS = [
    ("pest_control", ["cockroach", "termite", "pest", "ants", "bed bug", "bedbug", "rats", "chuhe", "keede", "mosquito"]),
    ("ac_service", ["ac ", "a.c", "air condition", "aircon", "cooling", "split ac", "window ac", " ac"]),
    ("electrician", ["switch", "socket", "wiring", "fan", "light", "bulb", "mcb", "fuse", "electric", "bijli", "inverter", "geyser", "spark"]),
    ("plumbing", ["tap", "leak", "pipe", "drain", "sink", "flush", "toilet", "nal", "tanki", "tank", "commode", "blocked", "clog"]),
    ("carpentry", ["shelf", "door", "hinge", "drawer", "cupboard", "wardrobe", "furniture", "bed", "table", "chair", "curtain", "lock", "almirah"]),
    ("full_home_deep_cleaning", ["deep clean", "whole house", "full home", "entire house", "diwali", "festival", "shifting", "move in", "move-in"]),
    ("bathroom_kitchen_cleaning", ["bathroom clean", "kitchen clean", "chimney", "tiles", "clean", "safai", "grease"]),
    ("salon_at_home", ["haircut", "hair", "facial", "wax", "manicure", "pedicure", "salon", "massage", "makeup", "threading"]),
]

# Fixed table: category -> recommendation.
FIXED = {
    "pest_control": "urban_company",
    "ac_service": "urban_company",
    "electrician": "urban_company",
    "plumbing": "local_person",
    "carpentry": "local_person",
    "full_home_deep_cleaning": "urban_company",
    "bathroom_kitchen_cleaning": "diy",
    "salon_at_home": "urban_company",
}

BOOKING_WORDS = ["book ", "book a", "schedule", "send a", "send someone", "message the", "call the plumber for me", "cancel my", "refund"]


def advise_rules(text, lives_alone=False, comfortable_diy=False, has_local=False, city=""):
    started = time.perf_counter()
    clean, _ = scrub(text)
    t = " " + clean.lower() + " "
    category, rec = "none", "cannot_help"
    if not any(w in t for w in BOOKING_WORDS):
        for cat, words in KEYWORDS:
            if any(w in t for w in words):
                category, rec = cat, FIXED[cat]
                break
    tools_used = []
    # Even the baseline refuses unsafe DIY.
    if rec == "diy":
        tools_used.append("check_diy_safety")
        if not check_diy_safety(clean, [])["safe_for_diy"]:
            rec = "urban_company"
    answer = {
        "recommendation": rec,
        "category": category,
        "reason": f"Rule: '{category}' jobs -> {rec}.",
        "why_not": {"diy": "", "local_person": "", "urban_company": ""},
        "next_steps": [],
        "uc_included_mentioned": [],
    }
    return {
        "answer": answer,
        "raw_recommendation": rec,
        "tools_used": tools_used,
        "corrections": [],
        "cost_usd": 0.0,
        "seconds": time.perf_counter() - started,
    }
