import unittest

import ranks

CSV = "name,alpha_rank,beta_rank\nAda,1,3\nBo,2,2\n"


class Ranks(unittest.TestCase):
    def test_load(self):
        self.assertEqual(ranks.load(CSV)[0], {"name": "Ada", "alpha": 1, "beta": 3})

    def test_alpha_required(self):
        with self.assertRaisesRegex(ValueError, "alpha_rank"):
            ranks.load("name,beta_rank\nAda,1\n")

    def test_average(self):
        self.assertEqual(ranks.average({"alpha": 1, "beta": 3}), 2)

    def test_summary(self):
        self.assertEqual(ranks.summary(ranks.load(CSV)), "2 players")


if __name__ == "__main__":
    unittest.main()
