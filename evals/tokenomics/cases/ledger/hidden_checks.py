"""Hidden checks for the ledger case. Each test is one expectation. Run with the work dir as sys.argv[1]
through grade.py; the model never sees this file. [conv] marks rules found only in docs/CONVENTIONS.md."""
import contextlib
import io
import tempfile
import unittest
from datetime import date
from pathlib import Path

from ledger import budget, cli, csvio, money, recurring, report, rules
from ledger.model import LedgerError, Txn


def t(d, desc, amount, cat="", account="a"):
    return Txn(date.fromisoformat(d), desc, amount, account, cat)


def load(text, profile, name="f.csv", **kw):
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / name
        p.write_text(text, encoding="utf-8")
        return csvio.load(str(p), profile, **kw)


def run(*argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = cli.main(list(argv))
    return code, out.getvalue(), err.getvalue()


class Hidden(unittest.TestCase):
    def err(self, fn, *a, has=()):
        with self.assertRaises(LedgerError) as c:
            fn(*a)
        for h in has:
            self.assertIn(h, str(c.exception))

    # money
    def test_money_forms(self):
        for s, v in {"12": 1200, "12.5": 1250, " -$12.50 ": -1250, "$-12.50": -1250, "+3": 300, "($1,234.56)": -123456,
                     "12.50-": -1250, "9.00 cr": 900, "9.00DR": -900}.items():
            self.assertEqual(money.parse_amount(s), v, s)

    def test_money_bad(self):
        for s in ("1,23", "", "abc", "1.2.3", "12,3456", "$"):
            with self.subTest(s):
                self.err(money.parse_amount, s)

    def test_money_half_even_conv(self):
        self.assertEqual([money.parse_amount(s) for s in ("1.005", "1.015", "-1.015")], [100, 102, -102])

    def test_split_remainders(self):
        self.assertEqual(money.split_amount(100, [1, 2, 4]), [14, 29, 57])
        self.assertEqual(money.split_amount(-100, [1, 1, 1]), [-34, -33, -33])
        self.assertEqual(money.split_amount(5, [0, 1]), [0, 5])

    def test_split_bad(self):
        self.err(money.split_amount, 5, [0, 0])
        self.err(money.split_amount, 5, [])

    # csv
    def test_card(self):
        got = load("Trans Date,Merchant,Debit,Credit\n2026-03-01,A,5.00,\n2026-03-02,B,,7.00\n", "card")
        self.assertEqual([x.amount for x in got], [-500, 700])

    def test_card_both_filled(self):
        self.err(load, "Trans Date,Merchant,Debit,Credit\n2026-03-01,A,5.00,5.00\n", "card", has=["f.csv:2:"])

    def test_export(self):
        got = load("date;payee;memo;value\n05.03.2026;Shop;gift;-1.234,56\n06.03.2026;Shop; ;2,5\n", "export")
        self.assertEqual([(x.description, x.amount) for x in got], [("Shop - gift", -123456), ("Shop", 250)])

    def test_header_loose_bom_extra(self):
        got = load("\ufeffamount ,Note, DATE,description\n-1.00,zz,03/05/2026,X\n", "checking", account="joint")
        self.assertEqual(got, [t("2026-03-05", "X", -100, account="joint")])

    def test_blank_rows(self):
        self.assertEqual(len(load("Date,Description,Amount\n\n,,\n03/05/2026,X,1\n", "checking")), 1)

    def test_error_line_conv(self):
        with self.assertRaises(LedgerError) as c:
            load("Date,Description,Amount\n\n03/05/2026,X,1\n03/06/2026,Y,zz\n", "checking", name="bank.csv")
        self.assertTrue(str(c.exception).startswith("bank.csv:4: "), str(c.exception))

    def test_bad_date_conv(self):
        self.err(load, "Date,Description,Amount\n13/45/2026,X,1\n", "checking", has=["f.csv:2: "])

    def test_missing_column_conv(self):
        with self.assertRaises(LedgerError) as c:
            load("Date,Amount\n03/05/2026,1\n", "checking")
        self.assertTrue(str(c.exception).startswith("f.csv:1: "))
        self.assertIn("description", str(c.exception).lower())

    def test_missing_file_conv(self):
        self.err(csvio.load, "/nope/none.csv", "checking")

    def test_merge_multiset_conv(self):
        a, b = t("2026-03-02", "Coffee", -300), t("2026-03-02", "COFFEE", -300)
        first = t("2026-03-01", "Z", -1)
        got = csvio.merge([a, a], [b, first])
        self.assertEqual(got, [first, a, a])

    def test_merge_tie_order_conv(self):
        a, b = t("2026-03-02", "b", -1), t("2026-03-02", "a", -1)
        self.assertEqual(csvio.merge([a], [b]), [a, b])

    # rules
    def test_rule_colon_category(self):
        self.assertEqual(rules.parse_rules('Transfer:Fee: has "wire"')[0].category, "Transfer:Fee")

    def test_rule_and_in_quotes(self):
        rs = rules.parse_rules('Shop: has "bed and bath" and under $50 and account card')
        got = rules.categorize([t("2026-03-01", "BED AND BATH 12", -4999, account="card"),
                                t("2026-03-01", "BED AND BATH 12", -5000, account="card")], rs)
        self.assertEqual([x.category for x in got], ["Shop", "Uncategorized"])

    def test_rule_regex_is_first_keep(self):
        rs = rules.parse_rules('A: matches /^uber\\s+(trip|eats)/\nB: is "uber trip"\nC: is "rent"')
        got = rules.categorize([t("2026-03-01", "UBER TRIP", -1), t("2026-03-01", "Rent", -1),
                                t("2026-03-01", "rent x", -1), t("2026-03-01", "rent", -1, "Kept")], rs)
        self.assertEqual([x.category for x in got], ["A", "C", "Uncategorized", "Kept"])

    def test_rule_errors_conv(self):
        for bad in ("no separator", 'A: near "x"', "A: matches /(/", "A: over abc"):
            with self.subTest(bad):
                with self.assertRaises(LedgerError) as c:
                    rules.parse_rules("# c\n\n" + bad, "my.rules")
                self.assertTrue(str(c.exception).startswith("my.rules:3: "), str(c.exception))

    # recurring
    def test_recurring_clamp_and_sort(self):
        tx = [t(d, "Gym*%d" % i, -2000) for i, d in enumerate(("2025-11-30", "2025-12-31", "2026-01-31"))]
        tx += [t(d, "Box", -700) for d in ("2026-01-05", "2026-01-12", "2026-01-19")]
        tx += [t(d, "Domain", -1200) for d in ("2024-02-29", "2025-02-28")]
        got = recurring.find_recurring(tx)
        self.assertEqual([(r.name, r.period, r.next_due, r.count) for r in got],
                         [("box", "weekly", date(2026, 1, 26), 3), ("domain", "yearly", date(2026, 2, 28), 2),
                          ("gym", "monthly", date(2026, 2, 28), 3)])

    def test_recurring_amount_band(self):
        ds = ("2026-01-10", "2026-02-10", "2026-03-10", "2026-04-10")
        ok = [t(d, "Power", a) for d, a in zip(ds, (-1000, -1200, -1000, -800))]
        self.assertEqual([r.amount for r in recurring.find_recurring(ok)], [-800])
        # Lower middle of 1000, 1000, 1210, 1210 is 1000, so 1210 is out of band.
        bad = [t(d, "Power", a) for d, a in zip(ds, (-1000, -1210, -1000, -1210))]
        self.assertEqual(recurring.find_recurring(bad), [])

    def test_recurring_ignores_income_and_pairs(self):
        self.assertEqual(recurring.find_recurring([t("2026-01-10", "Pay", 5), t("2026-02-10", "Pay", 5),
                                                   t("2026-03-10", "Pay", 5), t("2026-01-10", "Z", -5),
                                                   t("2026-02-10", "Z", -5)]), [])

    # budget
    def test_refunds_conv(self):
        tx = [t("2026-03-01", "x", -5000, "Shop"), t("2026-03-09", "x", 2000, "Shop"), t("2026-03-09", "p", 9000, "Pay"),
              t("2026-03-01", "x", -100, "Toys"), t("2026-03-02", "x", 300, "Toys")]
        self.assertEqual(budget.summarize(tx, "2026-03"), {"Shop": 3000})

    def test_transfers_conv(self):
        tx = [t("2026-03-01", "x", -5000, c) for c in ("Transfer", "Transfer:Savings", "Transfer:Fee", "Transferwise")]
        self.assertEqual(budget.summarize(tx, "2026-03"), {"Transfer:Fee": 5000, "Transferwise": 5000})

    def test_uncategorized_order_conv(self):
        tx = [t("2026-03-01", "x", -1, "B"), t("2026-03-01", "x", -1, "A"), t("2026-03-01", "x", -9)]
        self.assertEqual(list(budget.summarize(tx, "2026-03").items()), [("Uncategorized", 9), ("A", 1), ("B", 1)])

    def test_budget_overspend_rolls(self):
        tx = [t("2025-12-05", "x", -15000, "D"), t("2026-02-05", "x", -1000, "D")]
        a, d = budget.check_budget(tx, {"D": 10000, "A": 500}, "2026-02", "2025-12")
        self.assertEqual((d.carried, d.spent, d.left), (5000, 1000, 14000))
        self.assertEqual((a.category, a.carried, a.left), ("A", 1000, 1500))

    def test_budget_bad_range(self):
        self.err(budget.check_budget, [], {}, "2026-01", "2026-02")

    # report
    def test_report_half_even_conv(self):
        got = report.month_report([t("2026-03-01", "x", -1999, "A"), t("2026-03-01", "x", -1, "B")], "2026-03")
        self.assertIn("100.0%\nB", got.replace(" 99.9%", " BAD"))  # 99.95 rounds to 100.0
        self.assertTrue(got.splitlines()[3].endswith("  0.0%"), got)  # 0.05 rounds to 0.0

    def test_report_layout_wide(self):
        got = report.month_report([t("2026-03-01", "x", -123456, "Home improvement")], "2026-03").splitlines()
        self.assertEqual(got[2], "Home improvement     $1,234.56  100.0%")
        self.assertEqual(got[3], "-" * len(got[2]))

    def test_report_over_budget_and_empty(self):
        got = report.month_report([t("2026-03-01", "x", -24800, "Dining")], "2026-03", {"Dining": 20000, "Zoo": 1})
        self.assertTrue(got.endswith("100.0%\n\nOver budget: Dining by $48.00\n"), got)
        self.assertEqual(report.month_report([], "2026-03"), "Spending for 2026-03\n\nNo spending.\n")

    # cli
    def test_cli(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            (d / "a.csv").write_text("Date,Description,Amount\n" + "".join(
                "%02d/10/2026,NETBOX #%d,-9.99\n" % (m, m) for m in (1, 2, 3)), encoding="utf-8")
            (d / "r.txt").write_text('Fun: has "netbox"\n', encoding="utf-8")
            src = "checking:%s" % (d / "a.csv")
            code, out, err = run("report", "--month", "2026-03", "--rules", str(d / "r.txt"), src, src)
            self.assertEqual((code, err), (0, ""))
            self.assertIn("$9.99  100.0%", out)
            self.assertEqual(run("recurring", src)[1], "netbox | monthly | -$9.99 | next due 2026-04-10\n")
            code, out, err = run("recurring", "checking:%s" % (d / "gone.csv"))
            self.assertEqual((code, out), (2, ""))
            self.assertTrue(err.startswith("error: "), err)
