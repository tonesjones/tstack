DONE

Files changed: `ranks.py` and `test_ranks.py`, both in the work folder.

- **Verified:** `python -m unittest -v` ran 12 tests, all passing.
- **Required `beta_rank`:** `load` raises `ValueError("missing column: beta_rank")`. Tests cover the missing case and the both-missing case (alpha is reported first).
- **`unranked:` line:** `summary` adds `unranked: Name, Name` in file order when any player has a blank alpha or beta rank, and omits it otherwise. Tests cover file order, a player with both ranks blank listed once, the no-unranked case, and the line's position after the beta note.

Choices and things to check:
- I changed the header check to use `DictReader.fieldnames`. The old code read the header from the first row, so a header-only file was reported as missing `alpha_rank`. Tests cover this.
- Blank beta cells still load as `None`. I added a test for it.
- The existing "no beta_rank column" note now fires whenever every beta cell is blank, even when the column exists, so its text can be misleading. I left it unchanged because it was outside the two requested changes. You may want to reword or remove it.