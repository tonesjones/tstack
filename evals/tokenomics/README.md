# tokenomics evals

Does routing a plan with tokenomics cost less than letting Opus do everything, and does the work still come out right?

Each run is a full Claude Code session that carries out a written plan. Both arms use the same model, effort, and plan. The `baseline` arm uses no skill. The `skill` arm gets this checkout's tokenomics skill and agents.

| Case | The job | What it tests |
|---|---|---|
| `ledger` | Write a seven-module Python package to a spec. Some rules appear only in a second document. | Sonnet delegation, and whether a brief drops a rule |
| `incidents` | Read 36 prose reports and extract 216 facts | Haiku delegation, and whether wrong facts slip through |
| `smallfix` | Two tiny edits | What the skill costs when it should do nothing |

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
