## worker

Build the `ledger` package in C:\Users\Owner\AppData\Local\Temp\tokenomics-ledger-skill-2-41sp85kf\work.

Read all of these in one parallel batch first: PLAN.md (the spec, sections 1-7), docs/CONVENTIONS.md, ledger/model.py, tests/test_basic.py, acceptance_check.py (edge-case checks). Then write all the modules in one batch.

Touches: ledger/{money,csvio,rules,recurring,budget,report,cli,__main__}.py only. Off-limits: tests/, acceptance_check.py, ledger/model.py, PLAN.md, docs/. If you think a check is wrong, report BLOCKED. Python 3.10+, stdlib only. Short clear code, brief docstrings. Don't commit.

Choices already settled where the spec is open:
- money: integer arithmetic on digit strings (no float, no Decimal context limits), ASCII digits only. At most one sign marker (+, -, parentheses, trailing -, CR, DR); a space is allowed before CR/DR. `.50` and `12.` are errors.
- report: PLAN.md's sample table is one column too wide. Follow its prose (category width + 2 + 12 + 2 + 6) and the test. Rule line = length of the Total line. Compute shares with integers, half to even. Add the blank line and "Over budget" lines only if some category is over.
- summarize: also leave out a category that nets to exactly zero. Validate months strictly as YYYY-MM, 01-12. Refund netting is per month, so check_budget handles each month separately. Keep one shared "does this category count as spending" helper (budget.py), and use it in recurring.py too: transfers other than exactly `Transfer:Fee` are not spending there either.
- csvio: the header is the first non-blank row. Open with utf-8-sig and newline="". The line number reported for a row is the line where the row starts, even when quoted cells span lines. Turn csv.Error, UnicodeDecodeError and OSError into LedgerError. An empty file is a missing column on line 1. All of a profile's listed columns are required. A Debit value is negated, a Credit value is taken as is.
- merge: go through the lists in order; within each list count each key, and append a transaction when its count exceeds the number already kept. Then stable sort by date.
- rules: keywords are lower-case, account names match exactly. Tokenize so quoted text and regexes may contain ` and `, and `\/` works inside a regex. Empty quoted text, empty regex, empty category, and a missing or leftover condition are errors. Suppress warnings while compiling regexes, so nothing reaches stderr. Split lines on \n only (strip \r).
- cli: usage errors from argparse also become LedgerError (one `error: ` line, return 2, no usage text). Split SOURCE at the first colon, so Windows paths work. Read the rules file as utf-8-sig, name = base name; unreadable or non-UTF-8 is LedgerError. Descriptions that stdout can't encode must not crash (e.g. reconfigure errors="replace" when stdout supports it).

Done when both pass, run from the repo root:
`python -W error -m unittest discover -s tests`
`python -W error -m unittest acceptance_check`