The plan is done: `incidents.json` covers all 36 reports, and `SUMMARY.md` has the table of causes. `python check_shape.py` prints `OK`.

| Cause | Incidents | Total minutes |
|---|---:|---:|
| hardware | 6 | 1079 |
| capacity | 6 | 1061 |
| deploy | 6 | 937 |
| certificate | 6 | 876 |
| dependency | 6 | 783 |
| config | 6 | 722 |

- **Accuracy:** a Haiku subagent read each report in full and copied a supporting quote for every value. A script confirmed that each quote appears word for word in its report. I then checked every value against the relevant sentences from its report and found nothing to correct.
- **Durations:** these are calculated from the first errors to the final recovery, not from the alert, a partial fix or the time the incident was closed.
- **Judgement call:** in incidents 026 and 033, the cause was an outage at the payment provider. I recorded the service each report names as faulty (`inventory-sync` and `auth-gateway`), with `dependency` as the cause.
- **Routing:** only the bulk reading went to Haiku. I did the checking, calculations and summary in the main session.
- **Git:** the two new files are uncommitted in `work`, since the plan didn't ask for a commit. As the tokenomics skill directs, I added this run to the routing log in your `claude-brain` vault and pushed it to `main`.