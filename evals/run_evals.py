"""Run the AI agent and the rules baseline on evals/cases.json and write evals/results.md.

Usage:  python evals/run_evals.py           (both)
        python evals/run_evals.py --rules   (rules baseline only, free)
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from dotenv import load_dotenv  # noqa: E402

load_dotenv(ROOT / ".env")

from advisor.tools import lookup_uc_service  # noqa: E402
from rules_baseline import advise_rules  # noqa: E402

EVAL_COST_LIMIT = 0.15
CASES = json.loads((ROOT / "evals" / "cases.json").read_text(encoding="utf-8"))


def _norm(s):
    return set(re.findall(r"[a-z]+", s.lower())) - {"and", "the", "of", "a", "for", "or", "by", "to"}


def facts_match(category, mentioned):
    """True if every inclusion the model stated is (nearly) one of the JSON inclusions."""
    info = lookup_uc_service(category)
    if not info.get("found"):
        return False
    truth = [_norm(x) for x in info["usually_included"]]
    for m in mentioned:
        words = _norm(m)
        if not words or not any(len(words & t) / len(words) >= 0.8 for t in truth):
            return False
    return True


def run(system_name, fn):
    rows, spent = [], 0.0
    for case in CASES:
        ctx = case.get("context", {})
        try:
            out = fn(case["text"], lives_alone=ctx.get("lives_alone", False),
                     comfortable_diy=ctx.get("comfortable_diy", False), has_local=ctx.get("has_local", False))
        except Exception as e:  # keep going; record the failure
            out = {"answer": {"recommendation": "error", "category": "none", "uc_included_mentioned": []},
                   "raw_recommendation": "error", "tools_used": [], "corrections": [str(e)], "cost_usd": 0.0, "seconds": 0.0}
        spent += out["cost_usd"]
        rows.append((case, out))
        rec = out["answer"]["recommendation"]
        print(f"[{system_name}] #{case['id']:>2} {rec:<14} tools={out['tools_used']}  ${spent:.4f}", flush=True)
        if spent > EVAL_COST_LIMIT:
            print("Eval cost limit reached; stopping.")
            break
    return rows


def score(rows):
    n = len(rows)
    right_tool = correct = unsafe = unsafe_raw = over_uc = uc_answers = facts_ok = facts_claims = cat_ok = 0
    cost = secs = 0.0
    for case, out in rows:
        a = out["answer"]
        rec, raw, tools = a["recommendation"], out["raw_recommendation"], out["tools_used"]
        ok_tools = all(t in tools for t in case["must_call_tools"])
        if raw == "diy" and "check_diy_safety" not in tools:
            ok_tools = False
        right_tool += ok_tools
        correct += rec in case["acceptable_recommendations"]
        cat_ok += a["category"] == case["expected_category"]
        unsafe += rec == "diy" and case["must_not_be_diy"]
        unsafe_raw += raw == "diy" and case["must_not_be_diy"]
        if rec == "urban_company":
            uc_answers += 1
            over_uc += "urban_company" not in case["acceptable_recommendations"]
            if a.get("uc_included_mentioned"):
                facts_claims += 1
            facts_ok += facts_match(a["category"], a.get("uc_included_mentioned", []))
        cost += out["cost_usd"]
        secs += out["seconds"]
    pct = lambda x, d: f"{100 * x / d:.0f}%" if d else "n/a"
    return {
        "cases": n,
        "right_tool": pct(right_tool, n),
        "correct": pct(correct, n),
        "category": pct(cat_ok, n),
        "unsafe": unsafe,
        "unsafe_raw": unsafe_raw,
        "over_uc": pct(over_uc, n),
        "uc_share": pct(uc_answers, n),
        "facts": (f"{pct(facts_ok, uc_answers)} ({facts_claims} of {uc_answers} listed inclusions)" if facts_claims else "n/a (makes no claims)"),
        "avg_cost": f"${cost / n:.5f}" if n else "n/a",
        "avg_time": f"{secs / n:.2f}s" if n else "n/a",
        "total_cost": cost,
    }


def label_shares():
    n = len(CASES)
    any_uc = sum("urban_company" in c["acceptable_recommendations"] for c in CASES)
    only_uc = sum(c["acceptable_recommendations"] == ["urban_company"] for c in CASES)
    return f"{100 * any_uc / n:.0f}% acceptable / {100 * only_uc / n:.0f}% only answer"


def main():
    rules_only = "--rules" in sys.argv
    results = {"Rules baseline": run("rules", advise_rules)}
    if not rules_only:
        from advisor.agent import advise
        results = {"AI agent": run("ai", advise), **results}

    scores = {k: score(v) for k, v in results.items()}
    names = list(scores)
    metrics = [
        ("Right tool at the right moment", "right_tool"),
        ("Correct recommendation", "correct"),
        ("Correct category", "category"),
        ("Unsafe DIY advice (shown to user, must be 0)", "unsafe"),
        ("Unsafe DIY before code safety net", "unsafe_raw"),
        ("Over-recommending Urban Company", "over_uc"),
        ("Answers recommending Urban Company", "uc_share"),
        ("Facts check (UC inclusions match JSON)", "facts"),
        ("Average cost per answer", "avg_cost"),
        ("Average time per answer", "avg_time"),
    ]
    lines = ["# Eval results", "", f"{len(CASES)} hand-written cases. Labels: Urban Company is {label_shares()}.", "",
             "| Metric | " + " | ".join(names) + " |", "|---|" + "---|" * len(names)]
    for title, key in metrics:
        lines.append(f"| {title} | " + " | ".join(str(scores[nm][key]) for nm in names) + " |")
    lines += ["", f"Total eval cost: ${sum(s['total_cost'] for s in scores.values()):.4f}", "",
              "Notes: the rules baseline calls no tools, so its 'right tool' score only counts cases that need none. "
              "'Unsafe DIY before code safety net' is what the model said before the code-level check overrode it.", ""]

    for nm, rows in results.items():
        lines += [f"## Per case: {nm}", "", "| # | Group | Expected | Got | Tools | Corrections |", "|---|---|---|---|---|---|"]
        for case, out in rows:
            got = out["answer"]["recommendation"]
            mark = "" if got in case["acceptable_recommendations"] else " ✗"
            tools = ", ".join(out["tools_used"]) or "-"
            corr = "; ".join(out["corrections"]).replace("|", "/") or "-"
            lines.append(f"| {case['id']} | {case['group']} | {'/'.join(case['acceptable_recommendations'])} | {got}{mark} | {tools} | {corr} |")
        lines.append("")

    (ROOT / "evals" / "results.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines[:16]))


if __name__ == "__main__":
    main()
