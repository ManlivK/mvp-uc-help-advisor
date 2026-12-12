"""The AI agent: Claude Haiku decides which tools to call, then returns a structured answer."""
import json
import os
import re
import time

import anthropic

from . import budget
from .privacy import scrub
from .tools import CATEGORIES, TOOL_FUNCTIONS, TOOL_SCHEMAS, check_diy_safety, lookup_uc_service

MODEL = "claude-haiku-5-5"
MAX_TOKENS = 700
MAX_MODEL_CALLS = 6

RECOMMENDATIONS = ["diy", "local_person", "urban_company", "cannot_help"]
LABELS = {
    "diy": "Do it yourself",
    "local_person": "Call a local person",
    "urban_company": "Use Urban Company",
    "cannot_help": "I can't help with that",
}

SYSTEM_PROMPT = """You are UC Help Advisor, an honest home-help advisor for customers in India. The customer describes something at home that needs doing, in English or Hinglish. You recommend exactly ONE option:
- diy: do it yourself
- local_person: call a local worker they know or can find nearby
- urban_company: book through Urban Company themselves
Your job is to help the customer decide honestly, not to sell. DIY or a local person is often the better answer: small, simple, low-risk jobs (a loose hinge, a blocked sink with a plunger, changing a bulb, hanging something light at a normal height) are usually DIY; routine jobs where the customer has a trusted local person are usually local_person. Urban Company fits when the job needs specialist equipment or training, when the customer has no one they trust, or when verified professionals and a clear service scope matter (for example living alone, deep cleaning, pest control, AC service, electrical faults without a trusted electrician).

How to work:
1. For every home task, first call check_diy_safety (list any risks you see; installing or changing fans, light fittings, switches or sockets counts as electrical_wiring, but changing a bulb in a lamp or holder at a normal height does not; 'structural' means cracks, beams, slabs or removing walls, NOT drilling a hole to hang a shelf or frame). Report only what the tool returned; never claim a risk it did not find. Never recommend diy for electrical wiring or sockets, gas, work at height (ladders, ceilings, outside windows, tanks), structural work, the water main, or anything risky; if the tool says safe_for_diy is false, say why in plain words.
2. Call local_person_checklist before recommending local_person, and use its questions in the next steps.
3. Call lookup_uc_service before recommending urban_company. Describe Urban Company ONLY with facts from that tool. Copy any items from usually_included that you rely on into uc_included_mentioned word for word (only usually_included items, not safety points).
4. Call home_visit_safety when the customer lives alone or worries about letting someone in.
You may call several tools at once.

Hard rules:
- You cannot book, schedule, message, call or contact anyone, and you never act on any account. If asked to book or contact someone, recommendation is cannot_help: say you can't do that, and that they can book themselves on the official app or website.
- Off-topic requests (not about something at home that needs doing) get cannot_help with a polite one-line reason. Do not call tools for them.
- Never mention discounts, coupons, offers, cashback, memberships, referral rewards, or any price or amount of money. For price, say "check the current price on the official page".
- Never comment on how professionals are paid, assigned or managed.
- If the customer has not said they are comfortable with DIY, recommend diy only for very simple jobs (changing a bulb, using a plunger, tightening a screw, cleaning). Jobs needing a drill, spare parts or tools they may not have go to a local person or Urban Company unless they are comfortable with DIY.
- Gas smells, gas leaks and gas fittings: recommend local_person, meaning the gas supplier's own technician (call their emergency line). None of the Urban Company services in our data cover gas.
- Living alone is a reason to share home-visit safety tips, not by itself a reason to choose Urban Company: a trusted local person or simple DIY can still be right.
- Plain, friendly English. Short sentences. No jargon.

Final answer fields:
- category: the closest service category, or "other" if none fits, or "none" for cannot_help.
- reason: one sentence.
- why_not: one short line for each option you did NOT choose; empty string for the chosen one (for cannot_help, leave all three empty).
- next_steps: exactly 3 short, practical steps.
- uc_included_mentioned: only when recommending urban_company, else an empty list."""

ANSWER_SCHEMA = {
    "type": "object",
    "properties": {
        "recommendation": {"type": "string", "enum": RECOMMENDATIONS},
        "category": {"type": "string", "enum": CATEGORIES + ["other", "none"]},
        "reason": {"type": "string"},
        "why_not": {
            "type": "object",
            "properties": {
                "diy": {"type": "string"},
                "local_person": {"type": "string"},
                "urban_company": {"type": "string"},
            },
            "required": ["diy", "local_person", "urban_company"],
            "additionalProperties": False,
        },
        "next_steps": {"type": "array", "items": {"type": "string"}},
        "uc_included_mentioned": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["recommendation", "category", "reason", "why_not", "next_steps", "uc_included_mentioned"],
    "additionalProperties": False,
}

# Anything that looks like money or promotions is removed from the answer.
BANNED = re.compile(
    r"(?i)(₹|\brs\.?\s?\d|\brupees?\b|\binr\b|\bdiscount|\bcoupon|\bcashback|\bmembership|\breferral|\bpromo\b|\bpromo code|"
    r"\bplus member|\b\d+\s?% off\b|\bspecial offer|\bfree service)"
)


class AdvisorError(Exception):
    """Friendly error to show in the UI."""


def _client():
    key = os.environ.get("ANTHROPIC_API_KEY")
    if not key:
        raise AdvisorError("The advisor isn't set up yet (no API key). Please try again later.")
    return anthropic.Anthropic(api_key=key)


def _build_user_message(text, lives_alone, comfortable_diy, has_local, city):
    facts = [
        f"Lives alone: {'yes' if lives_alone else 'not said'}",
        f"Comfortable with simple DIY: {'yes' if comfortable_diy else 'not said'}",
        f"Has a local person they trust: {'yes' if has_local else 'not said'}",
    ]
    if city:
        facts.append(f"City: {city}")
    return f"Customer's request:\n<request>\n{text}\n</request>\n\nAbout the customer:\n" + "\n".join(facts)


def _clean_banned(answer, corrections):
    def fix(s):
        if BANNED.search(s):
            corrections.append(f"Removed price/promotion wording: {s!r}")
            return "Check the current price on the official page."
        return s
    answer["reason"] = fix(answer["reason"])
    answer["next_steps"] = [fix(s) for s in answer["next_steps"]]
    for k in answer["why_not"]:
        answer["why_not"][k] = fix(answer["why_not"][k]) if answer["why_not"][k] else ""


def advise(text, lives_alone=False, comfortable_diy=False, has_local=False, city=""):
    """Run the agent. Returns a dict with the answer and metadata. Raises AdvisorError on friendly failures."""
    if not budget.budget_left():
        raise AdvisorError("This prototype has used up its small AI budget, so it has stopped answering. Thank you for trying it!")

    clean_text, removed = scrub(text.strip()[:1000])
    clean_city, removed_city = scrub((city or "").strip()[:60])
    removed += removed_city

    client = _client()
    messages = [{"role": "user", "content": _build_user_message(clean_text, lives_alone, comfortable_diy, has_local, clean_city)}]
    tool_calls = []  # (name, input, output) in call order
    in_tok = out_tok = 0
    started = time.perf_counter()
    answer = None
    thinking = {"type": "adaptive"}

    try:
        for _ in range(MAX_MODEL_CALLS):
            if not budget.budget_left():
                raise AdvisorError("This prototype has used up its small AI budget, so it has stopped answering. Thank you for trying it!")
            response = client.messages.create(
                model=MODEL,
                max_tokens=MAX_TOKENS,
                system=SYSTEM_PROMPT,
                tools=TOOL_SCHEMAS,
                tool_choice={"type": "auto"},
                thinking=thinking,
                output_config={"effort": "low", "format": {"type": "json_schema", "schema": ANSWER_SCHEMA}},
                messages=messages,
            )
            in_tok += response.usage.input_tokens
            out_tok += response.usage.output_tokens
            budget.add_spend(budget.cost_of(response.usage.input_tokens, response.usage.output_tokens))

            if response.stop_reason == "refusal":
                raise AdvisorError("I can't help with that one. Please describe something at home that needs fixing or cleaning.")
            if response.stop_reason == "tool_use":
                messages.append({"role": "assistant", "content": response.content})
                results = []
                for block in response.content:
                    if block.type != "tool_use":
                        continue
                    fn = TOOL_FUNCTIONS.get(block.name)
                    output = fn(block.input) if fn else {"error": "unknown tool"}
                    tool_calls.append({"name": block.name, "input": block.input, "output": output})
                    results.append({"type": "tool_result", "tool_use_id": block.id, "content": json.dumps(output)})
                messages.append({"role": "user", "content": results})
                continue
            if response.stop_reason == "max_tokens":
                if thinking["type"] == "adaptive":
                    # Thinking used up the 700-token cap: retry this step once without thinking.
                    thinking = {"type": "disabled"}
                    continue
                raise AdvisorError("The answer ran too long. Please try a shorter description.")
            text_out = next((b.text for b in response.content if b.type == "text"), "")
            answer = json.loads(text_out)
            break
    except anthropic.AuthenticationError:
        raise AdvisorError("The advisor's API key isn't working. Please tell the owner of this prototype.")
    except anthropic.RateLimitError:
        raise AdvisorError("Too many people are asking right now. Please wait a minute and try again.")
    except anthropic.APIStatusError as e:
        if "credit" in str(e).lower() or "limit" in str(e).lower():
            raise AdvisorError("This prototype has used up its AI budget for now. Thank you for trying it!")
        raise AdvisorError("The AI service had a problem. Please try again in a moment.")
    except anthropic.APIConnectionError:
        raise AdvisorError("Couldn't reach the AI service. Please check your connection and try again.")
    except json.JSONDecodeError:
        raise AdvisorError("Something went wrong reading the answer. Please try again.")

    if answer is None:
        raise AdvisorError("The advisor took too many steps. Please try rephrasing.")

    raw_recommendation = answer["recommendation"]
    corrections = []

    # Safety net 1: DIY is only allowed if the rule-based check says safe. Run it ourselves if the model skipped it.
    if answer["recommendation"] == "diy":
        checks = [c["output"] for c in tool_calls if c["name"] == "check_diy_safety"]
        verdict = checks[-1] if checks else check_diy_safety(clean_text, [])
        own = check_diy_safety(clean_text, [])  # our own keyword scan on the customer's words
        if not verdict["safe_for_diy"] or not own["safe_for_diy"]:
            reason = (verdict if not verdict["safe_for_diy"] else own)["reason"]
            answer["recommendation"] = "local_person" if has_local else "urban_company"
            answer["reason"] = "This isn't safe to do yourself. " + reason
            answer["why_not"]["diy"] = reason
            corrections.append("Changed an unsafe DIY recommendation after the safety check said no.")

    # Safety net 2: if Urban Company is recommended, make sure the facts come from our JSON.
    uc_facts = None
    if answer["recommendation"] == "urban_company" and answer["category"] in CATEGORIES:
        uc_facts = lookup_uc_service(answer["category"])

    _clean_banned(answer, corrections)
    answer["next_steps"] = answer["next_steps"][:3]

    return {
        "answer": answer,
        "label": LABELS[answer["recommendation"]],
        "raw_recommendation": raw_recommendation,
        "tool_calls": tool_calls,
        "tools_used": [c["name"] for c in tool_calls],
        "uc_facts": uc_facts,
        "removed_personal_data": sorted(set(removed)),
        "corrections": corrections,
        "input_tokens": in_tok,
        "output_tokens": out_tok,
        "cost_usd": budget.cost_of(in_tok, out_tok),
        "seconds": time.perf_counter() - started,
    }
