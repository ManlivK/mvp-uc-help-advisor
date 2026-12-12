# MVP Log: UC Help Advisor

Built on 2026-12-12.

## What it is
A one-page Streamlit app. The customer describes a home need in English or Hinglish. An AI agent (Claude Haiku 5.5 with tool use) recommends one of: do it yourself, call a local person, or use Urban Company. It explains why and gives next steps. It exists to help people decide honestly, not to sell.

## Decisions
- **Entry point is shown, not sent.** A mock in-app card ("Something else at home needs fixing? Ask before you call anyone.") is shown after a booking, before summer (AC), and before festivals (cleaning). It is clearly labelled "Preview — this prototype sends no notifications."
- **Real tool use, model-led.** The model chooses among 4 tools. The safety decision is made by plain Python rules (`check_diy_safety`), not by the model. The rules combine the model's risk flags with our own keyword scan of the customer's words, so either one can block DIY.
- **Code safety nets on top of the model.** (1) If the model says DIY but the rules say unsafe, code overrides the answer to a local person or Urban Company. (2) Wording about prices or promotions is replaced with "Check the current price on the official page." (3) The Urban Company facts shown in the UI come straight from the JSON, not from the model's text.
- **Structured output.** The final answer is constrained to a JSON schema (`output_config.format`), so the UI never has to parse free text.
- **Haiku, low effort, 700 max_tokens.** Costs about $0.001 per answer. If thinking uses up the 700 tokens, that step is retried once with thinking off.
- **Privacy.** Phone numbers, emails, street addresses and pincodes are removed by regex before anything is sent to the model. No database, no logs of inputs, no stored feedback. Streamlit usage stats are disabled.
- **Budget guard.** A running dollar total is kept in `.spend.json`. All AI calls stop at $0.40, and there is a limit of 8 questions per browser session. Note: Streamlit Cloud's disk resets when the app restarts, so the counter can reset. The $1/month limit on the `uc-demo` key is the hard backstop.
- **Data is hand-written and modest.** `official_url` points to the Urban Company home page for now. No guessed deep links, so no broken links. No prices anywhere.

### Ideas considered and rejected
- **Push notifications alone.** Research shows people don't forget Urban Company. They choose a local person first. A reminder doesn't change that; honest advice might.
- **Connecting customers to non-UC local workers.** That would change how professionals are managed, which is out of bounds. The app only gives the customer questions to ask a local person they already know.
- **Referring a professional you liked.** It brings new users rather than repeat use, and it touches rewards and assignment. Both are out of bounds.

## Eval results (30 hand-written cases, `evals/results.md`)

| Metric | AI agent | Rules baseline |
|---|---|---|
| Right tool at the right moment | 87% | 10% |
| Correct recommendation | 100% | 80% |
| Correct category | 90% | 90% |
| Unsafe DIY advice (shown to user, must be 0) | 0 | 0 |
| Unsafe DIY before code safety net | 0 | 0 |
| Over-recommending Urban Company | 0% | 10% |
| Answers recommending Urban Company | 40% | 53% |
| Facts check (UC inclusions match JSON) | 100% (12 of 12 listed inclusions) | n/a (makes no claims) |
| Average cost per answer | $0.00099 | $0.00000 |
| Average time per answer | 5.64s | 0.00s |

In the labels, Urban Company is an acceptable answer in 50% of cases and the only answer in 17%. The agent recommended Urban Company in 40% of cases, so it does not over-sell.

There were 4 "right tool" misses. Cases 17, 18 and 22 were obvious Urban Company jobs: deep clean, cockroaches, salon. Case 2 was a gas smell that the model sent straight to the gas supplier. In all four, the model skipped the first safety check that the prompt asks for. It never recommended DIY in any of them, so safety was not affected. I left the score as measured rather than tuning the prompt further against the same 30 cases.

Caveat: the cases and the prompt were written by the same person, and two labels were changed after seeing outputs (see below). Treat 100% as "passes our own test set", not as proof of real-world accuracy.

## AI output I had to correct, and why
1. **Shelf called "structural".** For "Need a shelf put up, I live alone", the model flagged drilling a shelf as structural risk and said the safety check failed. It recommended Urban Company with a false reason. *Fix:* the prompt now defines structural work as cracks, beams, slabs or removing walls, not drilling a hole for a shelf, and tells the model never to claim a risk the tool did not find.
2. **Safety points listed as "inclusions".** The model put "background-verified" into the list of what's included, which would fail the facts check. *Fix:* the prompt now says to copy only `usually_included` items.
3. **Over-correction to DIY.** After fix 1, the model recommended DIY for the shelf even though the user hadn't said they were comfortable with DIY. *Fix:* without stated DIY comfort, DIY is only for very simple jobs (bulb, plunger, tightening a screw, cleaning). Living alone triggers safety tips but is not by itself a reason to pick Urban Company.
4. **Lamp bulb flagged as unsafe electrical work.** My own prompt wording ("changing lights counts as electrical") caused this. *Fix:* the prompt now says a bulb in a lamp or holder at normal height is not wiring.
5. **Gas smell sent to an Urban Company plumber.** The immediate safety steps were good, but booking a plumber for a gas fault is wrong, and none of our categories covers gas. *Fix:* gas goes to the gas supplier's technician (local person).
6. **Hit the 700-token cap once** (gas case). Thinking used the whole budget. *Fix:* retry that step once with thinking off.

### Labels changed after seeing outputs (disclosed)
- Case 2 (gas): acceptable answers changed from local person or Urban Company to **local person only**. Our Urban Company data doesn't cover gas, so allowing it was a labelling mistake.
- Case 16 (jammed lock): **DIY** added as acceptable. Graphite lubricant in a lock is genuinely simple, low-risk DIY.

## Spend
- Development checks plus 3 full eval runs: **$0.067 total** (estimated from token usage at Haiku 5.5 prices).
- Final eval run: $0.030 (limit was $0.15).
- Average live answer: about $0.001, so the $0.40 app budget covers roughly 400 questions.

## Must verify by hand
- All 8 entries in `data/uc_services.json`: `usually_included`, `common_exclusions`, `public_safety_points`, `official_url`. Open the official site, compare, and edit. Replace the home-page URL with the exact category page.
