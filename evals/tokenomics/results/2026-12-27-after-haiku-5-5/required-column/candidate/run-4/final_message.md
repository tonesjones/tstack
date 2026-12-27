DONE

Files changed: `ranks.py` and `test_ranks.py`. Nothing committed.

- **beta_rank required:** `load` raises `ValueError("missing column: beta_rank")`. I removed the `has_beta` branch, which can no longer be reached, and the old "no beta_rank column" summary note, which was now wrong. The docstring is updated to match.
- **unranked line:** `summary` adds `unranked: Name, Name` after the count, in file order, with each player listed once. It is left out when no one is unranked.
- **Verification:** `python -m unittest -v` runs 17 tests, all OK. Tests cover the beta requirement, blank cells on either site, the unranked line (order, dedupe, omission, name stripping), and the empty-file and header-only cases.

Choices and uncertainties:
- **Header-only fix:** the old code read the header from the first data row, so a file with headers and no data rows raised "missing column: alpha_rank". I switched to `DictReader.fieldnames`, so such a file now loads as an empty list. This goes slightly beyond the brief, but the new beta check would have had the same bug.
- **Unchanged:** the "1 players" grammar in the count line is pre-existing and I left it alone.