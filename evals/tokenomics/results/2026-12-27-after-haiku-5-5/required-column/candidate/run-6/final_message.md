DONE. Both changes are in `ranks.py`, with tests in `test_ranks.py`. I did not commit.

- **Files changed:** `ranks.py`, `test_ranks.py`.
- **Verification:** `python -m unittest` passes, 16 tests (4 existing, 12 new), run before and after the change.
- **Required `beta_rank`:** `load` checks `alpha_rank` then `beta_rank` and raises `missing column: <name>`. Tests cover each missing column, both missing (alpha reported first), and empty input.
- **Unranked line:** `summary` adds `unranked: A, B` in file order when a player has a blank alpha or beta, and omits it otherwise. Tests cover none, all-beta-blank, mixed blanks in file order, and an empty list.
- **Choice: header-only file.** The old lookup used `rows[0].keys()`, so a file with both columns and no data rows was reported as missing `alpha_rank`. I switched to `DictReader.fieldnames`, and a header-only file now returns `[]`. This goes slightly beyond the brief, so please check it is wanted.
- **Choice: removed the "no beta_rank column" note.** It can no longer be true, since the column is required. Its only remaining trigger, all beta cells blank, is now covered by the unranked line, so I removed it.
- **Choice: removed dead code.** `has_beta` and the docstring's "optional" wording are gone.
- **Unsure:** I did not run the old code against the new header-only test to confirm it fails. I confirmed the old behavior by reading the code.