Both fixes in `PLAN.md` are done. `python -m unittest` passes, and `README.md` no longer mentions `size=`.

- **Page count:** `page_count` in `pager.py` no longer adds an extra page when the items fill the last page exactly. Zero items still give one page; I checked that by hand, as no test covers it.
- **Rename:** the `size` parameter of `page_items` is now `per_page`, including in its docstring and the README example. Any code outside this repo that calls it with `size=` will need the same change.

I haven't committed the changes to `pager.py` and `README.md`, since the plan didn't ask for a commit.

**Routing:** the tokenomics skill kept the whole plan in this session, because two small edits cost less to do directly than to delegate. I added one row to the routing log in your claude-brain vault, then committed and pushed it to `main`.