DONE

Files changed: `ranks.py`, `test_ranks.py`. No commit made.

- **beta_rank required:** `load` raises `ValueError("missing column: beta_rank")` when the column is absent. The alpha check now runs in the same loop. The `has_beta` branch is gone, and blank beta cells parse to `None`.
- **unranked line:** `summary` adds `unranked: Name, Name` in file order (names stripped), only when at least one player has a blank alpha or beta.
- **Verified:** `python -m unittest -v` in `work`: 12 tests, all pass. Added tests cover the beta missing-column error, blank beta and blank alpha loading as unranked, the unranked line (order, names, both-blank players, beta-only blanks), and the no-line case.

Choices to review:
- **Removed the `note: no beta_rank column...` line from `summary`.** Its column-missing case can no longer happen. Its condition would also fire when every beta cell is blank, where the text would be false. Tell me if you want it kept with different wording.
- **Left alone:** a header-only CSV (no data rows) raises "missing column" even when both columns exist, because the header is read from the first row. This was already true for alpha; the beta check inherits it. Fixing it means reading `DictReader.fieldnames`, which changes alpha's behavior too, so I didn't make that change.