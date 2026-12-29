# Driving School Management System

Golok · Odoo 20.0 Community · 20.0.1.0.0

**Unverified release candidate.** Review [test evidence](docs/TEST_RESULTS.md), [coverage](docs/REQUIREMENTS_TRACEABILITY.md) and [limitations](docs/RELEASE.md) before considering a rollout. Licensing and publisher details are provisional.

## Install on a development database

1. Extract the archive into an add-ons directory. Confirm that the module folder directly contains __manifest__.py. Add its parent directory to addons_path and restart Odoo.
2. Use a disposable Odoo 20.0 Community database. Include demo data only for a practice installation. Refresh the Apps list in developer mode, find Driving School Management System and install. The dependencies are base, contacts, mail, product, account and web.
3. Open Settings → Users. Assign school roles and allowed companies using [the access matrix](docs/ACCESS.md). School finance staff also need Odoo invoicing rights. Use a supported PDF renderer and a report URL reachable from the Odoo host.
4. Before upgrading an existing installation, back it up and rehearse the upgrade on a separate copy. Update the app list, upgrade this module and verify the same references, enrollment terms, invoices and lesson history remain.

## Operating guide

1. **Set up the school.** Select the company, set the timezone on its contact and configure the accounting chart, sale journal, taxes and service products. The dashboard uses the selected company and the user's local day. Its week begins on Monday. The scheduled count includes in-progress sessions. Vehicle availability means open and free right now. Outstanding fees are shown in the selected currency only.
2. **Configure resources.** Under Resources create an instructor linked to an active internal user. Give that user the Instructor role. Enter vehicle registration, transmission and status. Configure an open availability window for each instructor and vehicle separately. Use blocked windows for exceptions. Resolve future bookings before changing availability or maintenance status. Document dates, if supplied, must cover the lesson.
3. **Agree on a package.** Under Training → Packages choose the vehicle, lesson count, minutes per lesson, validity in days, test requirement, price, currency and service product. Admission is day one. Open Learners, link or create a contact, then create and confirm an enrollment. Confirmation preserves the agreement when the package changes. Cancel open lessons before cancelling the enrollment. New enrollment on a cancelled record starts a separate draft.
4. **Schedule lessons.** Choose Schedule lessons for a batch. Set zero days between lessons for consecutive slots, or a positive interval for recurring sessions. Weekend skipping is optional. The school timezone determines each local day. Avoid ambiguous daylight-saving times. A conflicting batch is rejected as a unit. Use the calendar to review resource assignments. Open the scheduled lesson and choose Reschedule to change it with a reason. Direct drag changes to scheduled records are blocked.
5. **Record attendance.** Use Start, Complete or No show. A completed lesson counts once. A cancelled or missed lesson releases capacity and remains in history. Create a replacement against the original agreement. Remaining means all unfinished lessons. Unbooked excludes slots already reserved. Authorized staff should enter actual attendance only. Completion is staff-confirmed and does not use a server-clock cutoff.
6. **Assess skills.** Configure skills for each company. Use Assessments to record one score per skill per started or completed lesson, from 1 (needs practice) to 5 (proficient). Review the learner's lesson history and progress on the enrollment.
7. **Invoice and reconcile.** Open Fees and select an enrollment. Enter planned amounts and dates, then use Check total. Save a complete plan matching the fee. Invoice opens the existing invoice or creates one draft using the agreed unit price. The product's native tax settings apply. Check taxes, journal and total before posting. Register and reconcile payments in Odoo. Schedule allocations apply oldest due dates first. Posted credits reduce net billing. Outstanding is the signed open balance. Settled includes reconciled adjustments and is not a cash ledger. Before posting, the contract amount appears as unbilled. A cancelled invoice may be replaced. A posted invoice requires the native credit workflow.
8. **Test and certify.** When all required lessons are complete, create an internal test and finalize the marks. The passing threshold is inclusive. A retest uses a new attempt. Test times are informational and do not reserve a car or instructor. A manager may issue one active certificate after training and any required test. Revoke before reissuing. A course without a required test completes at the last lesson. Unpaid fees alone do not prevent a certificate. This document confirms internal training only.
9. **Report.** Select a report menu, filter by company, enrollment or date with native search, select the desired rows and choose Print. Use native export where permitted. The training certificate has its own Print certificate button.

## Troubleshooting and FAQ

- **Why is a slot rejected?** Check both resource windows, dates, transmission, existing bookings and unbooked lesson count. Adjacent slots are allowed. Resolve conflicting scheduled lessons before blocking time.
- **Why is an invoice missing?** Check the company, native accounting permissions, school role, product type and sale journal. A draft or unreconciled payment does not reduce outstanding charges.
- **Why is a certificate unavailable?** Check enrollment status, test result, remaining lessons, manager rights and any earlier active certificate.
- **Why does PDF printing stall?** Verify the configured report engine and access to Odoo report assets from the renderer. Use a separate local asset server when automated tests hold the HTTP transaction.
- **What is excluded?** Government licensing, RTO, GPS tracking, a portal, a separate mobile application and external integrations.

[Example walkthrough](docs/DEMO_GUIDE.md) · [Planning document in Gujarati](docs/IMPLEMENTATION_PLAN.md) · [Reconstructed scope](docs/SCOPE.md)
