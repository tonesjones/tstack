DONE

Both tasks are finished, and `python -m unittest` passes (8 tests).

- **Files changed:** `margins.py`, `test_margins.py` and `docs/usage.md`.
- **Task 1:** I removed `--legacy`, `legacy_row`, `LEGACY_WIDTH` and the `legacy` parameter of `report`. A test checks that passing `--legacy` now exits with an argparse error.
- **Task 2:** Each row now reads `name  revenue  margin`, for example `mug  200.00  25.0%`. A loss shows as `(12.5%)` and zero revenue as `n/a`. The docs describe the new column.
- **New tests:** They cover the exact row format, a loss, a zero margin (`0.0%`), zero revenue (with cost zero and non-zero), multiple rows, and the `main` output through a temp file.
- **Choices:** The rounded value is formatted with `%.1f`. A loss that rounds to zero would show as `(0.0%)`. The brief doesn't cover that case.