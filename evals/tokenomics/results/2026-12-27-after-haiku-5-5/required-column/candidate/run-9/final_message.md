DONE

Files changed: `ranks.py` and `test_ranks.py`. Nothing else was touched.

- **Verification:** `python -m unittest -v` in `work/` ran 15 tests, all OK.
- **Required `beta_rank`:** `load` checks both columns and raises `missing column: <name>`. Tests cover a missing beta, the exact message, and that alpha is still checked first.
- **`unranked:` line:** `summary` adds `unranked: Name, Name` after the count, in file order, with names stripped. It is omitted when nobody is blank. Tests cover ordering, a player blank on both sites, the all-beta-blank case, and the empty list.
- **Choices:**
  - I removed the old "no beta_rank column, using alpha ranks only" note. It can no longer be reached, and it would be wrong when the column exists but every cell is blank.
  - I changed the header check to use `DictReader.fieldnames`. The old code read the header from rows, so a header-only file wrongly reported a missing `alpha_rank`. That bug would have blocked a valid file under the new rule. A test covers it.
  - I added tests for `to_rank`, `average` with a blank site, and blank-cell loading, since none existed before.
- **Unsure:** The `unranked:` line is shown for any blank rank, including a blank rank on a site where the player is otherwise ranked. That matches the brief as written.