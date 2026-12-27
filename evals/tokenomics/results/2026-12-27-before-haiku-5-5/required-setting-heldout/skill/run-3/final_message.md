DONE

Files changed: `settings.py`, `test_settings.py`, `README.md`. I did not commit.

- `python -m unittest` in `work/`: 24 tests run, all pass (run with `-v`, same result).
- New tests cover each rule in CHANGE.md:
  - missing, `None`, empty, and whitespace-only `region` raise "region is not set".
  - upper, mixed, and padded case is accepted and stored lower-case.
  - unknown regions raise with the name as written, including case, spaces, and non-string values.
  - `DEFAULT_REGION` is gone and `keep` still defaults to 7.
- Existing tests pass unchanged.

Choices I made:
- `DEFAULT_REGION` is removed, so the `(default)` note in `describe` is gone too.
- `region_source` now always returns `"settings"`, because `load` requires the region. I kept the function and the `region_from` key so the output shape is unchanged.
- The unknown-region message uses the raw value, untrimmed, so `"  Mars "` appears as `"  Mars "`. This is my reading of "as the user wrote it".
- Non-string values are converted with `str()`, so `5` gives "unknown region: 5".
- README `region` row is now "yes", with default "none" and the valid names listed.

Unsure: whether the message should show the raw value or a trimmed one. I went with raw.