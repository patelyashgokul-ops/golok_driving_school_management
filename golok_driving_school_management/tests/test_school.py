from odoo.tests import TransactionCase


class TestSchool(TransactionCase):
    def test_registry(self):
        for name in ('res.partner', 'product.product', 'account.move'):
            self.assertIn(name, self.env.registry)

    def test_demo_isolation(self):
        school = self.env.ref('golok_driving_school_management.demo_school', raise_if_not_found=False)
        module = self.env['ir.module.module'].search([('name', '=', 'golok_driving_school_management')])
        self.assertEqual(bool(school), bool(module.demo))
        if self.env['ir.module.module'].search([('name', '=', 'base')]).demo:
            self.assertTrue(school, 'Explicit demo install requires the Sunrise fixtures')
        if school:
            for key, count in [('package', 5), ('instructor', 4), ('vehicle', 4), ('learner', 8), ('enrollment', 8)]:
                self.assertEqual(self.env['golok.driving.' + key].search_count([('company_id', '=', school.id)]), count)
            contract = self.env.ref('golok_driving_school_management.demo_enrollment_0')
            self.assertEqual((contract.progress, contract.remaining, len(contract.lesson_ids)), (60, 4, 10))
            self.assertEqual(len(contract.lesson_ids.history_ids), 2)
            self.assertEqual(contract.currency_id.name, 'INR')


