import argparse
import sys
from pathlib import Path

from .csvio import load, merge
from .model import LedgerError
from .money import format_amount
from .recurring import find_recurring
from .report import month_report
from .rules import categorize, parse_rules


def _load(sources):
    lists = []
    for s in sources:
        profile, sep, path = s.partition(":")
        if not sep:
            raise LedgerError("bad source %r" % s)
        lists.append(load(path, profile))
    return merge(*lists)


def main(argv=None):
    ap = argparse.ArgumentParser(prog="ledger")
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("report")
    r.add_argument("--month", required=True)
    r.add_argument("--rules", required=True)
    r.add_argument("sources", nargs="+")
    sub.add_parser("recurring").add_argument("sources", nargs="+")
    a = ap.parse_args(argv)
    try:
        txns = _load(a.sources)
        if a.cmd == "report":
            p = Path(a.rules)
            try:
                text = p.read_text(encoding="utf-8")
            except OSError as e:
                raise LedgerError("%s: can't read file" % p.name) from e
            sys.stdout.write(month_report(categorize(txns, parse_rules(text, p.name)), a.month))
        else:
            for x in find_recurring(txns):
                print("%s | %s | %s | next due %s" % (x.name, x.period, format_amount(x.amount), x.next_due))
    except LedgerError as e:
        print("error: %s" % e, file=sys.stderr)
        return 2
    return 0
