DONE

- **Files changed:** `settings.py`, `test_settings.py`, `README.md`.
- **settings.py:** `region` is now required. A missing, `None`, empty, or whitespace-only region raises `ValueError("region is not set")`. Region is stripped and lowercased before the check. Unknown regions raise `unknown region: ` plus the raw value as written. I removed `DEFAULT_REGION`, `region_source`, the `region_from` key and the "(default)" note in `describe`, because they can no longer be reached.
- **test_settings.py:** went from 2 to 15 tests. The new ones cover each missing-region form (missing, None, empty, spaces), case and surrounding-space normalisation, the exact error messages for unknown regions (including case and spaces kept as written), `keep` defaulting to 7 and parsing as int, the exact keys `load` returns, and `describe` with no default note.
- **README.md:** `region` is Required "yes" with no default. The case and space rule is noted in that row.
- **Verification:** `python -m unittest` ran before the change (2 tests, OK) and after it (15 tests, OK).
- **Choices:**
  - The unknown-region message uses the raw value unchanged, so `" East "` gives `unknown region:  East `. I read "as the user wrote it" literally.
  - I left the non-string `region` case alone. A number would fail with an `AttributeError`, which the brief doesn't cover.
- **Not committed:** I did not commit, since you didn't ask for it.