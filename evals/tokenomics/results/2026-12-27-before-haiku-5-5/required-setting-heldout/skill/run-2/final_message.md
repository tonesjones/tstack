DONE

Files changed: `settings.py`, `test_settings.py`, `README.md`. Nothing committed.

- **Verification:** `python -m unittest -v` in `work/` ran 16 tests, all OK. Each rule in `CHANGE.md` has a test: missing, None, empty, and spaces-only raise `region is not set`; case and surrounding spaces are ignored; the stored region is lowercase; an unknown region's message uses the name as written; no default region.
- **Choices:**
  - I removed `DEFAULT_REGION`, `region_source`, and the `region_from` key from `load`'s output, along with the "(default)" note in `describe`. They could no longer be reached. This drops `region_from` from the returned dict, so any caller reading that key will break.
  - "As the user wrote it" means the raw value, including its surrounding spaces, so `"  Mars "` gives `unknown region:   Mars `.
  - A non-string region is converted with `str()`, so it reports as unknown rather than raising a TypeError.
  - The README row now says `yes` and `none (must be set; ...)`.
- **Unsure:** I didn't confirm that nothing else reads `region_from` or depends on the old default; only the files you named were in scope.