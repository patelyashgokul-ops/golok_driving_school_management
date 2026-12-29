from odoo.tests import TransactionCase


class TestSchool(TransactionCase):
    def test_registry(self):
        for name in ('res.partner', 'product.product', 'account.move'):
            self.assertIn(name, self.env.registry)
