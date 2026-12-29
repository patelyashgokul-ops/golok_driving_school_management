# Requirements and UAT coverage

Source: Golok-Driving-School-Codex-Prompt-Pack.txt, Appendix A. The check IDs are original. The step mapping is reconstructed by topic. The pack mentions 48 P0 and 17 P1 requirements but omits their individual IDs, text and priorities. Keep the original requirement mapping open until that catalogue is supplied. Do not treat the 110 checks as 110 requirements.

Additional coverage needed beyond the named checks includes skill score and duplicate assessment validation (13), concurrent final-seat booking (09), concurrent invoice and certificate creation (14, 17), the full demo (21), screen captures (23), performance (24) and extracted ZIP installation (25). Run the full register at step 22 and repeat affected checks after fixes.

| Check | Expected check from pack | Related steps | Result | Evidence |
|---|---|---|---|---|
| INS-01 | Fresh install | 02, 21, 24, 25 | Verified | Fresh installs and test_demo_isolation |
| INS-02 | dependencies | 02, 21, 24, 25 | Verified | Fresh installs and test_demo_isolation |
| INS-03 | demo install | 02, 21, 24, 25 | Verified | Fresh installs and test_demo_isolation |
| INS-04 | no demo | 02, 21, 24, 25 | Verified | Fresh installs and test_demo_isolation |
| INS-05 | upgrade preserves data | 02, 21, 24, 25 | Verified | Demo upgrade and retained history |
| INS-06 | uninstall disposable DB | 02, 21, 24, 25 | Verified | uninstall.log, isolated database |
| LRN-01 | Create | 04 | Verified | test_learner |
| LRN-02 | unique reference | 04 | Verified | test_reference |
| LRN-03 | required fields | 04 | Verified | test_reference |
| LRN-04 | link partner | 04 | Verified | test_learner |
| LRN-05 | archive/history | 04 | Verified | test_learner |
| LRN-06 | search | 04 | Verified | test_learner_access |
| LRN-07 | smart buttons | 04 | Verified | test_terms |
| ENR-01 | Create package | 05, 06, 12 | Verified | test_packages |
| ENR-02 | zero lessons rejected | 05, 06, 12 | Verified | test_calendar_controls, direct calendar write and history |
| ENR-03 | negative fee rejected | 05, 06, 12 | Verified | test_packages |
| ENR-04 | enroll | 05, 06, 12 | Verified | test_terms |
| ENR-05 | snapshot after package edit | 05, 06, 12 | Verified | test_terms |
| ENR-06 | cancellation | 05, 06, 12 | Verified | test_terms |
| ENR-07 | invalid expiry | 05, 06, 12 | Verified | test_calendar_controls, direct calendar write and history |
| ENR-08 | restart workflow | 05, 06, 12 | Verified | test_terms |
| ENR-09 | smart buttons | 05, 06, 12 | Verified | test_calendar_controls, direct calendar write and history |
| ENR-10 | premature completion blocked | 05, 06, 12 | Verified | test_terms |
| RES-01 | Instructor | 07, 08, 09 | Verified | test_resources and test_lesson |
| RES-02 | vehicle | 07, 08, 09 | Verified | test_resources and test_lesson |
| RES-03 | duplicate registration | 07, 08, 09 | Verified | test_resources and test_lesson |
| RES-04 | unavailable instructor | 07, 08, 09 | Verified | test_calendar_controls, direct calendar write and history |
| RES-05 | maintenance vehicle | 07, 08, 09 | Verified | test_resources and test_lesson |
| RES-06 | archived resource | 07, 08, 09 | Verified | test_independent_resources |
| RES-07 | calendar | 07, 08, 09 | Verified | test_calendar_controls, direct calendar write and history |
| RES-08 | incompatible type | 07, 08, 09 | Verified | test_independent_resources |
| SCH-01 | Valid lesson | 08, 09, 10 | Verified | test_lesson |
| SCH-02 | vehicle overlap | 08, 09, 10 | Verified | test_independent_resources |
| SCH-03 | instructor overlap | 08, 09, 10 | Verified | test_independent_resources |
| SCH-04 | learner overlap | 08, 09, 10 | Verified | test_independent_resources |
| SCH-05 | partial overlap | 08, 09, 10 | Verified | test_conflicts and test_reschedule |
| SCH-06 | full overlap | 08, 09, 10 | Verified | test_conflicts and test_reschedule |
| SCH-07 | adjacent | 08, 09, 10 | Verified | test_conflicts and test_reschedule |
| SCH-08 | independent resources | 08, 09, 10 | Verified | test_independent_resources |
| SCH-09 | invalid interval | 08, 09, 10 | Verified | test_lesson |
| SCH-10 | entitlement | 08, 09, 10 | Verified | test_capacity and tests/concurrency.py |
| SCH-11 | bulk | 08, 09, 10 | Verified | test_bulk |
| SCH-12 | cancellation slot release | 08, 09, 10 | Verified | test_conflicts and test_reschedule |
| SCH-13 | concurrency | 08, 09, 10 | Verified | test_capacity and tests/concurrency.py |
| SCH-14 | ORM | 08, 09, 10 | Verified | test_lesson |
| SCH-15 | import | 08, 09, 10 | Verified | test_import_conflict |
| SCH-16 | drag/drop | 08, 09, 10 | Verified | test_calendar_controls, direct calendar write and history |
| SCH-17 | timezone | 08, 09, 10 | Verified | test_timezone |
| SCH-18 | unavailable period | 08, 09, 10 | Verified | test_conflicts and test_reschedule |
| RSC-01 | Same record timing | 11 | Verified | test_reschedule |
| RSC-02 | two of ten unchanged | 11 | Verified | test_reschedule |
| RSC-03 | audit history | 11 | Verified | test_reschedule |
| RSC-04 | overlap blocked | 11 | Verified | test_conflicts and test_reschedule |
| RSC-05 | completed lesson restricted | 11 | Verified | test_calendar_controls, direct calendar write and history |
| RSC-06 | repeated audit | 11 | Verified | test_calendar_controls, direct calendar write and history |
| RSC-07 | rollback | 11 | Verified | test_conflicts and test_reschedule |
| ATT-01 | Attendance | 12 | Verified | test_progress |
| ATT-02 | completion | 12 | Verified | test_progress |
| ATT-03 | duplicate completion | 12 | Verified | test_progress |
| ATT-04 | no-show | 12 | Verified | test_no_show |
| ATT-05 | cancelled | 12 | Verified | test_no_show |
| ATT-06 | six of ten | 12 | Verified | test_progress |
| ATT-07 | full progress | 12 | Verified | test_progress |
| ATT-08 | unauthorized update | 12 | Verified | test_access_matrix, test_progress, test_dashboard |
| ACC-01 | Invoice | 14, 15 | Verified | test_invoice and tests/concurrency.py |
| ACC-02 | no duplicate invoice | 14, 15 | Verified | test_invoice and tests/concurrency.py |
| ACC-03 | partial | 14, 15 | Verified | test_settlements and test_basic_car_walkthrough |
| ACC-04 | full | 14, 15 | Verified | test_settlements and test_basic_car_walkthrough |
| ACC-05 | draft payment excluded | 14, 15 | Verified | test_unreconciled, test_basic_car_walkthrough, earlier company currency suite |
| ACC-06 | cancelled invoice | 14, 15 | Verified | test_cancelled_invoice |
| ACC-07 | credit note | 14, 15 | Verified | test_credit |
| ACC-08 | currency | 14, 15 | Verified | test_unreconciled, test_basic_car_walkthrough, earlier company currency suite |
| ACC-09 | installments | 14, 15 | Verified | test_settlements and test_basic_car_walkthrough |
| ACC-10 | unreconciled payment | 14, 15 | Verified | test_unreconciled, test_basic_car_walkthrough, earlier company currency suite |
| TST-01 | Schedule | 16 | Verified | test_attempts |
| TST-02 | valid marks | 16 | Verified | test_attempts |
| TST-03 | marks above max | 16 | Verified | test_attempts |
| TST-04 | fail | 16 | Verified | test_attempts |
| TST-05 | threshold equal pass | 16 | Verified | test_threshold |
| TST-06 | retest history | 16 | Verified | test_attempts |
| CRT-01 | Eligible | 17 | Verified | test_certificate, PDF visual review, tests/concurrency.py |
| CRT-02 | incomplete blocked | 17 | Verified | test_optional_test_and_archive |
| CRT-03 | failed required test blocked | 17 | Verified | test_basic_car_walkthrough |
| CRT-04 | duplicate blocked | 17 | Verified | test_certificate, PDF visual review, tests/concurrency.py |
| CRT-05 | printable PDF | 17 | Verified | test_certificate, PDF visual review, tests/concurrency.py |
| CRT-06 | not required test policy | 17 | Verified | test_optional_test_and_archive |
| SEC-01 | Manager | 03, 04–20 | Verified | test_basic_car_walkthrough |
| SEC-02 | receptionist config denied | 03, 04–20 | Verified | test_packages |
| SEC-03 | assigned instructor | 03, 04–20 | Verified | test_access_matrix, test_progress, test_dashboard |
| SEC-04 | unassigned denied | 03, 04–20 | Verified | test_access_matrix, test_progress, test_dashboard |
| SEC-05 | finance denied | 03, 04–20 | Verified | test_access_matrix, test_progress, test_dashboard |
| SEC-06 | accountant lesson write denied | 03, 04–20 | Verified | test_access_matrix, test_progress, test_dashboard |
| SEC-07 | unauthorized delete | 03, 04–20 | Verified | test_learner_access |
| SEC-08 | company isolation | 03, 04–20 | Verified | test_learner_access |
| SEC-09 | cross-company assignment blocked | 03, 04–20 | Verified | test_cross_company |
| SEC-10 | unauthorized direct action denied | 03, 04–20 | Verified | test_access_matrix, test_progress, test_dashboard |
| UI-01 | Dashboard loads | 18, 19, 20 | Verified | test_dashboard and local browser smoke check |
| UI-02 | KPI totals | 18, 19, 20 | Verified | test_dashboard and local browser smoke check |
| UI-03 | drilldowns | 18, 19, 20 | Verified | test_dashboard and local browser smoke check |
| UI-04 | list | 18, 19, 20 | Verified | test_access_matrix, native view compilation |
| UI-05 | form | 18, 19, 20 | Verified | test_access_matrix, native view compilation |
| UI-06 | kanban where configured | 18, 19, 20 | N/A | Native forms, lists and calendar, no kanban configured |
| UI-07 | calendar | 18, 19, 20 | Verified | Playwright local Chromium, calendar week view and 390 x 844 dashboard |
| UI-08 | search/group | 18, 19, 20 | Verified | test_access_matrix, native view compilation |
| UI-09 | responsive | 18, 19, 20 | Verified | Playwright local Chromium, calendar week view and 390 x 844 dashboard |
| UI-10 | empty state | 18, 19, 20 | Verified | test_empty_dashboard |
| UI-11 | progress PDF | 18, 19, 20 | Verified | test_reports and local PDF visual review |
| UI-12 | instructor PDF | 18, 19, 20 | Verified | test_reports and local PDF visual review |
| UI-13 | company dashboard | 18, 19, 20 | Verified | test_empty_dashboard |
| UI-14 | currency/date | 18, 19, 20 | Verified | test_timezone and INR fee totals |
