# Requirements and UAT coverage

Source: Golok-Driving-School-Codex-Prompt-Pack.txt, Appendix A. The check IDs are original. The step mapping is reconstructed by topic. The pack mentions 48 P0 and 17 P1 requirements but omits their individual IDs, text and priorities. Keep the original requirement mapping open until that catalogue is supplied. Do not treat the 110 checks as 110 requirements.

Additional coverage needed beyond the named checks includes skill score and duplicate assessment validation (13), concurrent final-seat booking (09), concurrent invoice and certificate creation (14, 17), the full demo (21), screen captures (23), performance (24) and extracted ZIP installation (25). Run the full register at step 22 and repeat affected checks after fixes.

| Check | Expected check from pack | Related steps | Result | Evidence |
|---|---|---|---|---|
| INS-01 | Fresh install | 02, 21, 24, 25 | Pending | — |
| INS-02 | dependencies | 02, 21, 24, 25 | Pending | — |
| INS-03 | demo install | 02, 21, 24, 25 | Pending | — |
| INS-04 | no demo | 02, 21, 24, 25 | Pending | — |
| INS-05 | upgrade preserves data | 02, 21, 24, 25 | Pending | — |
| INS-06 | uninstall disposable DB | 02, 21, 24, 25 | Pending | — |
| LRN-01 | Create | 04 | Pending | — |
| LRN-02 | unique reference | 04 | Pending | — |
| LRN-03 | required fields | 04 | Pending | — |
| LRN-04 | link partner | 04 | Pending | — |
| LRN-05 | archive/history | 04 | Pending | — |
| LRN-06 | search | 04 | Pending | — |
| LRN-07 | smart buttons | 04 | Pending | — |
| ENR-01 | Create package | 05, 06, 12 | Pending | — |
| ENR-02 | zero lessons rejected | 05, 06, 12 | Pending | — |
| ENR-03 | negative fee rejected | 05, 06, 12 | Pending | — |
| ENR-04 | enroll | 05, 06, 12 | Pending | — |
| ENR-05 | snapshot after package edit | 05, 06, 12 | Pending | — |
| ENR-06 | cancellation | 05, 06, 12 | Pending | — |
| ENR-07 | invalid expiry | 05, 06, 12 | Pending | — |
| ENR-08 | restart workflow | 05, 06, 12 | Pending | — |
| ENR-09 | smart buttons | 05, 06, 12 | Pending | — |
| ENR-10 | premature completion blocked | 05, 06, 12 | Pending | — |
| RES-01 | Instructor | 07, 08, 09 | Pending | — |
| RES-02 | vehicle | 07, 08, 09 | Pending | — |
| RES-03 | duplicate registration | 07, 08, 09 | Pending | — |
| RES-04 | unavailable instructor | 07, 08, 09 | Pending | — |
| RES-05 | maintenance vehicle | 07, 08, 09 | Pending | — |
| RES-06 | archived resource | 07, 08, 09 | Pending | — |
| RES-07 | calendar | 07, 08, 09 | Pending | — |
| RES-08 | incompatible type | 07, 08, 09 | Pending | — |
| SCH-01 | Valid lesson | 08, 09, 10 | Pending | — |
| SCH-02 | vehicle overlap | 08, 09, 10 | Pending | — |
| SCH-03 | instructor overlap | 08, 09, 10 | Pending | — |
| SCH-04 | learner overlap | 08, 09, 10 | Pending | — |
| SCH-05 | partial overlap | 08, 09, 10 | Pending | — |
| SCH-06 | full overlap | 08, 09, 10 | Pending | — |
| SCH-07 | adjacent | 08, 09, 10 | Pending | — |
| SCH-08 | independent resources | 08, 09, 10 | Pending | — |
| SCH-09 | invalid interval | 08, 09, 10 | Pending | — |
| SCH-10 | entitlement | 08, 09, 10 | Pending | — |
| SCH-11 | bulk | 08, 09, 10 | Pending | — |
| SCH-12 | cancellation slot release | 08, 09, 10 | Pending | — |
| SCH-13 | concurrency | 08, 09, 10 | Pending | — |
| SCH-14 | ORM | 08, 09, 10 | Pending | — |
| SCH-15 | import | 08, 09, 10 | Pending | — |
| SCH-16 | drag/drop | 08, 09, 10 | Pending | — |
| SCH-17 | timezone | 08, 09, 10 | Pending | — |
| SCH-18 | unavailable period | 08, 09, 10 | Pending | — |
| RSC-01 | Same record timing | 11 | Pending | — |
| RSC-02 | two of ten unchanged | 11 | Pending | — |
| RSC-03 | audit history | 11 | Pending | — |
| RSC-04 | overlap blocked | 11 | Pending | — |
| RSC-05 | completed lesson restricted | 11 | Pending | — |
| RSC-06 | repeated audit | 11 | Pending | — |
| RSC-07 | rollback | 11 | Pending | — |
| ATT-01 | Attendance | 12 | Pending | — |
| ATT-02 | completion | 12 | Pending | — |
| ATT-03 | duplicate completion | 12 | Pending | — |
| ATT-04 | no-show | 12 | Pending | — |
| ATT-05 | cancelled | 12 | Pending | — |
| ATT-06 | six of ten | 12 | Pending | — |
| ATT-07 | full progress | 12 | Pending | — |
| ATT-08 | unauthorized update | 12 | Pending | — |
| ACC-01 | Invoice | 14, 15 | Pending | — |
| ACC-02 | no duplicate invoice | 14, 15 | Pending | — |
| ACC-03 | partial | 14, 15 | Pending | — |
| ACC-04 | full | 14, 15 | Pending | — |
| ACC-05 | draft payment excluded | 14, 15 | Pending | — |
| ACC-06 | cancelled invoice | 14, 15 | Pending | — |
| ACC-07 | credit note | 14, 15 | Pending | — |
| ACC-08 | currency | 14, 15 | Pending | — |
| ACC-09 | installments | 14, 15 | Pending | — |
| ACC-10 | unreconciled payment | 14, 15 | Pending | — |
| TST-01 | Schedule | 16 | Pending | — |
| TST-02 | valid marks | 16 | Pending | — |
| TST-03 | marks above max | 16 | Pending | — |
| TST-04 | fail | 16 | Pending | — |
| TST-05 | threshold equal pass | 16 | Pending | — |
| TST-06 | retest history | 16 | Pending | — |
| CRT-01 | Eligible | 17 | Pending | — |
| CRT-02 | incomplete blocked | 17 | Pending | — |
| CRT-03 | failed required test blocked | 17 | Pending | — |
| CRT-04 | duplicate blocked | 17 | Pending | — |
| CRT-05 | printable PDF | 17 | Pending | — |
| CRT-06 | not required test policy | 17 | Pending | — |
| SEC-01 | Manager | 03, 04–20 | Pending | — |
| SEC-02 | receptionist config denied | 03, 04–20 | Pending | — |
| SEC-03 | assigned instructor | 03, 04–20 | Pending | — |
| SEC-04 | unassigned denied | 03, 04–20 | Pending | — |
| SEC-05 | finance denied | 03, 04–20 | Pending | — |
| SEC-06 | accountant lesson write denied | 03, 04–20 | Pending | — |
| SEC-07 | unauthorized delete | 03, 04–20 | Pending | — |
| SEC-08 | company isolation | 03, 04–20 | Pending | — |
| SEC-09 | cross-company assignment blocked | 03, 04–20 | Pending | — |
| SEC-10 | unauthorized direct action denied | 03, 04–20 | Pending | — |
| UI-01 | Dashboard loads | 18, 19, 20 | Pending | — |
| UI-02 | KPI totals | 18, 19, 20 | Pending | — |
| UI-03 | drilldowns | 18, 19, 20 | Pending | — |
| UI-04 | list | 18, 19, 20 | Pending | — |
| UI-05 | form | 18, 19, 20 | Pending | — |
| UI-06 | kanban where configured | 18, 19, 20 | Pending | — |
| UI-07 | calendar | 18, 19, 20 | Pending | — |
| UI-08 | search/group | 18, 19, 20 | Pending | — |
| UI-09 | responsive | 18, 19, 20 | Pending | — |
| UI-10 | empty state | 18, 19, 20 | Pending | — |
| UI-11 | progress PDF | 18, 19, 20 | Pending | — |
| UI-12 | instructor PDF | 18, 19, 20 | Pending | — |
| UI-13 | company dashboard | 18, 19, 20 | Pending | — |
| UI-14 | currency/date | 18, 19, 20 | Pending | — |
