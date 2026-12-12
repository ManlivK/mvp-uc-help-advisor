"""Rules baseline (no AI): keyword -> category -> fixed recommendation. Same output shape as the agent."""
import re
import time

from advisor.agent import LABELS, comparison_rows, plan_b
from advisor.privacy import scrub
from advisor.tools import OTHER, check_diy_safety, diy_steps, lookup_uc_service, upcoming_home_needs

# Order matters: first match wins.
KEYWORDS = [
    (OTHER, ["gas", "cylinder", "crack in wall", "crack in the wall", "wall crack", "seepage"]),
    ("pest_control", ["cockroach", "termite", "pest", "ants", "bed bug", "bedbug", "rats", "chuhe", "keede", "deemak", "mosquito"]),
    ("ac_service", [" ac ", "a.c", "air condition", "aircon", "cooling"]),
    ("appliance_repair", ["washing machine", "fridge", "refrigerator", "microwave", "purifier", " ro ", "oven", "mixer"]),
    ("sofa_carpet_cleaning", ["sofa", "carpet", "couch", "rug"]),
    ("electrician", ["switch", "socket", "wiring", "fan", "light", "bulb", "mcb", "fuse", "electric", "bijli", "inverter", "geyser", "spark", "chingari"]),
    ("plumbing", ["tap", "leak", "pipe", "drain", "sink", "flush", "toilet", "nal", "tanki", "tank", "commode", "blocked", "clog"]),
    ("carpentry", ["shelf", "door", "hinge", "drawer", "cupboard", "wardrobe", "furniture", "bed", "table", "chair", "curtain", "lock", "almirah", "frame"]),
    ("full_home_deep_cleaning", ["deep clean", "whole house", "full home", "poore ghar", "entire house", "diwali", "festival", "shifting", "move in"]),
    ("bathroom_kitchen_cleaning", ["bathroom clean", "kitchen clean", "chimney", "tiles", "clean", "safai", "grease"]),
    ("salon_at_home", ["haircut", "hair", "facial", "wax", "manicure", "pedicure", "salon", "massage", "makeup", "threading"]),
]

# Fixed table: category -> recommendation.
FIXED = {
    OTHER: "local_person",
    "pest_control": "urban_company",
    "ac_service": "urban_company",
    "appliance_repair": "urban_company",
    "sofa_carpet_cleaning": "urban_company",
    "electrician": "urban_company",
    "plumbing": "local_person",
    "carpentry": "local_person",
    "full_home_deep_cleaning": "urban_company",
    "bathroom_kitchen_cleaning": "diy",
    "salon_at_home": "urban_company",
}
# The checklist baseline uses the same table for each seasonal item.
BOOKING_WORDS = ["book ", "book a", "schedule", "send a", "send someone", "send him", "message the", "cancel my", "refund"]
VAGUE_WORDS = ["problem", "issue", "kharab", "dikkat", "not working", "something wrong"]
SPLIT = re.compile(r"(?i)\s*(?:;|\n|\balso\b|\band also\b|, and\b|\baur\b|\bplus\b)\s*")


def _one(part, has_local):
    t = " " + part.lower() + " "
    for cat, words in KEYWORDS:
        if any(w in t for w in words):
            rec = FIXED[cat]
            if rec == "local_person" and not has_local and cat != OTHER:
                rec = "urban_company"
            return cat, rec
    return "none", "cannot_help"


def advise_rules(text, lives_alone=False, comfortable_diy=False, has_local=False, city="", follow_up=None):
    started = time.perf_counter()
    clean, removed = scrub(text)
    low = clean.lower()
    tools_used = []
    base = {"tool_calls": [], "removed_personal_data": removed, "corrections": [], "cost_usd": 0.0,
            "combined_plan": "", "home_visit_tips": None, "follow_up_question": ""}
    if not follow_up and len(low.split()) <= 3 and any(w in low for w in VAGUE_WORDS):
        return {**base, "type": "follow_up", "follow_up_question": "Can you describe what is happening?", "needs": [],
                "tools_used": ["ask_follow_up"], "seconds": time.perf_counter() - started}
    parts = [p for p in SPLIT.split(clean) if p and len(p.split()) >= 2] or [clean]
    needs = []
    for part in parts[:3]:
        if any(w in " " + part.lower() + " " for w in BOOKING_WORDS):
            cat, rec = "none", "cannot_help"
        else:
            cat, rec = _one(part, has_local)
        safety = None
        if rec != "cannot_help":
            tools_used.append("check_diy_safety")
            safety = check_diy_safety(part, [], cat)
            if rec == "diy" and not safety["safe_for_diy"]:
                rec = "urban_company"
        n = {"need": part[:40], "recommendation": rec, "raw_recommendation": rec, "category": cat,
             "reason": f"Rule: '{cat}' jobs -> {rec}.", "why_not": {"diy": "", "local_person": "", "urban_company": ""},
             "next_steps": [], "comparison": {}, "uc_included_mentioned": [], "label": LABELS[rec],
             "diy_steps": diy_steps(part, cat, True).get("steps") if rec == "diy" else None,
             "uc_facts": lookup_uc_service(cat) if rec == "urban_company" else None,
             "plan_b": plan_b(rec, cat)}
        n["comparison_rows"] = comparison_rows(n, safety) if rec != "cannot_help" else None
        needs.append(n)
    # Drop duplicate needs that a naive split produced (e.g. "and" inside one job).
    if len(needs) > 1 and len({n["category"] for n in needs}) == 1:
        needs = needs[:1]
    return {**base, "type": "answer", "needs": needs, "tools_used": tools_used, "seconds": time.perf_counter() - started}


def rules_checklist(month, home_facts, has_local=False):
    started = time.perf_counter()
    items = upcoming_home_needs(month, home_facts)["items"]
    out = []
    for it in items:
        rec = FIXED.get(it["category"], "urban_company")
        if rec == "local_person" and not has_local:
            rec = "urban_company"
        out.append({**it, "recommendation": rec, "line": f"Rule: {rec}.", "plan_b": plan_b(rec, it["category"])})
    ids = [i["item_id"] for i in items]
    return {"items": out, "raw_item_ids": ids, "rule_item_ids": ids, "tool_calls": [],
            "tools_used": ["upcoming_home_needs"], "corrections": [], "cost_usd": 0.0, "seconds": time.perf_counter() - started}
