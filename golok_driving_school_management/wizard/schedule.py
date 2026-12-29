from datetime import timedelta, timezone
from zoneinfo import ZoneInfo

from odoo import fields, models
from odoo.exceptions import ValidationError


class Schedule(models.TransientModel):
    _name = 'golok.driving.schedule'
    _description = 'Schedule lessons'
    _check_company_auto = True

    company_id = fields.Many2one('res.company', required=True, default=lambda self: self.env.company)
    enrollment_id = fields.Many2one('golok.driving.enrollment', required=True, check_company=True)
    instructor_id = fields.Many2one('golok.driving.instructor', required=True, check_company=True)
    vehicle_id = fields.Many2one('golok.driving.vehicle', required=True, check_company=True)
    start = fields.Datetime(required=True)
    count = fields.Integer(required=True, default=1)
    interval = fields.Integer(string='Days between lessons (0 for consecutive slots)', default=1)
    weekdays = fields.Boolean(string='Skip weekends', default=True)

    def action_book(self):
        self.ensure_one()
        self.check_access('read')
        contract = self.enrollment_id
        if (not contract.expiry or not 0 < self.count <= contract.lessons
                or not 0 <= self.interval <= 1 + (contract.expiry - contract.admission).days):
            raise ValidationError(self.env._('Check the requested count and interval.'))
        zone = ZoneInfo(self.company_id.partner_id.tz or 'UTC')
        local = self.start.replace(tzinfo=timezone.utc).astimezone(zone).replace(tzinfo=None)
        duration = timedelta(minutes=contract.minutes)
        values = []
        for index in range(self.count):
            while self.weekdays and local.weekday() > 4:
                local += timedelta(days=1)
            stamp = local.replace(tzinfo=zone)
            start = stamp.astimezone(timezone.utc).replace(tzinfo=None)
            if (start.replace(tzinfo=timezone.utc).astimezone(zone).replace(tzinfo=None) != local
                    or stamp.utcoffset() != stamp.replace(fold=1).utcoffset()):
                raise ValidationError(self.env._('Choose a time outside the daylight saving transition.'))
            values.append(dict(company_id=self.company_id.id, enrollment_id=contract.id,
                               instructor_id=self.instructor_id.id, vehicle_id=self.vehicle_id.id,
                               start=start, stop=start + duration))
            local += timedelta(days=self.interval) if self.interval else duration
        lessons = self.env['golok.driving.lesson'].create(values)
        return {'type': 'ir.actions.act_window', 'res_model': lessons._name, 'name': self.env._('Booked lessons'),
                'view_mode': 'list,calendar,form', 'domain': [('id', 'in', lessons.ids)]}


class Reschedule(models.TransientModel):
    _name = 'golok.driving.reschedule'
    _description = 'Move scheduled lesson'
    _check_company_auto = True

    company_id = fields.Many2one('res.company', required=True, default=lambda self: self.env.company)
    lesson_id = fields.Many2one('golok.driving.lesson', required=True, check_company=True)
    instructor_id = fields.Many2one('golok.driving.instructor', required=True, check_company=True)
    vehicle_id = fields.Many2one('golok.driving.vehicle', required=True, check_company=True)
    start = fields.Datetime(required=True)
    reason = fields.Char(required=True)

    def action_apply(self):
        self.ensure_one()
        self.check_access('read')
        self.lesson_id._move_slot(self)
        return {'type': 'ir.actions.act_window_close'}
