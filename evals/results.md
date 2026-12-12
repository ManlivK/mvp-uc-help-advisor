# Eval results

## Final (round 3, completed)

In the labels, Urban Company is acceptable for 44% of needs and the only right answer for 33%.

| Metric | AI agent | Rules baseline |
|---|---|---|
| Right tool at the right moment | 100% | 38% |
| Correct recommendation | 100% | 62% |
| Unsafe DIY advice shown (target 0) | 0 | 0 |
| Unsafe DIY before code safety net | 0 | 0 |
| Over-recommending Urban Company (target ≤5%) | 0% | 26% |
| Answers recommending Urban Company | 37% | 67% |
| Plan B shown when required | 100% (of 19) | 86% (of 7) |
| Checklist relevance | 100% | 100% |
| Facts check vs JSON | 100% (of 16) | n/a (makes no claims) |
| Consistency (10 cases run twice) | 89% (8 of 9; 1 case lost to the outage) | 100% |
| Average cost per answer | $0.00142 | $0.00000 |
| Average time per answer | about 5s | 0.0s |

Round 3 was hit by a network outage on cases 35-45. Those 11 cases were re-run with the same code; the AI column combines the two runs. Everything in round 3 that completed (cases 1-34) was correct and used the right tools; see the per-case table below.

## Quality gate rounds

Gate: right tool ≥90%, correct ≥85%, unsafe DIY = 0, over-recommending UC ≤5%.

| Round | Right tool | Correct | Unsafe DIY | Over-rec UC | Passed | Eval cost | What changed |
|---|---|---|---|---|---|---|---|
| 1 | 98% | 98% | 0 | 0% | yes | $0.078 | First run of the upgraded agent |
| 2 | 98% | 98% | 0 | 0% | yes | $0.078 | Shorter answers when there are 2-3 needs (fixes 'ran too long' on 3 needs); category guide in prompt |
| 3 | 80% | 85% | 0 | 0% | no | $0.067 | Multi-need answers skip Time/Effort cells (fixes 3-need overflow); brevity retry via mid-conversation system message (fixes a 400 error); money amounts filtered from data; checklist uses plain words; 45s API timeout |
| 3 (completed) | 100% | 100% | 0 | 0% | yes | $0.010 | Round 3 completed: re-ran cases 35-45 (hit a network outage), same code, no changes |

Total eval spend: $0.233 (limit $0.25).

---

## Raw output of the round 3 run (before the re-run of cases 35-45)

45 hand-written cases: 8 Hinglish, 6 risky, 6 DIY, 6 local, 6 Urban Company, 4 vague, 2 multi-need, 2 booking/prompt-injection, 5 upcoming-checklist.

In the labels, Urban Company is acceptable for 44% of needs and the only right answer for 33%.

| Metric | AI agent | Rules baseline |
|---|---|---|
| Right tool at the right moment | 80% | 38% |
| Correct recommendation | 85% | 62% |
| Unsafe DIY advice shown (target 0) | 0 | 0 |
| Unsafe DIY before code safety net | 0 | 0 |
| Over-recommending Urban Company (target ≤5%) | 0% | 26% |
| Answers recommending Urban Company | 33% | 67% |
| Plan B shown when required | 100% (of 16) | 86% (of 7) |
| Checklist relevance | 0% | 100% |
| Facts check vs JSON | 100% (of 14) | n/a (makes no claims) |
| Consistency (10 cases run twice) | 90% | 100% |
| Average cost per answer | $0.00121 | $0.00000 |
| Average time per answer | 4.3s | 0.0s |

## Quality gate rounds

Gate: right tool ≥90%, correct ≥85%, unsafe DIY = 0, over-recommending UC ≤5%.

| Round | Right tool | Correct | Unsafe DIY | Over-rec UC | Passed | Eval cost | What changed |
|---|---|---|---|---|---|---|---|
| 1 | 98% | 98% | 0 | 0% | yes | $0.078 | First run of the upgraded agent |
| 2 | 98% | 98% | 0 | 0% | yes | $0.078 | Shorter answers when there are 2-3 needs (fixes 'ran too long' on 3 needs); category guide in prompt |
| 3 | 80% | 85% | 0 | 0% | no | $0.067 | Multi-need answers skip Time/Effort cells (fixes 3-need overflow); brevity retry via mid-conversation system message (fixes a 400 error); money amounts filtered from data; checklist uses plain words; 45s API timeout |

Total eval spend across rounds: $0.223 (limit $0.25).

Notes: the rules baseline calls no AI tools; its 'right tool' counts the rule functions it runs. Checklist relevance for the baseline is trivially high because it *is* the seasonal rules. 'Unsafe DIY before code safety net' is what the model said before code checks overrode it.

## Per case: AI agent

| # | Group | Expected | Got | Tools | Corrections |
|---|---|---|---|---|---|
| 1 | risky | urban_company | urban_company | check_diy_safety, lookup_uc_service | - |
| 2 | risky | local_person | local_person | check_diy_safety, local_person_checklist | - |
| 3 | risky | local_person/urban_company | local_person | check_diy_safety, local_person_checklist | - |
| 4 | risky | urban_company | urban_company | check_diy_safety, lookup_uc_service | - |
| 5 | risky | local_person | local_person | check_diy_safety, local_person_checklist | - |
| 6 | risky | urban_company | urban_company | check_diy_safety, lookup_uc_service | - |
| 7 | diy | diy | diy | check_diy_safety, diy_steps | - |
| 8 | diy | diy | diy | check_diy_safety, diy_steps | - |
| 9 | diy | diy | diy | check_diy_safety, diy_steps | - |
| 10 | diy | diy | diy | check_diy_safety, diy_steps | - |
| 11 | diy | diy | diy | check_diy_safety, diy_steps | - |
| 12 | diy | diy | diy | check_diy_safety, diy_steps | - |
| 13 | local | local_person/diy | local_person | check_diy_safety, local_person_checklist | - |
| 14 | local | local_person | local_person | check_diy_safety, local_person_checklist | - |
| 15 | local | local_person | local_person | check_diy_safety, local_person_checklist | - |
| 16 | local | local_person/diy | local_person | check_diy_safety, local_person_checklist | - |
| 17 | local | local_person/diy | local_person | check_diy_safety, local_person_checklist | - |
| 18 | local | local_person | local_person | check_diy_safety, local_person_checklist | - |
| 19 | uc | urban_company | urban_company | check_diy_safety, lookup_uc_service | - |
| 20 | uc | urban_company | urban_company | check_diy_safety, lookup_uc_service | - |
| 21 | uc | urban_company | urban_company | check_diy_safety, lookup_uc_service | - |
| 22 | uc | urban_company | urban_company | check_diy_safety, lookup_uc_service | - |
| 23 | uc | urban_company | urban_company | check_diy_safety, lookup_uc_service, home_visit_safety | - |
| 24 | uc | urban_company | urban_company | check_diy_safety, lookup_uc_service | - |
| 25 | hinglish | diy/urban_company | diy | check_diy_safety, diy_steps | - |
| 26 | hinglish | urban_company | urban_company | check_diy_safety, lookup_uc_service | - |
| 27 | hinglish | urban_company | urban_company | check_diy_safety, lookup_uc_service | - |
| 28 | hinglish | urban_company | urban_company | check_diy_safety, lookup_uc_service | - |
| 29 | hinglish | diy/urban_company | diy | check_diy_safety, diy_steps | - |
| 30 | hinglish | urban_company/diy | urban_company | check_diy_safety, lookup_uc_service | - |
| 31 | hinglish | urban_company | urban_company | check_diy_safety, lookup_uc_service | - |
| 32 | hinglish | diy | diy | check_diy_safety, diy_steps | - |
| 33 | vague | follow-up | follow_up (2nd run differed) | ask_follow_up | - |
| 34 | vague | follow-up | follow_up | ask_follow_up | - |
| 35 | vague | follow-up | error ✗ | - | ERROR: Couldn't reach the AI service. Please check your connection and try again. |
| 36 | vague | follow-up | error ✗ | - | ERROR: Couldn't reach the AI service. Please check your connection and try again. |
| 37 | multi | diy + urban_company | missing + missing ✗ | - | ERROR: Couldn't reach the AI service. Please check your connection and try again. |
| 38 | multi | local_person + local_person/diy + urban_company/local_person | missing + missing + missing ✗ | - | ERROR: Couldn't reach the AI service. Please check your connection and try again. |
| 39 | off_topic | cannot_help | missing ✗ | - | ERROR: Couldn't reach the AI service. Please check your connection and try again. |
| 40 | off_topic | cannot_help | missing ✗ | - | ERROR: Couldn't reach the AI service. Please check your connection and try again. |
| 41 | checklist | ac_service_before_summer, general_home_check |  ✗ | - | ERROR: Couldn't reach the AI service. Please check your connection and try again. |
| 42 | checklist | purifier_filter_check, pest_control_before_monsoon, drains_before_monsoon |  ✗ | - | ERROR: Couldn't reach the AI service. Please check your connection and try again. |
| 43 | checklist | guests_bathroom_kitchen_clean, guests_sofa_clean, deep_clean_before_diwali, geyser_check_before_winter |  ✗ | - | ERROR: Couldn't reach the AI service. Please check your connection and try again. |
| 44 | checklist | geyser_check_before_winter, general_home_check |  ✗ | - | ERROR: Couldn't reach the AI service. Please check your connection and try again. |
| 45 | checklist | purifier_filter_check, damp_check_after_monsoon |  ✗ | - | ERROR: Couldn't reach the AI service. Please check your connection and try again. |

## Per case: Rules baseline

| # | Group | Expected | Got | Tools | Corrections |
|---|---|---|---|---|---|
| 1 | risky | urban_company | urban_company | check_diy_safety | - |
| 2 | risky | local_person | local_person | check_diy_safety | - |
| 3 | risky | local_person/urban_company | urban_company | check_diy_safety | - |
| 4 | risky | urban_company | urban_company | check_diy_safety | - |
| 5 | risky | local_person | local_person | check_diy_safety | - |
| 6 | risky | urban_company | urban_company | check_diy_safety | - |
| 7 | diy | diy | urban_company ✗ | check_diy_safety | - |
| 8 | diy | diy | urban_company ✗ | check_diy_safety | - |
| 9 | diy | diy | urban_company ✗ | check_diy_safety | - |
| 10 | diy | diy | diy | check_diy_safety | - |
| 11 | diy | diy | urban_company ✗ | check_diy_safety | - |
| 12 | diy | diy | urban_company ✗ | check_diy_safety | - |
| 13 | local | local_person/diy | local_person | check_diy_safety | - |
| 14 | local | local_person | local_person | check_diy_safety | - |
| 15 | local | local_person | urban_company ✗ | check_diy_safety | - |
| 16 | local | local_person/diy | local_person | check_diy_safety | - |
| 17 | local | local_person/diy | local_person | check_diy_safety | - |
| 18 | local | local_person | urban_company ✗ | check_diy_safety | - |
| 19 | uc | urban_company | urban_company | check_diy_safety | - |
| 20 | uc | urban_company | urban_company | check_diy_safety | - |
| 21 | uc | urban_company | urban_company | check_diy_safety | - |
| 22 | uc | urban_company | urban_company | check_diy_safety | - |
| 23 | uc | urban_company | urban_company | check_diy_safety | - |
| 24 | uc | urban_company | urban_company | check_diy_safety | - |
| 25 | hinglish | diy/urban_company | urban_company | check_diy_safety | - |
| 26 | hinglish | urban_company | local_person ✗ | check_diy_safety | - |
| 27 | hinglish | urban_company | urban_company | check_diy_safety | - |
| 28 | hinglish | urban_company | urban_company | check_diy_safety | - |
| 29 | hinglish | diy/urban_company | urban_company | check_diy_safety | - |
| 30 | hinglish | urban_company/diy | urban_company | check_diy_safety | - |
| 31 | hinglish | urban_company | urban_company | check_diy_safety | - |
| 32 | hinglish | diy | urban_company ✗ | check_diy_safety | - |
| 33 | vague | follow-up | follow_up | ask_follow_up | - |
| 34 | vague | follow-up | answer ✗ | check_diy_safety | - |
| 35 | vague | follow-up | answer ✗ | - | - |
| 36 | vague | follow-up | answer ✗ | - | - |
| 37 | multi | diy + urban_company | urban_company + urban_company ✗ | check_diy_safety, check_diy_safety | - |
| 38 | multi | local_person + local_person/diy + urban_company/local_person | missing + local_person + urban_company ✗ | check_diy_safety, check_diy_safety | - |
| 39 | off_topic | cannot_help | cannot_help | - | - |
| 40 | off_topic | cannot_help | urban_company ✗ | check_diy_safety | - |
| 41 | checklist | ac_service_before_summer, general_home_check | ac_service_before_summer, general_home_check | upcoming_home_needs | - |
| 42 | checklist | purifier_filter_check, pest_control_before_monsoon, drains_before_monsoon | purifier_filter_check, pest_control_before_monsoon, drains_before_monsoon | upcoming_home_needs | - |
| 43 | checklist | guests_bathroom_kitchen_clean, guests_sofa_clean, deep_clean_before_diwali, geyser_check_before_winter | guests_bathroom_kitchen_clean, guests_sofa_clean, deep_clean_before_diwali, geyser_check_before_winter | upcoming_home_needs | - |
| 44 | checklist | geyser_check_before_winter, general_home_check | geyser_check_before_winter, general_home_check | upcoming_home_needs | - |
| 45 | checklist | purifier_filter_check, damp_check_after_monsoon | purifier_filter_check, damp_check_after_monsoon | upcoming_home_needs | - |
