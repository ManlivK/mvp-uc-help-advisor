"""The four tools the AI agent can call. Plain Python, no network access."""
import json
import re
from pathlib import Path

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "uc_services.json"

CATEGORIES = [
    "bathroom_kitchen_cleaning",
    "full_home_deep_cleaning",
    "plumbing",
    "electrician",
    "carpentry",
    "ac_service",
    "pest_control",
    "salon_at_home",
]

RISK_FACTORS = [
    "electrical_wiring",
    "gas",
    "height",
    "structural",
    "water_main",
    "none",
]

# Words in the task text that make DIY unsafe, even if the model forgot to flag them.
UNSAFE_KEYWORDS = {
    "electrical_wiring": [
        "wiring", "wire", "socket", "switchboard", "switch board", "mcb", "fuse",
        "short circuit", "sparking", "spark", "shock", "inverter", "geyser",
        "earthing", "meter", "current aa", "current lag", "chingari", "naya point", "new point",
        "light point", "install a fan", "fan installed", "fan installation", "install the fan",
    ],
    "gas": ["gas", "cylinder", "lpg", "pipeline gas", "png", "burner smell", "gas leak", "refill"],
    "height": [
        "ceiling", "ladder", "roof", "terrace", "outside window", "high wall",
        "chandelier", "water tank", "tanki", "exterior", "balcony grill", "first floor outside",
    ],
    "structural": [
        "crack in wall", "wall crack", "beam", "pillar", "load bearing", "load-bearing",
        "seepage", "break wall", "remove wall", "foundation", "slab", "ceiling crack",
    ],
    "water_main": ["main line", "main pipe", "water main", "main valve", "pipe burst", "burst pipe"],
}

RISK_REASONS = {
    "electrical_wiring": "Electrical work beyond changing a bulb can cause shocks or fires. A qualified electrician should do it.",
    "gas": "Gas leaks and gas fittings can cause fires or explosions. Only a trained professional or your gas supplier should handle them.",
    "height": "Working at height (ceilings, ladders, outside windows, tanks) causes serious falls. Get someone with the right equipment.",
    "structural": "Cracks, walls, beams and slabs can affect the safety of the building. An expert needs to look at it.",
    "water_main": "Work on the main water line can flood your home or your neighbours'. A plumber should do it.",
}


def _load_services():
    with open(DATA_FILE, encoding="utf-8") as f:
        return {s["category"]: s for s in json.load(f)["services"]}


def check_diy_safety(task: str, risk_factors: list) -> dict:
    """Rule-based safety check. The model's risk flags AND our own keyword scan both count."""
    found = {r for r in (risk_factors or []) if r in RISK_REASONS}
    text = (task or "").lower()
    for risk, words in UNSAFE_KEYWORDS.items():
        if any(re.search(r"\b" + re.escape(w) + r"\b", text) for w in words):
            found.add(risk)
    if found:
        ordered = [r for r in RISK_REASONS if r in found]
        return {
            "safe_for_diy": False,
            "risks_found": ordered,
            "reason": " ".join(RISK_REASONS[r] for r in ordered),
        }
    return {
        "safe_for_diy": True,
        "risks_found": [],
        "reason": "No electrical, gas, height, structural or water-main risk found. Simple DIY is reasonable if you feel comfortable; stop if anything looks worse than expected.",
    }


def lookup_uc_service(category: str) -> dict:
    services = _load_services()
    s = services.get(category)
    if not s:
        return {"found": False, "message": f"No summary for '{category}'. Known categories: {', '.join(CATEGORIES)}"}
    return {
        "found": True,
        "category": s["category"],
        "label": s["label"],
        "usually_included": s["usually_included"],
        "common_exclusions": s["common_exclusions"],
        "public_safety_points": s["public_safety_points"],
        "official_url": s["official_url"],
        "checked_on": s["checked_on"],
        "price_note": "Prices are not stored here. Tell the customer to check the current price on the official page.",
    }


def local_person_checklist(category: str) -> dict:
    extra = {
        "plumbing": "Will you bring the parts, or should I buy them? Which brand?",
        "electrician": "Will you switch off the main power before working?",
        "carpentry": "Do you bring your own drill and fittings (screws, wall plugs)?",
        "ac_service": "Is gas refilling included, or only cleaning?",
        "pest_control": "Which chemical will you use, and how long should we stay out of the room?",
        "bathroom_kitchen_cleaning": "Which cleaning products will you use? Are they safe on my tiles?",
        "full_home_deep_cleaning": "How many people will come, and which rooms are included?",
        "salon_at_home": "Do you use fresh or single-use items for each customer?",
    }
    questions = [
        "What exactly is included in the job, and what is not?",
        "What is the total price, agreed before you start? Any extra charges?",
        "If the problem comes back, will you fix it again for free? For how long?",
        extra.get(category, "Who buys the materials, and are they included in the price?"),
        "How long will the job take, and when can you come?",
    ]
    return {"category": category, "questions_to_ask": questions}


def home_visit_safety(lives_alone: bool) -> dict:
    tips = [
        "Confirm the visit time and the person's name before they arrive.",
        "Keep valuables, cash and documents out of sight.",
        "Stay in the house during the visit and keep your phone with you.",
    ]
    if lives_alone:
        tips = [
            "Tell a friend or family member who is coming and when; consider asking them to be there or to call during the visit.",
            "Prefer daytime visits.",
        ] + tips
    services = _load_services()
    uc_points = sorted({p for s in services.values() for p in s["public_safety_points"]})
    return {
        "general_tips": tips,
        "urban_company_public_safety_points": uc_points,
        "note": "Urban Company points are summaries of what the company states publicly; check the official page.",
    }


TOOL_FUNCTIONS = {
    "check_diy_safety": lambda i: check_diy_safety(i.get("task", ""), i.get("risk_factors", [])),
    "lookup_uc_service": lambda i: lookup_uc_service(i.get("category", "")),
    "local_person_checklist": lambda i: local_person_checklist(i.get("category", "")),
    "home_visit_safety": lambda i: home_visit_safety(bool(i.get("lives_alone", False))),
}

TOOL_SCHEMAS = [
    {
        "name": "check_diy_safety",
        "description": "Rule-based check of whether a home task is safe for an ordinary person to do themselves. ALWAYS call this before recommending do-it-yourself. Returns safe_for_diy (true/false) and a reason.",
        "input_schema": {
            "type": "object",
            "properties": {
                "task": {"type": "string", "description": "Short description of the task, in English."},
                "risk_factors": {
                    "type": "array",
                    "items": {"type": "string", "enum": RISK_FACTORS},
                    "description": "Any risks you see. Use 'none' if there are none.",
                },
            },
            "required": ["task", "risk_factors"],
            "additionalProperties": False,
        },
        "strict": True,
    },
    {
        "name": "lookup_uc_service",
        "description": "Reads our manually written summary of an Urban Company service category: what is usually included, common exclusions, publicly stated safety points, official page link, and the date it was checked. Call this before recommending Urban Company, and use only these facts about Urban Company.",
        "input_schema": {
            "type": "object",
            "properties": {"category": {"type": "string", "enum": CATEGORIES}},
            "required": ["category"],
            "additionalProperties": False,
        },
        "strict": True,
    },
    {
        "name": "local_person_checklist",
        "description": "Returns 5 questions the customer should ask a local worker before hiring them. Call this before recommending a local person.",
        "input_schema": {
            "type": "object",
            "properties": {"category": {"type": "string", "enum": CATEGORIES}},
            "required": ["category"],
            "additionalProperties": False,
        },
        "strict": True,
    },
    {
        "name": "home_visit_safety",
        "description": "General safety tips for letting someone into your home, plus the safety points Urban Company states publicly. Call this when the customer lives alone or mentions feeling unsafe about a visitor.",
        "input_schema": {
            "type": "object",
            "properties": {"lives_alone": {"type": "boolean"}},
            "required": ["lives_alone"],
            "additionalProperties": False,
        },
        "strict": True,
    },
]
