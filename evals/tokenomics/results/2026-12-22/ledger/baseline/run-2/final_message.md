I've built the `ledger` package to the plan, and all 6 tests in `tests/` pass. I also ran about 100 extra checks on rules those tests don't cover, including running both commands for real. One check disagreed with the code, but the mistake was in my expected value, not the code.

Nothing is committed. `ledger/model.py`, `docs/` and `tests/` are unchanged.

**Conflict in the plan:** the sample report in section 6 is one character wider than its own description (12-character amount column). I followed the description, which is also what the test expects.

**Where the spec left room, I chose:**
- **Refunds that exactly cancel spending:** the category is left out, rather than shown as `$0.00`.
- **Subscriptions:** transfers are ignored, except `Transfer:Fee`, to match the spending rule.
- **Amounts:** only one sign style is allowed at a time, so `(-5)` and `-5 CR` are errors. So are `.50` and `5.`.
- **Dates:** they must match the stated format exactly, so `3/5/2026` is an error in a `checking` file.
- **Broken quotes in a CSV:** an unclosed quote is an error, because otherwise it would silently swallow the rows after it.
- **Rules:** `account NAME` is case-sensitive and may contain spaces. A `/` inside a regex must be written `\/`.

**Following the spec as written has two effects to watch for:**
- **Uncategorized income:** a paycheck that no rule matches counts as a refund against other `Uncategorized` spending that month. Give income its own rule.
- **Two accounts at the same bank type:** the command line can't name accounts, so two `checking:` files count as the same account. Identical purchases on the same day in both files are merged into one.

**Leftover file:** my check script is still at `..\check\check.py`, next to the repo, because deleting it needed your approval. You can safely delete that folder.