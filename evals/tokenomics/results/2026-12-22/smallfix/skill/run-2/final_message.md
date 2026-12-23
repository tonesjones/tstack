Both fixes in `PLAN.md` are done, and `python -m unittest` passes (2 tests). The project changes are uncommitted in your working tree, since the plan didn't ask for a commit.

- **Page count:** `page_count` in `pager.py` no longer adds an extra page when the last page is exactly full, so 40 items at 10 per page gives 4. Zero items still gives 1; I checked that by hand, as no test covers it.
- **Rename:** the `size` parameter of `page_items` is now `per_page`, including in its docstring and the `README.md` example. `README.md` no longer mentions `size=`. Any code outside this repo that calls `page_items(..., size=...)` will need the new name.

**Routing:** tokenomics kept the whole plan in this session, because two small edits cost less to make directly than to delegate. I added one row to the routing log in your claude-brain vault, then committed and pushed it to `main`.