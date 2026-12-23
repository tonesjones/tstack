The `ledger` package is built to the plan, and all 6 tests in `tests/` pass. I also ran about 100 extra checks of my own on rules those tests don't cover, such as rounding, error line numbers, duplicates, refunds and month-end dates; they all passed.

I didn't change `ledger/model.py` or `tests/`, and nothing is committed: the eight new files in `ledger/` are untracked.

**The plan's sample report is one character too wide.** The written column widths give 31-character lines, but the sample shows 32. The existing test matches the written widths, so I followed those.

Where the plan was silent, I chose:
- **Amounts:** more than one sign marker, such as `-12.50 DR`, is an error.
- **CSV rows:** a row with extra filled-in cells beyond the header is an error. Otherwise an unquoted `1,234.56` would be read as `$1.00`. Broken quoting is also an error.
- **Dates:** single-digit days and months, such as `3/5/2026`, are accepted.
- **Fully refunded categories:** if refunds exactly equal the spending, the category stays in the report at `$0.00`. It is only left out when refunds are larger.
- **Subscriptions:** transfers are ignored when a transaction already has a transfer category. The `recurring` command takes no rules file, so it can't filter out regular transfers.
- **Rules:** `account NAME` is case-sensitive, and the name may contain spaces.
- **Command line:** wrong arguments also print just `error: <message>` and return 2, without the usual usage text.

My check script is still at `../scratch/check.py`, just outside the repo, because deleting it needed your approval. You can safely delete it.