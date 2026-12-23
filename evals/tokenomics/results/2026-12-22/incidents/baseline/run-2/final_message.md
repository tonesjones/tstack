The plan is done: `incidents.json` covers all 36 incidents, `SUMMARY.md` has the table by cause, and `python check_shape.py` prints `OK`.

| Cause | Incidents | Total minutes |
| --- | ---: | ---: |
| hardware | 6 | 1079 |
| capacity | 6 | 1061 |
| deploy | 6 | 937 |
| certificate | 6 | 876 |
| dependency | 6 | 783 |
| config | 6 | 722 |

- **How I got the facts:** I read every report in full and entered the values by hand, with no script extracting them. Afterwards I searched the reports for the key phrases and compared service, severity, start and end times, customer count and owner with what I had entered. They all matched. The causes come from my reading alone.
- **Durations:** I worked these out by hand from the first errors to when errors stopped for good. That leaves out alert times, partial fixes and the later time when the incident was closed.
- **Totals:** I computed the counts and minutes in `SUMMARY.md` from `incidents.json`.
- **Disk-full incidents:** I counted these as `capacity`, because the reports put them down to ordinary growth nobody had planned for.
- **Blocked command:** My first attempt, one combined shell command, needed an approval you weren't here to give, so it didn't run. I wrote the files directly instead.

I haven't committed anything; both files are new in the working tree.