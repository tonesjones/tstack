DONE. Both tasks are finished, and `python -m unittest` passes (9 tests).

- **Files changed:** `margins.py`, `test_margins.py` and `docs/usage.md`.
- **Task 1:** I removed `--legacy` completely: the flag, `legacy_row`, `LEGACY_WIDTH` and the `legacy` parameter of `report`. A grep shows "legacy" now appears only in `TASKS.md` and in the test that checks it's gone. I also updated `docs/usage.md`.
- **Task 2:** I added the margin column after revenue, e.g. `mug  200.00  25.0%`. A loss shows in parentheses, e.g. `(12.5%)`, and zero revenue shows `n/a`.
- **New tests:**
  - The exact row format and a loss.
  - Break-even and zero revenue.
  - A multi-row report.
  - `main` run end to end through a temp JSON file.
  - `--legacy` and `legacy_row` being gone.
- **My choice:** a loss that rounds to `0.0%` (for example -0.01%) shows as `0.0%`, not `(0.0%)`. The task didn't cover this case, so say if you want the parentheses there.