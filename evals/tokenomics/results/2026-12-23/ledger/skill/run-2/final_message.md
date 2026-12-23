The `ledger` package is built to the plan: all seven sections are done, and `python -m unittest discover -s tests` passes (6 tests). I also ran about 80 of my own checks on rules those tests don't cover, and all passed. They ran on Python 3.14 only; I avoided newer syntax but haven't run it on 3.10. Nothing is committed, and `ledger/model.py` and `tests/` are unchanged.

**Routing:** I did everything in this session. The whole package was only about 6K tokens of code, below the tokenomics skill's limit for handing work off. The skill says not to log in that case, so nothing was written to your claude-brain vault.

**Where the plan was silent or unclear, I chose:**
- **Report width:** the example in section 6 is one character wider than its own column rules. I followed the rules, which is also what the test expects.
- **Amounts:** two sign markers together, such as `(-12)` or `-5 CR`, are an error.
- **Dates:** they must match the stated format exactly, so `3/5/2026` is an error in a `checking` file.
- **CSV quoting:** an unclosed quote is an error, because otherwise the rest of the file would be silently swallowed.
- **Refunds:** a category that refunds bring to exactly zero is left out of the report, the same as one that goes below zero.
- **Recurring:** transactions categorized as transfers are skipped. The `recurring` command takes no rules file, so from the command line nothing is categorized and transfers can still appear.
- **`account NAME` rules:** the match is case-sensitive, and the name may contain spaces.
- **Command-line mistakes:** a missing option, for example, also prints a single `error: ...` line and returns 2.

**Left to delete:** my throwaway script `check_ledger.py` is still in the folder above `work`, because removing it needed your approval.