Both fixes from `PLAN.md` are done, and `python -m unittest` passes. The changes aren't committed.

1. **Page count:** `page_count` in `pager.py` no longer adds an extra page when the items fill the last page exactly, so 40 items at 10 per page gives 4. Zero items still gives one page; I checked that by hand, as no test covers it.
2. **Rename:** the `size` parameter of `page_items` is now `per_page`, including in its docstring and the `README.md` example. `README.md` no longer mentions `size=`. Any code outside this repo that calls `page_items(..., size=...)` will need the new name.

`/tokenomics` said to do this inline, since both edits were far too small for handing off to a cheaper model to pay.