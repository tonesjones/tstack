import csv
from collections import Counter
from datetime import datetime
from pathlib import Path

from .model import LedgerError, Txn
from .money import parse_amount

_P = {"checking": (",", "%m/%d/%Y", "date", ["date", "description", "amount"]),
      "card": (",", "%Y-%m-%d", "trans date", ["trans date", "merchant", "debit", "credit"]),
      "export": (";", "%d.%m.%Y", "date", ["date", "payee", "memo", "value"])}


def _euro(s):
    if "," in s and "." in s.split(",", 1)[1]:
        raise LedgerError("bad amount %r" % s)
    return parse_amount(s.translate(str.maketrans(",.", ".,")))


def _row(r, profile):
    if profile == "checking":
        return r["description"], parse_amount(r["amount"])
    if profile == "card":
        if bool(r["debit"]) == bool(r["credit"]):
            raise LedgerError("need exactly one of Debit and Credit")
        return r["merchant"], -parse_amount(r["debit"]) if r["debit"] else parse_amount(r["credit"])
    return r["payee"] + (" - " + r["memo"] if r["memo"] else ""), _euro(r["value"])


def load(path, profile, account=None):
    path = Path(path)
    if profile not in _P:
        raise LedgerError("unknown profile %r" % profile)
    delim, fmt, datecol, cols = _P[profile]
    try:
        fh = open(path, encoding="utf-8-sig", newline="")
    except OSError as e:
        raise LedgerError("%s: can't read file" % path.name) from e
    out = []
    with fh:
        rd = csv.reader(fh, delimiter=delim)
        head = [h.strip().lower() for h in next(rd, [])]
        for c in cols:
            if c not in head:
                raise LedgerError("%s:1: missing column %s" % (path.name, c))
        start = rd.line_num + 1
        for cells in rd:
            line, start = start, rd.line_num + 1
            if not any(c.strip() for c in cells):
                continue
            r = {c: cells[head.index(c)].strip() if head.index(c) < len(cells) else "" for c in cols}
            try:
                d = datetime.strptime(r[datecol], fmt).date()
                desc, amt = _row(r, profile)
            except (LedgerError, ValueError) as e:
                raise LedgerError("%s:%d: %s" % (path.name, line, e)) from e
            out.append(Txn(d, " ".join(desc.split()), amt, account or profile))
    return out


def merge(*lists):
    kept, out = Counter(), []
    for lst in lists:
        seen = Counter()
        for x in lst:
            k = (x.date, x.amount, x.account.lower(), x.description.lower())
            seen[k] += 1
            if seen[k] > kept[k]:
                kept[k] += 1
                out.append(x)
    return sorted(out, key=lambda x: x.date)
