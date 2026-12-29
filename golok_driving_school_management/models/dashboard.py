from datetime import datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo

from odoo import api, fields, models
from odoo.exceptions import AccessError


class Dashboard(models.TransientModel):
    _name = 'golok.driving.dashboard'
    _description = 'School overview'
    _rec_name = 'company_id'

    company_id = fields.Many2one('res.company', required=True, default=lambda self: self.env.company)
    currency_id = fields.Many2one('res.currency', required=True, default=lambda self: self.env.company.currency_id)
    operations = fields.Boolean(compute='_metrics')
    finance = fields.Boolean(compute='_metrics')
    training = fields.Boolean(compute='_metrics')
    balance = fields.Monetary(compute='_metrics')
    learners = fields.Integer(compute='_metrics')
    instructors = fields.Integer(compute='_metrics')
    vehicles = fields.Integer(compute='_metrics')
    today = fields.Integer(compute='_metrics')
    pending = fields.Integer(compute='_metrics')
    week = fields.Integer(compute='_metrics')
    done = fields.Integer(compute='_metrics')

    def _domains(self):
        self.ensure_one()
        company = self.company_id
        if company not in self.env.companies:
            raise AccessError(self.env._('Select an active company.'))
        base = [('company_id', '=', company.id)]
        zone = ZoneInfo(self.env.context.get('tz') or self.env.user.tz or 'UTC')
        now = fields.Datetime.now()
        day = now.replace(tzinfo=timezone.utc).astimezone(zone).date()
        monday = day - timedelta(days=day.weekday())

        def period(first, length):
            def utc(date):
                return datetime.combine(date, time.min, zone).astimezone(timezone.utc).replace(tzinfo=None)
            return [('start', '>=', utc(first)), ('start', '<', utc(first + timedelta(days=length)))]

        domains = {}
        lesson = self.env['golok.driving.lesson']
        if lesson.has_access('read'):
            domains.update(
                today=('lesson', base + period(day, 1) + [('state', 'in', ('scheduled', 'in_progress', 'completed'))]),
                week=('lesson', base + period(monday, 7) + [('state', 'in', ('scheduled', 'in_progress'))]),
                done=('lesson', base + period(monday, 7) + [('state', '=', 'completed')]),
                pending=('test', base + [('result', '=', 'scheduled')]))
        if self.env.user.has_group('golok_driving_school_management.group_reception') or self.env.su:
            interval = base + [('start', '<=', now), ('stop', '>', now)]
            windows = self.env['golok.driving.availability'].search(interval)
            busy = lesson.search(interval + [('state', 'in', ('scheduled', 'in_progress', 'completed'))]).vehicle_id
            vehicles = windows.filtered(lambda w: not w.blocked).vehicle_id - windows.filtered('blocked').vehicle_id - busy
            domains.update(
                learners=('learner', base + [('active', '=', True)]),
                instructors=('instructor', base + [('active', '=', True), ('user_id.active', '=', True)]),
                vehicles=('vehicle', base + [('id', 'in', vehicles.ids), ('status', '=', 'available'),
                                              '|', ('insurance_expiry', '=', False), ('insurance_expiry', '>=', day),
                                              '|', ('fitness_expiry', '=', False), ('fitness_expiry', '>=', day)]))
        if (self.env.su or self.env.user.has_group('account.group_account_invoice') and (
            self.env.user.has_group('golok_driving_school_management.group_manager') or
            self.env.user.has_group('golok_driving_school_management.group_accountant')
        )):
            domains['balance'] = ('enrollment', base + [('currency_id', '=', self.currency_id.id),
                                                        ('invoice_ids.state', '=', 'posted')])
        return domains

    @api.depends('currency_id', 'company_id')
    @api.depends_context('uid', 'tz', 'company')
    def _metrics(self):
        for row in self:
            domains = row._domains()
            row.operations = 'learners' in domains
            row.training = 'today' in domains
            row.finance = 'balance' in domains
            for key in ('learners', 'instructors', 'vehicles', 'today', 'pending', 'week', 'done', 'balance'):
                value = 0
                if key in domains:
                    name, domain = domains[key]
                    model = self.env['golok.driving.' + name]
                    value = sum(model.search(domain).mapped('outstanding')) if key == 'balance' else model.search_count(domain)
                row[key] = value

    def action_details(self):
        self.ensure_one()
        self.check_access('read')
        key = self.env.context.get('metric')
        domains = self._domains()
        if key not in domains:
            raise AccessError(self.env._('This metric is unavailable.'))
        model, domain = domains[key]
        return {'type': 'ir.actions.act_window', 'name': self.env._('School records'),
                'res_model': 'golok.driving.' + model, 'domain': domain, 'view_mode': 'list,form'}

    @api.model
    def action_dashboard(self):
        row = self.create({})
        return {'type': 'ir.actions.act_window', 'name': self.env._('Driving School'),
                'res_model': self._name, 'res_id': row.id, 'view_mode': 'form', 'target': 'current'}
