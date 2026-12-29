from odoo import api, fields, models
from odoo.exceptions import ValidationError

from .package import TRANSMISSIONS, VEHICLES


class Instructor(models.Model):
    _name = 'golok.driving.instructor'
    _inherit = 'golok.driving.record'
    _description = 'Driving instructor'

    active = fields.Boolean(default=True)
    user_id = fields.Many2one('res.users', required=True, ondelete='restrict', check_company=True,
                              domain=[('share', '=', False)])
    name = fields.Char(related='user_id.name', store=True)
    phone = fields.Char(related='user_id.partner_id.phone', compute_sudo=False)
    licence = fields.Char(groups='golok_driving_school_management.group_manager')
    licence_expiry = fields.Date()
    experience = fields.Integer(string='Experience (years)')
    vehicle_type = fields.Selection(VEHICLES + [('both', 'Both')], required=True)

    _unique_user = models.Constraint('UNIQUE(company_id,user_id)', 'This instructor is already registered.')

    @api.constrains('user_id', 'experience')
    def _validate_user(self):
        for record in self:
            if record.user_id.share or record.experience < 0:
                raise ValidationError(self.env._('Select an internal user and nonnegative experience.'))


class Vehicle(models.Model):
    _name = 'golok.driving.vehicle'
    _inherit = 'golok.driving.record'
    _description = 'Training vehicle'
    _rec_name = 'registration'

    registration = fields.Char(required=True)
    active = fields.Boolean(default=True)
    vehicle_type = fields.Selection(VEHICLES, required=True)
    transmission = fields.Selection(TRANSMISSIONS, required=True)
    brand = fields.Char()
    model = fields.Char()
    insurance_expiry = fields.Date()
    fitness_expiry = fields.Date()
    status = fields.Selection([('available', 'Available'), ('maintenance', 'Maintenance'),
                               ('inactive', 'Inactive')], required=True, default='available')

    _unique_registration = models.Constraint('UNIQUE(registration)', 'Registration already in use.')

    @api.model
    def _normalize(self, vals):
        if 'registration' in vals:
            value = ''.join((vals['registration'] or '').upper().split()).replace('-', '')
            if not value or not value.isalnum():
                raise ValidationError(self.env._('Enter a valid vehicle registration.'))
            vals['registration'] = value
        return vals

    @api.model_create_multi
    def create(self, vals_list):
        vals_list = [dict(values) for values in vals_list]
        return super().create([self._normalize(vals) for vals in vals_list])

    def write(self, vals):
        return super().write(self._normalize(dict(vals)))

