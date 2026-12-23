The plan is done: `incidents.json` covers all 36 reports, and `SUMMARY.md` is computed from it. `python check_shape.py` prints `OK`.

I read every report and recorded the facts by hand. A script only worked out the durations from the start and end times.

I then checked the values against the reports:
- **Service, severity, times, customers and owner:** each value appears in its report in the phrase that states it, such as "Errors stopped for good at…" or "so it now sits with…". There were no mismatches.
- **Cause:** I compared each one with the sentence in the report that gives the confirmed cause, and all 36 agree.

| Cause | Incidents | Total minutes |
| --- | ---: | ---: |
| hardware | 6 | 1079 |
| capacity | 6 | 1061 |
| deploy | 6 | 937 |
| certificate | 6 | 876 |
| dependency | 6 | 783 |
| config | 6 | 722 |

I counted full disks from ordinary growth (incidents 005, 012, 013 and 020) as `capacity`, not `hardware`. The feature flag switched on for everyone (028) is `config`, because no code changed.

I haven't committed either file, since the plan didn't ask for it.