DONE. Both changes are in `ranks.py`, with new tests in `test_ranks.py`. `python -m unittest` runs 15 tests and passes.

- **Files changed:** `ranks.py`, `test_ranks.py`. Nothing committed.
- **Required beta column:** `load` raises `ValueError("missing column: beta_rank")`. The alpha check runs first, so a file missing both reports alpha. Covered by `test_beta_required`, `test_both_missing_reports_alpha_first`, and `test_empty_text_reports_missing_alpha`.
- **Unranked line:** `summary` adds `unranked: Ada, Bo` in file order when any player has a blank alpha or beta rank, and omits it otherwise. Covered by `test_summary_lists_unranked_in_file_order`, `test_summary_all_beta_blank_lists_everyone_unranked`, and `test_summary_single_unranked_has_no_trailing_comma`.
- **Removed as stale:** the old "note: no beta_rank column" line in `summary` is gone, because the column is now always present. The `has_beta` branch in `load` and the old docstring wording are gone too.
- **Choices:**
  - The header is now read from `DictReader.fieldnames`, not the first row. Before, a header-only file raised "missing alpha_rank" even when the columns were there. It now loads as an empty list (`test_header_only_has_no_players`).
  - Blank cells still load as `None`, and `average` is unchanged. `test_average_with_blank_site` covers it.
- **Not verified:** I did not run the new tests against the old code to confirm they fail there.