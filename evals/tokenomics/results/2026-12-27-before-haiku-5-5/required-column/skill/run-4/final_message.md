DONE

Files changed: `ranks.py` and `test_ranks.py`, both in the work folder.

- **beta_rank required:** `load` now raises `ValueError("missing column: beta_rank")`. Alpha is still checked first, so a file missing both names alpha.
- **unranked line:** `summary` adds `unranked: Name, Name` in file order, after the count and any note. It is left out when no one is blank.
- **Header fix (beyond the brief):** the old header check read the first row's keys, so a header-only file with both columns raised "missing column". It now reads `reader.fieldnames`.

Verification: `python -m unittest -v` runs 13 tests, all passing. I added 9 new tests covering the missing beta column (with and without data rows), empty input, header-only input, column order with blank cells, the unranked line in file order, a player blank on both sites appearing once, the line being absent when all are ranked, and the line when beta is entirely blank. I did not run the new tests against the old code to confirm they fail there.

Choices and open points:
- The unranked line goes after the count and the note.
- The existing note `no beta_rank column, using alpha ranks only` now fires when every beta cell is blank, but the column exists, so its text is misleading. I left the wording alone since the brief didn't cover it. Say if you want it changed.