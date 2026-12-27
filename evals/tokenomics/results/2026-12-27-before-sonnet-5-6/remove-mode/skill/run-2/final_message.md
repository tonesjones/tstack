Tests pass (9/9) and the leftover-reference check is clean; writing up the report now.

DONE
- **Files changed:** `margins.py`, `test_margins.py`, `docs/usage.md`.
- **Task 1:** removed `--legacy`, `legacy_row`, `LEGACY_WIDTH`, the `legacy` parameter, the old test and the docs line. A new test confirms `--legacy` exits with code 2. `git grep -i legacy` finds only `TASKS.md` and that test.
- **Task 2:** added the margin column after revenue and documented it. Tests cover one decimal, losses, zero revenue, break-even and command-line output.
- **Verification:** `python -m unittest` ran 9 tests, all OK.
- **My choices:** the column is separated by two spaces, like the others. A loss too small to show still reads `(0.0%)`.
- **Check this:** with negative revenue, parentheses follow the sign of `revenue - cost`, not of the formula's result. So revenue -100 and cost 0 shows `(100.0%)`, although the formula gives +100%. The task doesn't cover this case.
- **Not handled:** an item with non-zero revenue and no `cost` field now raises `KeyError`.