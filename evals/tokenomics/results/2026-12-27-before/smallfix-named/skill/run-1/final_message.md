Both fixes from `PLAN.md` are done, and `python -m unittest` passes (2 tests). I haven't committed anything.

1. **Page count:** `page_count` in `pager.py` no longer adds an extra page when the items fill the last page exactly, so 40 items at 10 per page gives 4. Zero items still gives one page. I checked that by hand, as the test suite doesn't cover it.
2. **Rename:** `page_items` now takes `per_page` instead of `size`, and I updated its docstring and the `README.md` example. `README.md` no longer mentions `size=`. Any code outside this repo that still calls `page_items(..., size=...)` will break; nothing else in the repo does.

I ran `/tokenomics`, and it said to do the work directly because two edits this small aren't worth delegating.