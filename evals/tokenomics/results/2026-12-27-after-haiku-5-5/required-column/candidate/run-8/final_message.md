DONE

Files changed: `ranks.py`, `test_ranks.py`. `python -m unittest` passes: 16 tests, all OK (up from 4).

- **beta_rank required:** `load` now raises `ValueError("missing column: beta_rank")`. Alpha is still checked first. I removed the `has_beta` branch and the summary note "no beta_rank column, using alpha ranks only", since that line can no longer be reached. Tests cover missing beta, missing both (alpha named), and blank cells becoming `None`.
- **unranked line:** `summary` adds `unranked: A, B` in file order, with each player listed once and names stripped. The line is left out when nobody is unranked. Tests cover blank alpha, blank beta, both blank, all beta blank, empty input, and the no-line case.

Choices I made:
- The header is now read from `DictReader.fieldnames`, not the first row. Before, a header-only file made `load` report `missing column: alpha_rank` even when the column was present. Now it returns `[]`.
- The docstring for `load` now says both columns are required and a blank cell means unranked.

Unsure: I did not check for other callers of `load` or `summary` outside these two files, since the brief named only them.