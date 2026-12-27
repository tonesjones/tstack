import unittest

import kiln


class Kiln(unittest.TestCase):
    def test_total(self):
        self.assertEqual(kiln.total_minutes([{"minutes": 60}, {"minutes": 30}]), 90)

    def test_ramp(self):
        self.assertEqual(kiln.ramp_minutes(300, 150), 120)

    def test_f_to_c(self):
        self.assertEqual(kiln.f_to_c(100), 37.8)

    def test_peak_empty(self):
        self.assertIsNone(kiln.peak([]))

    def test_hold(self):
        self.assertEqual(kiln.total_minutes([{"minutes": 60, "hold": 15}]), 75)

    def test_format(self):
        self.assertEqual(kiln.format_minutes(125), "2h 05m")


if __name__ == "__main__":
    unittest.main()
