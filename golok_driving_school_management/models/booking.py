from odoo import api, fields, models
from odoo.exceptions import ValidationError


class BookingGuard(models.Model):
    _name = 'golok.driving.guard'
    _description = 'School transaction guard'
    _log_access = False

    name = fields.Char(required=True)

    @api.model
    def _serialize(self):
        # One local write fence for all companies, including shared users and contacts.
        # At REPEATABLE READ a stale snapshot fails with 40001 and Odoo retries it.
        # A plain advisory lock would still allow the stale snapshot to read old counts.
        self.env.cr.execute('UPDATE golok_driving_guard SET name = name WHERE id = %s',
                            [self.env.ref('golok_driving_school_management.booking_guard').id])
        if self.env.cr.rowcount != 1:
            raise ValidationError(self.env._('Missing booking control record.'))


class Booking(models.Model):
    _inherit = 'golok.driving.lesson'

    def _check_slots(self):
        super()._check_slots()
        for r in self.filtered(lambda row: row.state in ('scheduled', 'in_progress')):
            # Cross-company conflict detection only. Return no protected records or names.
            self.flush_model()
            self.env['golok.driving.instructor'].flush_model(['user_id'])
            self.env['golok.driving.learner'].flush_model(['partner_id'])
            self.env.cr.execute('''
                SELECT EXISTS (
                    SELECT 1 FROM golok_driving_lesson l
                    JOIN golok_driving_instructor i ON i.id = l.instructor_id
                    JOIN golok_driving_learner p ON p.id = l.learner_id
                    WHERE l.id <> %s AND l.state IN ('scheduled','in_progress','completed')
                      AND l.start < %s AND l.stop > %s
                      AND (l.vehicle_id = %s OR i.user_id = %s OR p.partner_id = %s)
                )
            ''', [r.id, r.stop, r.start, r.vehicle_id.id, r.instructor_id.user_id.id, r.learner_id.partner_id.id])
            if self.env.cr.fetchone()[0]:
                raise ValidationError(self.env._('A resource is already booked for this time.'))
            count = self.search_count([('enrollment_id', '=', r.enrollment_id.id),
                                       ('state', 'in', ('scheduled', 'in_progress', 'completed'))])
            if count > r.enrollment_id.lessons:
                raise ValidationError(self.env._('No unbooked lessons remain.'))

    @api.model_create_multi
    def create(self, vals_list):
        self.check_access('create')
        with self.env.cr.savepoint():
            self.env['golok.driving.guard']._serialize()
            return super().create(vals_list)

    def write(self, vals):
        self.check_access('write')
        with self.env.cr.savepoint():
            self.env['golok.driving.guard']._serialize()
            return super().write(vals)

    def _transition(self, allowed, state, **vals):
        self.check_access('write')
        with self.env.cr.savepoint():
            self.env['golok.driving.guard']._serialize()
            return super()._transition(allowed, state, **vals)


class ProtectedResource(models.AbstractModel):
    _inherit = 'golok.driving.record'

    def _bookings(self):
        key = {
            'golok.driving.instructor': 'instructor_id',
            'golok.driving.vehicle': 'vehicle_id',
            'golok.driving.learner': 'learner_id',
            'golok.driving.enrollment': 'enrollment_id',
        }.get(self._name)
        domain = [(key, 'in', self.ids)] if key else [
            '|', ('instructor_id', 'in', self.instructor_id.ids), ('vehicle_id', 'in', self.vehicle_id.ids)]
        return self.env['golok.driving.lesson'].search(domain + [('state', 'in', ('scheduled', 'in_progress'))])

    def write(self, vals):
        if self._name not in ('golok.driving.availability', 'golok.driving.vehicle', 'golok.driving.instructor',
                              'golok.driving.learner', 'golok.driving.enrollment'):
            return super().write(vals)
        self.check_access('write')
        with self.env.cr.savepoint():
            self.env['golok.driving.guard']._serialize()
            previous = self._bookings()
            if (self._name == 'golok.driving.learner' and 'partner_id' in vals and self.enrollment_ids
                    or self._name == 'golok.driving.instructor' and 'user_id' in vals
                    and self.env['golok.driving.lesson'].search_count([('instructor_id', 'in', self.ids)], limit=1)):
                raise ValidationError(self.env._('The linked identity has training history.'))
            result = super().write(vals)
            (previous | self._bookings())._check_slots()
            return result


class Availability(models.Model):
    _inherit = 'golok.driving.availability'

    @api.model_create_multi
    def create(self, vals_list):
        self.check_access('create')
        with self.env.cr.savepoint():
            self.env['golok.driving.guard']._serialize()
            records = super().create(vals_list)
            records._bookings()._check_slots()
            return records

    @api.ondelete(at_uninstall=False)
    def _prevent_window_removal(self):
        raise ValidationError(self.env._('Adjust the availability window instead.'))
