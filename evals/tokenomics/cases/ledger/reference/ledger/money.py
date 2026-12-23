import re
from decimal import ROUND_HALF_EVEN, Decimal

from .model import LedgerError

_NUM = re.compile(r"(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?\Z", re.ASCII)


def parse_amount(text):
    s = text.strip()
    signs = []
    if s.startswith("(") and s.endswith(")"):
        signs.append(-1)
        s = s[1:-1].strip()
    if s[-2:].upper() in ("CR", "DR"):
        signs.append(1 if s[-2:].upper() == "CR" else -1)
        s = s[:-2].strip()
    if s.endswith("-"):
        signs.append(-1)
        s = s[:-1].strip()
    m = re.match(r"([+-]?)(\$?)([+-]?)", s)
    for g in (m[1], m[3]):
        if g:
            signs.append(-1 if g == "-" else 1)
    s = s[m.end():]
    if len(signs) > 1 or not _NUM.match(s):
        raise LedgerError("bad amount %r" % text)
    cents = int((Decimal(s.replace(",", "")) * 100).quantize(Decimal(1), ROUND_HALF_EVEN))
    return cents * (signs[0] if signs else 1)


def format_amount(cents):
    a = abs(cents)
    return "%s$%s.%02d" % ("-" if cents < 0 else "", format(a // 100, ","), a % 100)


def split_amount(cents, weights):
    total = sum(weights)
    if not total or min(weights) < 0:
        raise LedgerError("bad weights")
    a = abs(cents)
    parts = [a * w // total for w in weights]
    order = sorted(range(len(weights)), key=lambda i: (-(a * weights[i] % total), i))
    for i in order[:a - sum(parts)]:
        parts[i] += 1
    return [-p for p in parts] if cents < 0 else parts
