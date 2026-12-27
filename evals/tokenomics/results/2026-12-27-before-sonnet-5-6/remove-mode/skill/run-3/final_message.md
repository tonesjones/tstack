DONE: `--legacy` is removed and the report now has a margin column after revenue.
- Files changed: `margins.py`, `test_margins.py`, `docs/usage.md`.
- Verified: `python -m unittest` ran 8 tests, all OK. `git grep -i legacy` finds only `TASKS.md` and the new test that checks `--legacy` is rejected.
- Tests cover column position, one decimal, loss, zero revenue, break-even and `-0.0`, command-line output and flag rejection. I replaced the old `test_legacy` with the rejection test.
- Choice: the sign is judged after rounding, so a loss under 0.05% shows `0.0%`, not `(0.0%)`.
- Choice: columns are separated by two spaces, matching the existing row.
- Unsure: with negative revenue (e.g. returns), the formula as written can show a money-losing item as a positive margin (revenue -100, cost 50 gives `150.0%`). The task doesn't cover this, so I left the formula as specified and added no test.
- Every item now needs a `cost` field unless its revenue is zero; a missing one raises `KeyError`.