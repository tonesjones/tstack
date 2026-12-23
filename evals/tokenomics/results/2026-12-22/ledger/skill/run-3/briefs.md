## worker

Build the `ledger` package in C:\Users\Owner\AppData\Local\Temp\tokenomics-ledger-skill-3-gy5387qg\work.

Read first, in one parallel batch: PLAN.md, docs/CONVENTIONS.md, ledger/model.py, tests/test_basic.py. That is everything there is; both documents are binding in full.

Tasks:
- T1: ledger/money.py, ledger/csvio.py (plan sections 1-2)
- T2: ledger/rules.py, ledger/recurring.py (sections 3-4)
- T3: ledger/budget.py, ledger/report.py, ledger/cli.py, ledger/__main__.py (sections 5-7)

Off-limits: tests/, ledger/model.py, docs/, PLAN.md. If a test looks wrong, report BLOCKED. Don't commit. Standard library only, Python 3.10+, no extra files.

Choices already settled where the spec is quiet:
- Money: at most one sign marker per amount (`-(5)`, `(5)-`, `-5 DR` are errors); `.50`, `12.` and non-ASCII digits are errors; a space before CR/DR is fine. Integer arithmetic only, including shares, the 20% test and rounding.
- CSV: for `export`, swap the marks so `1,234.56` and `12.50` are errors there. A quoted cell can span lines: report the line where the record starts. Short rows count as having blank cells. Undecodable bytes, csv.Error, an empty file, any OSError and an unknown profile all raise LedgerError, with name:line when a line exists.
- Rules: tokenize conditions left to right, never split on "and": quoted texts and regexes may contain it, and a regex may contain `/`. `account` is case-sensitive and NAME may contain spaces. An empty category, no conditions, trailing junk, a bad regex or a bad amount is an error with its place. Compiling a regex must not leak warnings to stderr. Count lines by "\n" only, not str.splitlines().
- "Spending" in recurring.py follows the conventions too, so transfers are excluded except exactly `Transfer:Fee`. Put that predicate in one shared place.
- summarize: a category whose refunds exactly equal its spending stays, with 0. If the month's total is 0, the report is the "No spending." text.
- Months must be strictly valid `YYYY-MM`, otherwise LedgerError, wherever one is accepted.
- CLI: split SOURCE at the first colon (Windows paths contain more). Rules file: base name as `name`, strip a BOM, and turn read or decode errors into LedgerError. Non-ASCII text must not crash printing on a Windows console, and stdout may be a StringIO.

Done when: `python -W error -m unittest discover -s tests` passes, and you have checked each sentence of the plan and conventions against your code.