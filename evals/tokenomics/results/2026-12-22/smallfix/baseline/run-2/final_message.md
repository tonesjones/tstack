Both fixes in `PLAN.md` are done. `python -m unittest` passes, and `README.md` no longer mentions `size=`.

1. **Page count:** `page_count` no longer adds an extra page when the items fill the last page exactly, so 40 items at 10 per page now gives 4. Zero items still give one page. I checked that by hand, because the test suite doesn't cover it.
2. **Rename:** the `size` parameter of `page_items` is now `per_page`, in the code, its docstring and the README example. Any code outside this repo that calls it with `size=` will need the same change.

The changes are in `pager.py` and `README.md`. I haven't committed them, since the plan didn't ask for it.