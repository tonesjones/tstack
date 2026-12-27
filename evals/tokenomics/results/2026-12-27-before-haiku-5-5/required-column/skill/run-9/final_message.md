DONE

Files changed: `ranks.py` and `test_ranks.py`, both in the `work` folder. Nothing committed.

- **Required beta column:** `load` checks `alpha_rank` and then `beta_rank`, raising `ValueError("missing column: <name>")`. Tests cover a missing beta column, the exact message, and empty input.
- **Unranked line:** `summary` adds `unranked: Name, Name` in file order when a player has a blank alpha or beta rank, and omits it otherwise. Tests cover blank alpha, blank beta, both blank (listed once), whitespace-only cells, file order versus alphabetical, and the no-unranked case.
- **Verified:** `python -m unittest -v` runs 16 tests, all passing.

Choices I made:
- The old "no beta_rank column" note is removed. With the column now required, it would fire whenever every beta cell is blank and give a misleading message.
- `load` now reads the header from `DictReader.fieldnames`. The old code took it from the first row, so a header-only file was rejected as missing `alpha_rank` even when both columns were present. Tests cover this.
- Left as is: the existing "1 players" wording, which is not pluralized.

Unsure: I did not check whether any caller depends on the old optional-beta behaviour or the removed note, since no other files were in scope.