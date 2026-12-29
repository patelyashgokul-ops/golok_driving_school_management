from odoo import api, fields, models
from odoo.exceptions import ValidationError


class DrivingTest(models.Model):
    _name = 'golok.driving.test'
    _inherit = 'golok.driving.numbered'
    _description = 'Internal driving test'
    _rec_name = 'reference'
    _order = 'scheduled desc, id desc'

    enrollment_id = fields.Many2one('golok.driving.enrollment', check_company=True, required=True, ondelete='restrict')
    instructor_id = fields.Many2one('golok.driving.instructor', check_company=True, required=True, ondelete='restrict')
    scheduled = fields.Datetime(required=True)
    attempt = fields.Integer(readonly=True, required=True, copy=False)
    maximum = fields.Integer(required=True, default=100)
    threshold = fields.Integer(required=True, default=70)
    marks = fields.Integer()
    notes = fields.Text()
    result = fields.Selection([('scheduled', 'Scheduled'), ('failed', 'Failed'), ('passed', 'Passed')],
                              readonly=True, required=True, default='scheduled', copy=False)
    _attempt = models.Constraint('UNIQUE(enrollment_id,attempt)', 'Duplicate test attempt.')
    _open = models.UniqueIndex("(enrollment_id) WHERE result = 'scheduled'")

    @api.model_create_multi
    def create(self, vals_list):
        self.check_access('create')
        self.env['golok.driving.guard']._serialize()
        attempts = self.browse()
        for values in vals_list:
            contract = self.env['golok.driving.enrollment'].browse(values.get('enrollment_id'))
            contract.check_access('read')
            if contract.state != 'ready_for_test' or contract.remaining or not contract.test_required:
                raise ValidationError(self.env._('Complete the required training before scheduling the test.'))
            previous = self.search([('enrollment_id', '=', contract.id)], order='attempt desc', limit=1)
            previous.flush_recordset(['result'])
            if previous and previous.result != 'failed':
                raise ValidationError(self.env._('Only a failed test may be repeated.'))
            if values.get('marks') and not (self.env.su or self.env.user.has_group('golok_driving_school_management.group_manager')):
                raise ValidationError(self.env._('Only an examiner or manager can enter marks.'))
            attempts |= super().create(dict(values, result='scheduled', attempt=(previous.attempt or 0) + 1))
        return attempts

    @api.constrains('maximum', 'threshold', 'marks', 'scheduled', 'instructor_id')
    def _validate_scores(self):
        for r in self:
            if not 0 < r.threshold <= r.maximum or not 0 <= r.marks <= r.maximum or not r.instructor_id.active:
                raise ValidationError(self.env._('Check the examiner, passing score and marks.'))

    def write(self, vals):
        self.check_access('write')
        if set(vals) - {'marks', 'notes'} or any(r.result != 'scheduled' for r in self):
            raise ValidationError(self.env._('Test details and final results are protected.'))
        return super().write(vals)

    def action_result(self):
        self.check_access('write')
        self.env['golok.driving.guard']._serialize()
        for r in self:
            if r.result != 'scheduled' or r.enrollment_id.sudo().state != 'ready_for_test':
                raise ValidationError(self.env._('This test cannot be finalized.'))
            super(DrivingTest, r).write({'result': 'passed' if r.marks >= r.threshold else 'failed'})

