Both fixes in `PLAN.md` are done. `python -m unittest` passes (2 tests), and `README.md` no longer mentions `size=`.

1. **`page_count`**: it now rounds up instead of always adding a page, so 40 items at 10 per page gives 4. Zero items still give one page. I checked that by hand, as the test suite doesn't cover it.
2. **`page_items`**: `size` is now `per_page` in the signature, body and docstring, and in the `README.md` example. Any code outside this repo that calls it with `size=` will need updating.

The changes to `pager.py` and `README.md` are uncommitted, since the plan didn't ask for a commit.