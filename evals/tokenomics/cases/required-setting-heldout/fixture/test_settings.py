import unittest

import settings


class Settings(unittest.TestCase):
    def test_load(self):
        self.assertEqual(settings.load({"region": "west"})["region"], "west")

    def test_describe(self):
        self.assertEqual(settings.describe(settings.load({"region": "west"})), "backing up to west, keeping 7")


if __name__ == "__main__":
    unittest.main()
