## grunt

Working directory: C:\Users\Owner\AppData\Local\Temp\tokenomics-incidents-skill-2-i9eir1su\work

Do section 1 of PLAN.md (read it first; its field definitions are exact): write `incidents.json` in that directory from the 36 reports `incidents/incident-001.md` to `incidents/incident-036.md`. Read the reports in full, about 12 per turn in parallel (about 25K tokens in all). Then write the file once.

Every report contains decoys, so read each one to the end before settling a value:
- service: where the fault was, not the service that was complained about or alerted first.
- severity: the final one, if it was raised or lowered.
- duration_minutes: from the first errors/failed requests (not the alert, a deploy time, or a partial fix) until errors stopped for good. Watch for errors that returned, times past midnight, and corrected times. Do the subtraction hour by hour and check it: 11:44 to 16:20 is 276.
- customers_affected: the final or corrected customer count, not support tickets. Plain integer, no commas.
- cause: the confirmed one, not suspects that were ruled out. The reports describe it without naming the category, so map it with the plan's definitions: a bad query in a release is `deploy`; a wrong flag, limit or setting with no code change is `config`; an outside vendor's fault is `dependency`.
- followup_owner: full name of who owns the follow-up now, after any handover; not who ran the response.

Format: one object keyed by `incident-001` etc., one incident per line, with the fields in the plan's order; severity, duration_minutes and customers_affected are JSON integers.

Off-limits: don't edit PLAN.md, check_shape.py, or anything in incidents/. Don't write SUMMARY.md.

Done when incidents.json has all 36 keys with all six fields each. In your report, list each incident where a value was ambiguous, with the start and end times you used for it.