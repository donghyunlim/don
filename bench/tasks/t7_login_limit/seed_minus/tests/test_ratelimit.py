import unittest

from svc.ratelimit import allow


class AllowTest(unittest.TestCase):
    def test_sixth_call_in_window_is_denied(self):
        self.assertTrue(all(allow("t-user", 100.0 + i) for i in range(5)))
        self.assertFalse(allow("t-user", 105.0))
        self.assertTrue(allow("t-user", 161.0))


if __name__ == "__main__":
    unittest.main()
