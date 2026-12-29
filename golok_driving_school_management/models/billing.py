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
            lines = move.invoice_line_ids.filtered(lambda line: line.display_type == 'product')
            if (len(lines) != 1 or lines.product_id != contract.product_id or lines.quantity != 1
                    or lines.discount or contract.currency_id.compare_amounts(lines.price_unit, contract.fee)):
                raise ValidationError(self.env._('Post one training service at the agreed unit price.'))
        return super()._post(soft=soft)


class Billing(models.Model):
    _inherit = 'golok.driving.enrollment'

    invoice_ids = fields.One2many('account.move', 'driving_enrollment_id', readonly=True,
                                  groups='account.group_account_invoice')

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
