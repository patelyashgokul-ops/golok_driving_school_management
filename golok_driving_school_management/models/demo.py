from datetime import datetime, time, timedelta

from odoo import Command, api, fields, models


class DemoSchool(models.Model):
    _inherit = 'golok.driving.package'

    @api.model
    def _install_demo_school(self):
        prefix = 'golok_driving_school_management.'
        if self.env.ref(prefix + 'demo_school', raise_if_not_found=False):
            return
        env = self.env(context=dict(self.env.context, no_reset_password=True, mail_create_nosubscribe=True))
        inr = env.ref('base.INR')
        if not inr.active:
            inr.active = True

        def make(key, model_name, **values):
            record = env[model_name].create(values)
            env['ir.model.data']._update_xmlids([{
                'record': record, 'xml_id': prefix + 'demo_' + key, 'noupdate': True,
            }])
            return record

        company = make('school', 'res.company', name='Sunrise Driving Academy',
                       currency_id=inr.id, country_id=env.ref('base.in').id)
        company.partner_id.tz = 'Asia/Kolkata'
        env = self.with_env(env).with_company(company).env
        for i, skill in enumerate(('Steering control', 'Parking', 'Mirror checks', 'Safe observation')):
            make('skill_%s' % i, 'golok.driving.skill', name=skill)
        packages = []
        for i, (name, count, duration, fee) in enumerate([
            ('Basic Car', 10, 30, 5000), ('Advanced', 20, 45, 12000), ('Refresher', 5, 30, 2500),
            ('Two-Wheeler', 10, 30, 3000), ('Automatic', 15, 30, 9000),
        ]):
            product = make('service_%s' % i, 'product.product', name=name, type='service',
                           company_id=company.id, list_price=fee)
            packages.append(make('package_%s' % i, self._name, name=name, code='SUN-%s' % i,
                                 lessons=count, minutes=duration, validity=90, fee=fee, currency_id=inr.id,
                                 vehicle_type='bike' if i == 3 else 'car', test_required=i != 2,
                                 transmission='automatic' if i == 4 else 'manual', product_id=product.id))
        teachers, vehicles = [], []
        for i, name in enumerate(('Nisha Shah', 'Ravi Joshi', 'Kiran Verma', 'Asha Rao')):
            user = make('user_%s' % i, 'res.users', name=name, login='sunrise%s@example.invalid' % i,
                        company_id=company.id, company_ids=[Command.set(company.ids)],
                        group_ids=[Command.set(env.ref(prefix + 'group_instructor').ids)])
            teachers.append(make('teacher_%s' % i, 'golok.driving.instructor', user_id=user.id,
                                 experience=i+3, vehicle_type='both'))
            vehicles.append(make('vehicle_%s' % i, 'golok.driving.vehicle', registration='DEMO%03d' % (i+1),
                                 brand='Sunrise', model=('Compact', 'Automatic', 'Sedan', 'Motorcycle')[i],
                                 vehicle_type='bike' if i == 3 else 'car',
                                 transmission='automatic' if i == 1 else 'manual',
                                 status='maintenance' if i == 2 else 'available'))
        today = fields.Date.today()
        start = today - timedelta(days=today.weekday()+7)
        days = [start + timedelta(days=n) for n in range(28) if n % 7 < 5]
        for i in range(4):
            for n, day in enumerate(days):
                stamp = datetime.combine(day, time(3, 30))
                for key, obj in [('vehicle_id', vehicles[i]), ('instructor_id', teachers[i])]:
                    make('window_%s_%s_%s' % (key, i, n), 'golok.driving.availability',
                         start=stamp, stop=stamp + timedelta(hours=9), **{key: obj.id})
        for i, name in enumerate(('Aarav Patel', 'Mira Shah', 'Dev Joshi', 'Riya Desai',
                                  'Kabir Rao', 'Nina Verma', 'Isha Mehta', 'Arjun Sen')):
            contact = make('contact_%s' % i, 'res.partner', name=name, company_id=company.id)
            learner = make('learner_%s' % i, 'golok.driving.learner', partner_id=contact.id)
            contract = make('enrollment_%s' % i, 'golok.driving.enrollment', learner_id=learner.id,
                            package_id=packages[i % 5].id, admission=start)
            if i == 7:
                continue
            contract.action_confirm()
            if i:
                continue
            for n in range(10):
                stamp = datetime.combine(days[n // 2], time(4 + n % 2))
                lesson = make('lesson_%s' % n, 'golok.driving.lesson', enrollment_id=contract.id,
                              instructor_id=teachers[0].id, vehicle_id=vehicles[0].id,
                              start=stamp, stop=stamp + timedelta(minutes=30))
                if n in (3, 6):
                    env['golok.driving.reschedule'].create(dict(
                        lesson_id=lesson.id, instructor_id=teachers[0].id, vehicle_id=vehicles[0].id,
                        start=stamp + timedelta(hours=3), reason='Learner requested a later time')).action_apply()
                if n < 6:
                    lesson.action_complete()

