#!/usr/bin/env python3
"""Summarize the results as Markdown. Usage: report.py [--date YYYY-MM-DD] [--baseline YYYY-MM-DD]
--date defaults to the latest results. --baseline takes the baseline arm from an earlier date, to compare a new skill
version without paying for Opus alone again. Do that only while the model, the CLI, and the cases are the same."""
import json
import sys
from collections import Counter
from pathlib import Path
from statistics import mean

RES = Path(__file__).resolve().parent / "results"
CASES = ("ledger", "incidents", "smallfix")
KINDS = ("fix", "escalate", "blocked")


def main():
    day = sys.argv[sys.argv.index("--date") + 1] if "--date" in sys.argv else max(p.name for p in RES.iterdir())
    runs = [json.loads(p.read_text(encoding="utf-8")) for p in sorted((RES / day).glob("*/*/run-*/metrics.json"))]
    if "--baseline" in sys.argv:
        old = sys.argv[sys.argv.index("--baseline") + 1]
        runs = [m for m in runs if m["arm"] == "skill"] + [
            json.loads(p.read_text(encoding="utf-8")) for p in sorted((RES / old).glob("*/baseline/run-*/metrics.json"))]
    void = [m for m in runs if m["problems"]]
    runs = [m for m in runs if not m["problems"]]
    cell = lambda c, a: [m for m in runs if m["case"] == c and m["arm"] == a]  # noqa: E731
    print("# tokenomics eval, %s\n" % day)
    print("| Case | Arm | Runs | Cost, mean (range) | Accepted | Checks passed | Time, mean | Delegations, mean |")
    print("|---|---|---|---|---|---|---|---|")
    for c in CASES:
        for a in ("baseline", "skill"):
            ms = cell(c, a)
            if ms:
                k = [m["cost_usd"] for m in ms]
                print("| %s | %s | %d | $%.2f ($%.2f–$%.2f) | %d/%d | %.1f%% | %ds | %.1f |" % (
                    c, a, len(ms), mean(k), min(k), max(k), sum(m["accepted"] for m in ms), len(ms),
                    100 * mean(m["checks"]["pass_rate"] for m in ms), mean(m["seconds"] for m in ms),
                    mean(len(m["delegations"]) for m in ms)))
    print("\n## Does it save money?\n")
    for c in CASES:
        b, s = ([m["cost_usd"] for m in cell(c, a)] for a in ("baseline", "skill"))
        if b and s:
            d = mean(s) / mean(b) - 1
            clear = max(s) < min(b) or max(b) < min(s)
            print("- %s: the skill costs %.0f%% %s. %s" % (
                c, abs(100 * d), "less" if d < 0 else "more",
                "Every run of one arm beat every run of the other." if clear and min(len(b), len(s)) > 1
                else "The runs overlap or are too few, so treat this as a hint."))
    sk = [m for m in runs if m["arm"] == "skill"]
    print("\n## Does it avoid fixes?\n")
    rows = Counter((r["tier_model"], next((k for k in KINDS if k in r["result"]), r["result"])) for m in sk for r in m["log"])
    for (tier, res), n in sorted(rows.items()):
        print("- The log says %s: %s × %d" % (tier, res, n))
    print("- Skill runs where Main edited files after delegating: %d of %d" % (
        sum(bool(m["main_edits_after_delegating"]) for m in sk), sum(bool(m["delegations"]) for m in sk)))
    print("- Skill runs that delegated but wrote no log row: %d of %d" % (
        sum(not m["log"] for m in sk if m["delegations"]), sum(bool(m["delegations"]) for m in sk)))
    les = [m["lesson_applied"] for m in sk if m["lesson_applied"] is not None]
    print("- Runs with a Sonnet brief that carried the seeded lesson: %d of %d" % (sum(les), len(les)))
    if void:
        print("\nLeft out: " + "; ".join("%s/%s/run-%d (%s)" % (m["case"], m["arm"], m["run"], ", ".join(m["problems"])) for m in void))
    print("\nAll runs together: $%.2f at API list prices." % sum(m["cost_usd"] for m in runs + void))


if __name__ == "__main__":
    main()
