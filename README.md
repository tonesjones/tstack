# tstack

Personal Claude skills, versioned in one repo and released as uploadable zips.

| Skill | Purpose |
|---|---|
| [unslop](skills/unslop/SKILL.md) | Remove AI writing tells from prose. |
| [deslop](skills/deslop/SKILL.md) | Remove AI-generated slop from a code diff. |
| [technical-writing](skills/technical-writing/SKILL.md) | Layered technical-writing standard. |
| [reflect](skills/reflect/SKILL.md) | Turn a finished task's lessons into skill edits. Runs only when you ask. |
| [teach](skills/teach/SKILL.md) | Explain what a body of work is, how it works, and why, in plain terms. Folds in pstack's `how` and `why`. |
| [tokenomics](skills/tokenomics/SKILL.md) | Route a plan's tasks to the main session's model, a cheaper tier, a fork, or Codex, and keep the main session's own costs down. |
| [scope-audit](skills/scope-audit/SKILL.md) | Audit a drifting project against its goal and recommend what to keep, cut, or park. |
| [codex-delegate](skills/codex-delegate/SKILL.md) | Hand bounded tasks or diff reviews to the Codex CLI (Luna or Sol tier) and review the results. |
| [create-verification-skill](skills/create-verification-skill/SKILL.md) | Generate a project-local `verify-<app>` skill that launches the app, drives it like a user, and captures evidence. |
| [maintain-verification-skill](skills/maintain-verification-skill/SKILL.md) | Audit a verification skill's feature map against source and a live run, and ship one PR of proven fixes. |
| [shutdown-when-done](skills/shutdown-when-done/SKILL.md) | On Windows, finish the session's work after you go to sleep, then start a 10-minute cancellable shutdown. Runs only from `/shutdown-when-done <duration>`. |

## Mods

`mods/` holds Claude Code mods, which change the app itself rather than teach Claude a task.

| Mod | Purpose |
|---|---|
| [usage-meter](mods/usage-meter/README.md) | Show session and subagent costs, cache hits, context use, and a cache countdown. Auto-compacts idle sessions and reports plan-limit use when a session ends. Defaults match a Pro subscription, and its README covers API pricing. |

## Evidence

`evals/` holds A/B tests that compare each skill against the same model without it; see [evals/README.md](evals/README.md). Latest results: [evals/results-2026-10-05.md](evals/results-2026-10-05.md), with one fixture per skill, Haiku 4.5 and Sonnet 5.5 for every skill, Opus 5.5 for some, 3 runs per cell, and a blind LLM rubric where judgment is needed. Every Haiku figure below comes from Haiku 4.5. The A/B tests haven't been re-run on Haiku 5.5.

- **unslop:** keep. There's a small gain for Sonnet (blind rubric 67% to 83%), none for Opus, and Haiku still adds new tells.
- **technical-writing:** keep. Structure improves (Sonnet 90% to 100% deterministic, Haiku rubric 67% to 83%). Every arm still invents some steps.
- **reflect:** revise. Every model finds the right learnings with or without the skill. The skill changes format and length, not substance, on this fixture.
- **tokenomics:** keep, at 1.11.0 or later. See [Does tokenomics save money?](#does-tokenomics-save-money)
- **deslop:** keep for Haiku-tier only. On slop the skill doesn't name, Haiku goes from 81% to 83%. Sonnet and Opus are at 100% without it. The 2026-10-03 gain (74% to 91%) came mostly from slop the skill names.

A trigger-routing test led to tighter descriptions for unslop, technical-writing, and deslop (Haiku routing 84/98 to 90/98, Sonnet 79/98 to 84/98).

A 2026-10-07 re-run of the trigger test on Haiku 5.5, with the current descriptions and 2 runs per prompt, loaded the right skill on 37 of 76 prompts. Haiku 4.5 managed 69 of the same 76. Haiku 5.5 mostly did the task itself instead of loading a skill. It hit deslop on 9/16, reflect 7/18, technical-writing 4/16, and unslop 6/14, and it correctly loaded nothing on 11/12 negatives. Results: `evals/triggers/results/2026-10-07/`.

### Does tokenomics save money?

Not much yet. On these tests, tokenomics 1.11.0 costs about the same as letting Opus 5.6 do all the work. The version before it, 1.10.0, cost more.

tokenomics decides when Opus should hand work to a cheaper model. The handoff has its own cost, because Opus has to load the skill, write instructions, and check the result. The test asks whether the cheaper work pays for that.

**How we tested.** Opus 5.6 carried out the same three written plans with and without the skill, three times each. A script then checked the finished files. Opus never saw those checks.

| Job | Opus alone | With 1.10.0 | With 1.11.0 |
|---|---:|---:|---:|
| Write a Python package from a spec | $1.03 | $1.28 | $0.86 |
| Pull 216 facts from 36 reports | $0.53 | $0.58 | $0.48 |
| Make two tiny edits | $0.10 | $0.27 | $0.13 |

Each figure is the average cost of a run at API list prices, measured on December 22, 2026. All 27 runs passed every check.

**What we learned**

- **The skill was the expensive part.** With 1.10.0, the two tiny edits cost $0.16 more even though Opus handed nothing off. Version 1.11.0 loads less text, skips the log when Opus does the work itself, and tells Opus to check a sample instead of every fact.
- **Haiku is cheap and was accurate here.** It pulled the facts for one to three cents a run, and the checks found no mistakes in the finished files. Opus spent far more than that on instructions and checking.
- **Small jobs should stay with Opus.** Version 1.11.0 hands work off only when the job is large.

**What the numbers don't show**

- The Python saving is probably closer to 7% than 17%. Claude Code refused some large commands, so Opus often wrote the files twice, and the runs without the skill lost more to this. Version 1.11.0 also handed nothing off on that job.
- On the facts job, the runs with and without the skill overlap in cost. The $0.05 gap could be chance.
- We haven't tested a job large enough for 1.11.0 to hand to Sonnet, or a long session. Handing work off should help most there.
- We adjusted the wording of two rules in 1.11.0 after these runs and didn't repeat them.
- Neither version showed that the skill reduces mistakes, because Opus alone made none.

To run the tests yourself, see [evals/tokenomics/README.md](evals/tokenomics/README.md). The [results folder](evals/tokenomics/results) has every run.

## Layout

Each skill lives in `skills/<name>/` with a `SKILL.md` and any `reference/`, `references/`, or `scripts/` it needs. The folder name must match the `name` in the frontmatter.

## Agents

`agents/` holds the subagents that tokenomics delegates to:

| Agent | Model | Effort | Work |
|---|---|---|---|
| `worker` | Sonnet | medium | Implementation to a spec, multi-file refactors |
| `scout` | Haiku 5.5 | medium | Small changes a test or command proves |
| `Explore` | Haiku 5.5 | medium | Read-only searches |
| `grunt` | Haiku 5.5 | low | Mechanical work that follows a pattern from the brief |

`Explore` replaces the built-in Explore agent, which runs on the main session's model. Claude Code loads agents from `~/.claude/agents/` when a session starts. Link or copy them there, then start a new session:

```bash
ln -s "$PWD/agents/worker.md" ~/.claude/agents/worker.md
ln -s "$PWD/agents/scout.md" ~/.claude/agents/scout.md
ln -s "$PWD/agents/grunt.md" ~/.claude/agents/grunt.md
ln -s "$PWD/agents/explore.md" ~/.claude/agents/explore.md
```

## Install

1. Download `<name>.zip` from the [latest release](https://github.com/tonesjones/tstack/releases/latest).
2. In the Claude desktop app, open **Settings > Capabilities > Skills** and upload the zip.

Each uploaded skill updates separately. Every release attaches all the zips, but its notes start with a **Re-upload** line and a table of each skill's version and whether it changed since the previous tag. Upload only the changed zips; the others hold the same skill you already have. If you skipped a release, compare the versions in the table with the `Version:` line of your installed copies.

`codex-delegate` needs Python 3.9+ and the Codex CLI with a ChatGPT login. Its `scripts/codex_bridge.py` installs the CLI if it is missing; run `python3 scripts/codex_bridge.py status` to check.

`create-verification-skill` and `maintain-verification-skill` need Claude Code, since they launch and drive the app from a shell. Both run only when you invoke them.

`shutdown-when-done` needs Python 3.9+ and the hook in its `reference/install.md`. Without the hook it can't arm.

`teach` works best in Claude Code (CLI or the desktop Code tab), where it can read the repo, run git, and spawn subagents.

## Release

1. Bump the `Version:` line in each changed `SKILL.md` and add an entry to [CHANGELOG.md](CHANGELOG.md) that names each one as `<skill> X.Y.Z`.
2. Run `python scripts/validate_skills.py` and, if `codex_bridge.py` changed, the bridge tests. The CI workflow runs both on every pull request to `main`. It fails a skill that changed since the previous tag but kept the same `Version:`.
3. Push a tag such as `v1.3.0`. The release workflow validates the skills, zips each one, and attaches the zips to a GitHub release. `scripts/release_notes.py` writes the top of the release notes: which skills changed since the previous tag and need a re-upload. Run it locally to preview.

## Stop hook

`.claude/settings.json` runs `.claude/hooks/on_stop.py` each time Claude finishes a turn in this repo. If the branch changed a skill, the changelog, or the validator, it runs `scripts/validate_skills.py`. If `codex-delegate` or its tests changed, it also runs the bridge tests, which take about 30 seconds. A failure sends Claude back to fix it, up to three times per turn. After that Claude can stop, and you see a warning.

It needs Python 3.9+ and, on Windows, Git Bash. It doesn't replace CI, which runs both checks on every pull request.

## Scripts

- `scripts/validate_skills.py` checks frontmatter, folder names, version lines, and Cursor-specific leftovers. For each skill changed since the last `v*` tag, it also checks that the newest CHANGELOG entry names the skill's version, as `<skill> X.Y.Z`.
- `scripts/measure_session.py` totals a Claude Code session's tokens per model and compares the cost with an all-Opus baseline.
- `tests/stop_hook/` tests the Stop hook: `python3 -m unittest discover -s tests/stop_hook`.
- `tests/codex_bridge/` tests `codex_bridge.py` against a fake Codex CLI: `python3 -m unittest discover -s tests/codex_bridge`.
