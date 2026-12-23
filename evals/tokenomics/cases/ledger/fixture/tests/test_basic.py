"""Happy-path tests. They cover only part of the spec."""
import tempfile
import unittest
from datetime import date
from pathlib import Path

from ledger import budget, csvio, money, recurring, report, rules
from ledger.model import Txn


def t(d, desc, amount, cat="", account="a"):
    return Txn(date.fromisoformat(d), desc, amount, account, cat)


class Basic(unittest.TestCase):
    def test_money(self):
        self.assertEqual(money.parse_amount("$1,234.56"), 123456)
        self.assertEqual(money.parse_amount("(12.50)"), -1250)
        self.assertEqual(money.format_amount(-123456), "-$1,234.56")
        self.assertEqual(money.split_amount(100, [1, 1, 1]), [34, 33, 33])

    def test_csv(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "c.csv"
            p.write_text("Date,Description,Amount\n03/05/2026,CORNER  SHOP,-12.50\n", encoding="utf-8")
            got = csvio.load(p, "checking")
        self.assertEqual(got, [t("2026-03-05", "CORNER SHOP", -1250, account="checking")])

    def test_rules(self):
        rs = rules.parse_rules('# mine\nGroceries: has "market" and over 10\n')
        got = rules.categorize([t("2026-03-01", "Farm Market", -2000), t("2026-03-01", "Farm Market", -500)], rs)
        self.assertEqual([x.category for x in got], ["Groceries", "Uncategorized"])

    def test_recurring(self):
        got = recurring.find_recurring([t("2026-01-10", "STREAMCO #1", -999), t("2026-02-10", "STREAMCO #2", -999),
                                        t("2026-03-10", "STREAMCO #3", -999)])
        self.assertEqual([(r.name, r.period, r.next_due) for r in got],
                         [("streamco", "monthly", date(2026, 4, 10))])

    def test_budget(self):
        tx = [t("2026-01-05", "x", -5000, "Dining"), t("2026-02-05", "x", -12000, "Dining")]
        line, = budget.check_budget(tx, {"Dining": 10000}, "2026-02", "2026-01")
        self.assertEqual((line.carried, line.spent, line.left), (5000, 12000, 3000))

    def test_report(self):
        got = report.month_report([t("2026-03-05", "x", -7500, "Groceries"), t("2026-03-05", "x", -2500, "Dining")],
                                  "2026-03")
        self.assertEqual(got, "Spending for 2026-03\n\n"
                              "Groceries        $75.00   75.0%\n"
                              "Dining           $25.00   25.0%\n"
                              "-------------------------------\n"
                              "Total           $100.00  100.0%\n")


if __name__ == "__main__":
    unittest.main()
