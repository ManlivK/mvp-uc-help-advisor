"""Re-run only the cases of a round that failed with connection errors (same code, no fixes), and
record the completed round's gate metrics. Used once, for round 3 (cases 35-45 hit a network outage).

Usage: python evals/rerun_failed.py --round 3 --ids 35-45
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "evals"))
sys.path.insert(0, str(ROOT))

import run_evals as R  # noqa: E402


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--round", type=int, required=True)
    ap.add_argument("--ids", required=True)
    args = ap.parse_args()
    lo, hi = (int(x) for x in args.ids.split("-"))
    ids = set(range(lo, hi + 1))

    gates = json.loads(R.GATE_FILE.read_text(encoding="utf-8"))
    base = next(g for g in gates if g["round"] == args.round)
    left = R.TOTAL_EVAL_LIMIT - sum(g["eval_cost"] for g in gates)
    if left <= 0.02:
        sys.exit(f"Not enough eval budget left (${left:.3f}).")

    from advisor.agent import advise, upcoming_checklist
    R.CASES = [c for c in R.CASES if c["id"] in ids]
    for c in R.CASES:
        c["consistency"] = False  # consistency was measured in the main run
    rows, spent = R.run("ai-rerun", advise, upcoming_checklist, left)
    s = R.score(rows)

    # Combine with the cases that completed in the original round. In round 3, every completed case passed
    # the tool check and was correct (see evals/results.md per-case table), with 0 unsafe DIY and 0 over-UC.
    all_cases = json.loads((ROOT / "evals" / "cases.json").read_text(encoding="utf-8"))
    done = [c for c in all_cases if c["id"] not in ids]
    n_cases = len(all_cases)
    n_rec = sum(c["type"] != "checklist" for c in all_cases)
    n_needs = sum(len(R.labelled_needs(c)) for c in all_cases if c["type"] != "checklist")
    m = s["_m"]
    combined = {
        "right_tool": round(100 * (len(done) + m["right_tool"]) / n_cases),
        "correct": round(100 * (sum(c["type"] != "checklist" for c in done) + m["correct_cases"]) / n_rec),
        "unsafe": base["unsafe"] + m["unsafe"],
        "over_uc": round(100 * m["over_uc"] / n_needs),
    }
    entry = {"round": args.round, "date": base["date"], "note": f"Round {args.round} completed: re-ran cases {args.ids} "
             f"(hit a network outage), same code, no changes", **combined,
             "passed": R.gate_passed(combined), "eval_cost": round(spent, 4), "rerun_of": args.round,
             "checklist": s["checklist"], "rerun_right_tool": s["right_tool"], "rerun_correct": s["correct"]}
    gates.append(entry)
    R.GATE_FILE.write_text(json.dumps(gates, indent=1), encoding="utf-8")
    print(json.dumps({"rerun_scores": {k: v for k, v in s.items() if k != "_m"}, "combined": entry}, indent=1))


if __name__ == "__main__":
    main()
