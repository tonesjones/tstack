DONE: both changes are in `ranks.py`, with new tests in `test_ranks.py`. `python -m unittest` runs 18 tests and all pass.

- **Files changed:** `ranks.py`, `test_ranks.py`.
- **Required beta:** `load` raises `ValueError("missing column: beta_rank")` when the column is absent. Tests cover the missing-beta error, the both-missing case (alpha is named first), and empty input.
- **Unranked line:** `summary` adds `unranked: Name, Name` in file order, using stripped names, for players blank on either site. It is omitted when nobody is unranked. Tests cover file order, blank-on-either-site, stripped names, the omitted case, and the line placed after the beta note.
- **Choice:** the header now comes from `DictReader.fieldnames`, not the first data row. Before, a header-only file loaded with no header at all, so the new beta check would have wrongly rejected it. Tests cover header-only files.
- **Not changed:** the existing `summary` note "no beta_rank column" now only fires when every beta cell is blank, so its wording is misleading. I left it alone because it wasn't one of the two requested changes; it can be removed or reworded if you want.
- **Also unchanged:** a missing `name` column still raises a raw `KeyError`.
- **Unsure:** the count line still reads "1 players" for one player (existing wording). My test for that case encodes it, so it changes if you fix the wording.