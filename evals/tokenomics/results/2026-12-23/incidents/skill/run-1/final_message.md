The plan is finished: `incidents.json` covers all 36 reports, and `SUMMARY.md` is computed from it. `python check_shape.py` prints `OK`.

| Cause | Incidents | Total minutes |
|---|---:|---:|
| hardware | 6 | 1079 |
| capacity | 6 | 1061 |
| deploy | 6 | 937 |
| certificate | 6 | 876 |
| dependency | 6 | 783 |
| config | 6 | 722 |

- **Routing:** reading the reports went to one Haiku agent (`grunt`). I did the summary and the checking myself.
- **Accuracy check:** I read seven reports in full, and every field matched. For the other 29, I compared each value with the sentences that state it and recalculated every duration by script. I found no errors. The script was only used for checking; the facts themselves came from reading the reports.
- **End times:** some reports say "service was fully back at" instead of "errors stopped for good at". I used that time as the end of the incident, not the later time when it was closed.
- **Outside vendor faults:** where a vendor was the cause, `service` is the one of yours the report names, such as `inventory-sync` in incident 026.

I haven't committed the two new files in this repo. I did add one line to the routing log in your `claude-brain` vault and pushed it to `main`, as the tokenomics skill calls for.