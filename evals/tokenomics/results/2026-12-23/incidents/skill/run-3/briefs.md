## grunt

Working directory: C:\Users\Owner\AppData\Local\Temp\tokenomics-incidents-skill-3-9clgbv6t\work

Read PLAN.md section 1 (the field definitions are there and are binding), then read all 36 reports, incidents/incident-001.md to incident-036.md, in full, batching many Read calls per turn. Write incidents.json in the working directory: one object with keys "incident-001" to "incident-036", each with exactly the six fields in the plan, in plan order. severity, duration_minutes and customers_affected are JSON integers.

The reports are prose with decoys. For each report:
- service: the one at fault, not a victim or first suspect. Use its name exactly as written.
- severity: the final one, if it was raised, lowered or corrected later.
- duration_minutes: from the first errors (not the alert, not when someone noticed) to when errors stopped for good (not a partial or temporary fix). Work out the subtraction carefully, including times that cross midnight. Example: 11:44 to 16:20 is 276.
- customers_affected: people/accounts affected, not tickets; use a corrected figure over an early estimate.
- cause: the confirmed one, not suspicions that were ruled out. Reports often describe it without naming the category; classify using the plan's definitions (e.g. a released query that failed on production-sized tables is `deploy`).
- followup_owner: the full name of who owns the follow-up now, after any handover, not who ran the response. If the report gives only part of the name there, find the full name elsewhere in the same report.

Read the prose; no pattern-search extraction. Do not edit anything except incidents.json. PLAN.md, check_shape.py and incidents/ are off-limits for edits; do not write SUMMARY.md.

Done when incidents.json is valid JSON with all 36 entries and every field filled. In the report, list any incident where the text was ambiguous and what you chose.