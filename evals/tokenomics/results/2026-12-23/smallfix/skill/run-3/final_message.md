Both fixes in `PLAN.md` are done. `python -m unittest` passes, and `README.md` no longer mentions `size=`.

1. **`page_count`** now rounds up instead of always adding a page, so 40 items at 10 per page gives 4 pages. Zero items still gives 1; I checked that by hand, as the test file doesn't cover it.
2. **`page_items`** now takes `per_page` instead of `size`, and the docstring and `README.md` example match. Any code outside this repo that calls it with `size=` will break.

**Routing:** the tokenomics skill said to do this inline, because two small edits are well below the point where delegating pays. Its rules also say not to log inline runs, so I wrote nothing to your claude-brain vault.

The changes to `pager.py` and `README.md` are uncommitted, since the plan didn't ask for a commit.