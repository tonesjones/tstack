DONE

Files changed: `ranks.py` and `test_ranks.py`, both in the work folder.

- **`beta_rank` required:** `load` now raises `ValueError("missing column: beta_rank")` when it's absent. I removed the optional-column branch and the `summary` note about a missing beta column, since that message can no longer be true.
- **`unranked:` line:** `summary` adds `unranked: Name, Name` in file order for players with a blank rank on either site. The line is left out when there are none.
- **Verification:** `python -m unittest -v` in the work folder ran 11 tests, all OK. I added 7 tests covering: missing `beta_rank`, missing `alpha_rank` reported first, a header-only file, blank cells loading as `None`, unranked names in file order, no `unranked` line when none are blank, and an all-blank beta column giving only the unranked line.

Choices:
- I switched the header check from the first row's keys to `reader.fieldnames`. The old check made a header-only file raise "missing column: alpha_rank" even when the header was present. Behavior change: a header-only file with both columns now returns `[]`.
- Names in the `unranked` line are stripped, as they already are in `load`.

Unsure: I did not run the new tests against the old code to confirm each one fails there. The header-only test should fail on the old code, but I didn't check that.