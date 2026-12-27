DONE

Files changed: `ranks.py` and `test_ranks.py` (in the work folder). Nothing committed.

- **Required `beta_rank`:** `load` now raises `ValueError("missing column: beta_rank")` when the column is absent. A blank beta cell still loads as `None`.
- **`unranked:` line:** `summary` adds `unranked: Name, Name` in file order when any player has a blank alpha or beta rank. The line is omitted when there are none.
- **Verification:** `python -m unittest -v` runs 14 tests, all pass. The 4 original tests are kept, and 10 new ones cover the missing beta column, empty and header-only files, blank and whitespace cells, unranked order and single-site blanks, the no-unranked case, and all-beta-blank.

Choices to review:
- I removed the old `note: no beta_rank column, using alpha ranks only` line. The column is now always required, so the note would be false when every beta cell is blank. Say if you want it back in some form.
- Header detection now uses `reader.fieldnames`. Before, a header-only file produced no rows, so it failed with "missing alpha_rank" even when the column existed. A fully empty file now reports `missing column: alpha_rank`.
- Git printed LF→CRLF warnings for both files. These come from line-ending config, and I did not change line endings.