## grunt

Working directory: C:\Users\Owner\AppData\Local\Temp\tokenomics-incidents-skill-1-vak3f93x\work

Read all 36 reports, incidents/incident-001.md through incidents/incident-036.md, in one parallel batch on your first turn (about 24K tokens total). Then write incidents.json in the working directory: one object with 36 keys ("incident-001" ... "incident-036"), one line per incident. Change no other file.

Each value has exactly these fields:
- "service" (string): where the fault was, not a service that only showed symptoms ("a victim").
- "severity" (integer): the final severity, not the one first paged or later revised.
- "duration_minutes" (integer): from the first errors (NOT the alert/page) until errors stopped for good (NOT a partial fix, NOT the time the incident was closed). Mind times that cross midnight, and durations stated in words.
- "customers_affected" (integer, no comma): not the count of support tickets or people who wrote in.
- "cause": the confirmed cause, exactly one of deploy, config, capacity, dependency, hardware, certificate. deploy = fault in released code; config = wrong setting or flag with no code change; dependency = fault at an outside vendor; capacity = ran out of a resource or load limit; hardware = failed physical part; certificate = expired or bad certificate. Reports also mention causes that were suspected and ruled out; ignore those.
- "followup_owner" (string): full name of the person who owns the follow-up work NOW. Not the person who ran the response, and if it was handed over, the latest owner.

Worked example, incident-001: first failed requests 11:44, alert 11:47, partial fix 16:03, errors stopped for good 16:20, so
"incident-001": {"service": "search-index", "severity": 3, "duration_minutes": 276, "customers_affected": 5555, "cause": "deploy", "followup_owner": "Lars Holm"}

Done when: the file is valid JSON with all 36 keys and every value matches its report. In your report, list any incident whose facts were ambiguous, with the reason.