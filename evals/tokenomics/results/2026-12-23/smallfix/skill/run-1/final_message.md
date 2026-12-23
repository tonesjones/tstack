Both fixes in `PLAN.md` are done. `python -m unittest` passes (2 tests), and `README.md` no longer mentions `size=`.

1. **`page_count`:** it now rounds up, so 40 items at 10 per page gives 4 pages instead of 5. Zero items still give one page; I checked that by hand, since no test covers it.
2. **`page_items`:** the `size` parameter is now `per_page` in the code, the docstring and the README example. Any code outside this repo that calls it with `size=` will need updating.

**Routing:** the tokenomics skill's check said the plan was too small to delegate, so I did it all in this session. The skill says not to log runs like this, so I didn't touch your claude-brain vault.

The changes are uncommitted on `main`.