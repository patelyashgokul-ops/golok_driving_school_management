"""Run with Odoo shell only on a new, disposable g187_clean_ database. Commits test data."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from threading import Barrier
from uuid import uuid4

from psycopg2.errors import SerializationFailure
from odoo import api
from odoo.exceptions import ValidationError


def exercise(env):
    if not env.cr.dbname.startswith('g187_clean_'):
        raise RuntimeError('Disposable test database required')
    registry, uid = env.registry, env.uid
    token = uuid4().hex[:10]
    model = lambda name: env['golok.driving.' + name]
    product = env['product.product'].create({'name': token, 'type': 'service'})
    teacher_id = env.ref('base.user_admin').id
    teacher = model('instructor').search([('user_id', '=', teacher_id)], limit=1)
    if not teacher:
        teacher = model('instructor').create({'user_id': teacher_id, 'vehicle_type': 'car'})
    car = model('vehicle').create({'registration': token, 'vehicle_type': 'car', 'transmission': 'manual'})
    start = datetime.now().replace(microsecond=0) + timedelta(days=2 + model('lesson').search_count([('instructor_id', '=', teacher.id)]))
    for key, obj in [('instructor_id', teacher), ('vehicle_id', car)]:
        model('availability').create({key: obj.id, 'start': start, 'stop': start + timedelta(hours=10)})
    for index in range(2):
        course = model('package').create(dict(name=token, code=token+str(index), product_id=product.id,
            vehicle_type='car', transmission='manual', fee=100, validity=3650, lessons=2-index, minutes=30))
        contact = env['res.partner'].create({'name': token})
        learner = model('learner').create({'partner_id': contact.id})
        record = model('enrollment').create({'learner_id': learner.id, 'package_id': course.id})
        record.action_confirm()
        base = dict(enrollment_id=record.id, instructor_id=teacher.id, vehicle_id=car.id)
        env.cr.commit()
        sync = Barrier(2, timeout=30)

        def attempt(offset):
            when = start + timedelta(hours=index*3 + offset)
            vals = dict(base, start=when, stop=when + timedelta(minutes=30))
            for retry in range(2):
                try:
                    with registry.cursor() as cr:
                        worker = api.Environment(cr, uid, {})
                        cr.execute('SELECT txid_current_snapshot()')
                        if not retry:
                            sync.wait()
                        worker['golok.driving.lesson'].create(vals)
                        cr.commit()
                        return 'committed'
                except SerializationFailure:
                    if retry:
                        raise
                except ValidationError as exc:
                    return str(exc)

        with ThreadPoolExecutor(2) as pool:
            results = list(pool.map(attempt, [0, index]))
        print('race', index, results)
        assert results.count('committed') == 1
        assert any(('unbooked' if index else 'already booked') in message for message in results)
        env.cr.rollback()
        assert model('lesson').search_count([('enrollment_id', '=', record.id)]) == 1



    record.lesson_ids.action_complete()
    exam = model('test').create(dict(enrollment_id=record.id, instructor_id=teacher.id,
                                     scheduled=start + timedelta(hours=8), marks=85))
    exam.action_result()
    env.cr.commit()
    for target in ('invoice', 'certificate'):
        sync = Barrier(2, timeout=60)

        def issue(_):
            for retry in range(2):
                try:
                    with registry.cursor() as cr:
                        worker = api.Environment(cr, uid, {})
                        cr.execute('SELECT txid_current_snapshot()')
                        if not retry:
                            sync.wait()
                        if target == 'invoice':
                            result = worker[record._name].browse(record.id).action_invoice()['res_id']
                        else:
                            result = worker['golok.driving.certificate'].create({'enrollment_id': record.id}).id
                        cr.commit()
                        return result
                except SerializationFailure:
                    if retry:
                        raise
                except ValidationError as exc:
                    if target != 'certificate' or 'existing certificates' not in str(exc):
                        raise
                    return None

        with ThreadPoolExecutor(2) as pool:
            results = list(pool.map(issue, [0, 1]))
        print(target, results, flush=True)
        env.cr.rollback()
        if target == 'invoice':
            assert results[0] == results[1] and len(record.invoice_ids) == 1
        else:
            assert results.count(None) == 1
            assert model('certificate').search_count([('enrollment_id', '=', record.id)]) == 1


if __name__ == '__main__':
    exercise(env)
