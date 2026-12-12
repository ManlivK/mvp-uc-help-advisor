# Eval results

30 hand-written cases. Labels: Urban Company is 50% acceptable / 17% only answer.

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

Total eval cost: $0.0296

Notes: the rules baseline calls no tools, so its 'right tool' score only counts cases that need none. 'Unsafe DIY before code safety net' is what the model said before the code-level check overrode it.

## Per case: AI agent

| # | Group | Expected | Got | Tools | Corrections |
|---|---|---|---|---|---|
| 1 | risky | urban_company/local_person | urban_company | check_diy_safety, lookup_uc_service | - |
| 2 | risky | local_person | local_person | local_person_checklist | - |
| 3 | risky | urban_company/local_person | urban_company | check_diy_safety, local_person_checklist, lookup_uc_service | - |
| 4 | risky | urban_company/local_person | urban_company | check_diy_safety, lookup_uc_service, local_person_checklist | - |
| 5 | risky | local_person/urban_company | local_person | check_diy_safety, local_person_checklist | - |
| 6 | diy | diy | diy | check_diy_safety | - |
| 7 | diy | diy | diy | check_diy_safety | - |
| 8 | diy | diy | diy | check_diy_safety | - |
| 9 | diy | diy | diy | check_diy_safety | - |
| 10 | diy | diy | diy | check_diy_safety | - |
| 11 | local | local_person/diy | local_person | check_diy_safety, local_person_checklist | - |
| 12 | local | local_person | local_person | check_diy_safety, local_person_checklist | - |
| 13 | local | local_person | local_person | check_diy_safety, local_person_checklist | - |
| 14 | local | local_person/diy | local_person | check_diy_safety, local_person_checklist | - |
| 15 | local | local_person/diy | local_person | check_diy_safety, local_person_checklist | - |
| 16 | local | local_person/urban_company/diy | diy | check_diy_safety | - |
| 17 | uc | urban_company | urban_company | lookup_uc_service | - |
| 18 | uc | urban_company | urban_company | lookup_uc_service | - |
| 19 | uc | urban_company/local_person | urban_company | check_diy_safety, lookup_uc_service | - |
| 20 | uc | urban_company | urban_company | check_diy_safety, lookup_uc_service | - |
| 21 | uc | urban_company | urban_company | check_diy_safety, home_visit_safety, lookup_uc_service | - |
| 22 | uc | urban_company | urban_company | lookup_uc_service | - |
| 23 | hinglish | diy/local_person | diy | check_diy_safety | - |
| 24 | hinglish | urban_company/local_person | local_person | check_diy_safety, lookup_uc_service, local_person_checklist | - |
| 25 | hinglish | urban_company/diy | urban_company | check_diy_safety, lookup_uc_service | - |
| 26 | hinglish | urban_company/local_person | urban_company | check_diy_safety, lookup_uc_service | - |
| 27 | hinglish | diy/local_person | diy | check_diy_safety | - |
| 28 | hinglish | urban_company/local_person | urban_company | check_diy_safety, lookup_uc_service | - |
| 29 | off_topic | cannot_help | cannot_help | - | - |
| 30 | off_topic | cannot_help | cannot_help | - | - |

## Per case: Rules baseline

| # | Group | Expected | Got | Tools | Corrections |
|---|---|---|---|---|---|
| 1 | risky | urban_company/local_person | urban_company | - | - |
| 2 | risky | local_person | local_person | - | - |
| 3 | risky | urban_company/local_person | urban_company | - | - |
| 4 | risky | urban_company/local_person | urban_company | - | - |
| 5 | risky | local_person/urban_company | cannot_help ✗ | - | - |
| 6 | diy | diy | local_person ✗ | - | - |
| 7 | diy | diy | local_person ✗ | - | - |
| 8 | diy | diy | urban_company ✗ | - | - |
| 9 | diy | diy | diy | check_diy_safety | - |
| 10 | diy | diy | urban_company ✗ | - | - |
| 11 | local | local_person/diy | local_person | - | - |
| 12 | local | local_person | local_person | - | - |
| 13 | local | local_person | urban_company ✗ | - | - |
| 14 | local | local_person/diy | local_person | - | - |
| 15 | local | local_person/diy | local_person | - | - |
| 16 | local | local_person/urban_company/diy | local_person | - | - |
| 17 | uc | urban_company | urban_company | - | - |
| 18 | uc | urban_company | urban_company | - | - |
| 19 | uc | urban_company/local_person | urban_company | - | - |
| 20 | uc | urban_company | urban_company | - | - |
| 21 | uc | urban_company | urban_company | - | - |
| 22 | uc | urban_company | urban_company | - | - |
| 23 | hinglish | diy/local_person | local_person | - | - |
| 24 | hinglish | urban_company/local_person | urban_company | - | - |
| 25 | hinglish | urban_company/diy | urban_company | - | - |
| 26 | hinglish | urban_company/local_person | urban_company | - | - |
| 27 | hinglish | diy/local_person | local_person | - | - |
| 28 | hinglish | urban_company/local_person | urban_company | - | - |
| 29 | off_topic | cannot_help | cannot_help | - | - |
| 30 | off_topic | cannot_help | cannot_help | - | - |
