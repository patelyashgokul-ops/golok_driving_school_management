from odoo import api, fields, models
from odoo.exceptions import ValidationError


class Skill(models.Model):
    _name = 'golok.driving.skill'
    _inherit = 'golok.driving.record'
    _description = 'Driving skill'

    name = fields.Char(required=True, translate=True)
    active = fields.Boolean(default=True)


class Assessment(models.Model):
    _name = 'golok.driving.assessment'
    _inherit = 'golok.driving.record'
    _description = 'Practical assessment'
    _rec_name = 'skill_id'

    lesson_id = fields.Many2one('golok.driving.lesson', required=True, check_company=True, ondelete='restrict')
    skill_id = fields.Many2one('golok.driving.skill', required=True, check_company=True, ondelete='restrict')
    instructor_id = fields.Many2one(related='lesson_id.instructor_id', store=True)
    enrollment_id = fields.Many2one(related='lesson_id.enrollment_id', store=True)
    score = fields.Integer(string='Score (1–5)', required=True)
    notes = fields.Text()
    _unique = models.Constraint('UNIQUE(lesson_id,skill_id)', 'Skill already evaluated for this lesson.')

    @api.constrains('lesson_id', 'skill_id', 'score')
    def _validate(self):
        for row in self:
            row.lesson_id.check_access('read')
            if row.lesson_id.state not in ('in_progress', 'completed') or not row.skill_id.active or not 1 <= row.score <= 5:
                raise ValidationError(self.env._('Use a started lesson, active skill and score from 1 to 5.'))
