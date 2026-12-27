"""Merge player ranks from two draft sites, alpha and beta."""
import csv
import io


def load(text):
    """Parse a CSV export. `alpha_rank` is required. `beta_rank` is optional."""
    rows = list(csv.DictReader(io.StringIO(text)))
    header = rows[0].keys() if rows else []
    if "alpha_rank" not in header:
        raise ValueError("missing column: alpha_rank")
    has_beta = "beta_rank" in header
    out = []
    for r in rows:
        out.append({
            "name": r["name"].strip(),
            "alpha": to_rank(r["alpha_rank"]),
            "beta": to_rank(r["beta_rank"]) if has_beta else None,
        })
    return out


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
    if players and all(p["beta"] is None for p in players):
        lines.append("note: no beta_rank column, using alpha ranks only")
    return "\n".join(lines)
