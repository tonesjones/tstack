from collections import defaultdict
from dataclasses import dataclass

from .model import LedgerError


@dataclass(frozen=True)
class BudgetLine:
    category: str
    budget: int
    carried: int
    spent: int
    left: int


def _month(s):
    try:
        y, m = s.split("-")
        if len(y) == 4 and len(m) == 2 and 1 <= int(m) <= 12:
            return int(y) * 12 + int(m) - 1
    except ValueError:
        pass
    raise LedgerError("bad month %r" % s)


def _spend(txns, key):
    neg, pos = defaultdict(int), defaultdict(int)
    for x in txns:
        c = x.category or "Uncategorized"
        if x.date.year * 12 + x.date.month - 1 != key:
            continue
        if (c == "Transfer" or c.startswith("Transfer:")) and c != "Transfer:Fee":
            continue
        (neg if x.amount < 0 else pos)[c] += abs(x.amount)
    net = {c: v - pos[c] for c, v in neg.items()}
    return dict(sorted(((c, v) for c, v in net.items() if v > 0), key=lambda i: (-i[1], i[0])))


def summarize(txns, month):
    return _spend(txns, _month(month))


def check_budget(txns, budgets, month, start):
    end, first = _month(month), _month(start)
    if first > end:
        raise LedgerError("start %s is after %s" % (start, month))
    txns = list(txns)
    months = [_spend(txns, k) for k in range(first, end + 1)]
    out = []
    for c, b in sorted(budgets.items()):
        carried = sum(b - m.get(c, 0) for m in months[:-1])
        spent = months[-1].get(c, 0)
        out.append(BudgetLine(c, b, carried, spent, b + carried - spent))
    return out
