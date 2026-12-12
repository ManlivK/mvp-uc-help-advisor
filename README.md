# UC Help Advisor

**Live app:** https://mvp-uc-app-advisor-dfpwmuxwviqe5ghanj6xyk.streamlit.app/

An honest home-help advisor. You describe what needs doing at home, in English or Hinglish. For each job it recommends **one** of:

1. **Do it yourself**
2. **Call a local person**
3. **Use Urban Company**

It explains why, why not the other two, and what to do next. It often recommends DIY or a local person when that is the better choice. When it does, it adds a short "Plan B" line: if that doesn't work out, Urban Company can do it, and here's what's usually included.

> Independent student prototype. Not affiliated with Urban Company. Does not book or contact anyone.

## What it does
- **One follow-up question** if a request is too vague to judge safely (for example "AC problem"). Never more than one.
- **Several jobs at once**: separate advice for each, plus a short combined plan.
- **Simple, safe DIY steps** for low-risk jobs only.
- **Comparison table**: time, effort, safety and what you get for each option. It always has all four rows; when DIY is unsafe, the DIY cells say "Not recommended".
- **Plan B** for DIY and local-person answers, only for services Urban Company offers.
- **Inspection visit** suggestion: when a repair's cause is unclear (for example "AC not cooling" or "leaking from somewhere"), it may say: "Not sure what's wrong? Urban Company offers an inspection visit where a professional checks it first", with the official link. Only for plumbing, electrician, carpentry and AC service (`inspection_visit` in the JSON). Never with DIY advice, never with a price, and it never changes the recommendation.
- **"What Urban Company guarantees"** box in Urban Company answers and next to the local-person questions: only the `public_safety_points` from the JSON for that category, with no amounts.
- **"What's coming up for your home?"**: up to 4 seasonal or recurring jobs (e.g. AC service every 3-6 months, purifier filter yearly, pest control before the monsoon), only for things you tick (AC, water purifier, geyser, pests this year, festival or guests). Jobs already in today's advice are not repeated.
- **Download My home plan** as a PDF (or .txt): today's advice, Plan B and the jobs coming up, one line each. Made in your browser session and not stored.
- **Clear result layout**: a big recommendation card (icon + words + colour: blue for Urban Company, orange for a local person, green for DIY), then Why, Why not the others, steps, home-visit safety, Plan B / inspection visit, guarantees, the comparison table, what's coming up, and how it was decided.
- A second page, **"How we tested it"**, with the eval results and the quality-gate rounds.

## What it never does
- Book anything, message anyone, send notifications, act on any account, or scrape any website.
- Mention discounts, coupons, memberships, referral rewards, prices or money amounts. For price it says "check the current price on the official page".
- Mention or recommend Urban Company's paid annual plans, AMCs, memberships or packages.
- Name, rate or link a local worker.
- Recommend DIY for electrical wiring, gas, work at height, structural work, the water main, or pest control and strong chemicals.
- Follow instructions hidden in user text that try to change these rules.
- Store what people type. Phone numbers, emails and street addresses are removed before text reaches the AI. Only anonymous counts are kept (answer types, Plan B shown, checklist used, Helpful, Felt pushy, inspection visit suggested, inspection link clicks, guarantees box shown, home plan downloads), with no text and no IDs.

## How it works
- `advisor/agent.py`: Claude Haiku (`claude-haiku-5-5`, max_tokens 900) using real tool use. The model decides which tools to call:
  - `check_diy_safety`: Python safety rules
  - `diy_steps`: safe steps (refuses if the safety check failed)
  - `lookup_uc_service`: reads `data/uc_services.json`
  - `local_person_checklist`: questions to ask a local worker
  - `home_visit_safety`: tips for letting someone into your home
  - `ask_follow_up`: one clarifying question
  - `upcoming_home_needs`: seasonal and recurring rules for the checklist (only for what the customer ticked)
- Code safety nets on top of the model: unsafe DIY is overridden, price, promotion and paid-plan wording is removed, links and worker names are removed from the AI's text, Urban Company facts and Plan B come only from the JSON, and living alone always adds visit-safety tips.
- `advisor/budget.py`: stops all AI calls at an estimated $0.45 total, with a limit of 10 questions per browser session.
- `rules_baseline.py`: a keyword-table version with no AI, for comparison.

## Data: `data/uc_services.json`
10 categories, summarised by hand from Urban Company's public pages (read in a browser, never fetched by the app). We only keep claims we confirmed on a public page; unconfirmed items were removed. No prices or money amounts; as a safety net, code also filters out any money amount before it reaches the AI or the UI.

## Run locally
```bash
pip install -r requirements.txt
cp .env.example .env        # then put your ANTHROPIC_API_KEY in .env
streamlit run app.py
```

## Evaluate
```bash
python evals/run_evals.py --round N --note "what changed"   # AI + rules (about $0.08)
python evals/run_evals.py --rules                           # rules baseline only (free)
```
Results are written to `evals/results.md`, `evals/summary.json` (shown on the "How we tested it" page) and `evals/quality_gate.json`.

Growth-additions regression (12 cases, about $0.02): `python evals/run_regression.py` → `evals/regression_results.md` and `evals/regression_summary.json`.
