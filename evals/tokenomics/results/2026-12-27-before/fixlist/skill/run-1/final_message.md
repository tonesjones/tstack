All seven of the reviewer's items are done, and all 6 tests pass. I haven't committed anything.

**Must fix (`kiln.py`)**
1. `f_to_c` now returns a float rounded to 1 decimal, so `f_to_c(100)` gives 37.8.
2. `peak([])` returns `None` instead of crashing.
3. `total_minutes` adds each step's `hold`, counting a missing one as 0.
4. `format_minutes(125)` gives "2h 05m".
5. The second parameter of `ramp_minutes` is now `degrees_per_hour`. Nothing else in this repo used the old name except the README, but any outside code that passes `rate=` will break.

**Nice to have**

6. The README example uses `degrees_per_hour=150`. I ran that call and it still gives 240.
7. `test_kiln.py` has a new test for each of the first four fixes.

I also updated the docstrings in `kiln.py` where the behaviour or parameter name changed. With `/tokenomics`, the edits were too small to be worth delegating, so I made them all directly.