from odoo.tests import TransactionCase
from odoo.tests.common import new_test_user


class TestRoles(TransactionCase):
    def test_hierarchy(self):
        prefix = 'golok_driving_school_management.group_'
        for role in ('admin', 'manager', 'reception', 'instructor', 'accountant'):
            user = new_test_user(self.env, login='school_' + role, groups=prefix + role)
            self.assertEqual(user.has_group(prefix + 'manager'), role in ('admin', 'manager'))
            self.assertEqual(user.has_group(prefix + 'reception'), role in ('admin', 'manager', 'reception'))
            self.assertFalse(user.has_group('account.group_account_manager'))
            self.assertFalse(user.has_group('account.group_account_invoice'))

    def test_sequence_override(self):
        seq = self.env['ir.sequence']
        code = 'golok.driving.lesson'
        other = self.env['res.company'].create({'name': 'Test branch'})
        seq.create({'name': 'Branch', 'code': code, 'company_id': other.id, 'prefix': 'BR/'})
        self.assertTrue(seq.with_company(other).next_by_code(code).startswith('BR/'))
        self.assertTrue(seq.next_by_code(code).startswith('LES/'))
