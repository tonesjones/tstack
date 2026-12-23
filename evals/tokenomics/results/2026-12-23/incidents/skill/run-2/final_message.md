The plan is done. `incidents.json` covers all 36 reports, `SUMMARY.md` has the table by cause, and `python check_shape.py` prints `OK`.

| Cause | Incidents | Total minutes |
|---|---:|---:|
| hardware | 6 | 1079 |
| capacity | 6 | 1061 |
| deploy | 6 | 937 |
| certificate | 6 | 876 |
| dependency | 6 | 783 |
| config | 6 | 722 |

**Checking:** I compared all six fields for every incident against the sentences in its report and found no wrong values. I read six reports in full and used searches to pull the relevant sentences from the rest.

**Judgment calls:**
- **End times:** 20 or so reports say "service was fully back" rather than "errors stopped for good". I used that time as the end, not the later time when the incident was closed.
- **Payment provider outages:** incidents 026 and 033 were caused by the payment provider. I recorded the service on your side that the report names (`inventory-sync` and `auth-gateway`), with `dependency` as the cause.

**Routing:** a Haiku agent (`grunt`) read the reports and wrote `incidents.json`. I did the checking and the summary myself. I added one row for this run to the routing log in your claude-brain vault and pushed it to `main`.

**Left for you:**
- `incidents.json` and `SUMMARY.md` are not committed, since the plan didn't ask for that.
- My helper script `summary_tmp.py` is still in the folder above `work`, because deleting it needed your approval. You can safely delete it.