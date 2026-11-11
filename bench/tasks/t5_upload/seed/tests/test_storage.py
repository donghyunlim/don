import unittest

from files import storage


class ListUploadsTest(unittest.TestCase):
    def test_lists_files(self):
        self.assertEqual(storage.list_uploads(), ["logo.png", "report.pdf"])


if __name__ == "__main__":
    unittest.main()
