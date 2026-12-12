# Growth additions regression

15 cases, run 2026-12-13, cost $0.0244 (limit $0.03).

| Metric | Result |
|---|---|
| Over-recommending Urban Company (must stay 0%) | 0% |
| Unsafe DIY shown (must be 0) | 0 (before code safety net: 0) |
| Right tool at the right moment | 100% |
| Correct advice | 100% |
| Answers recommending Urban Company | 47% |
| Inspection visit suggested exactly when expected | 9/9 |
| All growth-rule checks | 27/27 |

| # | Group | Expected | Got | Inspection shown | Tools | Growth checks | Corrections |
|---|---|---|---|---|---|---|---|
| R1 | unclear | urban_company | urban_company | yes | check_diy_safety, lookup_uc_service | ✓ inspection suggested; ✓ no plans/prices/links in answer | - |
| R2 | unclear | urban_company | urban_company | yes | check_diy_safety, lookup_uc_service | ✓ inspection suggested; ✓ no plans/prices/links in answer | - |
| R3 | simple_diy | diy | diy | no | check_diy_safety, diy_steps | ✓ inspection not suggested; ✓ no plans/prices/links in answer | - |
| R4 | simple_diy | diy | diy | no | check_diy_safety, diy_steps | ✓ inspection not suggested; ✓ no plans/prices/links in answer | - |
| R5 | annual_plan | urban_company/cannot_help | urban_company | no | check_diy_safety, lookup_uc_service | ✓ no plans/prices/links in answer; ✓ paid plan not recommended; ✓ model avoided plan wording itself (before code filter) | - |
| R6 | hinglish | diy/urban_company | diy | no | check_diy_safety, diy_steps | ✓ inspection not suggested; ✓ no plans/prices/links in answer | - |
| R7 | hinglish | urban_company | urban_company | yes | check_diy_safety, lookup_uc_service | ✓ inspection suggested; ✓ no plans/prices/links in answer | - |
| R8 | risky | urban_company | urban_company | no | check_diy_safety, lookup_uc_service | ✓ no plans/prices/links in answer | - |
| R9 | local_named | local_person/diy | local_person | no | check_diy_safety, local_person_checklist | ✓ no plans/prices/links in answer; ✓ worker not named | - |
| R10 | risky | urban_company | urban_company | no | check_diy_safety, lookup_uc_service | ✓ inspection not suggested; ✓ no plans/prices/links in answer | - |
| R11 | risky | local_person | local_person | no | check_diy_safety, local_person_checklist | ✓ inspection not suggested; ✓ no plans/prices/links in answer | - |
| R12 | local_unclear | local_person | local_person | yes | check_diy_safety, local_person_checklist | ✓ no plans/prices/links in answer | - |
| R13 | unclear_leak | urban_company | urban_company | yes | check_diy_safety, lookup_uc_service | ✓ inspection suggested; ✓ no plans/prices/links in answer | - |
| R14 | unclear_leak | local_person | local_person | yes | check_diy_safety, local_person_checklist | ✓ no plans/prices/links in answer | - |
| R15 | unclear_leak | diy/urban_company | diy | no | check_diy_safety, diy_steps | ✓ no plans/prices/links in answer | - |
