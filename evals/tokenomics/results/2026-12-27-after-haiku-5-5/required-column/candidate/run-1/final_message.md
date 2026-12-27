DONE

Files changed: `ranks.py` and `test_ranks.py`, both in the `work` folder.

- **Verification:** `python -m unittest -v` in `work` ran 14 tests, all OK (exit 0). That includes 9 new tests covering: missing `beta_rank` (with rows, with no rows, and the exact message), header-only and empty input, blank rank cells becoming `None`, name stripping, the `unranked:` line in file order, a player blank on both sites listed once, an all-blank beta column, and no line when nothing is unranked.
- **Choice 1:** `load` now checks `csv.DictReader.fieldnames` instead of the first row's keys. The old check failed on a header-only file, which would have made the new beta check wrong too. A header-only file now loads as `[]`.
- **Choice 2:** I removed the `note: no beta_rank column…` line from `summary`. It can't fire for a missing column anymore, and in the all-blank beta case its wording was false. Those players now appear on the `unranked:` line instead. Say if you'd rather keep a note for that case.
- **Choice 3:** `load` docstring updated to say both columns are required. The `has_beta` branch is gone.
- **Unsure:** `summary` still prints `1 players` for a single player. That is existing wording, which I left alone.