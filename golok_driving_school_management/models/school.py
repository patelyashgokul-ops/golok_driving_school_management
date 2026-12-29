from odoo import api, fields, models
from odoo.exceptions import ValidationError


class SchoolRecord(models.AbstractModel):
    _name = 'golok.driving.record'
    _description = 'School company ownership'
    _check_company_auto = True

    company_id = fields.Many2one('res.company', default=lambda self: self.env.company,
                                 required=True, index=True, ondelete='restrict')

    def write(self, vals):
        if 'company_id' in vals and any(r.company_id.id != vals['company_id'] for r in self):
            raise ValidationError(self.env._('School records cannot change company.'))
        return super().write(vals)


class NumberedRecord(models.AbstractModel):
    _name = 'golok.driving.numbered'
    _inherit = 'golok.driving.record'
    _description = 'Numbered school record'

    reference = fields.Char(required=True, copy=False, readonly=True, index=True)
    _unique_reference = models.Constraint('UNIQUE(company_id, reference)', 'Reference already used.')

    @api.model_create_multi
    def create(self, vals_list):
        vals_list = [dict(values) for values in vals_list]
        self.check_access('create')
        default = self.default_get(['company_id']).get('company_id')
        for vals in vals_list:
            company = self.env['res.company'].browse(vals.setdefault('company_id', default))
            if company not in self.env.companies:
                raise ValidationError(self.env._('Select an active company.'))
            if not vals.get('reference'):
                vals['reference'] = self.env['ir.sequence'].with_company(company).next_by_code(self._name)
        return super().create(vals_list)

    def write(self, vals):
        if 'reference' in vals:
            raise ValidationError(self.env._('References cannot be changed.'))
        return super().write(vals)


class Learner(models.Model):
    _name = 'golok.driving.learner'
    _inherit = 'golok.driving.numbered'
    _description = 'Driving learner'
    _rec_names_search = ['name', 'reference']

    active = fields.Boolean(default=True)
    partner_id = fields.Many2one('res.partner', required=True, ondelete='restrict', check_company=True)
    name = fields.Char(related='partner_id.name', store=True)
    phone = fields.Char(related='partner_id.phone', compute_sudo=False)
    email = fields.Char(related='partner_id.email', compute_sudo=False)
    emergency_contact = fields.Char(groups='golok_driving_school_management.group_reception')
    birth_date = fields.Date(groups='golok_driving_school_management.group_reception')

    @api.constrains('birth_date', 'partner_id')
    def _validate_identity(self):
        for learner in self:
            learner.partner_id.check_access('read')
            if not learner.name or (learner.birth_date and learner.birth_date > fields.Date.today()):
                raise ValidationError(self.env._('Check the contact name and date of birth.'))
