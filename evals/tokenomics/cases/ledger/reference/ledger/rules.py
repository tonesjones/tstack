import re
from dataclasses import dataclass, replace

from .model import LedgerError
from .money import parse_amount

_COND = re.compile(r'\s*(?:(has|is)\s+"([^"]*)"|(matches)\s+/((?:\\.|[^/\\])*)/|(over|under|account)\s+(\S+))\s*(?:(and)\b|\Z)')


@dataclass(frozen=True)
class Rule:
    category: str
    conditions: tuple


def _parse(line):
    cat, sep, rest = line.partition(": ")
    if not sep or not cat.strip():
        raise LedgerError("expected 'category: condition'")
    conds, pos, more = [], 0, True
    while more:
        m = _COND.match(rest, pos)
        if not m:
            raise LedgerError("bad condition %r" % rest[pos:].strip())
        kind = m[1] or m[3] or m[5]
        val = m[2] if m[1] else m[4] if m[3] else m[6]
        if kind in ("over", "under"):
            val = parse_amount(val)
        elif kind == "matches":
            try:
                val = re.compile(val, re.I)
            except re.error as e:
                raise LedgerError("bad regex: %s" % e) from e
        conds.append((kind, val))
        pos, more = m.end(), bool(m[7])
    return Rule(cat.strip(), tuple(conds))


def parse_rules(text, name="<rules>"):
    out = []
    for n, line in enumerate(text.splitlines(), 1):
        if not line.strip() or line.strip().startswith("#"):
            continue
        try:
            out.append(_parse(line.strip()))
        except LedgerError as e:
            raise LedgerError("%s:%d: %s" % (name, n, e)) from e
    return out


def _ok(x, kind, v):
    d = x.description
    if kind == "has":
        return v.lower() in d.lower()
    if kind == "is":
        return v.lower() == d.lower()
    if kind == "matches":
        return bool(v.search(d))
    if kind == "over":
        return abs(x.amount) > v
    if kind == "under":
        return abs(x.amount) < v
    return x.account == v


def categorize(txns, rules):
    return [x if x.category else replace(x, category=next(
        (r.category for r in rules if all(_ok(x, *c) for c in r.conditions)), "Uncategorized")) for x in txns]
