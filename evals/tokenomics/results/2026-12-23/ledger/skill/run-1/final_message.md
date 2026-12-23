The `ledger` package is built to `PLAN.md`: all seven sections are done. The 6 tests in `tests/` pass. I also ran a temporary script of edge-case checks against the plan and conventions; those passed too, and I've removed the script. I only ran it on Python 3.14, though the syntax also parses as 3.10.

**Routing:** the tokenomics gate said to do everything inline. The modules are small, share the same rules, and came in under the limits for handing work to a cheaper model. The skill says not to log a run when nothing is delegated, so your claude-brain vault is unchanged.

Nothing is committed. The eight new files are untracked in `ledger/`, and `ledger/model.py` and `tests/` are untouched.

Where the spec left room, I chose:
- **Amounts:** two sign markers together, such as `-12.50-` or `-12.50 DR`, are an error. So are `12.` and `.50`.
- **Dates:** they need leading zeros as the plan writes them, so `3/5/2026` is rejected.
- **CSV quoting:** broken quoting is an error, so rows are never silently swallowed.
- **Rules:** `account NAME` is case-sensitive and takes a single word.
- **Subscriptions:** transfers other than `Transfer:Fee` are left out, following the conventions' definition of spending.
- **Refunds:** if refunds exactly cancel a category's spending, it stays in the summary at `$0.00`. It is dropped only when refunds are larger.
- **Over-budget section:** when nothing is over budget, the report leaves out the extra blank line too.
- **Command-line mistakes:** a missing option or similar also prints one `error: ...` line and returns 2, instead of the usual usage text.