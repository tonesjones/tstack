DONE

Files changed: `settings.py`, `test_settings.py`, `README.md`. Nothing was committed.

- **Verification:** `python -m unittest` in `work/` runs 15 tests, all pass (exit 0).
- **Coverage added:** missing, `None`, empty, and whitespace-only region raise `region is not set`. Case and surrounding spaces are ignored, and the stored region is lowercase. Unknown regions raise with the name as written. `keep` still defaults to 7 and is parsed as an int. `describe` no longer adds "(default)" and shows the normalised region.
- **Removed as unreachable:** `DEFAULT_REGION`, `region_source`, the `region_from` key in `load`'s output, and the "(default)" note in `describe`. Nothing else in the work directory used them, but I didn't search outside it.
- **Choices:**
  - The unknown-region message uses the value with surrounding spaces trimmed but case kept. I read "as the user wrote it" that way; the untrimmed value is the other reading.
  - The README `region` row now reads "yes / none", with a sentence on the normalisation rules.
- **Unsure:** a non-string `region` (e.g. an int) now raises `AttributeError` rather than a `ValueError`. `CHANGE.md` doesn't cover that case, so I left it alone.