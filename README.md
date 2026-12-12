# UC Help Advisor

An honest home-help advisor. You describe something at home that needs doing, in English or Hinglish, and it recommends **one** of:

1. **Do it yourself**
2. **Call a local person**
3. **Use Urban Company**

It explains why, why not the other two, and what to do next. It often recommends DIY or a local person when that is the better choice.

> Independent student prototype. Not affiliated with Urban Company. Does not book or contact anyone.

## What it never does
- Book anything, message anyone, send notifications, act on any account, or scrape any website.
- Mention discounts, coupons, memberships, referral rewards or prices (it says "check the current price on the official page").
- Recommend DIY for electrical wiring, gas, work at height, structural work or the water main.
- Store anything about users. Phone numbers, emails and street addresses are removed before text is sent to the AI. There is no database and no input logging.

## How it works
- `advisor/agent.py`: Claude Haiku (`claude-haiku-5-5`, max_tokens 700) with real tool use. The model decides which tools to call:
  - `check_diy_safety`: Python rules that decide whether DIY is safe
  - `lookup_uc_service`: reads `data/uc_services.json`
  - `local_person_checklist`: questions to ask a local worker
  - `home_visit_safety`: tips for letting someone into your home
- Code-level safety nets: an unsafe DIY answer is overridden; price or promotion wording is removed.
- `advisor/budget.py`: stops all AI calls once an estimated $0.40 has been spent (tracked in `.spend.json`). There is also a limit of 8 questions per browser session.
- `rules_baseline.py`: a keyword-table baseline with no AI, for comparison.

## Data: `data/uc_services.json`
These are general summaries of 8 categories, written by hand. **They were not fetched from the website.**
**Verify each entry by opening the official page; edit if different.** `official_url` currently points to the Urban Company home page. Replace it with the exact category page once you've checked it.

## Run locally
```bash
pip install -r requirements.txt
cp .env.example .env        # then put your ANTHROPIC_API_KEY in .env
streamlit run app.py
```

## Evaluate
```bash
python evals/run_evals.py          # AI agent + rules baseline (about $0.03)
python evals/run_evals.py --rules  # rules baseline only (free)
```
Results are written to `evals/results.md`.
