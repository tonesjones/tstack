All seven of the reviewer's items are done, and all 6 tests pass. Nothing is committed; the changes are in your working tree.

**Must fix (`kiln.py`)**
1. `f_to_c` returns a float rounded to 1 decimal, so `f_to_c(100)` gives `37.8`.
2. `peak([])` returns `None`.
3. `total_minutes` adds each step's `hold`, and counts a missing one as 0.
4. `format_minutes(125)` gives `"2h 05m"`.
5. `ramp_minutes` now calls its second parameter `degrees_per_hour`. Any code outside this repo that passes `rate=` will break; nothing else in the repo did.

**Nice to have**

6. The README example uses `degrees_per_hour=150`. I ran it and it still gives 240.
7. `test_kiln.py` has a new test for each of the first four fixes.

I also updated the docstrings to match the new behaviour. `/tokenomics` judged the job too small to be worth delegating, so I did it all directly.