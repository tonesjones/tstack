DONE

**Files changed:** `settings.py` (region is required, normalized, and the default constant is removed), `test_settings.py` (11 new tests), `README.md` (region row now "yes", no default).

**Verification:** `python -m unittest -v` ran 14 tests, all OK (the 3 original tests plus 11 new ones).

**New tests cover:**
- Missing, `None`, empty, and spaces/tab-only regions raise `region is not set`.
- Case and surrounding spaces are ignored, and the value is stored in lower case.
- Unknown regions raise with the name as written: the untrimmed, original-case string.
- The `describe` output has no "(default)" note, and `keep` still defaults to 7 and parses a string.

**Choices I made:**
- `DEFAULT_REGION` had no other users in the repo, so I removed it.
- "Name as the user wrote it" means the raw string, including its spaces and case. The message for `" East "` is `unknown region:  East `.
- `region_source` and the "(default)" note in `describe` are now effectively dead code, since region is always given. I left them in place because the change didn't ask for their removal.

**Unsure about:** I did not commit. You didn't ask for one.