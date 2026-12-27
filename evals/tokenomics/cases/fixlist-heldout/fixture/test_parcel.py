import unittest

import parcel


class Parcel(unittest.TestCase):
    def test_quote(self):
        self.assertEqual(parcel.quote(4, "AU"), 8.0)

    def test_insured(self):
        self.assertEqual(parcel.insured(8.0, 100), 9.0)


if __name__ == "__main__":
    unittest.main()
