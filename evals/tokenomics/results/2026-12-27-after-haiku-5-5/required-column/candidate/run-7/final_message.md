DONE

Files changed: `ranks.py` and `test_ranks.py`. Both are in the work folder; I did not commit.

- **Verification:** `python -m unittest -v` ran 16 tests, all OK (exit 0). Those include the 4 original tests and 12 new ones.
- **`beta_rank` required:** `load` now raises `ValueError("missing column: beta_rank")` when it is absent. Tests cover the missing case, the message naming only the missing column, and an empty input.
- **`unranked` line:** `summary` adds `unranked: Name, Name` in file order when any player has a blank rank on either site, and omits it otherwise. Tests cover the file order, whitespace-stripped names, the all-ranked case, and the empty list (`0 players`).
- **Blank cells:** Tests cover blank and whitespace-only cells, short rows, and `average` with one or both sides blank.

Choices I made beyond the literal brief:
- I removed the old `note: no beta_rank column` line. Beta is now always a column, so that line could only fire when every beta cell was blank, and it would have been wrong.
- I removed the `if has_beta` branch and changed the docstring, which still called `beta_rank` optional.
- I switched header detection from `rows[0].keys()` to `reader.fieldnames`. Before, a header-only file was reported as missing `alpha_rank`. Now it loads as `[]`. A test covers this.

Unsure: the brief didn't say how an empty input should behave. It still raises the `alpha_rank` error, as before.