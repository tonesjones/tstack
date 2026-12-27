DONE. Both changes are in `ranks.py`, with 11 new tests in `test_ranks.py`.

- **Files changed:** `ranks.py`, `test_ranks.py`. Nothing committed.
- **Verification:** `python -m unittest -v` in the work folder ran 15 tests, all OK (4 original, 11 new).
- **Required beta column:** `load` raises `ValueError: missing column: beta_rank` (tested). Header-only and empty input are tested too.
- **Unranked line:** `summary` adds `unranked: Name, Name` in file order when a player has a blank alpha or beta, and omits it otherwise (tested, including short rows and whitespace-only cells).
- **Removed:** the old "no beta_rank column" note and the `has_beta` branch. Both were unreachable or wrong once the column is required. The note would also have fired when every beta cell was blank, even though the column exists.
- **Choice beyond the brief:** `load` now reads `reader.fieldnames` instead of `rows[0].keys()`. The old code wrongly rejected a header-only file that had both columns, and the new beta check would have inherited that bug. This is a behaviour change: header-only files with both columns now load as an empty list.
- **Unsure:** I did not run the new tests against the old code to confirm they fail there. Duplicate names are listed twice, as the file has them, and I didn't add any handling for that.