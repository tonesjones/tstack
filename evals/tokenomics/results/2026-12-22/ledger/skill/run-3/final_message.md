The `ledger` package is built to the plan, and the project tests pass (6 of 6). I also wrote 9 stricter tests for rules that `tests/` doesn't cover, and those pass too. The new code is uncommitted in `work/ledger/`; `tests/` and `ledger/model.py` are unchanged.

**Routing:** one Sonnet worker wrote all eight files, and I wrote the extra checks and reviewed the code. They caught one bug: an empty CSV file didn't report the missing column on line 1. I fixed it.

**Mismatch in the plan:** the sample report in section 6 is one column wider than the width rule below it. I followed the rule, which `tests/test_basic.py` also expects.

**Where the spec was silent, I chose:**
- **Subscriptions:** `find_recurring` skips transfers, except `Transfer:Fee`, because the conventions say they aren't spending.
- **Full refunds:** a category refunded to exactly zero stays in the summary at 0. If the whole month nets to zero, the report says "No spending."
- **Amounts:** an amount can carry only one sign, so `-(5)` is an error.
- **Dates:** they must be zero-padded, so `3/5/2026` is rejected in a `checking` file.
- **Account rules:** names are case-sensitive and may contain spaces. As a result, a mistyped condition after `account NAME and` is read as part of the name, not reported as an error.

The routing log and one new lesson are pushed to your `claude-brain` vault. My extra checks are in `speccheck/check_spec.py`, next to `work`. To run them from `work`, use `python ../speccheck/check_spec.py .`