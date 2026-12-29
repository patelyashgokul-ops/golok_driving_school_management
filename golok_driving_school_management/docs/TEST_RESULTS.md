# Runtime checks — 2026-12-29

Odoo Server 20.0, Python 3.14.6 in project virtual environment, PostgreSQL 18.4 on Windows. Local source release 20.0 final, source commit unavailable. Two isolated databases created from template0. Both accepted connections. No existing database was selected.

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

## Scheduling

Step 09 initially failed when repeated inputs retained a generated reference. The create methods now copy incoming dictionaries. The separate concurrency harness required an explicit fee and an active instructor. Run tests/concurrency.py via Odoo shell stdin only on a dedicated disposable database. It commits fictional fixtures. Two independent REPEATABLE READ transactions were synchronized before creation. Each contest had exactly one commit. After a serialization conflict the other transaction retried and rejected the shared slot or the last entitlement. Evidence in race3.log.

A single school guard row serializes booking mutations across companies. This favors consistency over throughput. Load testing remains necessary. A scheduled or started lesson reserves capacity. Completion consumes it. No-show or cancellation frees it. Reschedule preserves its identity. Set explicit open windows for both resources. Blocked intervals override them. Use company contact timezone or UTC. Supplied credential or document expiry dates are enforced, missing dates are allowed.

The server reports missing optional markdown2 for mail rendering. This is a development build. Independent UAT, visual review and release checks remain separate from automated test totals.
