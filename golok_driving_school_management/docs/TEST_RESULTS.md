# Baseline and test results

The module directory was empty at initial inspection. Git status reported no repository here or in parent directories. No application code was installed or executed. Paths below are relative to the module directory.

| Inspection | Observed |
|---|---|
| ../../.venv/Scripts/python.exe --version | Python 3.14.6 |
| ../../.venv/Scripts/python.exe ../../odoo-20.0/odoo-bin --version | Odoo Server 20.0 |
| ../../odoo-20.0/odoo/release.py | 20.0 final series. Source commit unverified. |
| Get-Service *postgres* | postgresql-x64-18 running. Database access untested. |
| Local odoo.conf addons_path | Core addons and custom_addons configured |
| Directory inspection | account, contacts, mail, product and web present. Actual module installation and dependency sufficiency pending. |

## Pending execution

0 executed, 0 passed, 0 failed, 110 pending in the [UAT register](REQUIREMENTS_TRACEABILITY.md). No compatibility or release claim. Only the version command was run against Odoo.

Before first install verify the development role can create an isolated disposable database. Use separate fresh databases for demo and no-demo. Verify CLI options against the local source. Record date, source revision, sanitized command, test database type, counts, failures and evidence per run. Preserve all existing databases. Proposed version 20.0.1.0.0, USD 79 and OPL-1 remain subject to review.
