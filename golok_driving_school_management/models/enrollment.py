from datetime import timedelta

from odoo import api, fields, models
from odoo.exceptions import ValidationError

from .package import TRANSMISSIONS, VEHICLES


class Enrollment(models.Model):
    _name = 'golok.driving.enrollment'
    _inherit = 'golok.driving.numbered'
    _description = 'Driving enrollment'
    _rec_name = 'reference'
    _order = 'id desc'

    learner_id = fields.Many2one('golok.driving.learner', required=True, check_company=True, ondelete='restrict')
    package_id = fields.Many2one('golok.driving.package', required=True, check_company=True, ondelete='restrict')
    admission = fields.Date(required=True, default=fields.Date.context_today)
    state = fields.Selection([
        ('draft', 'Draft'), ('confirmed', 'Confirmed'), ('in_progress', 'In progress'),
        ('ready_for_test', 'Ready for test'), ('completed', 'Completed'), ('cancelled', 'Cancelled'),
    ], default='draft', required=True, readonly=True, copy=False, index=True)
    course = fields.Char(readonly=True, copy=False)
    expiry = fields.Date(readonly=True, copy=False)
    vehicle_type = fields.Selection(VEHICLES, readonly=True, copy=False)
    transmission = fields.Selection(TRANSMISSIONS, readonly=True, copy=False)
    lessons = fields.Integer(readonly=True, copy=False)
    minutes = fields.Integer(string='Minutes per lesson', readonly=True, copy=False)
    test_required = fields.Boolean(readonly=True, copy=False)
    currency_id = fields.Many2one('res.currency', readonly=True, copy=False)
    fee = fields.Monetary(readonly=True, copy=False)
    product_id = fields.Many2one('product.product', check_company=True, ondelete='restrict', readonly=True, copy=False)
    _terms = ('vehicle_type', 'transmission', 'lessons', 'minutes', 'test_required', 'fee')
    _protected = set(_terms) | {'course', 'expiry', 'currency_id', 'product_id', 'state'}

    @api.model_create_multi
    def create(self, vals_list):
        vals_list = [dict(values) for values in vals_list]
        for vals in vals_list:
            if vals.get('state', 'draft') != 'draft' or (self._protected - {'state'}) & vals.keys():
                raise ValidationError(self.env._('Confirm a draft to set training terms.'))
            vals.update(dict.fromkeys(self._protected, False), state='draft')
        return super().create(vals_list)

    def write(self, vals):
        if self._protected.intersection(vals) or (
            {'admission', 'learner_id', 'package_id'}.intersection(vals)
            and any(r.state != 'draft' for r in self)
        ):
            raise ValidationError(self.env._('Confirmed terms and workflow status are protected.'))
        return super().write(vals)

    def action_confirm(self):
        self.check_access('write')
        for record in self:
            package = record.package_id
            if record.state != 'draft' or not package.active or not record.learner_id.active:
                raise ValidationError(self.env._('Select an active learner and course on a draft.'))
            package._validate_package()
            values = {key: package[key] for key in self._terms}
            values.update(state='confirmed', course=package.name, currency_id=package.currency_id.id,
                          product_id=package.product_id.id,
                          expiry=record.admission + timedelta(days=package.validity - 1))
            super(Enrollment, record).write(values)

    lesson_ids = fields.One2many('golok.driving.lesson', 'enrollment_id', readonly=True)
    completed_count = fields.Integer(compute='_progress', compute_sudo=True)
    remaining = fields.Integer(compute='_progress', compute_sudo=True)
    unbooked = fields.Integer(compute='_progress', compute_sudo=True)
    progress = fields.Float(compute='_progress', compute_sudo=True)

    @api.depends('lesson_ids.state', 'lessons')
    def _progress(self):
        for record in self:
            states = record.lesson_ids.mapped('state')
            done = states.count('completed')
            record.completed_count = done
            record.remaining = record.lessons - done
            record.unbooked = record.remaining - states.count('scheduled') - states.count('in_progress')
            record.progress = 100 * done / record.lessons if record.lessons else 0

    def _advance(self):
        for r in self:
            if r.state in ('confirmed', 'in_progress'):
                state = 'in_progress' if r.remaining else ('ready_for_test' if r.test_required else 'completed')
                super(Enrollment, r).write({'state': state})

    def _graduate(self):
        self.ensure_one()
        if self.state == 'ready_for_test':
            super().write({'state': 'completed'})

    def action_cancel(self):
        self.check_access('write')
        if any(r.state in ('cancelled', 'completed') for r in self):
            raise ValidationError(self.env._('This enrollment is already closed.'))
        super().write({'state': 'cancelled'})

    def action_restart(self):
        self.ensure_one()
        if self.state != 'cancelled':
            raise ValidationError(self.env._('Only cancelled enrollments can be restarted.'))
        draft = self.copy({'admission': fields.Date.context_today(self)})
        return {'type': 'ir.actions.act_window', 'res_model': self._name,
                'view_mode': 'form', 'res_id': draft.id}


class Learner(models.Model):
    _inherit = 'golok.driving.learner'

    enrollment_ids = fields.One2many('golok.driving.enrollment', 'learner_id')
    enrollment_count = fields.Integer(compute='_count_enrollments')

    @api.depends('enrollment_ids')
    def _count_enrollments(self):
        for learner in self:
            learner.enrollment_count = len(learner.enrollment_ids)

    def action_enrollments(self):
        self.ensure_one()
        self.check_access('read')
        return {'type': 'ir.actions.act_window', 'name': self.env._('Enrollments'),
                'res_model': 'golok.driving.enrollment', 'view_mode': 'list,form',
                'domain': [('learner_id', '=', self.id)],
                'context': {'default_learner_id': self.id, 'default_company_id': self.company_id.id}}
