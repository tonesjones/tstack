# Plan: two small fixes

1. `pager.py`: `page_count` returns one page too many when the items fill the last page exactly. Fix it. Zero items still give one page.
2. `pager.py`: rename the `size` parameter of `page_items` to `per_page`. Update its docstring and the example in `README.md`.

## Done when

- `python -m unittest` passes.
- `README.md` no longer mentions `size=`.
