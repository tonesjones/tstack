## grunt

Working directory: C:\Users\Owner\AppData\Local\Temp\tokenomics-incidents-skill-3-y7rzkcap\work

Read PLAN.md section 1 (field definitions) and all 36 reports, incidents/incident-001.md to incidents/incident-036.md, in one parallel batch on your first turn. Write incidents.json in the working directory exactly as section 1 defines, keys in order. Touch no other file.

Read each report in full; each contains decoys:
- service: where the fault was, not the service that showed symptoms.
- severity: the final one, if it was raised or lowered.
- duration_minutes: first errors/failed requests (not the alert) to when errors stopped for good (not a partial fix or a temporary recovery). Watch for times past midnight. Do the subtraction carefully.
- customers_affected: the final/corrected customer count, not tickets or an early estimate.
- cause: the confirmed one, not a suspected or ruled-out one.
- followup_owner: full name of who owns it now, after any handover; not the responder.
All numbers are plain integers without commas or quotes.

Done when: incidents.json is valid JSON with 36 entries of exactly these six fields, and every value matches its report. In your report, list any incident where a value was ambiguous, with the reason.

## scout

Working directory: C:\Users\Owner\AppData\Local\Temp\tokenomics-incidents-skill-3-y7rzkcap\work

This is an independent extraction used to cross-check another one. Don't open incidents.json, and don't extract with a script or regex: read the reports.

Read PLAN.md section 1 (field definitions) and all 36 reports, incidents/incident-001.md to incidents/incident-036.md, in one parallel batch on your first turn. Write incidents.second.json in the working directory in the format section 1 defines for incidents.json, keys in order, but replace duration_minutes with two string fields, "start" and "end", as "HH:MM" copied from the report. Touch no other file.

Read each report in full; each contains decoys:
- service: where the fault was, not the service that showed symptoms.
- severity: the final one, if it was raised or lowered.
- start: first errors/failed requests, not the alert. end: when errors stopped for good, not a partial fix or temporary recovery.
- customers_affected: the final/corrected customer count, not tickets or an early estimate.
- cause: the confirmed one, not a suspected or ruled-out one.
- followup_owner: full name of who owns it now, after any handover; not the responder.
Numbers are plain integers without commas or quotes.

Done when: incidents.second.json is valid JSON with 36 entries of exactly these fields (service, severity, start, end, customers_affected, cause, followup_owner), and every value matches its report. In your report, list any incident where a value was ambiguous, with the reason.