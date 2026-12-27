import unittest

import margins


class Margins(unittest.TestCase):
    def test_row(self):
        self.assertEqual(margins.report([{"name": "mug", "revenue": 200.0, "cost": 150.0}]), "mug  200.00  25.0%")


if __name__ == "__main__":
    unittest.main()
