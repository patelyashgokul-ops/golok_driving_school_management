from odoo import api, fields, models
from odoo.exceptions import ValidationError


class Completion(models.Model):
    _inherit = 'golok.driving.enrollment'

    def _graduate(self):
        self.ensure_one()
        if self.state == 'ready_for_test':
            super().write({'state': 'completed'})


class Certificate(models.Model):
    _name = 'golok.driving.certificate'
    _inherit = 'golok.driving.numbered'
    _description = 'Training certificate'
    _rec_name = 'reference'

    enrollment_id = fields.Many2one('golok.driving.enrollment', required=True, ondelete='restrict', check_company=True)
    learner = fields.Char(readonly=True, required=True)
    course = fields.Char(readonly=True, required=True)
    lessons = fields.Integer(readonly=True, required=True)
    issued = fields.Date(readonly=True, required=True)
    completion = fields.Date(readonly=True, required=True)
    signer = fields.Char(readonly=True, required=True)
    revoked = fields.Boolean(readonly=True, default=False)
    _one_active = models.UniqueIndex('(enrollment_id) WHERE revoked IS NOT TRUE')

    @api.model_create_multi
    def create(self, vals_list):
        self.check_access('create')
        self.env['golok.driving.guard']._serialize()
        result = self.browse()
        for vals in vals_list:
            contract = self.env['golok.driving.enrollment'].browse(vals.get('enrollment_id'))
            contract.check_access('read')
            if (contract.state not in ('ready_for_test', 'completed') or contract.remaining or
                    self.search_count([('enrollment_id', '=', contract.id), ('revoked', '=', False)])):
                raise ValidationError(self.env._('Check training completion and existing certificates.'))
            passed = self.env['golok.driving.test'].search([
                ('enrollment_id', '=', contract.id), ('result', '=', 'passed')], limit=1)
            if contract.test_required and not passed:
                raise ValidationError(self.env._('The learner must pass the required test.'))
            contract._graduate()
            today = fields.Date.context_today(self)
            prior = self.search([('enrollment_id', '=', contract.id)], limit=1)
            result |= super().create(dict(company_id=contract.company_id.id, enrollment_id=contract.id,
                signer=self.env.user.name, issued=today, completion=prior.completion or today,
                learner=contract.learner_id.name, course=contract.course,
                lessons=contract.completed_count, revoked=False))
        return result

    def write(self, vals):
        raise ValidationError(self.env._('Revoke a certificate and issue a new one to correct it.'))

    def action_revoke(self):
        self.check_access('write')
        self.env['golok.driving.guard']._serialize()
        super().write({'revoked': True})

    def action_print(self):
        self.check_access('read')
        return self.env.ref('golok_driving_school_management.print_certificate').report_action(self)
