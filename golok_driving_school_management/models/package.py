from odoo import api, fields, models
from odoo.exceptions import ValidationError


VEHICLES = [('car', 'Car'), ('bike', 'Two-wheeler')]
TRANSMISSIONS = [('manual', 'Manual'), ('automatic', 'Automatic')]


class Package(models.Model):
    _name = 'golok.driving.package'
    _inherit = 'golok.driving.record'
    _description = 'Training package'
    _rec_names_search = ['name', 'code']

    active = fields.Boolean(default=True)
    code = fields.Char(required=True)
    name = fields.Char(required=True)
    vehicle_type = fields.Selection(VEHICLES, required=True)
    transmission = fields.Selection(TRANSMISSIONS, required=True)
    lessons = fields.Integer(required=True, string='Lesson count')
    minutes = fields.Integer(required=True, string='Minutes per lesson')
    validity = fields.Integer(required=True, string='Validity (days)')
    test_required = fields.Boolean(default=True)
    currency_id = fields.Many2one('res.currency', required=True, default=lambda self: self.env.company.currency_id)
    fee = fields.Monetary(required=True)
    product_id = fields.Many2one('product.product', required=True, check_company=True,
                                 ondelete='restrict', domain=[('type', '=', 'service')])

    _unique_code = models.Constraint('UNIQUE(company_id, code)', 'Package code already used.')

    @api.constrains('lessons', 'minutes', 'validity', 'fee', 'product_id', 'currency_id')
    def _validate_package(self):
        for course in self:
            if min(course.lessons, course.minutes, course.validity) <= 0 or course.fee < 0:
                raise ValidationError(self.env._('Use positive lesson counts, minutes and days, and a nonnegative fee.'))
            if not course.currency_id.active or course.product_id.type != 'service' or not course.product_id.active:
                raise ValidationError(self.env._('Select an active currency and service product.'))
