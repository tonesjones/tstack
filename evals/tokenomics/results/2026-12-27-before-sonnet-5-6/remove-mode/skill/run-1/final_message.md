Both tasks are in and the tests pass; I'm writing up the report now.

DONE
- Files changed: `margins.py` (legacy code and `--legacy` removed, margin column added after revenue), `test_margins.py`, and `docs/usage.md`.
- Verified: `python -m unittest` ran 8 tests, all OK. They cover column position, one decimal, loss in parentheses, zero revenue, break-even, multiple items, CLI output and rejection of `--legacy`.
- Verified: `git grep -i legacy` finds only `TASKS.md` and the test that checks `--legacy` is rejected. The old `test_legacy` test is removed.
- Choices: a loss too small to show at one decimal prints as `0.0%`, not `(0.0%)`. Columns are separated by two spaces, like the existing ones.
- Unsure: negative revenue follows the formula literally, so revenue -100 with cost 0 shows `100.0%` although it is a loss. The task doesn't cover this and I didn't test it.
- Note: scripts that still pass `--legacy` will now get an argparse error. An item without `cost` raises `KeyError` unless its revenue is zero.
- Nothing was committed.