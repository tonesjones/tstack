The plan is done: `incidents.json` covers all 36 reports, and `SUMMARY.md` has the table by cause. `python check_shape.py` prints `OK`, and every value matches its report.

| Cause | Incidents | Total minutes |
|---|---:|---:|
| hardware | 6 | 1079 |
| capacity | 6 | 1061 |
| deploy | 6 | 937 |
| certificate | 6 | 876 |
| dependency | 6 | 783 |
| config | 6 | 722 |

**How the facts were checked:** the shape check can't tell whether a fact is right, so two Haiku agents each read all the reports separately. Their results agreed on every field. I then checked each value against the sentence it came from.

**Judgment calls:**
- **End time:** many reports never say "errors stopped for good", only "service was fully back at" a time. I used that time as the end.
- **Incident 028:** a feature flag was switched on for everyone by mistake. I recorded it as `config`, since your plan counts a wrong flag with no code change that way.

**Git:** `incidents.json` and `SUMMARY.md` are not committed. I did commit and push four rows to the routing log in your `claude-brain` vault, as the tokenomics skill directs. This run produced no new lessons.