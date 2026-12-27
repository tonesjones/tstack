DONE

Files changed: `ranks.py` and `test_ranks.py`. Nothing committed.

- **Verified:** `python -m unittest` in the work folder runs 12 tests, all OK.
- **beta_rank required:** `load` checks `alpha_rank` then `beta_rank` and raises `ValueError("missing column: <name>")`. Tested for the beta case, the empty-input case, and the header-only case.
- **unranked line:** `summary` adds `unranked: Name, Name` in file order when any player has a blank alpha or beta rank, and omits it otherwise. Tested for ordering, the all-beta-blank case, and the empty list.
- **Removed as unreachable/wrong:** the `has_beta` branch in `load` and the "no beta_rank column" note in `summary`, since beta is always present now.
- **Bug fix beyond the brief:** the column check read the header from parsed rows, so a header-only CSV was reported as missing `alpha_rank`. It now reads `DictReader.fieldnames`. This was needed for the required-column check to be correct.
- **Unsure:** I did not confirm that the new tests fail on the old code. The header-only test should fail there.