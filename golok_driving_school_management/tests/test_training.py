from datetime import timedelta

from psycopg2.errors import UniqueViolation, NotNullViolation
from odoo.tools import mute_logger
from odoo import fields
from odoo.exceptions import AccessError, ValidationError
from odoo.tests import TransactionCase
from odoo.tests.common import new_test_user


class TestTraining(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.prefix = 'golok_driving_school_management.group_'
        cls.staff = new_test_user(cls.env, login='school_desk', groups=cls.prefix + 'reception')
        cls.teacher = new_test_user(cls.env, login='school_teacher', groups=cls.prefix + 'instructor')
        cls.contact = cls.env['res.partner'].create({'name': 'Sample Learner'})
        cls.learner = cls.env['golok.driving.learner'].with_user(cls.staff).create({
            'partner_id': cls.contact.id,
        })

    def test_learner(self):
        self.assertTrue(self.learner.reference.startswith('LEA/'))
        self.contact.name = 'Updated'
        self.assertEqual(self.learner.name, 'Updated')
        with self.assertRaises(ValidationError):
            self.learner.birth_date = fields.Date.today() + timedelta(days=1)
        self.learner.action_archive()
        self.assertFalse(self.learner.active)
        self.assertTrue(self.learner.exists())

    def test_reference(self):
        with mute_logger('odoo.sql_db'), self.assertRaises(UniqueViolation):
            self.learner.create({'partner_id': self.contact.id, 'reference': self.learner.reference})
        with mute_logger('odoo.sql_db'), self.assertRaises(NotNullViolation):
            self.learner.create({})

    def test_learner_access(self):
        with self.assertRaises(AccessError):
            self.learner.with_user(self.teacher).read(['name'])
        with self.assertRaises(AccessError):
            self.learner.unlink()
        branch = self.env['res.company'].create({'name': 'Other School'})
        other = self.env['golok.driving.learner'].with_company(branch).create({
            'partner_id': self.contact.id, 'reference': self.learner.reference,
        })
        self.assertFalse(self.learner.search([('id', '=', other.id)]))

    def _course(self):
        service = self.env['product.product'].create({'name': 'Driving lessons', 'type': 'service'})
        return self.env['golok.driving.package'].create({
            'name': 'Basic Car', 'code': 'B', 'product_id': service.id, 'lessons': 10,
            'minutes': 30, 'fee': 5000, 'vehicle_type': 'car', 'transmission': 'manual', 'validity': 90,
        })

    def test_packages(self):
        course = self._course()
        self.assertEqual(course.with_user(self.staff).lessons, 10)
        with self.assertRaises(AccessError):
            course.with_user(self.staff).fee = 1
        goods = self.env['product.product'].create({'name': 'Goods', 'type': 'consu'})
        for field, value in [('minutes', 0), ('lessons', -1), ('validity', 0), ('fee', -1), ('product_id', goods.id)]:
            with self.subTest(field=field), self.assertRaises(ValidationError):
                course.write({field: value})
        course.action_archive()
        self.assertFalse(course.active)

    def _enroll(self):
        return self.env['golok.driving.enrollment'].with_user(self.staff).create({
            'learner_id': self.learner.id, 'package_id': self._course().id,
        })

    def test_terms(self):
        record = self._enroll()
        record.action_confirm()
        record.with_env(self.env).package_id.write({'fee': 7000, 'lessons': 20})
        self.assertEqual((record.lessons, record.fee), (10, 5000))
        self.assertEqual(record.expiry, record.admission + timedelta(days=89))
        for vals in [{'state': 'completed'}, {'expiry': record.admission}, {'fee': 20}, {'learner_id': False}]:
            with self.assertRaises(ValidationError):
                record.write(vals)
        record.action_cancel()
        draft = record.browse(record.action_restart()['res_id'])
        self.assertEqual((record.state, draft.state), ('cancelled', 'draft'))
        self.assertEqual(self.learner.enrollment_count, 2)
        self.learner.action_archive()
        with self.assertRaises(ValidationError):
            draft.action_confirm()

    def _resources(self):
        instructor = self.env['golok.driving.instructor'].create({'user_id': self.teacher.id, 'vehicle_type': 'car'})
        car = self.env['golok.driving.vehicle'].create({
            'registration': ' Test-01 ', 'vehicle_type': 'car', 'transmission': 'manual',
        })
        return instructor, car

    def test_resources(self):
        instructor, car = self._resources()
        self.assertEqual(car.registration, 'TEST01')
        self.assertEqual(instructor.with_user(self.teacher).user_id.id, self.teacher.id)
        with self.assertRaises(AccessError):
            car.with_user(self.staff).status = 'maintenance'
        car.status = 'maintenance'
        with mute_logger('odoo.sql_db'), self.assertRaises(UniqueViolation):
            car.copy({'registration': 'test 01'})
        with self.assertRaises(ValidationError):
            instructor.experience = -1

    def _booking(self):
        contract = self._enroll()
        contract.action_confirm()
        teacher, car = self._resources()
        start = fields.Datetime.to_datetime(contract.admission) + timedelta(days=2, hours=9)
        for key, resource in [('instructor_id', teacher), ('vehicle_id', car)]:
            self.env['golok.driving.availability'].create({
                key: resource.id, 'start': start, 'stop': start + timedelta(hours=12),
            })
        return dict(enrollment_id=contract.id, instructor_id=teacher.id, vehicle_id=car.id,
                    start=start, stop=start + timedelta(minutes=30))

    def test_lesson(self):
        vals = self._booking()
        lessons = self.env['golok.driving.lesson'].with_user(self.staff)
        for minutes in (0, -1, 31):
            with self.assertRaises(ValidationError):
                lessons.create(dict(vals, stop=vals['start'] + timedelta(minutes=minutes)))
        car = self.env['golok.driving.vehicle'].browse(vals['vehicle_id'])
        car.status = 'maintenance'
        with self.assertRaises(ValidationError):
            lessons.create(vals)
        car.status = 'available'
        lesson = lessons.create(vals)
        self.assertEqual(lesson.with_user(self.teacher).learner_name, self.contact.name)
        lesson.action_cancel()
        self.assertEqual(lesson.state, 'cancelled')

    def test_conflicts(self):
        vals = self._booking()
        model = self.env['golok.driving.lesson'].with_user(self.staff)
        first = model.create(vals)
        for delta in (0, 1, 29):
            with self.assertRaises(ValidationError):
                model.create(self._shift(vals, delta))
        second = model.create(self._shift(vals, 30))
        with self.assertRaises(ValidationError):
            second.start = first.start
        with self.assertRaises(ValidationError):
            first.with_env(self.env).vehicle_id.status = 'maintenance'
        with self.assertRaises(ValidationError):
            self.env['golok.driving.availability'].create({
                'vehicle_id': vals['vehicle_id'], 'blocked': True, 'start': first.start, 'stop': second.stop,
            })
        with self.assertRaises(ValidationError):
            first.enrollment_id.action_cancel()
        first.action_cancel()
        model.create(vals)
        with self.assertRaises(ValidationError):
            model.create([self._shift(vals, 60), self._shift(vals, 65)])
        self.assertEqual(model.search_count([('enrollment_id', '=', vals['enrollment_id'])]), 3)

    @staticmethod
    def _shift(vals, minutes):
        delta = timedelta(minutes=minutes)
        return dict(vals, start=vals['start'] + delta, stop=vals['stop'] + delta)

    def test_capacity(self):
        vals = self._booking()
        model = self.env['golok.driving.lesson'].with_user(self.staff)
        model.create([self._shift(vals, 30 * i) for i in range(10)])
        with self.assertRaises(ValidationError):
            model.create(self._shift(vals, 300))

    def test_bulk(self):
        vals = self._booking()
        vals.pop('stop')
        wizard = self.env['golok.driving.schedule'].with_user(self.staff).create(
            dict(vals, count=10, interval=0, weekdays=False))
        ids = wizard.action_book()['domain'][0][2]
        self.assertEqual(len(ids), 10)
        with self.assertRaises(ValidationError):
            wizard.action_book()
        wizard.count = 11
        with self.assertRaises(ValidationError):
            wizard.action_book()

    def test_reschedule(self):
        vals = self._booking()
        model = self.env['golok.driving.lesson'].with_user(self.staff)
        lessons = model.create([self._shift(vals, 30 * i) for i in range(10)])
        for index in (3, 6):
            lesson = lessons[index]
            before = lesson.start
            wizard = self.env['golok.driving.reschedule'].with_user(self.staff).with_context(
                lesson.action_reschedule()['context']).create({'reason': 'Time change'})
            wizard.start = lessons[0].start
            with self.assertRaises(ValidationError):
                wizard.action_apply()
            self.assertEqual(lesson.start, before)
            wizard.start = before + timedelta(hours=6)
            wizard.action_apply()
            self.assertEqual(lesson.change_count, 1)
            self.assertEqual(lesson.history_ids.old_start, before)
            with self.assertRaises(AccessError):
                lesson.history_ids.write({'reason': 'Edited'})
        self.assertEqual(model.search_count([('enrollment_id', '=', vals['enrollment_id'])]), 10)

    def _ten(self):
        vals = self._booking()
        model = self.env['golok.driving.lesson'].with_user(self.staff)
        return model.create([self._shift(vals, 30 * i) for i in range(10)])

    def test_progress(self):
        lessons = self._ten()
        enrollment = lessons.enrollment_id
        lessons[:6].with_user(self.teacher).action_complete()
        self.assertEqual((enrollment.progress, enrollment.remaining, enrollment.unbooked), (60, 4, 0))
        with self.assertRaises(ValidationError):
            lessons[0].action_complete()
        with self.assertRaises(ValidationError):
            lessons[6].write({'state': 'completed'})
        lessons[6:].action_start()
        lessons[6:].action_complete()
        self.assertEqual((enrollment.state, enrollment.progress), ('ready_for_test', 100))

    def test_no_show(self):
        lessons = self._ten()
        lessons[0].action_no_show()
        lessons[1].action_cancel()
        self.assertEqual((lessons.enrollment_id.remaining, lessons.enrollment_id.unbooked), (10, 2))

    def test_assessment(self):
        lesson = self._ten()[0]
        lesson.action_start()
        skill = self.env['golok.driving.skill'].create({'name': 'Parking'})
        scores = self.env['golok.driving.assessment'].with_user(self.teacher)
        vals = dict(lesson_id=lesson.id, skill_id=skill.id)
        with self.assertRaises(ValidationError):
            scores.create(dict(vals, score=6))
        score = scores.create(dict(vals, score=4))
        self.assertEqual(score.instructor_id.user_id.id, self.teacher.id)
        with mute_logger('odoo.sql_db'), self.assertRaises(UniqueViolation):
            scores.create(dict(vals, score=5))
        with self.assertRaises(AccessError):
            score.write({'score': 3})

    def _passed(self):
        lessons = self._ten()
        exam = self.env['golok.driving.test']
        values = dict(enrollment_id=lessons.enrollment_id.id, instructor_id=lessons.instructor_id.id,
                      scheduled=lessons[-1].stop)
        with self.assertRaises(ValidationError):
            exam.create(values)
        lessons.action_complete()
        one = exam.create(values)
        one.marks = 55
        one.action_result()
        self.assertEqual(one.result, 'failed')
        two = exam.create(dict(values, scheduled=one.scheduled + timedelta(days=1)))

        with self.assertRaises(ValidationError):
            one.marks = 99
        with self.assertRaises(ValidationError):
            two.marks = 101
        two.with_user(self.teacher).marks = 85
        two.with_user(self.teacher).action_result()
        self.assertEqual((two.attempt, two.result), (2, 'passed'))
        return two.enrollment_id

    def test_attempts(self):
        self._passed()

    def test_certificate(self):
        model = self.env['golok.driving.certificate']
        contract = self._passed()
        vals = {'enrollment_id': contract.id}
        with self.assertRaises(AccessError):
            model.with_user(self.staff).create(vals)
        cert = model.create(vals)
        with self.assertRaises(ValidationError):
            model.create(vals)
        self.assertEqual(contract.state, 'completed')
        pdf, kind = self.env['ir.actions.report'].with_context(force_report_rendering=True)._render_qweb_pdf(
            'golok_driving_school_management.print_certificate', res_ids=cert.ids)
        self.assertEqual(kind, 'pdf')
        self.assertTrue(pdf.startswith(b'%PDF'))
        cert.action_revoke()
        self.assertNotEqual(cert.reference, model.create(vals).reference)

    def test_access_matrix(self):
        accountant = new_test_user(self.env, login='school_finance', groups=self.prefix + 'accountant')
        another = new_test_user(self.env, login='another_teacher', groups=self.prefix + 'instructor')
        lessons = self._ten()
        for user in (another, accountant):
            with self.assertRaises(AccessError):
                lessons.with_user(user).action_complete()
        with self.assertRaises(AccessError):
            lessons.enrollment_id.with_user(accountant).action_invoice()
        self.assertFalse(lessons.enrollment_id.with_user(accountant).can_bill)
        self.assertFalse(lessons.with_user(another).search([('id', 'in', lessons.ids)]))
        for model, user in [('lesson', self.teacher), ('lesson', self.staff), ('enrollment', accountant),
                            ('learner', self.staff), ('package', self.staff), ('assessment', self.teacher)]:
            for mode in ('list', 'form', 'search'):
                view = self.env['golok.driving.' + model].with_user(user).get_view(view_type=mode)
                self.assertTrue(view['arch'])

    def test_dashboard(self):
        self._ten()
        dashboard = self.env['golok.driving.dashboard'].with_user(self.staff).create({})
        self.assertTrue(dashboard.operations)
        self.assertFalse(dashboard.finance)
        action = dashboard.with_context(metric='learners').action_details()
        self.assertEqual(dashboard.learners, self.learner.search_count(action['domain']))
        teacher = self.env['golok.driving.dashboard'].with_user(self.teacher).create({})
        self.assertFalse(teacher.operations)
        with self.assertRaises(AccessError):
            teacher.with_context(metric='balance').action_details()

    def test_reports(self):
        lessons = self._ten()
        reports = self.env['ir.actions.report'].with_user(self.staff)
        for name, records in [('summary', lessons.enrollment_id), ('progress', lessons.enrollment_id), ('schedule', lessons)]:
            html, kind = reports._render_qweb_html('golok_driving_school_management.print_' + name,
                                                   records.ids)
            self.assertIn(b'Sample Learner', html)
            self.assertEqual(kind, 'html')

    def test_independent_resources(self):
        vals = self._booking()
        teacher = self.env['golok.driving.instructor'].create({'user_id': self.staff.id, 'vehicle_type': 'car'})
        vehicle = self.env['golok.driving.vehicle'].browse(vals['vehicle_id']).copy({'registration': 'SECOND'})
        for key, resource in [('instructor_id', teacher), ('vehicle_id', vehicle)]:
            self.env['golok.driving.availability'].create({
                key: resource.id, 'start': vals['start'], 'stop': vals['stop']})
        contact = self.env['res.partner'].create({'name': 'Second learner'})
        learner = self.env['golok.driving.learner'].create({'partner_id': contact.id})
        course = self.env['golok.driving.enrollment'].browse(vals['enrollment_id'])
        second = course.copy({'learner_id': learner.id})
        second.action_confirm()
        model = self.env['golok.driving.lesson'].with_user(self.staff)
        model.create(vals)
        alt = dict(vals, vehicle_id=vehicle.id, instructor_id=teacher.id, enrollment_id=second.id)
        for key in ('vehicle_id', 'instructor_id', 'enrollment_id'):
            with self.subTest(resource=key), self.assertRaisesRegex(ValidationError, 'already booked'):
                model.create(dict(alt, **{key: vals[key]}))
        model.create(alt)
        with self.assertRaises(ValidationError):
            vehicle.active = False
        with self.assertRaises(ValidationError):
            teacher.vehicle_type = 'bike'
        with self.assertRaises(ValidationError):
            vehicle.transmission = 'automatic'

    def test_optional_test_and_archive(self):
        vals = self._booking()
        c = self.env['golok.driving.enrollment'].browse(vals['enrollment_id'])
        c.package_id.write({'test_required': False, 'lessons': 1})
        other = c.copy()
        other.action_confirm()
        cert = self.env['golok.driving.certificate']
        with self.assertRaises(ValidationError):
            cert.create({'enrollment_id': other.id})
        row = self.env['golok.driving.lesson'].create(dict(vals, enrollment_id=other.id))
        row.action_complete()
        issued = cert.create({'enrollment_id': other.id})
        self.assertEqual(issued.lessons, 1)
        self.learner.action_archive()
        self.assertEqual(other.progress, 100)
        self.assertTrue(row.exists())

    def test_threshold(self):
        lessons = self._ten()
        lessons.action_complete()
        exam = self.env['golok.driving.test'].create({
            'enrollment_id': lessons.enrollment_id.id, 'instructor_id': lessons.instructor_id.id,
            'scheduled': lessons[-1].stop, 'marks': 70})
        exam.action_result()
        self.assertEqual(exam.result, 'passed')

    def test_import_conflict(self):
        vals = self._booking()
        model = self.env['golok.driving.lesson'].with_user(self.staff).with_context(tz='UTC')
        model.create(vals)
        keys = ['enrollment_id/.id', 'instructor_id/.id', 'vehicle_id/.id', 'start', 'stop']
        result = model.load(keys, [[str(vals[key.split('/')[0]]) for key in keys]])
        self.assertFalse(result['ids'])
        self.assertIn('already booked', str(result['messages']))

    def test_timezone(self):
        vals = self._booking()
        row = self.env['golok.driving.lesson'].create(vals)
        india = fields.Datetime.context_timestamp(row.with_context(tz='Asia/Kolkata'), row.start)
        self.assertEqual((india.hour, india.minute), (14, 30))
        self.assertIn('date_start', row.get_view(view_type='calendar')['arch'])

    def test_cross_company(self):
        branch = self.env['res.company'].create({'name': 'Branch B'})
        course = self._course()
        learner = self.env['golok.driving.learner'].with_company(branch).create({'partner_id': self.contact.id})
        from odoo.exceptions import UserError
        with self.assertRaises(UserError):
            self.env['golok.driving.enrollment'].create({'learner_id': learner.id, 'package_id': course.id})

    def test_calendar_controls(self):
        vals = self._booking()
        rows = self.env['golok.driving.lesson'].with_user(self.staff)
        contract = self.env['golok.driving.enrollment'].browse(vals['enrollment_id'])
        with self.assertRaises(ValidationError):
            contract.package_id.lessons = 0
        with self.assertRaises(ValidationError):
            contract.package_id.validity = -1
        teacher = self.env['golok.driving.instructor'].browse(vals['instructor_id'])
        teacher.active = False
        with self.assertRaises(ValidationError):
            rows.create(vals)
        teacher.active = True
        lesson = rows.create(vals)
        for obj in (teacher, contract, lesson.vehicle_id):
            action = obj.action_lessons()
            self.assertIn('calendar', action['view_mode'])
            self.assertIn(lesson.id, rows.search(action['domain']).ids)
        with self.assertRaises(ValidationError):
            lesson.write({'start': vals['start'] + timedelta(hours=1), 'stop': vals['stop'] + timedelta(hours=1)})
        wizard = self.env['golok.driving.reschedule'].with_user(self.staff).with_context(
            lesson.action_reschedule()['context']).create({'reason': 'Later start'})
        for n in (1, 2):
            wizard.start = vals['start'] + timedelta(hours=n)
            wizard.action_apply()
        self.assertEqual(lesson.change_count, 2)
        lesson.action_complete()
        with self.assertRaises(ValidationError):
            wizard.action_apply()

    def test_empty_dashboard(self):
        branch = self.env['res.company'].create({'name': 'Empty School'})
        dashboard = self.env['golok.driving.dashboard'].with_company(branch).create({})
        self.assertEqual((dashboard.learners, dashboard.today, dashboard.balance), (0, 0, 0))
        self.assertNotIn(self.learner.id, self.env['golok.driving.learner'].search(
            dashboard.with_context(metric='learners').action_details()['domain']).ids)

