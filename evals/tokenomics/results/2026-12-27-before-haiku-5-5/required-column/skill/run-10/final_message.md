DONE

Files changed: `ranks.py`, `test_ranks.py`.

- **Required `beta_rank`:** `load` raises `ValueError("missing column: beta_rank")` when it's absent. Blank cells still load as `None`.
- **Unranked line:** `summary` adds `unranked: Name, Name` (file order, names stripped) when any player has a blank alpha or beta rank. The line is omitted otherwise.
- **Verified:** `python -m unittest` ran 16 tests, all OK. I added 13 new tests covering the missing-beta error, header-only files, blank cells, unranked ordering and stripping, the no-unranked case, and the empty list.

Choices to review:
- `load` now reads the header from `DictReader.fieldnames`. The old `rows[0].keys()` was empty for a header-only file, so a valid header-only export would have been rejected once beta was required.
- The note `no beta_rank column, using alpha ranks only` is now false, since the column is always present. I reworded it to `no beta ranks, using alpha ranks only`. It still fires when every beta cell is blank.

Unsure: the brief didn't mention the note, so revert that wording if you'd rather keep it.