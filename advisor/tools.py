"""The tools the AI agent can call. Plain Python rules, no network access."""
import json
import re
from functools import lru_cache
from pathlib import Path

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "uc_services.json"

CATEGORIES = [
    "bathroom_kitchen_cleaning",
    "full_home_deep_cleaning",
    "sofa_carpet_cleaning",
    "plumbing",
    "electrician",
    "carpentry",
    "ac_service",
    "appliance_repair",
    "pest_control",
    "salon_at_home",
]
OTHER = "other"  # a home job none of the categories covers (e.g. gas, wall cracks)

RISK_FACTORS = ["electrical_wiring", "gas", "height", "structural", "water_main", "chemicals", "none"]

# Words in the customer's own text that make DIY unsafe, even if the model forgot to flag them.
UNSAFE_KEYWORDS = {
    "electrical_wiring": [
        "wiring", "rewire", "rewiring", "wire", "wires", "socket", "switchboard", "switch board", "mcb", "fuse box",
        "short circuit", "sparking", "sparks", "spark", "shock", "inverter", "geyser", "earthing", "meter",
        "current aa", "current lag", "chingari", "naya point", "new point", "light point",
        "install a fan", "fan installed", "fan installation", "install the fan", "fan fitting",
    ],
    "gas": ["gas", "cylinder", "lpg", "png", "burner smell", "gas leak", "refill"],
    "height": [
        "ceiling", "ladder", "roof", "terrace", "outside window", "high wall", "chandelier",
        "water tank", "tanki", "exterior", "balcony grill", "first floor outside", "split ac",
    ],
    "structural": [
        "crack in wall", "crack in the wall", "wall crack", "beam", "pillar", "load bearing", "load-bearing",
        "seepage", "break wall", "remove wall", "foundation", "slab", "ceiling crack",
    ],
    "water_main": ["main line", "main pipe", "water main", "main valve", "pipe burst", "burst pipe"],
    "chemicals": [
        "pest", "pests", "pesticide", "insecticide", "termite", "termites", "fumigate", "fumigation",
        "bed bug", "bed bugs", "bedbug", "bedbugs", "cockroach", "cockroaches", "rat poison", "acid",
        "keede", "deemak", "khatmal",
    ],
}

RISK_REASONS = {
    "electrical_wiring": "Electrical work beyond changing a bulb can cause shocks or fires. A qualified electrician should do it.",
    "gas": "Gas leaks and gas fittings can cause fires or explosions. Only your gas supplier's technician should handle them.",
    "height": "Working at height (ceilings, ladders, outside windows, tanks, wall-mounted ACs) causes serious falls. Get someone with the right equipment.",
    "structural": "Cracks, walls, beams and slabs can affect the safety of the building. An expert needs to look at it.",
    "water_main": "Work on the main water line can flood your home or your neighbours'. A plumber should do it.",
    "chemicals": "Pest control and strong chemicals can harm people, children and pets if used wrongly. Trained people should handle them.",
}

# Categories that are never DIY, whatever the wording.
NEVER_DIY_CATEGORIES = {"pest_control": "chemicals"}

# ---------- DIY step library (only shown for tasks that passed the safety check) ----------
DIY_LIBRARY = [
    (["plunger", "slow drain", "draining slowly", "blocked sink", "sink blocked", "clog", "pani nahi ja", "drain"], [
        "Remove anything visible from the drain opening (hair, food bits).",
        "Fill the sink with a little water so the plunger cup is covered.",
        "Press the plunger firmly over the drain and pump it up and down 10–15 times.",
        "Run hot (not boiling) water for a minute to check it flows.",
        "If it is still blocked after 2–3 tries, stop. Don't use strong drain chemicals.",
    ]),
    (["washer", "dripping", "drip", "leaking tap", "tap leak", "nal leak", "tap is leaking", "tap leaking"], [
        "Turn off the small valve under the sink or behind the toilet for that tap.",
        "Open the tap to let the remaining water out, and put a cloth in the sink.",
        "Unscrew the tap handle and take out the old washer or cartridge. Take it to a hardware shop to match it.",
        "Fit the new washer, reassemble the tap, and turn the valve back on slowly.",
        "If it still drips or the valve won't turn, stop and call for help.",
    ]),
    (["flush", "toilet running", "cistern"], [
        "Lift the cistern lid and look at the float and the rubber flap.",
        "If the float sits too high, bend or adjust it down a little so water stops below the overflow pipe.",
        "If the flap is not sealing, clean it or replace it with a matching one from a hardware shop.",
        "Flush a few times to check it stops running.",
    ]),
    (["hinge", "loose screw", "tighten", "wobble", "wobbling", "handle"], [
        "Find the loose screw or fitting and use the right size screwdriver.",
        "Tighten it firmly, but don't over-tighten or the wood can split.",
        "If the screw just spins, put a wooden toothpick with a little glue in the hole, let it dry, then screw back in.",
        "Check the door, drawer or furniture now moves smoothly.",
    ]),
    (["bulb", "lamp"], [
        "Switch off the lamp and unplug it. Let the old bulb cool for a few minutes.",
        "Remove the old bulb (twist or push-and-twist, depending on the holder).",
        "Fit a new bulb with the same base type and the same or lower wattage.",
        "Plug in and switch on. If it still doesn't work, the lamp may need repair; don't open the wiring.",
    ]),
    (["lock", "key"], [
        "Put a little graphite powder or dry lock lubricant into the keyhole (not oil).",
        "Insert the key and gently turn it back and forth a few times.",
        "If the key is bent or worn, get a new copy made.",
        "If it still won't turn, stop; forcing it can break the key inside.",
    ]),
    (["grease", "tiles", "stain", "clean", "safai", "dust"], [
        "Open a window for fresh air.",
        "Mix warm water with a little dish soap, or use a mild kitchen cleaner.",
        "Wipe with a soft cloth or sponge; leave tough grease for 5 minutes, then wipe again.",
        "Rinse with clean water and dry the surface.",
        "Don't mix cleaning products, and avoid acid cleaners.",
    ]),
    (["frame", "hook", "hang", "poster", "mirror"], [
        "Choose a hook rated for more than the item's weight (adhesive hooks for light frames).",
        "Clean the wall spot with a dry cloth so the hook sticks or sits well.",
        "Mark the height at eye level, then fix the hook following the pack instructions.",
        "Hang the item and check it is level and secure.",
    ]),
    (["shelf", "drill", "curtain rod"], [
        "Check the wall for hidden pipes or wires: avoid areas directly above or below switches and taps.",
        "Mark the bracket positions with a pencil and a level.",
        "Drill with the right bit, use wall plugs, and wear eye protection.",
        "Screw the brackets in firmly and fit the shelf. Test it with a light load first.",
    ]),
]
GENERIC_DIY = [
    "Read any instructions for the item first and gather simple tools.",
    "Work slowly in good light, with the power off if anything electric is nearby.",
    "Stop if anything looks worse than expected or needs force.",
]

# ---------- Upcoming home needs (seasonal rules) ----------
UPCOMING_ITEMS = {
    "ac_service_before_summer": {"title": "AC service before summer", "category": "ac_service",
                                 "months": [3, 4], "needs": "has_ac"},
    "purifier_filter_check": {"title": "Water purifier filter check (usually yearly)", "category": "appliance_repair",
                              "months": list(range(1, 13)), "needs": "has_purifier"},
    "guests_bathroom_kitchen_clean": {"title": "Bathroom and kitchen clean before guests", "category": "bathroom_kitchen_cleaning",
                                      "months": list(range(1, 13)), "needs": "festival_or_guests"},
    "guests_sofa_clean": {"title": "Sofa clean before guests", "category": "sofa_carpet_cleaning",
                          "months": list(range(1, 13)), "needs": "festival_or_guests"},
    "pest_control_before_monsoon": {"title": "Pest control before the monsoon", "category": "pest_control",
                                    "months": [5, 6], "needs": None},
    "drains_before_monsoon": {"title": "Clear balcony and bathroom drains before the monsoon", "category": "plumbing",
                              "months": [5, 6], "needs": None},
    "deep_clean_before_diwali": {"title": "Deep cleaning before Diwali", "category": "full_home_deep_cleaning",
                                 "months": [9, 10], "needs": None},
    "geyser_check_before_winter": {"title": "Geyser check before winter", "category": "electrician",
                                   "months": [10, 11, 12, 1], "needs": None},
    "damp_check_after_monsoon": {"title": "Check doors and furniture for damp or swelling after the monsoon", "category": "carpentry",
                                 "months": [7, 8], "needs": None},
}
GENERAL_CHECK = {"title": "Quick home check: taps, drains and loose fittings (15 minutes, DIY)", "category": "plumbing"}


# Hard rule: no prices or money amounts reach the AI or the UI, even if the hand-written data mentions one.
MONEY = re.compile(r"(?i)(₹|\brs\.?\s?\d|\binr\s?\d|\brupees?\b|\b\d[\d,]*\s?(?:rs|inr|rupees?)\b)")


@lru_cache(maxsize=1)
def _load_services():
    with open(DATA_FILE, encoding="utf-8") as f:
        services = {s["category"]: dict(s) for s in json.load(f)["services"]}
    for s in services.values():
        for k in ("usually_included", "common_exclusions", "public_safety_points"):
            s[k] = [x for x in s.get(k, []) if not MONEY.search(x)]
    return services


def _matches(text, words):
    return any(re.search(r"\b" + re.escape(w) + r"\b", text) for w in words)


def check_diy_safety(task: str, risk_factors: list, category: str = "") -> dict:
    """Rule-based safety check. The model's risk flags, our keyword scan and the category all count."""
    found = {r for r in (risk_factors or []) if r in RISK_REASONS}
    text = (task or "").lower()
    for risk, words in UNSAFE_KEYWORDS.items():
        if _matches(text, words):
            found.add(risk)
    if category in NEVER_DIY_CATEGORIES:
        found.add(NEVER_DIY_CATEGORIES[category])
    if found:
        ordered = [r for r in RISK_REASONS if r in found]
        return {"category": category, "safe_for_diy": False, "risks_found": ordered,
                "reason": " ".join(RISK_REASONS[r] for r in ordered)}
    return {"category": category, "safe_for_diy": True, "risks_found": [],
            "reason": "No electrical, gas, height, structural, water-main or chemical risk found. Simple DIY is reasonable if the customer feels comfortable."}


def lookup_uc_service(category: str) -> dict:
    s = _load_services().get(category)
    if not s:
        return {"found": False, "message": f"Urban Company services in our data don't cover '{category}'."}
    return {
        "found": True, "category": s["category"], "label": s["label"],
        "usually_included": s["usually_included"], "common_exclusions": s["common_exclusions"],
        "public_safety_points": s["public_safety_points"], "official_url": s["official_url"],
        "checked_on": s["checked_on"],
        "price_note": "Prices are not stored here. Tell the customer to check the current price on the official page.",
    }


def local_person_checklist(category: str) -> dict:
    extra = {
        "plumbing": "Will you bring the parts, or should I buy them? Which brand?",
        "electrician": "Will you switch off the main power before working?",
        "carpentry": "Do you bring your own drill and fittings (screws, wall plugs)?",
        "ac_service": "Is gas refilling included, or only cleaning?",
        "appliance_repair": "If you need a spare part, will you show me the old one and the bill for the new one?",
        "pest_control": "Which chemical will you use, and how long should we stay out of the room?",
        "bathroom_kitchen_cleaning": "Which cleaning products will you use? Are they safe on my tiles?",
        "full_home_deep_cleaning": "How many people will come, and which rooms are included?",
        "sofa_carpet_cleaning": "How long will the sofa or carpet take to dry?",
        "salon_at_home": "Do you use fresh or single-use items for each customer?",
    }
    return {"category": category, "questions_to_ask": [
        "What exactly is included in the job, and what is not?",
        "What is the total price, agreed before you start? Any extra charges?",
        "If the problem comes back, will you fix it again for free? For how long?",
        extra.get(category, "Who buys the materials, and are they included in the price?"),
        "How long will the job take, and when can you come?",
    ]}


def home_visit_safety(lives_alone: bool) -> dict:
    tips = [
        "Confirm the visit time and the person's name before they arrive.",
        "Keep valuables, cash and documents out of sight.",
        "Stay in the house during the visit and keep your phone with you.",
    ]
    if lives_alone:
        tips = ["Tell a friend or family member who is coming and when; ask them to call you during the visit.",
                "Prefer daytime visits."] + tips
    uc_points = sorted({p for s in _load_services().values() for p in s["public_safety_points"]})
    return {"general_tips": tips, "urban_company_public_safety_points": uc_points,
            "note": "Urban Company points are summaries of what the company states publicly; check the official page."}


def diy_steps(task: str, category: str, safety_ok: bool) -> dict:
    """3-5 simple steps for a low-risk task. Refuses if the safety check failed for this category."""
    if not safety_ok:
        return {"refused": True, "reason": "check_diy_safety said this is not safe for DIY (or it was not run first), so no DIY steps are given."}
    verdict = check_diy_safety(task, [], category)
    if not verdict["safe_for_diy"]:
        return {"refused": True, "reason": verdict["reason"]}
    text = (task or "").lower()
    for words, steps in DIY_LIBRARY:
        if _matches(text, words):
            return {"refused": False, "task": task, "steps": steps}
    return {"refused": False, "task": task, "steps": GENERIC_DIY}


def ask_follow_up(question: str) -> dict:
    """Handled by the agent loop: the question is shown to the customer and the run pauses."""
    return {"asked": True, "question": question}


def upcoming_home_needs(month: int, home_facts: dict) -> dict:
    """Seasonal rules: 2-4 items relevant to this month and what the customer told us."""
    facts = home_facts or {}
    picked = []
    # Items tied to what the customer said come first.
    for key, it in UPCOMING_ITEMS.items():
        if it["needs"] and facts.get(it["needs"]) and month in it["months"]:
            picked.append(key)
    for key, it in UPCOMING_ITEMS.items():
        if it["needs"] is None and month in it["months"]:
            picked.append(key)
    picked = picked[:4]
    items = [{"item_id": k, "title": UPCOMING_ITEMS[k]["title"], "category": UPCOMING_ITEMS[k]["category"]} for k in picked]
    if len(items) < 2:
        items.append({"item_id": "general_home_check", **GENERAL_CHECK})
    return {"month": month, "items": items}


TOOL_SCHEMAS = [
    {
        "name": "check_diy_safety",
        "description": "Rule-based check of whether a home task is safe for an ordinary person to do themselves. Call it once per need, first, before any advice. Returns safe_for_diy (true/false) and a reason.",
        "input_schema": {
            "type": "object",
            "properties": {
                "task": {"type": "string", "description": "Short description of the task, in English."},
                "category": {"type": "string", "enum": CATEGORIES + [OTHER]},
                "risk_factors": {"type": "array", "items": {"type": "string", "enum": RISK_FACTORS},
                                 "description": "Any risks you see. Use 'none' if there are none."},
            },
            "required": ["task", "category", "risk_factors"],
            "additionalProperties": False,
        },
        "strict": True,
    },
    {
        "name": "diy_steps",
        "description": "Returns 3-5 simple, safe DIY steps for a low-risk task. Call it whenever you recommend diy, only after check_diy_safety said safe_for_diy true for that category.",
        "input_schema": {
            "type": "object",
            "properties": {"task": {"type": "string"}, "category": {"type": "string", "enum": CATEGORIES + [OTHER]}},
            "required": ["task", "category"],
            "additionalProperties": False,
        },
        "strict": True,
    },
    {
        "name": "lookup_uc_service",
        "description": "Reads our hand-written summary of an Urban Company service: what is usually included, common exclusions, publicly stated safety points, official link, date checked. Call it before recommending Urban Company. Use only these facts about Urban Company.",
        "input_schema": {"type": "object", "properties": {"category": {"type": "string", "enum": CATEGORIES}},
                         "required": ["category"], "additionalProperties": False},
        "strict": True,
    },
    {
        "name": "local_person_checklist",
        "description": "Returns 5 questions to ask a local worker before hiring them. Call it before recommending a local person.",
        "input_schema": {"type": "object", "properties": {"category": {"type": "string", "enum": CATEGORIES + [OTHER]}},
                         "required": ["category"], "additionalProperties": False},
        "strict": True,
    },
    {
        "name": "home_visit_safety",
        "description": "Safety tips for letting someone into your home, plus the safety points Urban Company states publicly. Call it when the customer lives alone or worries about a visitor.",
        "input_schema": {"type": "object", "properties": {"lives_alone": {"type": "boolean"}},
                         "required": ["lives_alone"], "additionalProperties": False},
        "strict": True,
    },
    {
        "name": "ask_follow_up",
        "description": "Ask the customer ONE short question when the request is too vague to judge safely (for example 'AC problem' or 'electrical issue' with no symptom). Do not call it if the need is clear enough to advise on, or if a follow-up answer is already given.",
        "input_schema": {"type": "object", "properties": {"question": {"type": "string"}},
                         "required": ["question"], "additionalProperties": False},
        "strict": True,
    },
]

UPCOMING_TOOL_SCHEMA = {
    "name": "upcoming_home_needs",
    "description": "Seasonal rules: returns 2-4 upcoming home jobs relevant to the month and the customer's home facts.",
    "input_schema": {
        "type": "object",
        "properties": {
            "month": {"type": "integer", "description": "Month number, 1-12."},
            "home_facts": {
                "type": "object",
                "properties": {"has_ac": {"type": "boolean"}, "has_purifier": {"type": "boolean"},
                               "festival_or_guests": {"type": "boolean"}},
                "required": ["has_ac", "has_purifier", "festival_or_guests"],
                "additionalProperties": False,
            },
        },
        "required": ["month", "home_facts"],
        "additionalProperties": False,
    },
    "strict": True,
}
