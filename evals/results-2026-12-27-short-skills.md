# Short unslop and technical-writing, 2026-12-27

pstack cut its unslop and technical-writing skills by about half in November. These runs compare short tstack versions with the current ones. unslop went from 1,433 to 701 words, and technical-writing from 2,105 to 798.

## Rule set before any run

Adopt a short version only if, on Sonnet and on Opus, its deterministic mean is at most 3 points lower and its blind-rubric mean at most 8 points lower (one rubric item in 3 runs) than the current version. A larger drop on Haiku blocks it too, unless reading the outputs shows a grader mistake.

## Results

Each cell is the mean of 3 runs, current version → short version.

| Skill | Model | Deterministic | Blind rubric |
|---|---|---|---|
| unslop | Haiku 5.5 | 90% → 89% | 83% → 83% |
| unslop | Sonnet 5.6 | 100% → 100% | 100% → 100% |
| unslop | Opus 5.6 | 100% → 100% | 100% → 92% |
| technical-writing | Haiku 5.5 | 100% → 100% | 92% → 67% |
| technical-writing | Sonnet 5.6 | 100% → 97% | 75% → 75% |
| technical-writing | Opus 5.6 | 100% → 93% | 83% → 75% |

- **unslop: adopt the short version (2.0.0).** The Opus drop is one rubric item in one run, which is the limit the rule allows.
- **technical-writing: keep the long version.** The short one missed the deterministic limit on Opus and the rubric limit on Haiku. In 2 of 3 Opus runs and 1 of 3 Sonnet runs it described the backup step in words and gave no `cp` command. In one Haiku run it put open questions about the source into the runbook. The likely cause is its first rule, which says not to write in anything the source lacks. The short text is in `technical-writing/results/2026-12-27-short/candidate/` for another try.

## Other checks

- **reflect 2.1.0:** 4 runs on the existing session (2 on Sonnet, 2 on Opus), with no comparison arm. All 4 found both expected lessons and sent them to the right skill. All 4 also drafted a permission rule for `--skip-existing` and said that it was untested. Deterministic scores were 100%, 88%, 100%, and 88%. Both misses came from naming the 429 change as an example in a different finding, not from proposing it as a lesson. The session has no repository, so the new check for repeat mistakes never ran.
- **blast-radius 1.0.0:** one Sonnet run with the skill and one without, on a small made-up repository. A one-line change there turned "no price yet" into "free order" in two files outside the diff. Both runs found it and proved it by running code, so this case shows no gain in what gets found. The skill's report added a verdict on what is hardest to undo, the disproved safety fact, and a cleared list. It needs a harder case.

## Limits

- One fixture per skill and 3 runs per cell. Small differences are noise.
- The runs were subagents, not the `claude -p` children that `run_ab.py` starts, because the cloud container's CLI wasn't signed in. Each got the skill text as a file and was told to follow it. Don't compare these scores with earlier reports.
- Haiku and Sonnet ran as `general-purpose` agents. Opus ran as `tstack:grunt`, which has file tools only. Both arms of a model always used the same agent type.
- One Haiku run on the short unslop called a tool that posts to the user's chat. It had already edited its file, so its score counts.
- One Sonnet grader scored all 18 outputs of a skill in one pass, without knowing the arm or the model.
