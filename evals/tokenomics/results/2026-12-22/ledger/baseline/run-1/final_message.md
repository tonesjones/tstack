The `ledger` package is built to `PLAN.md`: all seven sections are done, and `python -m unittest discover -s tests` passes (6 tests). I also ran a throwaway script of about 130 edge cases drawn from the plan and `docs/CONVENTIONS.md`, including the command line, and none failed.

I left `ledger/model.py` and `tests/` alone, and nothing is committed. I ran everything on Python 3.14 only, so 3.10 is untested.

**Conflict in the plan:** the sample report in section 6 has one more space before the amounts than its own column rules give. I followed the written rules, which `tests/test_basic.py` also expects.

Where the spec left room, I chose:
- **Amounts:** only one sign marker is allowed, so `-(12.50)` and `(12.50) CR` are errors.
- **CSV dates:** they must match the format exactly, so `3/5/2026` is an error.
- **Malformed CSV files:** these raise an error:
  - unclosed quotes
  - a required column that appears twice
  - rows with extra non-blank cells, such as an unquoted `1,234.56`
- **Fully refunded categories:** if refunds exactly equal the charges, the category stays at $0.00. It is left out only when refunds are larger, as the conventions say.
- **Subscriptions:** charges in `Transfer` categories are skipped, except `Transfer:Fee`. The `recurring` command takes no rules file, so this only affects code calling `find_recurring` directly.
- **Rules:** `account NAME` is case-sensitive, because the plan marks only the text conditions as case-insensitive.
- **Command line:** bad arguments also print `error: <message>` and return 2, instead of the usual usage text.

My check script is still at `C:\Users\Owner\AppData\Local\Temp\ledger-check\check.py`, because deleting it needed your approval. You can delete it, or use it as a starting point for more tests.