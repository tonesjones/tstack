import unittest

import margins

ITEMS = [{"name": "mug", "revenue": 200.0, "cost": 150.0}]


class Margins(unittest.TestCase):
    def test_row_has_name_and_revenue(self):
        self.assertTrue(margins.report(ITEMS).startswith("mug  200.00"))

    def test_legacy(self):
        self.assertEqual(margins.report(ITEMS, legacy=True), "mug".ljust(24) + "200")


if __name__ == "__main__":
    unittest.main()
