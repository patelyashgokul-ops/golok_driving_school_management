from odoo import Command, fields
from odoo.addons.account.tests.common import AccountTestInvoicingCommon
from odoo.exceptions import ValidationError


class TestBilling(AccountTestInvoicingCommon):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.env.user.sudo().write({'group_ids': [Command.link(cls.env.ref('golok_driving_school_management.group_manager').id)]})
        product = cls.env['product.product'].create({
            'name': 'Lessons', 'type': 'service', 'taxes_id': [Command.clear()],
            'property_account_income_id': cls.company_data['default_account_revenue'].id,
        })
        package = cls.env['golok.driving.package'].create(dict(
            name='Test course', code='BILL', product_id=product.id, vehicle_type='car',
            transmission='manual', lessons=10, minutes=30, validity=60, fee=5000))
        learner = cls.env['golok.driving.learner'].create({'partner_id': cls.partner_a.id})
        cls.contract = cls.env['golok.driving.enrollment'].create({
            'learner_id': learner.id, 'package_id': package.id})
        cls.contract.action_confirm()

    def test_invoice(self):
        action = self.contract.action_invoice()
        self.assertEqual(action['res_id'], self.contract.action_invoice()['res_id'])
        invoice = self.contract.invoice_ids
        self.assertEqual(invoice.partner_id, self.partner_a)
        self.assertEqual(invoice.amount_total, 5000)
        invoice.invoice_date = fields.Date.today()
        with self.assertRaises(ValidationError):
            invoice.invoice_line_ids.price_unit = 6000
            invoice.action_post()
        invoice.action_post()
        self.assertEqual(invoice.state, 'posted')


    def test_settlements(self):
        c = self.contract
        today = fields.Date.today()
        self.assertEqual(c.unbilled, 5000)
        self.env['golok.driving.fee.installment'].create([
            dict(enrollment_id=c.id, amount=value, due=today) for value in (3000, 2000)])
        c.action_check_plan()
        c.action_invoice()
        invoice = c.invoice_ids
        self.assertEqual(c.outstanding, 0)
        invoice.invoice_date = today
        invoice.action_post()
        self.assertEqual(c.outstanding, 5000)
        bank = self.company_data['default_journal_bank']
        self.pay_with_statement_line(invoice, bank.id, today, 3000)
        self.assertEqual((c.settled, c.outstanding), (3000, 2000))
        self.pay_with_statement_line(invoice, bank.id, today, 2000)
        self.assertEqual(c.outstanding, 0)
        self.assertEqual(c.installment_ids.mapped('status'), ['settled', 'settled'])

    def test_statement(self):
        html, kind = self.env['ir.actions.report']._render_qweb_html(
            'golok_driving_school_management.print_fees', self.contract.ids)
        self.assertIn(self.contract.reference.encode(), html)
