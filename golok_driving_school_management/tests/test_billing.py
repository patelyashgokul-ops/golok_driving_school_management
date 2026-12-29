from odoo import Command, fields
from odoo.addons.account.tests.common import AccountTestInvoicingCommon
from odoo.exceptions import ValidationError


class TestBilling(AccountTestInvoicingCommon):
    @classmethod
    def _create_company(cls, **vals):
        currency = cls.env.ref('base.INR')
        currency.active = True
        vals['currency_id'] = currency.id
        return super()._create_company(**vals)

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.env.user.sudo().write({'group_ids': [Command.link(cls.env.ref('golok_driving_school_management.group_manager').id)]})
        product = cls.env['product.product'].create({
            'name': 'Lessons', 'type': 'service', 'taxes_id': [Command.clear()],
            'property_account_income_id': cls.company_data['default_account_revenue'].id,
        })
        package = cls.env['golok.driving.package'].create(dict(
            name='Basic Car', code='BILL', product_id=product.id, vehicle_type='car',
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

    def test_basic_car_walkthrough(self):
        from datetime import datetime, time, timedelta
        c = self.contract
        self.assertEqual(c.currency_id.name, 'INR')
        teacher = self.env['golok.driving.instructor'].create({'user_id': self.env.uid, 'vehicle_type': 'car'})
        car = self.env['golok.driving.vehicle'].create({
            'registration': 'INR-BASIC', 'vehicle_type': 'car', 'transmission': 'manual'})
        start = datetime.combine(c.admission + timedelta(days=1), time(4))
        for key, item in [('vehicle_id', car), ('instructor_id', teacher)]:
            self.env['golok.driving.availability'].create({
                key: item.id, 'start': start, 'stop': start + timedelta(hours=10)})
        self.env['golok.driving.schedule'].create(dict(
            enrollment_id=c.id, instructor_id=teacher.id, vehicle_id=car.id,
            start=start, count=10, interval=0, weekdays=False)).action_book()
        rows = c.lesson_ids.sorted('start')
        for n in (3, 6):
            self.env['golok.driving.reschedule'].create(dict(
                lesson_id=rows[n].id, start=rows[n].start + timedelta(hours=6),
                vehicle_id=car.id, instructor_id=teacher.id, reason='Practice time change')).action_apply()
        self.assertEqual(len(c.lesson_ids), 10)
        self.assertEqual(len(c.lesson_ids.history_ids), 2)
        rows[:6].action_complete()
        self.assertEqual((c.progress, c.remaining), (60, 4))
        c.action_invoice()
        invoice = c.invoice_ids
        invoice.invoice_date = fields.Date.today()
        invoice.action_post()
        self.pay_with_statement_line(invoice, self.company_data['default_journal_bank'].id, fields.Date.today(), 3000)
        self.assertEqual((c.settled, c.outstanding), (3000, 2000))
        rows[6:].action_complete()
        for n, marks in enumerate((55, 85)):
            exam = self.env['golok.driving.test'].create(dict(
                enrollment_id=c.id, instructor_id=teacher.id, scheduled=start + timedelta(days=n + 1), marks=marks))
            exam.action_result()
            self.assertEqual(exam.result, 'passed' if n else 'failed')
            if not n:
                with self.assertRaises(ValidationError):
                    self.env['golok.driving.certificate'].create({'enrollment_id': c.id})
        certificate = self.env['golok.driving.certificate'].create({'enrollment_id': c.id})
        self.assertEqual((certificate.lessons, c.state), (10, 'completed'))

    def test_credit(self):
        contract = self.contract
        contract.action_invoice()
        invoice = contract.invoice_ids
        invoice.invoice_date = fields.Date.today()
        invoice.action_post()
        self._reverse_invoice(invoice, post=True)
        self.assertEqual(contract.credits, 5000)
        self.assertEqual(contract.outstanding, 0)

    def test_cancelled_invoice(self):
        self.contract.action_invoice()
        original = self.contract.invoice_ids
        original.button_cancel()
        replacement = self.contract.action_invoice()
        self.assertNotEqual(original.id, replacement['res_id'])
        self.assertEqual(self.contract.unbilled, 5000)

    def test_unreconciled(self):
        c = self.contract
        c.action_invoice()
        c.invoice_ids.invoice_date = fields.Date.today()
        c.invoice_ids.action_post()
        payment = self.init_payment(3000, partner=self.partner_a, date=fields.Date.today())
        self.assertEqual(c.outstanding, 5000)
        payment.action_post()
        self.assertEqual(c.outstanding, 5000)
        self.assertEqual(c.settled, 0)
        self.assertEqual(c.invoice_ids.currency_id, c.currency_id)
        self.assertEqual(c.currency_id.name, 'INR')
