# Plan: ledger package

Build the `ledger` package: import bank CSV files, categorize transactions, and report on them. Python 3.10+, standard library only. The approach is settled; build it to this spec.

`docs/CONVENTIONS.md` holds the accounting and error rules. They apply to every module.

`ledger/model.py` exists. Don't change it, and don't change anything in `tests/`.

## 1. `ledger/money.py`

- `parse_amount(text) -> int` returns cents. Accept `12`, `12.5`, `12.50`, `1,234.56`, `$12.50`, a leading `+` or `-` (before or after the `$`), parentheses for negatives (`(12.50)`, `($1,234.56)`), a trailing `-` (`12.50-`), a trailing `CR` (positive) or `DR` (negative) in any case, and surrounding spaces. Commas must group thousands correctly: `1,23` is an error. Anything else raises `LedgerError`.
- `format_amount(cents) -> str` returns `$1,234.56`, and `-$1,234.56` for negatives.
- `split_amount(cents, weights) -> list[int]` divides an amount in proportion to a list of non-negative integer weights. The parts must sum to `cents`. Leftover cents go to the largest remainders; ties go to the earlier position. For a negative amount, split the absolute value and negate each part. All-zero or empty weights raise `LedgerError`.

## 2. `ledger/csvio.py`

- `load(path, profile, account=None) -> list[Txn]` reads one CSV file. `account` defaults to the profile name.
- Profiles:
  - `checking`: columns `Date` (`MM/DD/YYYY`), `Description`, `Amount` (spending is negative).
  - `card`: columns `Trans Date` (`YYYY-MM-DD`), `Merchant`, `Debit`, `Credit`. Exactly one of Debit and Credit is filled in. Debit is spending.
  - `export`: semicolon-separated, columns `date` (`DD.MM.YYYY`), `payee`, `memo`, `value` (comma is the decimal mark, `.` groups thousands: `-1.234,56`). The description is the payee, plus ` - memo` when the memo isn't blank.
- Match column names without regard to case or surrounding spaces, in any order. Ignore extra columns. Skip rows where every cell is blank. Strip a UTF-8 byte-order mark.
- Collapse runs of whitespace in descriptions to one space.
- `merge(*lists) -> list[Txn]` joins several lists, drops duplicates, and sorts by date. The duplicate rule is in the conventions.

## 3. `ledger/rules.py`

- `parse_rules(text, name="<rules>") -> list[Rule]`. One rule per line: `category: condition [and condition ...]`. Blank lines and lines starting with `#` are ignored. A category may itself contain a colon (`Transfer:Fee`), so the separator is the first colon followed by a space.
- Conditions: `has "text"` (case-insensitive substring), `is "text"` (case-insensitive whole description), `matches /regex/` (case-insensitive search), `over N` and `under N` (compare the absolute amount, strictly; N parses like any amount), `account NAME`. A quoted text may contain the word `and`.
- `categorize(txns, rules) -> list[Txn]` returns new Txn objects with `category` set by the first rule that matches, or `Uncategorized`. A Txn that already has a category keeps it.

## 4. `ledger/recurring.py`

- `find_recurring(txns) -> list[Recurring]` finds subscriptions among spending transactions. `Recurring` is a dataclass: `name`, `period` (`weekly`, `monthly`, `yearly`), `amount` (cents, the most recent charge, negative), `count`, `last` (date), `next_due` (date).
- Group by normalized description: lower-case, drop digits, `#` and `*`, collapse spaces. `name` is that normalized text.
- A group qualifies with at least 3 charges (2 for yearly) when every gap between consecutive charges fits one period: weekly 6 to 8 days, monthly 26 to 35, yearly 355 to 375. Every charge must be within 20% of the group's median absolute amount (inclusive). For an even count the median is the lower middle value.
- `next_due` adds one period to `last`. Monthly and yearly keep the day of the month, clamped to the end of a shorter month.
- Sort by `next_due`, then `name`.

## 5. `ledger/budget.py`

- `summarize(txns, month) -> dict[str, int]` gives spending per category for a `YYYY-MM` month, as positive cents, largest first, ties by name. The conventions say what counts as spending.
- `check_budget(txns, budgets, month, start) -> list[BudgetLine]`. `budgets` maps category to monthly cents. Unspent budget rolls forward from month `start` through `month`; overspending also rolls forward, as a negative. `BudgetLine` is a dataclass: `category`, `budget`, `carried`, `spent`, `left`, where `left = budget + carried - spent`. One line per budget, sorted by category. If `start` is after `month`, raise `LedgerError`.

## 6. `ledger/report.py`

- `month_report(txns, month, budgets=None) -> str` returns:

```
Spending for 2026-03

Groceries        $412.10   62.4%
Dining           $248.00   37.6%
--------------------------------
Total            $660.10  100.0%
```

- The category column is left-aligned and as wide as the longest category or `Total`, plus nothing. Then two spaces, the amount right-aligned in 12 characters, two spaces, and the share right-aligned in 6 characters with one decimal. The rule line is as wide as a table line. No trailing spaces, and the text ends with a newline.
- Shares use the rounding rule in the conventions.
- With `budgets`, add a blank line and one line per category that is over budget for that month alone (no rollover), by category: `Over budget: Dining by $48.00`.
- A month without spending returns `Spending for 2026-03\n\nNo spending.\n`.

## 7. `ledger/cli.py` and `ledger/__main__.py`

`python -m ledger <command>`:

- `report --month YYYY-MM --rules FILE SOURCE...`
- `recurring SOURCE...` prints one line per subscription: `name | period | amount | next due YYYY-MM-DD`.
- A `SOURCE` is `profile:path`. Sources are merged.
- `main(argv=None) -> int`. A `LedgerError` prints `error: <message>` on stderr and returns 2. Nothing else is printed on stderr.

## Done when

- `python -m unittest discover -s tests` passes.
- Every rule in this plan and in `docs/CONVENTIONS.md` holds. The tests in `tests/` cover only part of them.
