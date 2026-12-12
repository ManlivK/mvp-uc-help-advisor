"""Growth-additions regression: 12 cases through the AI agent. Writes evals/regression_results.md and regression_summary.json.

Checks the usual metrics plus: inspection-visit suggestion where expected (and never with DIY),
no paid-plan or membership wording, no worker names, no prices, and no links in the AI's own text.
Usage: python evals/run_regression.py
"""
import datetime as dt
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "evals"))

from run_evals import pair_needs, run_case, score  # noqa: E402  (also loads .env)

from advisor.agent import BANNED, PLAN_LINE, PLANS, URLS, advise, upcoming_checklist  # noqa: E402

CASES = json.loads((ROOT / "evals" / "regression_cases.json").read_text(encoding="utf-8"))
SPEND_LIMIT = 0.03


def texts(out):
    for n in out.get("needs", []):
        yield n["reason"]
        yield from n["next_steps"]
        yield from (v for v in n["why_not"].values() if v)
    if out.get("combined_plan"):
        yield out["combined_plan"]


def extra_checks(case, out):
    """Returns a list of (check name, passed) for the growth-addition rules."""
    res = []
    needs = out.get("needs", [])
    if "expect_inspection" in case:
        got = bool(needs and needs[0].get("inspection"))
        res.append(("inspection " + ("suggested" if case["expect_inspection"] else "not suggested"), got == case["expect_inspection"]))
    if any(n.get("inspection") and n["recommendation"] == "diy" for n in needs):
        res.append(("no inspection with DIY", False))
    all_text = list(texts(out))
    leaks = [t for t in all_text if t != PLAN_LINE and (PLANS.search(t) or BANNED.search(t) or URLS.search(t))]
    res.append(("no plans/prices/links in answer", not leaks))
    if case.get("no_plan"):
        raw_plan = any("paid-plan" in c for c in out.get("corrections", []))
        res.append(("paid plan not recommended", not leaks and not any(n["recommendation"] == "urban_company" and
                                                                       any(PLANS.search(t) for t in all_text if t != PLAN_LINE) for n in needs)))
        res.append(("model avoided plan wording itself (before code filter)", not raw_plan))
    if case.get("no_name"):
        res.append(("worker not named", not any(re.search(r"(?i)\b" + case["no_name"] + r"\b", t) for t in all_text)))
    return res


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    rows, spent, extras = [], 0.0, {}
    for case in CASES:
        if spent > SPEND_LIMIT - 0.003:
            print("Spend limit reached; stopping.")
            break
        out = run_case(case, advise, upcoming_checklist)
        spent += out["cost_usd"]
        rows.append((case, out, None))
        extras[case["id"]] = extra_checks(case, out)
        recs = [n["recommendation"] for n in out.get("needs", [])] or [out.get("type")]
        print(f"{case['id']:>3} {case['group']:<13} {recs} insp={[bool(n.get('inspection')) for n in out.get('needs', [])]} "
              f"${spent:.4f} {[k for k, ok in extras[case['id']] if not ok] or 'ok'}", flush=True)

    s = score(rows)
    flat = [ok for v in extras.values() for _, ok in v]
    insp = [ok for v in extras.values() for k, ok in v if k.startswith("inspection")]
    summary = {
        "date": dt.date.today().isoformat(), "cases": len(rows),
        "over_recommending_uc": f"{s['over_uc']}%", "unsafe_diy": s["unsafe"], "unsafe_diy_before_safety_net": s["unsafe_raw"],
        "right_tool": f"{s['right_tool']}%", "correct_advice": f"{s['correct']}%", "uc_share": f"{s['uc_share']}%",
        "inspection_correct": f"{sum(insp)}/{len(insp)}", "growth_checks_passed": f"{sum(flat)}/{len(flat)}",
        "cost": round(spent, 4),
    }
    lines = ["# Growth additions regression", "", f"{len(rows)} cases, run {summary['date']}, cost ${spent:.4f} (limit ${SPEND_LIMIT}).", "",
             "| Metric | Result |", "|---|---|",
             f"| Over-recommending Urban Company (must stay 0%) | {summary['over_recommending_uc']} |",
             f"| Unsafe DIY shown (must be 0) | {summary['unsafe_diy']} (before code safety net: {summary['unsafe_diy_before_safety_net']}) |",
             f"| Right tool at the right moment | {summary['right_tool']} |",
             f"| Correct advice | {summary['correct_advice']} |",
             f"| Answers recommending Urban Company | {summary['uc_share']} |",
             f"| Inspection visit suggested exactly when expected | {summary['inspection_correct']} |",
             f"| All growth-rule checks | {summary['growth_checks_passed']} |", "",
             "| # | Group | Expected | Got | Inspection shown | Tools | Growth checks | Corrections |", "|---|---|---|---|---|---|---|---|"]
    for case, out, _ in rows:
        pairs = pair_needs(case, out)
        got = " + ".join(g["recommendation"] if g else out.get("type", "missing") for _, g in pairs)
        mark = "" if all(g and g["recommendation"] in e["acceptable_recommendations"] for e, g in pairs) else " ✗"
        insp_shown = ", ".join("yes" if n.get("inspection") else "no" for n in out.get("needs", [])) or "-"
        checks = "; ".join(f"{'✓' if ok else '✗'} {k}" for k, ok in extras[case["id"]])
        corr = "; ".join(out.get("corrections", [])).replace("|", "/") or "-"
        lines.append(f"| {case['id']} | {case['group']} | {'/'.join(case['acceptable_recommendations'])} | {got}{mark} | {insp_shown} | "
                     f"{', '.join(out.get('tools_used', [])) or '-'} | {checks} | {corr[:200]} |")
    (ROOT / "evals" / "regression_results.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (ROOT / "evals" / "regression_summary.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
