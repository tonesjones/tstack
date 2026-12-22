# Ledger conventions

These rules apply to every module.

## Money

- Amounts are integer cents. Never use floats for money, or for the results of a division of money.
- More than two decimals in an input amount round half to even: `1.005` is 100 cents and `1.015` is 102.
- A percentage shown to a person also rounds half to even at the last digit shown.

## What counts as spending

- Spending is a negative transaction. A positive one is income, unless it is a refund.
- A refund is a positive transaction in a category that also has a negative transaction in the same month. It reduces that category's spending. A category never goes below zero: when refunds are larger, leave the category out.
- `Transfer` and every category below it (`Transfer:Savings`) don't count as spending. The exception is `Transfer:Fee`, which does.
- `Uncategorized` counts like any other category.
- A transaction whose `category` is empty counts as `Uncategorized`.

## Duplicates

Two transactions are duplicates when date, amount, account, and description match, ignoring case. Banks do list two identical purchases on one day, so duplicates only count **between** lists: if one list holds a transaction twice and another holds it once, keep two. In general, keep the highest number any single list holds. When dates tie, keep the order of first appearance.

## Errors

- Every problem with input data raises `LedgerError`.
- A problem in a file or a rules text names the place: `<name>:<line>: <problem>`, where line is the line number in the file, counting from 1 and including the header, blank lines, and comments. For CSV files, `<name>` is the file's base name, not its path.
- A missing column is reported on line 1 and names the column.
- A missing file raises `LedgerError`, not `OSError`.
