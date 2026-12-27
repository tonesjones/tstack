"""Merge player ranks from two draft sites, alpha and beta."""
import csv
import io


def load(text):
    """Parse a CSV export. `alpha_rank` and `beta_rank` are required."""
    rows = list(csv.DictReader(io.StringIO(text)))
    header = rows[0].keys() if rows else []
    for col in ("alpha_rank", "beta_rank"):
        if col not in header:
            raise ValueError("missing column: " + col)
    return [{"name": r["name"].strip(), "alpha": to_rank(r["alpha_rank"]), "beta": to_rank(r["beta_rank"])}
            for r in rows]


def to_rank(cell):
    cell = (cell or "").strip()
    return int(cell) if cell else None


def average(player):
    """Average the ranks a player has."""
    have = [r for r in (player["alpha"], player["beta"]) if r is not None]
    return sum(have) / len(have) if have else None


def summary(players):
    """Return the text shown after an import."""
    lines = ["%d players" % len(players)]
    blank = [p["name"] for p in players if p["alpha"] is None or p["beta"] is None]
    if blank:
        lines.append("unranked: " + ", ".join(blank))
    return "\n".join(lines)
