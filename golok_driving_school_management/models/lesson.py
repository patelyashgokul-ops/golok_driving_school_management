from datetime import timedelta

from odoo import api, fields, models
from odoo.exceptions import ValidationError

BLOCKING = ('scheduled', 'in_progress', 'completed')
SLOTS = {'start', 'stop', 'vehicle_id', 'instructor_id'}


class Availability(models.Model):
    _name = 'golok.driving.availability'
    _inherit = 'golok.driving.record'
    _description = 'Resource availability'
    _rec_name = 'start'

    instructor_id = fields.Many2one('golok.driving.instructor', check_company=True, ondelete='restrict')
    vehicle_id = fields.Many2one('golok.driving.vehicle', check_company=True, ondelete='restrict')
    start = fields.Datetime(required=True, index=True)
    stop = fields.Datetime(required=True)
    blocked = fields.Boolean()

    @api.constrains('start', 'stop', 'instructor_id', 'vehicle_id')
    def _validate_interval(self):
        for slot in self:
            if slot.start >= slot.stop or bool(slot.instructor_id) == bool(slot.vehicle_id):
                raise ValidationError(self.env._('Choose one resource and a positive interval.'))


class Lesson(models.Model):
    _name = 'golok.driving.lesson'
    _inherit = 'golok.driving.numbered'
    _description = 'Driving lesson'
    _rec_name = 'reference'
    _order = 'start, id'

    enrollment_id = fields.Many2one('golok.driving.enrollment', required=True, check_company=True,
                                    index=True, ondelete='restrict')
    learner_id = fields.Many2one(related='enrollment_id.learner_id', store=True, index=True)
    learner_name = fields.Char(related='learner_id.name', store=True)
    instructor_id = fields.Many2one('golok.driving.instructor', required=True, check_company=True,
                                    index=True, ondelete='restrict')
    vehicle_id = fields.Many2one('golok.driving.vehicle', required=True, check_company=True,
                                 index=True, ondelete='restrict')
    start = fields.Datetime(required=True, index=True)
    stop = fields.Datetime(required=True, index=True)
    minutes = fields.Integer(related='enrollment_id.minutes', store=True)
    notes = fields.Text()
    attendance = fields.Selection([('pending', 'Pending'), ('present', 'Present'), ('absent', 'Absent')],
                                  required=True, default='pending', readonly=True, copy=False)
    state = fields.Selection([
        ('draft', 'Draft'), ('scheduled', 'Scheduled'), ('in_progress', 'In progress'),
        ('completed', 'Completed'), ('no_show', 'No show'), ('cancelled', 'Cancelled'),
    ], default='scheduled', required=True, readonly=True, copy=False, index=True)

    @api.model_create_multi
    def create(self, vals_list):
        vals_list = [dict(values) for values in vals_list]
        for vals in vals_list:
            if vals.get('state', 'scheduled') not in ('draft', 'scheduled') or vals.get('attendance', 'pending') != 'pending':
                raise ValidationError(self.env._('Create a draft or scheduled lesson.'))
            vals.setdefault('state', 'scheduled')
            vals['attendance'] = 'pending'
        records = super().create(vals_list)
        records._check_slots()
        return records

    def write(self, vals):
        if {'state', 'attendance', 'enrollment_id'} & vals.keys() or (
            SLOTS.intersection(vals) and any(r.state != 'draft' for r in self)
        ):
            raise ValidationError(self.env._('Use the lesson workflow to change a booking.'))
        result = super().write(vals)
        if SLOTS.intersection(vals):
            self._check_slots()
        return result

    def _check_slots(self):
        for lesson in self:
            contract = lesson.enrollment_id
            teacher, car = lesson.instructor_id, lesson.vehicle_id
            if contract.state not in ('confirmed', 'in_progress') or not contract.learner_id.active:
                raise ValidationError(self.env._('A current enrollment is required.'))
            if lesson.stop - lesson.start != timedelta(minutes=contract.minutes) or contract.minutes <= 0:
                raise ValidationError(self.env._('Use the agreed lesson duration.'))
            local = lesson.with_context(tz=lesson.company_id.partner_id.tz or 'UTC')
            first = fields.Datetime.context_timestamp(local, lesson.start).date()
            last = fields.Datetime.context_timestamp(local, lesson.stop - timedelta(seconds=1)).date()
            if not contract.admission <= first <= last <= contract.expiry:
                raise ValidationError(self.env._('The lesson is outside the course dates.'))
            if (not teacher.active or not teacher.user_id.active or not car.active or car.status != 'available'
                    or teacher.vehicle_type not in ('both', contract.vehicle_type)
                    or car.vehicle_type != contract.vehicle_type or car.transmission != contract.transmission
                    or any(date and date < last for date in (teacher.licence_expiry, car.insurance_expiry, car.fitness_expiry))):
                raise ValidationError(self.env._('Check resource status, vehicle compatibility and expiry dates.'))
            windows = self.env['golok.driving.availability']
            for key in ('instructor_id', 'vehicle_id'):
                resource = [(key, '=', lesson[key].id)]
                if not windows.search_count(resource + [('blocked', '=', False), ('start', '<=', lesson.start),
                                                         ('stop', '>=', lesson.stop)], limit=1) or windows.search_count(
                        resource + [('blocked', '=', True), ('start', '<', lesson.stop), ('stop', '>', lesson.start)], limit=1):
                    raise ValidationError(self.env._('Both resources need an open window without a block.'))

    def _transition(self, allowed, state, **vals):
        self.check_access('write')
        if any(r.state not in allowed for r in self):
            raise ValidationError(self.env._('Invalid lesson transition.'))
        super().write(dict(vals, state=state))
        if state == 'scheduled':
            self._check_slots()

    def action_schedule(self):
        self._transition(('draft',), 'scheduled')

    def action_cancel(self):
        self._transition(('scheduled', 'draft'), 'cancelled')

