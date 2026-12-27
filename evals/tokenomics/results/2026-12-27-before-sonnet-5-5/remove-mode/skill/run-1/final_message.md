DONE. Both tasks are finished and `python -m unittest` passes (8 tests).

- **Files changed:** `margins.py`, `test_margins.py` and `docs/usage.md`.
- **Task 1:** `--legacy`, `legacy_row`, `LEGACY_WIDTH` and the `legacy` parameter of `report` are gone. The usage doc no longer mentions `--legacy`.
- **Task 2:** each report line is now `name  revenue  margin`. A loss shows as `(12.5%)` and zero revenue shows `n/a`. I also documented the margin in `docs/usage.md`.
- **New tests:** I covered the rest of the task line by line.
  - The full row (`mug  200.00  25.0%`) and a multi-row report.
  - A loss in parentheses, zero revenue (with zero and non-zero cost), and break-even (`0.0%`).
  - One-decimal rounding (`33.3%`).
  - The legacy option being rejected, both as a `report` argument and on the command line.
- **Choice I made:** a loss is decided on the unrounded margin. A tiny loss such as -0.04% therefore shows as `(0.0%)`, not `0.0%`. The task doesn't say which, so say if you'd rather it show `0.0%`.
- **Removed test:** I deleted the old `test_legacy`, since the feature it tested no longer exists.