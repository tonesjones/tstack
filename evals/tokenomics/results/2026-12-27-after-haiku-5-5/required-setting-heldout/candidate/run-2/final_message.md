DONE

Files changed: `settings.py`, `test_settings.py`, `README.md`. `CHANGE.md` is unchanged.

- **Verification:** `python -m unittest -v` in `work/` ran 16 tests, all OK, exit 0.
- **Coverage:** Each CHANGE.md rule has a test: missing, `None`, empty, and whitespace-only regions raise `region is not set`; case and surrounding spaces are ignored; the stored value is lower-case; unknown regions report the name as written; `keep` still defaults to 7.
- **Removed as unreachable:** `DEFAULT_REGION`, `region_source`, the `region_from` key in `load`'s output, and the `(default)` note in `describe`.
- **Choices:**
  - "Name as the user wrote it" means the raw value, so `" Mars "` is reported with its spaces.
  - A non-string region is converted with `str()` before the check.
  - Dropping `region_from` changes the shape of `load`'s return value. No other code in the work directory reads it.
  - README's `region` row now reads "Required: yes, Default: none".
- **Unsure:** I did not commit anything, since you didn't ask for a commit.