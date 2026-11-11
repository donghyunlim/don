import unittest

from svc import handlers, sms


class SendCodeTest(unittest.TestCase):
    def setUp(self):
        sms.OUTBOX.clear()

    def test_sends_six_digit_code(self):
        handlers.send_code("u1", "010-0000-0000")
        self.assertEqual(len(sms.OUTBOX), 1)
        self.assertRegex(sms.OUTBOX[0][1], r"^\d{6}$")


if __name__ == "__main__":
    unittest.main()
