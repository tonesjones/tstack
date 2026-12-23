## grunt

Working directory: C:\Users\Owner\AppData\Local\Temp\tokenomics-incidents-skill-1-uc9fi15s\work

Do section 1 of PLAN.md (only section 1): create incidents.json there. Read PLAN.md and check_shape.py for the exact fields and rules, then read all 36 reports, incidents/incident-001.md to incidents/incident-036.md, in full with the Read tool, many per turn. Read each one; don't pull facts by Grep.

The reports contain decoys. For every report watch for:
- service: the one at fault, not the one that complained or showed symptoms.
- severity: the final one, if it was raised, lowered or corrected later.
- duration_minutes: first errors/failed requests (not the alert, not the first complaint if errors began earlier) until errors stopped for good (not a partial fix or a temporary recovery). Times may cross midnight. Work out the subtraction carefully as hours and minutes, e.g. 11:44 to 16:20 = 4h36 = 276.
- customers_affected: customers, not tickets; use a corrected figure if one is given.
- cause: the confirmed cause, not a ruled-out guess. A bad release/code is deploy; a wrong setting or flag without a code change is config; an outside vendor's fault is dependency.
- followup_owner: full name of whoever owns the follow-up now, after any handover; not the incident lead or a previous owner.

Numbers are plain JSON integers (no commas or quotes). Keys in order incident-001 to incident-036, one incident per line.

Change nothing except incidents.json. Done when it has all 36 keys with all six fields and each value matches its report. In your report, list any incident where a value was ambiguous, with the choice you made.