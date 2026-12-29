# Sunrise Driving Academy walkthrough

Use an isolated demo database. Enable demo data when installing the application. In Settings grant the test manager access to the fictional Sunrise Driving Academy and switch to that company. The demo creates no posted financial transactions. It activates INR if necessary.

1. Open Training → Packages. Check Basic Car (10 × 30 min, ₹5,000), Advanced (20 × 45 min, ₹12,000), Refresher (5 × 30 min, ₹2,500), Two-Wheeler (10 × 30 min, ₹3,000) and Automatic (15 × 30 min, ₹9,000).
2. Open Learners → Aarav Patel → Enrollments. Basic Car starts at 60% with four lessons left and ten existing records. Inspect the history for lessons 4 and 7. The lesson order on screen follows the new times. Use the original references to identify them.
3. To exercise the booking conflict, choose another confirmed manual car enrollment and an open instructor. Try the same car at the same time as an active lesson. The application must reject the booking. A time directly after another lesson is allowed when free. For a fresh batch use Schedule lessons and open windows for both resources.
4. For payment practice use only a disposable accounting-enabled company with INR journals, accounts and the appropriate taxes. An authorized school manager or school accountant also needs Odoo invoicing rights. Configure the demonstration service with no taxes for the exact figures. Open the enrollment invoice, post it, and reconcile ₹3,000. Check that ₹2,000 remains. A draft payment does not settle the invoice.
5. Complete four more scheduled lessons. Enter the first internal driving test with 55 out of 100 and threshold 70. Finalize the failure, then create another attempt with 85 and finalize it. The earlier result remains visible.
6. As manager open Certificates, create a record for the enrollment, save and print. Try a duplicate. Only one active certificate is allowed. Outstanding fees alone do not block training completion.

The fixture stops at step 2. Subsequent steps can be exercised without recording live transactions. See TEST_RESULTS.md for automated coverage.
