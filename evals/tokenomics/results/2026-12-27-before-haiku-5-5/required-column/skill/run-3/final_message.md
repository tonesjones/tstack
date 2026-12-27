DONE. Both changes are in `ranks.py`, with new tests in `test_ranks.py`. `python -m unittest` runs 16 tests, all passing.

- **Files changed:** `ranks.py`, `test_ranks.py`. Nothing committed.
- **Required beta column:** `load` raises `ValueError: missing column: beta_rank`. Tests cover a missing beta column, both columns missing (alpha is reported first), and empty input.
- **Unranked line:** `summary` adds `unranked: Name, Name` in file order, using stripped names, for a blank rank on either site. Tests cover both sites, ordering, the stripped name, and that the line is omitted when everyone is ranked.
- **Choice 1:** I checked columns via `reader.fieldnames` instead of the first row. The old code raised "missing column: alpha_rank" for a header-only file, which would now also break the beta check. A header-only file with both columns now loads as `[]`.
- **Choice 2:** I removed the old "no beta_rank column" note from `summary`. The column can no longer be missing, so that note would now be wrong for a file where every beta cell is blank.
- **Unsure:** The count line still says "1 players" for a single player. That is the existing format, and I left it unchanged.