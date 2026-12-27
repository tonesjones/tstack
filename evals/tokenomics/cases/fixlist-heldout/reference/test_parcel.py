import unittest

import parcel


class Parcel(unittest.TestCase):
    def test_quote(self):
        self.assertEqual(parcel.quote(4, "AU"), 8.0)

    def test_insured(self):
        self.assertEqual(parcel.insured(8.0, 100), 9.0)

    def test_minimum(self):
        self.assertEqual(parcel.quote(0, "AU"), 4.5)

    def test_zone_case(self):
        self.assertEqual(parcel.zone("nz"), 2)

    def test_label(self):
        self.assertEqual(parcel.label("A", "x" * 40), "A\n" + "x" * 30)

    def test_insured_negative(self):
        with self.assertRaises(ValueError):
            parcel.insured(8.0, -1)


if __name__ == "__main__":
    unittest.main()
