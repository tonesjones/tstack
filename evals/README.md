# Skill A/B evals

Measures whether a skill beats the same model without it. Layout follows skill-creator
(`evals.json`, `grading.json`, `aggregate_benchmark.py`).

## 2026-10-05 harness (all phase-1 skills)

`run_ab.py <skill> --models haiku,sonnet[,opus] [--case NAME] --work DIR` runs each (model, arm, repeat) as an isolated `claude -p` child with a throwaway `HOME`. It writes `evals/<skill>/results/<date>/<case>/<model>-<arm>/run-N/` with outputs, `final_message.md`, `timing.json`, and `grading.json`, and it is idempotent, so rerun the same command to resume. The cases are `unslop/build-times-post`, `technical-writing/cert-rotation-runbook`, and `reflect/pypi-release-session`.

- `llm_grade.py <skill> --all <results_dir>`: blind rubric grading (`<skill>/rubric.md`). The grader never sees the arm or model. reflect's rubric runs inside `reflect/grade.py --llm sonnet`.
- `aggregate.py <skill>`: markdown tables, with deterministic and LLM scores reported separately.
- `triggers/run_triggers.py --model haiku --label current [--skills-dir DIR] [--reps N]`: trigger routing over `triggers/prompts.json`.

Results and caveats: [results-2026-10-05.md](results-2026-10-05.md).

Short versions of unslop and technical-writing against the current ones: [results-2026-12-27-short-skills.md](results-2026-12-27-short-skills.md).

Regression cases rebuilt from real failures: [results-2026-12-27.md](results-2026-12-27.md). To compare a skill with a candidate version, add `--arms skill,candidate --candidate DIR`, where DIR holds the candidate's `SKILL.md`.

`run_ab.py` and `llm_grade.py` need a signed-in `claude` CLI, which cloud sessions don't have. If you run cases as subagents instead, use an agent type limited to file tools, such as `tstack:grunt`. A `general-purpose` agent also gets the session's chat and connector tools, and one posted to the user's chat during a run.
