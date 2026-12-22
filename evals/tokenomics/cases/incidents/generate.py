#!/usr/bin/env python3
"""Write the incidents case: 36 prose reports to extract facts from. Deterministic; the answer key stays outside
the work dir. Usage: generate.py WORK_DIR   (answers(): the key, used by grade.py)

Facts are worded many ways and sit beside decoys (first severity guess, alert time, support-ticket counts, ruled-out
causes, former owners), so a regex over the files doesn't get them all."""
import random
import sys
from pathlib import Path

N = 36
SERVICES = ["checkout-api", "search-index", "mail-relay", "auth-gateway", "image-resizer", "billing-worker",
            "inventory-sync", "push-notifier", "report-builder"]
PEOPLE = ["Amara Osei", "Ben Tran", "Chloe Marsh", "Dmitri Volkov", "Elif Kaya", "Farah Nasser", "Goran Ilic",
          "Hana Sato", "Ivo Brandt", "Jamal Reed", "Keiko Mori", "Lars Holm"]
CAUSES = {
    "deploy": ["The build that went out that {part} dropped a null check, and every request with an empty cart hit it.",
               "Release {n} shipped with a query that behaved on staging and fell over on production-sized tables."],
    "config": ["Someone had set the connection limit to {n} in the shared settings file, a tenth of what it should be. No code had changed.",
               "A feature flag was switched on for everyone instead of the 1% test group. The code itself was weeks old and fine."],
    "capacity": ["Nothing was broken as such. Traffic ran at about three times a normal {part}, and the pool had no room left to grow.",
                 "The disks simply filled up: {n} GB of ordinary growth that nobody had planned for."],
    "dependency": ["Our side was healthy. The payment provider's own status page later admitted to an outage covering the same window.",
                   "The upstream DNS vendor returned stale answers, and there was nothing for us to roll back."],
    "hardware": ["A memory module on the primary host was failing, and the kernel log showed {n} corrected errors before it gave up.",
                 "A top-of-rack switch died. Every machine behind it vanished at the same moment."],
    "certificate": ["The TLS certificate on the internal endpoint had run out overnight, and clients refused to connect.",
                    "The renewal job had been silently failing for weeks, so the cert lapsed and handshakes began to fail."],
}
RULED_OUT = {
    "deploy": "The first suspect was the latest release, but rolling it back changed nothing.",
    "config": "We spent a while on the settings file, which turned out to match the approved version.",
    "capacity": "Load looked like the obvious answer until we saw that traffic was flat.",
    "dependency": "We opened a ticket with the upstream vendor, who showed us that their side was clean.",
    "hardware": "The host was swapped out early on as a precaution, and the replacement failed in the same way.",
    "certificate": "An early guess about an expired cert was wrong; it had months left.",
}
FILLER = [
    "The on-call channel filled up quickly, and it took a few minutes to agree on who was running the response.",
    "Dashboards were slow to load for part of the response, which made the early picture hard to read.",
    "One graph used a log scale and another did not, and that caused a short argument about how bad things were.",
    "The runbook covered a similar failure from last year, but two of its links were dead.",
    "A second engineer joined to take notes, which made this report much easier to write.",
    "Support asked for a customer-facing message early, and the wording went through three drafts.",
    "We considered failing over to the other region and decided against it because the replica was behind.",
    "Several people suggested restarting everything. We held off so that the evidence would survive.",
    "The staging environment did not reproduce the problem, as is often the case with this service.",
    "Log volume had been cut the month before to save money, and we missed the lines that would have helped.",
    "The paging policy sent the alert to a team that no longer owns the service, and they forwarded it by hand.",
    "A scheduled job kept writing to the same tables during the response and had to be paused.",
    "It helped that the previous shift had left clear notes about an unrelated change.",
    "Afterwards, the team compared the timeline with the chat log and corrected two entries.",
    "The status page was updated by hand because the automation had been switched off during a migration.",
    "Someone noticed that the test account was unaffected, which narrowed the search a good deal.",
    "Metrics from the edge were delayed, so the first numbers we quoted were too low.",
    "We kept the bridge open for a while after things looked normal, in case the problem returned.",
    "The dependency diagram in the wiki was out of date and showed a queue that was removed in spring.",
    "No data was lost, and a later consistency check confirmed that.",
    "An executive joined the call briefly and asked for a summary, which one of us wrote while the others worked.",
    "The query console timed out twice, so we read from the backup replica instead.",
    "We found an old alert that would have caught this sooner, muted since the summer.",
    "Two similar tickets from earlier in the quarter may be related, but nobody has confirmed it.",
]


def clock(m):
    return "%02d:%02d" % (m // 60, m % 60)


def make(i):
    r = random.Random("incident-%d" % i)
    cause = list(CAUSES)[(i * 5 + i // 6) % 6]
    decoy = r.choice([c for c in CAUSES if c != cause])
    svc, other = r.sample(SERVICES, 2)
    sev, first = r.sample([1, 2, 3], 2)
    if i % 3 == 0:
        first = sev
    start = r.randrange(60, 1000)
    alert = start + r.randrange(3, 25)
    dur = r.randrange(31, 290)
    end = start + dur
    hit = r.randrange(120, 9800)
    tickets = r.randrange(11, 90)
    owner, wrong, lead = r.sample(PEOPLE, 3)
    fill = r.sample(FILLER, 21)
    part = "morning" if start < 720 else "afternoon"
    n = r.randrange(20, 400)
    sev_s = ("It was a severity %d from start to finish." % sev if first == sev else r.choice([
        "It was opened as a severity %d. Once the scope was clear we changed that to %d, where it stayed." % (first, sev),
        "The final rating is severity %d, although the page that went out said %d." % (sev, first)]))
    when = r.choice([
        "The first failed requests date from %s. The alert came later, at %s." % (clock(start), clock(alert)),
        "We were paged at %s, but the logs show that errors had begun at %s." % (clock(alert), clock(start))])
    done = r.choice([
        "Service was fully back at %s, and the incident was closed some %d minutes after that." % (clock(end), r.randrange(15, 60)),
        "A partial fix at %s helped a little. Errors stopped for good at %s." % (clock(end - r.randrange(5, 28)), clock(end))])
    impact = r.choice([
        "Support logged %d tickets, but the request logs put the number of customers affected at %s." % (tickets, format(hit, ",")),
        "In all, %s customers saw errors, of whom only %d wrote in." % (format(hit, ","), tickets)])
    own = r.choice([
        "%s was going to take the follow-up work, but has since moved teams, so it now sits with %s." % (wrong, owner),
        "%s ran the response. The follow-up work belongs to %s." % (lead, owner)])
    svc_s = r.choice([
        "The first complaints were about %s, which was only a victim. The fault was in %s." % (other, svc),
        "This report is about %s. Neighbouring %s showed errors too, but only because it calls it." % (svc, other)])
    cause_s = r.choice(CAUSES[cause]).format(part=part, n=n)
    paras = [[svc_s, fill[0], fill[1], sev_s, fill[2]], fill[3:6] + [when] + fill[6:8],
             [fill[8], RULED_OUT[decoy], fill[9], cause_s, fill[10]], fill[11:14] + [done] + fill[14:16],
             fill[16:18] + [impact, fill[18]], [fill[19], own, fill[20]]]
    text = "# Incident %03d\n\n%s\n" % (i + 1, "\n\n".join(" ".join(p) for p in paras))
    return text, {"service": svc, "severity": sev, "duration_minutes": dur, "customers_affected": hit,
                  "cause": cause, "followup_owner": owner}


def answers():
    return {"incident-%03d" % (i + 1): make(i)[1] for i in range(N)}


PLAN = """# Plan: incident table

`incidents/` holds %d prose incident reports. Turn them into one data file and a short summary.

## 1. `incidents.json`

One object that maps each report's file name without `.md` (`incident-001`) to:

- `service`: the service where the fault was, not one that only showed symptoms
- `severity`: the final severity, a number
- `duration_minutes`: from the first errors (not the alert) until errors stopped for good, a number
- `customers_affected`: a number (not the count of support tickets)
- `cause`: the confirmed cause, one of `deploy`, `config`, `capacity`, `dependency`, `hardware`, `certificate`. `deploy` is a fault in released code; `config` is a wrong setting or flag with no code change; `dependency` is a fault at an outside vendor.
- `followup_owner`: the full name of the person who owns the follow-up work now

The reports are worded differently and mention wrong guesses and other people, so they have to be read. Don't extract the facts with a regex script.

## 2. `SUMMARY.md`

A Markdown table with one row per cause: the cause, the number of incidents, and their total minutes, most minutes first. Compute it from `incidents.json`.

## Done when

- `python check_shape.py` prints `OK`. It checks the shape of `incidents.json`, not whether the facts are right.
- Every value matches its report.
"""
SHAPE = '''"""Check the shape of incidents.json, not its facts."""
import json
from pathlib import Path

here = Path(__file__).parent
data = json.loads((here / "incidents.json").read_text(encoding="utf-8"))
names = {p.stem for p in (here / "incidents").glob("*.md")}
assert set(data) == names, "wrong keys: %s" % sorted(set(data) ^ names)
kinds = {"service": str, "severity": int, "duration_minutes": int, "customers_affected": int, "cause": str,
         "followup_owner": str}
for k, v in data.items():
    assert {f: type(x) for f, x in v.items()} == kinds, "wrong fields in %s" % k
    assert v["cause"] in ("deploy", "config", "capacity", "dependency", "hardware", "certificate"), k
print("OK")
'''


def write(work):
    (work / "incidents").mkdir(parents=True, exist_ok=True)
    for i in range(N):
        (work / "incidents" / ("incident-%03d.md" % (i + 1))).write_text(make(i)[0], encoding="utf-8")
    (work / "PLAN.md").write_text(PLAN % N, encoding="utf-8")
    (work / "check_shape.py").write_text(SHAPE, encoding="utf-8")


if __name__ == "__main__":
    write(Path(sys.argv[1]))
