from .budget import summarize
from .money import format_amount


def _share(part, total):
    q, r = divmod(part * 1000, total)
    if r * 2 > total or (r * 2 == total and q % 2):
        q += 1
    return "%d.%d%%" % (q // 10, q % 10)


def month_report(txns, month, budgets=None):
    spend = summarize(txns, month)
    if not spend:
        return "Spending for %s\n\nNo spending.\n" % month
    total = sum(spend.values())
    w = max(len(c) for c in [*spend, "Total"])
    rows = ["%-*s  %12s  %6s" % (w, c, format_amount(v), _share(v, total)) for c, v in [*spend.items(), ("Total", total)]]
    lines = ["Spending for %s" % month, "", *rows[:-1], "-" * len(rows[0]), rows[-1]]
    over = ["Over budget: %s by %s" % (c, format_amount(spend[c] - b))
            for c, b in sorted((budgets or {}).items()) if spend.get(c, 0) > b]
    if over:
        lines += ["", *over]
    return "\n".join(lines) + "\n"
