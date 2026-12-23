# tokenomics evals

Does routing a plan with tokenomics cost less than letting Opus do everything, and does the work still come out right?

Each run is a full Claude Code session that carries out a written plan. Both arms use the same model, effort, and plan. The `baseline` arm uses no skill. The `skill` arm gets this checkout's tokenomics skill and agents.

| Case | The job | What it tests |
|---|---|---|
| `ledger` | Write a seven-module Python package to a spec. Some rules appear only in a second document. | Sonnet delegation, and whether a brief drops a rule |
| `incidents` | Read 36 prose reports and extract 216 facts | Haiku delegation, and whether wrong facts slip through |
| `smallfix` | Two tiny edits | What the skill costs when it should do nothing |

## What we found

**Version 1.11.0 of the skill costs about the same as Opus 5.6 working alone.** Version 1.10.0 cost more on every job. All 27 runs passed the quality checks.

Each figure is the average cost of three runs, at API list prices:

| Case | Opus alone | With 1.10.0 | With 1.11.0 | 1.11.0 against Opus alone |
|---|---|---|---|---|
| `ledger` | $1.03 | $1.28 | $0.86 | 17% less |
| `incidents` | $0.53 | $0.58 | $0.48 | 9% less |
| `smallfix` | $0.10 | $0.27 | $0.13 | 22% more |

**Why 1.10.0 cost more.** Handing work to a cheaper model saved less than the steps around it cost. In `incidents`, Haiku read the reports for $0.01 to $0.03 a run. Opus then checked every fact again, which used up the saving. In `smallfix`, the skill correctly delegated nothing, but loading it, deciding, and logging the decision still added about $0.16.

**What 1.11.0 changed.** The skill is shorter, delegates only larger tasks, and no longer logs work that Opus keeps. It also tells Opus to check a sample of the results instead of all of them.

**How far to trust the 1.11.0 savings:**

- **`ledger`:** the skill delegated nothing in these runs, so the saving did not come from a cheaper model. A problem in the test setup also made Opus write most of the package twice in five of the six runs compared. Without that, we estimate a saving of about 7%, not 17%.
- **`incidents`:** the cheapest run without the skill cost less than two of the three runs with it. Treat the 9% as a hint.
- **`smallfix`:** the difference is about 2 cents.

We still don't know whether delegating to Sonnet saves money under the 1.11.0 rules, because no case is large enough to trigger it. The next step is to add one that is.

To print the full reports, run these commands:

```
python evals/tokenomics/report.py --date 2026-12-22                          # 1.10.0
python evals/tokenomics/report.py --date 2026-12-23 --baseline 2026-12-22    # 1.11.0
```

## Run it

You need a signed-in `claude` CLI. Runs count against your own usage.

```
python evals/tokenomics/run.py --runs 1        # one round: 6 sessions
python evals/tokenomics/run.py --runs 1,2,3    # all three rounds; finished runs are skipped
python evals/tokenomics/report.py
```

To test a new version of the skill against an earlier baseline:

```
python evals/tokenomics/run.py --arms skill --date 2026-12-23
python evals/tokenomics/report.py --date 2026-12-23 --baseline 2026-12-22
```

Each session stops at $6 of list-price usage (`--max-usd`).

## What it measures

- **Money:** the CLI's own cost figure, at API list prices, with subagents included. `metrics.json` splits it by model.
- **Quality:** `grade.py` scores the finished files with checks the model never sees. No model does any grading. A run is accepted when everything passes, or for `incidents` when at least 98% of the facts are right.
- **Fixes:** the results that tokenomics logs, plus an independent count of the times Main edited files after delegating. Treat that count as a rough signal: it includes scratch files, and misses changes made through Bash.
- **Lessons:** the throwaway vault starts with one lesson for Sonnet. The report counts the runs whose Sonnet briefs all carried it.

## Limits

- In the 2026-12-22 and 2026-12-23 `ledger` runs, the CLI refused large Bash commands that wrote whole files, so Opus often wrote the package twice. That inflated both arms, unevenly. Tell both arms to use the Write tool before the next comparison.
- With tokenomics 1.11.0, every `ledger` run judged itself under the Sonnet gate, so Sonnet delegation at that gate is untested.
- The wording of the 1.11.0 gate and its sampling rule changed slightly after the 2026-12-23 runs.
- Three runs per cell show big differences only.
- The sessions start empty. In a long session Main re-reads more context each turn, so delegation saves more there than these numbers show.
- The skill arm is told to use tokenomics. Whether the skill triggers by itself isn't tested.

`tests/tokenomics_eval` checks the graders against a known good answer and broken ones, and the runner against a fake CLI.
