DONE

Files changed: `ranks.py` and `test_ranks.py`. Nothing committed.

- **Verification:** `python -m unittest -v` in `work/` runs 15 tests, all passing. The 9 new tests cover the required `beta_rank` check, blank ranks, short rows, header-only and empty input, and the `unranked:` line (file order, stripped names, omitted when none, placement after the beta note).
- **Choice:** the header check now uses `DictReader.fieldnames` instead of `rows[0].keys()`. The old check reported a missing column for a header-only file even when both columns were present. The new `beta_rank` check needed this fix to be correct, so I made it.
- **Choice:** `load` now always sets `beta` from the column, so a blank beta cell gives `None` as before.
- **Unsure:** the existing `note: no beta_rank column, using alpha ranks only` line is now misleading. It still fires when the beta column exists but every beta cell is blank, and it then says the column is missing. I left it unchanged because the brief didn't cover it. Reword or remove it if you want.