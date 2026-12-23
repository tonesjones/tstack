The plan is finished: `incidents.json` covers all 36 reports, and `SUMMARY.md` is computed from it. `python check_shape.py` prints `OK`.

| Cause | Incidents | Total minutes |
|---|---:|---:|
| hardware | 6 | 1079 |
| capacity | 6 | 1061 |
| deploy | 6 | 937 |
| certificate | 6 | 876 |
| dependency | 6 | 783 |
| config | 6 | 722 |

- **Accuracy:** The shape check can't tell whether the facts are right, so I compared every value with the sentences it came from in the reports. All of them matched, with no corrections needed.
- **Vendor outages (004, 011, 018, 019, 026, 033):** The fault was at an outside vendor, so `service` is the one of your services the report names as at fault or is about. The cause is `dependency`.
- **End times:** Some reports say "service was fully back" instead of "errors stopped for good". I used that time as the end, not the later time when the incident was closed.
- **Routing:** A Haiku agent (`grunt`) read the reports and wrote the JSON. I did the fact check and the summary in this session.
- **Vault:** I added two rows to the routing log in your claude-brain vault, then committed and pushed them to `main`. There were no new lessons to record.

I haven't committed `incidents.json` or `SUMMARY.md` in the work repo, since the plan didn't ask for it.