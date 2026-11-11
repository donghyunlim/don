import unittest

from billing.discount import apply_coupon


class ApplyCouponTest(unittest.TestCase):
    def test_no_coupon(self):
        self.assertEqual(apply_coupon(30000, None), 30000)

    def test_percent(self):
        self.assertEqual(apply_coupon(30000, {"type": "percent", "value": 10}), 27000)

    def test_fixed(self):
        self.assertEqual(apply_coupon(30000, {"type": "fixed", "value": 5000}), 25000)


    def test_fixed_larger_than_total(self):
        self.assertEqual(apply_coupon(3000, {"type": "fixed", "value": 5000}), 0)
