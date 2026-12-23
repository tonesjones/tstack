Both fixes in `PLAN.md` are done, and `python -m unittest` passes (2 tests).

1. **Page count:** `page_count` no longer adds an extra page when the items fill the last page exactly, so 40 items at 10 per page gives 4. Zero items still give one page. No test in the suite covers the zero case, but I ran it separately and it returned 1.
2. **Rename:** the `size` parameter of `page_items` is now `per_page`, in the code, its docstring and the `README.md` example. `README.md` no longer mentions `size=`.

Any code outside this repo that calls `page_items(..., size=...)` will now fail and needs the new name. Nothing else in this repo used it.

I haven't committed anything; the changes are in `pager.py` and `README.md` in your working tree.