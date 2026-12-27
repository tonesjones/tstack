Both fixes in `PLAN.md` are done, and `python -m unittest` passes. I haven't committed anything.

1. **Page count:** `page_count` in `pager.py` no longer adds an extra page when the items fill the last page exactly, so 40 items at 10 per page gives 4. Zero items still give one page. The tests don't cover the zero case, so I checked it by hand.
2. **Rename:** the `size` parameter of `page_items` is now `per_page`, including in its docstring and the `README.md` example. `README.md` no longer mentions `size=`. Any code outside this repo that still calls `page_items(..., size=...)` will need the new name.

`/tokenomics` said to do this directly: with only two small edits, handing them to a cheaper model would have cost more than it saved.