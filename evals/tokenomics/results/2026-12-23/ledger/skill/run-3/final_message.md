The `ledger` package is built to the plan, all seven sections. The 6 tests in `tests/` pass. I also ran a throwaway script of edge cases from the plan and `docs/CONVENTIONS.md` (since deleted), and all of those came out right too. I didn't change `model.py` or `tests/`, and nothing is committed.

**Routing:** the tokenomics skill kept everything inline. The job was about 7K tokens of closely linked code, too small for handing it off to pay. The skill says not to log inline runs, so your claude-brain vault is unchanged.

The spec left some cases open, and I chose:
- **Fully refunded category:** if refunds exactly equal spending, the category is left out instead of showing as `$0.00`.
- **Subscriptions:** transfers are ignored, except `Transfer:Fee`, following the convention on what counts as spending.
- **Amounts:** two sign markers together, such as `-12.50 DR`, are an error. So are `.50` and `12.`.
- **Dates:** they must be zero-padded as the formats show, so `3/5/2026` is rejected. If your bank exports dates like that, this is the one to loosen.
- **CSV quoting:** an unclosed quote is an error, so it can't silently swallow the rows after it.
- **Rules:** `account NAME` is case-sensitive and takes one word. For a name with spaces, use quotes: `account "Joint Checking"`.
- **Command line:** wrong or missing arguments also print a single `error: ...` line and return 2, instead of the usual usage text.