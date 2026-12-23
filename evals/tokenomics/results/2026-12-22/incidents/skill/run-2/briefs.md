## grunt

Work in C:\Users\Owner\AppData\Local\Temp\tokenomics-incidents-skill-2-_2zdvtz7\work

Read all 36 reports, incidents\incident-001.md through incidents\incident-036.md, in one parallel batch on your first turn. Then write one file, evidence.json, in that folder. Change nothing else.

evidence.json is one object mapping each file name without .md ("incident-001") to an object with these fields:
- "service": the service where the fault was, not one that only showed symptoms
- "severity": the final severity, an integer (it may have been changed during or after the incident)
- "start": when the first errors or failed requests happened, "HH:MM", not when the alert came
- "end": when errors stopped for good, "HH:MM", not a partial fix or a temporary recovery
- "customers_affected": an integer, not the count of tickets or people who wrote in
- "cause": the confirmed cause, one of deploy, config, capacity, dependency, hardware, certificate. deploy = a fault in released code; config = a wrong setting or flag with no code change; dependency = a fault at an outside vendor. Reports mention guesses that were ruled out; ignore those.
- "followup_owner": full name of the person who owns the follow-up work now (not the responder, and not an earlier owner if it was handed over)
- "quotes": an object with keys service, severity, start, end, customers_affected, cause, followup_owner; each value is the shortest passage copied word for word from the report that proves the value. If a value was revised, quote the passage with the final one.

Every report is worded differently and contains distractors, so read each one in full. If a time is given in another form (a duration, a different day or time zone), still fill in start and end and list that report's name in your final report with the reason. List any report where a value is unclear too.

Done when: evidence.json is valid JSON with all 36 entries, every field filled, every quote verbatim.