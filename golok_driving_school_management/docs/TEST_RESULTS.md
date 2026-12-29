# Runtime checks — 2026-12-29

Odoo Server 20.0, Python 3.14.6 in project virtual environment, PostgreSQL 18.4 on Windows. Local source release 20.0 final, source commit unavailable. Three isolated databases created from template0 for clean, demo and extracted-archive checks. No existing database was selected.

Commands below use placeholders for the local configuration, isolated data directory and loopback test port. Initial database bootstrap runs discovered zero module tests. Those runs were excluded and the explicit install flag was supplied again.

    python odoo-bin server -c CONFIG -D TEST_DATA -d TEST_DB --http-interface=127.0.0.1 -p TEST_PORT --max-cron-threads=0 --stop-after-init --without-demo=True -i golok_driving_school_management --test-tags=/golok_driving_school_management
    python odoo-bin server -c CONFIG -D DEMO_DATA -d DEMO_DB --http-interface=127.0.0.1 -p DEMO_PORT --max-cron-threads=0 --stop-after-init --with-demo -i golok_driving_school_management --test-tags=/golok_driving_school_management
    python odoo-bin server -c CONFIG -D TEST_DATA -d TEST_DB --http-interface=127.0.0.1 -p TEST_PORT --max-cron-threads=0 --stop-after-init -u golok_driving_school_management --test-tags=/golok_driving_school_management

## Cumulative runs

Counts below are per run from odoo.tests.result. Repeated tests are not additional UAT checks. Each log is stored in the local development evidence directory outside the add-on.

| Run | Passed | Failures | Errors |
|---|---:|---:|---:|
| inst-clean.log | 1 | 0 | 0 |
| inst-demo.log | 1 | 0 | 0 |
| 3-clean.log | 3 | 0 | 0 |
| 4-clean.log | 6 | 0 | 0 |
| 5-clean.log | 7 | 0 | 0 |
| 6-clean.log | 8 | 0 | 0 |
| 7-clean.log | 9 | 0 | 0 |
| 8-clean.log | 10 | 0 | 0 |
| 9-clean.log | 11 | 0 | 1 |
| fix9-clean.log | 12 | 0 | 0 |
| 10-clean.log | 13 | 0 | 0 |
| 11-clean.log | 14 | 0 | 0 |
| 12-clean.log | 16 | 0 | 0 |
| 13-clean.log | 17 | 0 | 0 |
| 14-clean.log | 16 | 0 | 1 |
| fix14-clean.log | 18 | 0 | 0 |
| 15-clean.log | 19 | 0 | 0 |
| 16-clean.log | 20 | 0 | 0 |
| 17-clean.log | 20 | 0 | 1 |
| fix17-clean.log | 20 | 0 | 1 |
| pdf17-clean.log | 21 | 0 | 0 |
| 18-clean.log | 22 | 0 | 0 |
| 19-clean.log | 23 | 0 | 0 |
| 20-clean.log | 25 | 0 | 0 |
| 21-demo.log | 25 | 1 | 0 |
| nodemo21-clean.log | 26 | 0 | 0 |
| fix21-demo.log | 25 | 1 | 0 |
| seed21-demo.log | 26 | 0 | 0 |
| fresh21-demo.log | 26 | 0 | 0 |
| walk21-clean.log | 27 | 0 | 0 |
| 22-clean.log | 34 | 0 | 1 |
| regression22-demo.log | 35 | 0 | 0 |
| fix22-clean.log | 35 | 0 | 0 |
| uat22-clean.log | 38 | 0 | 0 |
| 23-clean.log | 38 | 0 | 0 |

## Scheduling

Step 09 initially failed when repeated inputs retained a generated reference. The create methods now copy incoming dictionaries. The separate concurrency harness required an explicit fee and an active instructor. Run tests/concurrency.py via Odoo shell stdin only on a dedicated disposable database. It commits fictional fixtures. Two independent REPEATABLE READ transactions were synchronized before creation. Each contest had exactly one commit. After a serialization conflict the other transaction retried and rejected the shared slot or the last entitlement. Evidence in race3.log.

A single school guard row serializes booking mutations across companies. This favors consistency over throughput. Load testing remains necessary. A scheduled or started lesson reserves capacity. Completion consumes it. No-show or cancellation frees it. Reschedule preserves its identity. Set explicit open windows for both resources. Blocked intervals override them. Use company contact timezone or UTC. Supplied credential or document expiry dates are enforced, missing dates are allowed.

The server reports missing optional markdown2 for mail rendering. This is a development build. Independent UAT, visual review and release checks remain separate from automated test totals.

## Interpretation and reruns

- Step 14 required assigning the test accountant the separate school manager role to configure a course. Step 17 corrected the internal graduation transition. A stalled PDF renderer was stopped and rendering retried with a dedicated loopback Odoo asset server. The test environment needs the wkhtmltopdf binary, its Odoo engine and reachable assets.
- Both initial Step 21 upgrade checks detected missing fixtures. The seed21 run recorded a demo loader error that Odoo handled by disabling demo data. Its green test count is invalid as demo evidence. The corrected fresh installation loaded 217 external identifiers, compared with zero in the clean database. The later upgrade preserved demo enrollments and lesson history. A stronger assertion checks the base demo flag. The final source also seeds four driving skills for new demo schools.
- Step 22 uncovered stale invoice state before replacement. Explicitly flushing the cancellation resolved the duplicate-index error. A similar flush before retest creation was verified using two attempts in one transaction. The 38-test suite includes INR settlements, refunds via reversal, failed and successful tests, attendance, access checks and rendered certificates.
- The standalone concurrency harness later covered two additional contests. Both invoice requests returned the same record and one certificate was issued. Expected PostgreSQL serialization conflicts were retried in fresh transactions. The harness writes synthetic records only in disposable test databases.
- A local Chromium session opened the school menu, dashboard, learner drilldown and calendar, verified the conflict dialog, and captured the real user interface at 1920 × 1080. The dashboard was also checked at 390 × 844. The screens show fictional data including additional records produced for the screenshots. Four other report PDFs and the certificate were rendered and visually inspected.
- The UAT register links 109 applicable checks to evidence and marks one optional kanban view inapplicable. These are evidence mappings across multiple checks per test. They do not represent 109 independent automated tests. Calendar edits were checked through the same server write path. Browser drag gestures and the full role permutation matrix still warrant manual review.
- Step 24 timing on one local disposable run with 100 synthetic lessons took 2.101 s for batch scheduling, 0.007 s for a calendar data query, 0.220 s for a dashboard metrics read and 5.960 s for a four-page schedule PDF. The fixture was rolled back. This was a smoke check without a production load target.

