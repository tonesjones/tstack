import calendar
import re
from collections import defaultdict
from dataclasses import dataclass
from datetime import date, timedelta


@dataclass(frozen=True)
class Recurring:
    name: str
    period: str
    amount: int
    count: int
    last: date
    next_due: date


_PERIODS = (("weekly", 6, 8, 3), ("monthly", 26, 35, 3), ("yearly", 355, 375, 2))


def _next(d, period):
    if period == "weekly":
        return d + timedelta(7)
    y, m = (d.year + 1, d.month) if period == "yearly" else (d.year + d.month // 12, d.month % 12 + 1)
    return date(y, m, min(d.day, calendar.monthrange(y, m)[1]))


def find_recurring(txns):
    groups = defaultdict(list)
    for x in txns:
        if x.amount < 0:
            groups[" ".join(re.sub(r"[\d#*]", "", x.description.lower()).split())].append(x)
    out = []
    for name, xs in groups.items():
        xs.sort(key=lambda x: x.date)
        gaps = [(b.date - a.date).days for a, b in zip(xs, xs[1:])]
        med = sorted(-x.amount for x in xs)[(len(xs) - 1) // 2]
        if any(abs(-x.amount - med) * 5 > med for x in xs):
            continue
        for period, lo, hi, need in _PERIODS:
            if len(xs) >= need and all(lo <= g <= hi for g in gaps):
                last = xs[-1]
                out.append(Recurring(name, period, last.amount, len(xs), last.date, _next(last.date, period)))
    return sorted(out, key=lambda r: (r.next_due, r.name))
