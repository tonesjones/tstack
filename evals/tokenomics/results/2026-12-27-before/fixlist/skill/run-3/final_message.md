All seven reviewer items are done, and all 6 tests pass. Nothing is committed; the changes are in your working tree.

**Must fix** (`kiln.py`)
1. `f_to_c` returns a float rounded to 1 decimal, so `f_to_c(100)` gives `37.8`.
2. `peak([])` returns `None`.
3. `total_minutes` adds each step's `hold`, counting a missing one as 0.
4. `format_minutes(125)` gives `"2h 05m"`.
5. The second parameter of `ramp_minutes` is now `degrees_per_hour`. Nothing else in this repo used the old name except the README, but any outside code calling it with `rate=` will break.

**Nice to have**

6. The README example uses `degrees_per_hour=150`. I ran that call, and it still returns 240 as the README says.
7. `test_kiln.py` has a new test for each of the first four fixes.

I also updated the docstrings to match the new behavior. On `/tokenomics`: the job was too small for handing it to a cheaper model to pay off, so I did it all here.