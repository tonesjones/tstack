import unittest

import kiln


class Kiln(unittest.TestCase):
    def test_total(self):
        self.assertEqual(kiln.total_minutes([{"minutes": 60}, {"minutes": 30}]), 90)

    def test_ramp(self):
        self.assertEqual(kiln.ramp_minutes(300, 150), 120)


if __name__ == "__main__":
    unittest.main()
