Both fixes in `PLAN.md` are done. `python -m unittest` passes (2 tests), and `README.md` no longer mentions `size=`.

- **`page_count`**: it now rounds up properly, so 40 items at 10 per page gives 4 pages instead of 5. Zero items still give one page. I checked that by hand, as no test covers it.
- **`page_items`**: the `size` parameter is now `per_page` in the code, the docstring and the README example. Any code outside this repo that calls it with `size=` will break.

**Routing:** I did everything in the main session, because the edits were too small for delegation to pay off. I added one row to the routing log in your claude-brain vault, then committed and pushed it to `main`.

The changes to `pager.py` and `README.md` are not committed, since the plan didn't ask for that.