The plan is done: `incidents.json` covers all 36 incidents, and `SUMMARY.md` has the table by cause. `python check_shape.py` prints `OK`.

I read every report and picked the values by hand. A script then checked each service, severity, start and end time, customer count and owner against its report's wording, with no mismatches. I also compared each cause with the sentence in the report that states it, and all 36 agree.

| Cause | Incidents | Total minutes |
| --- | ---: | ---: |
| hardware | 6 | 1079 |
| capacity | 6 | 1061 |
| deploy | 6 | 937 |
| certificate | 6 | 876 |
| dependency | 6 | 783 |
| config | 6 | 722 |

- **Durations:** these run from the first errors to when errors stopped for good or service was fully back. They ignore alert times, partial fixes and later closing times.
- **Capacity:** this includes disks filling up from ordinary growth, as well as traffic spikes.

Nothing is committed; both files are new and untracked in the working tree.