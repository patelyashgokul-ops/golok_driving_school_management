from odoo import Command, api, fields, models
from odoo.exceptions import AccessError, ValidationError


class Move(models.Model):
    _inherit = 'account.move'

    driving_enrollment_id = fields.Many2one('golok.driving.enrollment', copy=False, readonly=True,
                                            check_company=True, ondelete='restrict', index=True)
    _one_training_invoice = models.UniqueIndex(
        "(driving_enrollment_id) WHERE driving_enrollment_id IS NOT NULL AND state != 'cancel' AND move_type = 'out_invoice'"
    )

    def write(self, vals):
        if 'driving_enrollment_id' in vals:
            raise ValidationError(self.env._('The enrollment link cannot be reassigned.'))
        return super().write(vals)

    @api.constrains('driving_enrollment_id', 'company_id', 'currency_id', 'partner_id', 'move_type', 'state')
    def _check_training_invoice(self):
        for move in self.filtered('driving_enrollment_id'):
            enrollment = move.driving_enrollment_id
            enrollment._check_billing()
            if (move.move_type != 'out_invoice' or move.partner_id != enrollment.learner_id.partner_id
                    or move.currency_id != enrollment.currency_id or move.company_id != enrollment.company_id):
                raise ValidationError(self.env._('Invoice details must match the enrollment.'))

    def _post(self, soft=True):
        for move in self.filtered('driving_enrollment_id'):
            contract = move.driving_enrollment_id
            contract._check_billing()
            if contract.state in ('cancelled', 'draft'):
                raise ValidationError(self.env._('Cannot post an invoice for an inactive agreement.'))
            lines = move.invoice_line_ids.filtered(lambda line: line.display_type == 'product')
            if (len(lines) != 1 or lines.product_id != contract.product_id or lines.quantity != 1
                    or lines.discount or contract.currency_id.compare_amounts(lines.price_unit, contract.fee)):
                raise ValidationError(self.env._('Post one training service at the agreed unit price.'))
        return super()._post(soft=soft)


class Billing(models.Model):
    _inherit = 'golok.driving.enrollment'

    invoice_ids = fields.One2many('account.move', 'driving_enrollment_id', readonly=True,
                                  groups='account.group_account_invoice')

    can_bill = fields.Boolean(compute='_can_bill')

    @api.depends_context('uid')
    def _can_bill(self):
        allowed = self.env.su or (self.env.user.has_group('account.group_account_invoice') and any(
            self.env.user.has_group('golok_driving_school_management.group_' + role)
            for role in ('manager', 'accountant')
        ))
        for record in self:
            record.can_bill = allowed

    def _check_billing(self):
        self.ensure_one()
        self.check_access('read')
        if not self.env.su and not (self.env.user.has_group('account.group_account_invoice') and any(
            self.env.user.has_group('golok_driving_school_management.group_' + role)
            for role in ('manager', 'accountant')
        )):
            raise AccessError(self.env._('School finance and invoicing permissions are required.'))

    def action_invoice(self):
        self._check_billing()
        invoices = self.invoice_ids.filtered(lambda m: m.state != 'cancel')
        if not invoices:
            if self.state in ('draft', 'cancelled') or self.product_id.type != 'service' or not self.product_id.active:
                raise ValidationError(self.env._('Confirm the course and check its service product first.'))
            self.env['account.move'].check_access('create')
            self.invoice_ids.flush_recordset(['state'])
            self.env['golok.driving.guard']._serialize()
            invoices = self.env['account.move'].with_company(self.company_id).create({
                'move_type': 'out_invoice', 'partner_id': self.learner_id.partner_id.id,
                'company_id': self.company_id.id, 'currency_id': self.currency_id.id,
                'driving_enrollment_id': self.id, 'invoice_origin': self.reference,
                'invoice_line_ids': [Command.create({'product_id': self.product_id.id,
                    'name': self.course, 'price_unit': self.fee, 'quantity': 1})],
            })
        return {'type': 'ir.actions.act_window', 'res_model': 'account.move', 'view_mode': 'form',
                'res_id': invoices.id}


class FeePlan(models.Model):
    _inherit = 'golok.driving.enrollment'

    installment_ids = fields.One2many('golok.driving.fee.installment', 'enrollment_id',
                                      groups='account.group_account_invoice')
    billed = fields.Monetary(compute='_balances', groups='account.group_account_invoice')
    outstanding = fields.Monetary(compute='_balances', groups='account.group_account_invoice')
    settled = fields.Monetary(compute='_balances', groups='account.group_account_invoice')
    credits = fields.Monetary(compute='_balances', groups='account.group_account_invoice')
    unbilled = fields.Monetary(compute='_balances', groups='account.group_account_invoice')

    @api.depends('invoice_ids.state', 'invoice_ids.amount_residual', 'invoice_ids.amount_total',
                 'invoice_ids.reversal_move_ids.state', 'invoice_ids.reversal_move_ids.amount_residual',
                 'invoice_ids.reversal_move_ids.amount_total', 'fee', 'state')
    @api.depends_context('uid')
    def _balances(self):
        for r in self:
            if not r.can_bill:
                r.billed = r.settled = r.credits = r.outstanding = r.unbilled = 0
                continue
            posted = r.invoice_ids.filtered(lambda move: move.state == 'posted')
            credits = posted.reversal_move_ids.filtered(lambda m: m.state == 'posted' and m.move_type == 'out_refund')
            r.credits = sum(credits.mapped('amount_total'))
            r.billed = sum(posted.mapped('amount_total')) - r.credits
            r.outstanding = sum(posted.mapped('amount_residual')) - sum(credits.mapped('amount_residual'))
            r.settled = r.billed - r.outstanding
            r.unbilled = 0 if posted or r.state == 'cancelled' else r.fee

    def action_check_plan(self):
        self.ensure_one()
        self._check_billing()
        if self.currency_id.compare_amounts(sum(self.installment_ids.mapped('amount')), self.fee):
            raise ValidationError(self.env._('Installments must total the agreed fee.'))
        return {'type': 'ir.actions.client', 'tag': 'display_notification',
                'params': {'message': self.env._('Installments match the agreement.'), 'type': 'success'}}


class Installment(models.Model):
    _name = 'golok.driving.fee.installment'
    _inherit = 'golok.driving.record'
    _description = 'Training fee installment'
    _order = 'due, id'
    _rec_name = 'due'

    enrollment_id = fields.Many2one('golok.driving.enrollment', required=True, check_company=True, ondelete='restrict')
    due = fields.Date(required=True)
    currency_id = fields.Many2one(related='enrollment_id.currency_id')
    amount = fields.Monetary(required=True)
    status = fields.Selection([('planned', 'Planned'), ('partial', 'Partly settled'), ('settled', 'Settled'),
                               ('overdue', 'Overdue')], compute='_status')

    @api.constrains('amount', 'enrollment_id', 'due')
    def _validate_amounts(self):
        self.env['golok.driving.guard']._serialize()
        for line in self:
            contract = line.enrollment_id
            contract._check_billing()
            if contract.state in ('draft', 'cancelled') or line.amount <= 0 or contract.currency_id.compare_amounts(
                    sum(contract.installment_ids.mapped('amount')), contract.fee) > 0:
                raise ValidationError(self.env._('Use a positive installment within the agreed fee.'))

    @api.depends('enrollment_id.settled', 'enrollment_id.credits', 'enrollment_id.installment_ids.amount',
                 'enrollment_id.installment_ids.due')
    def _status(self):
        for contract in self.enrollment_id:
            available = contract.settled + contract.credits
            for line in contract.installment_ids.sorted('due'):
                if contract.currency_id.compare_amounts(available, line.amount) >= 0:
                    line.status = 'settled'
                elif line.due < fields.Date.context_today(line):
                    line.status = 'overdue'
                else:
                    line.status = 'partial' if available > 0 else 'planned'
                available -= line.amount


class FeeReport(models.Model):
    _inherit = 'golok.driving.enrollment'

    def check_fee_report(self):
        self._check_billing()
        return True

