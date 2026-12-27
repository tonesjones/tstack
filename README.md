# tstack

Personal Claude skills, versioned in one repo and released as uploadable zips.

| Skill | Purpose |
|---|---|
| [unslop](skills/unslop/SKILL.md) | Remove AI writing tells from prose. |
| [technical-writing](skills/technical-writing/SKILL.md) | Layered technical-writing standard. |
| [reflect](skills/reflect/SKILL.md) | Turn a finished task's lessons into skill edits. Runs only when you ask. |
| [teach](skills/teach/SKILL.md) | Explain what a body of work is, how it works, and why, in plain terms. Folds in pstack's `how` and `why`. |
| [reframe](skills/reframe/SKILL.md) | Teach the expert words for what you're building, then rewrite your description with them. |
| [tokenomics](skills/tokenomics/SKILL.md) | Route a plan's tasks to the main session's model, a cheaper tier, a fork, or Codex, and keep the main session's own costs down. |
| [blast-radius](skills/blast-radius/SKILL.md) | Find what a change could break outside its own diff, and prove the fact its safety rests on by running real code. |
| [scope-audit](skills/scope-audit/SKILL.md) | Audit a drifting project against its goal and recommend what to keep, cut, or park. |
| [codex-delegate](skills/codex-delegate/SKILL.md) | Hand bounded tasks or diff reviews to the Codex CLI (Luna or Sol tier) and review the results. |
| [antigravity-delegate](skills/antigravity-delegate/SKILL.md) | Get a read-only diff review or answer from Google Antigravity's CLI, and check the results. The weekly quota allows about eight medium-sized reviews. |
| [create-verification-skill](skills/create-verification-skill/SKILL.md) | Generate a project-local `verify-<app>` skill that launches the app, drives it like a user, and captures evidence. |
| [maintain-verification-skill](skills/maintain-verification-skill/SKILL.md) | Audit a verification skill's feature map against source and a live run, and ship one PR of proven fixes. |
| [shutdown-when-done](skills/shutdown-when-done/SKILL.md) | On Windows, finish the session's work after you go to sleep, then start a 10-minute cancellable shutdown. Runs only from `/shutdown-when-done <duration>`. |

## Evidence

`evals/` holds A/B tests that compare each skill against the same model without it; see [evals/README.md](evals/README.md). Latest results: [evals/results-2026-10-05.md](evals/results-2026-10-05.md), with one fixture per skill, Haiku 4.5 and Sonnet 5.5 for every skill, Opus 5.5 for some, 3 runs per cell, and a blind LLM rubric where judgment is needed. Every Haiku figure below comes from Haiku 4.5. The A/B tests haven't been re-run on Haiku 5.5.

- **unslop:** keep, at half the length. On 2026-12-27 version 2.0.0 scored about the same as 1.2.1 on Haiku 5.5, Sonnet 5.6, and Opus 5.6 ([results](evals/results-2026-12-27-short-skills.md)). In the earlier test of 1.x, there was a small gain for Sonnet (blind rubric 67% to 83%), none for Opus, and Haiku still added new tells.
- **technical-writing:** keep the long version. A version of 798 words scored worse on Opus and Haiku in the same 2026-12-27 test. In the earlier test, structure improved (Sonnet 90% to 100% deterministic, Haiku rubric 67% to 83%). Every arm still invented some steps.
- **reflect:** revise. Every model finds the right learnings with or without the skill. The skill changes format and length, not substance, on this fixture.
- **tokenomics:** keep, at 1.11.0 or later. On three planned jobs with Opus 5.6, 1.10.0 cost more on average than Opus alone on all three. 1.11.0 is about break-even: 9% less on bulk reading (overlapping runs) and 2 cents more on a tiny edit. It cost 17% less on a coding job where it delegated nothing, and a quirk of the test setup inflated that gap. Every run passed. Sonnet delegation at the new limits is untested. Summary: [what the tokenomics evals found](evals/tokenomics/README.md#what-we-found).

deslop was removed in 1.19.0: Claude Code's built-in `/simplify` covers its job. The trigger numbers below come from runs that still included it.

A trigger-routing test led to tighter descriptions for unslop, technical-writing, and deslop (Haiku routing 84/98 to 90/98, Sonnet 79/98 to 84/98).

A 2026-10-07 re-run of the trigger test on Haiku 5.5, with the current descriptions and 2 runs per prompt, loaded the right skill on 37 of 76 prompts. Haiku 4.5 managed 69 of the same 76. Haiku 5.5 mostly did the task itself instead of loading a skill. It hit deslop on 9/16, reflect 7/18, technical-writing 4/16, and unslop 6/14, and it correctly loaded nothing on 11/12 negatives. Results: `evals/triggers/results/2026-10-07/`.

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

### As a plugin

On claude.ai, open [Customize > Plugins](https://claude.ai/customize/plugins), choose **Add > Add marketplace**, enter `tonesjones/tstack`, and add **tstack**. Changes merged to `main` need no release or zip, but you may have to update the plugin yourself:

1. In **Customize > Plugins**, choose **Add > Manage marketplaces**.
2. On the `tonesjones/tstack` marketplace, select **Check for updates**.
3. Start a new Claude Code session, which loads the updated skills.

[Anthropic's docs](https://claude.com/docs/plugins/overview) also describe a **Sync automatically** option for marketplaces you add from GitHub. If you see it, turn it on to skip steps 1 and 2.

The manifests in `.claude-plugin/` set no `version`, so every commit counts as a new version. Don't add one.

- Plugin skills are named `tstack:<skill>`. Remove the uploaded copies, or you will have two of each.
- `shutdown-when-done` still needs its hook, which runs from a fixed folder on your PC that plugin updates don't reach. When its version changes, copy the new folder there. The hook accepts `/tstack:shutdown-when-done` from version 1.2.0; an older hook treats it as an ordinary message and disarms.
- Plugin agents are named `tstack:<agent>`, so `tstack:Explore` doesn't replace the built-in `Explore`. Keep the `~/.claude/agents/` links below for that.

### As zips

1. Download `<name>.zip` from the [latest release](https://github.com/tonesjones/tstack/releases/latest).
2. In the Claude desktop app, open **Settings > Capabilities > Skills** and upload the zip.

Each uploaded skill updates separately. Every release attaches all the zips, but its notes start with a **Re-upload** line and a table of each skill's version and whether it changed since the previous tag. Upload only the changed zips; the others hold the same skill you already have. If you skipped a release, compare the versions in the table with the `Version:` line of your installed copies.

`codex-delegate` needs Python 3.9+ and the Codex CLI with a ChatGPT login. Its `scripts/codex_bridge.py` installs the CLI if it is missing; run `python3 scripts/codex_bridge.py status` to check.

`antigravity-delegate` needs Python 3.9+, git, and the [Antigravity CLI](https://antigravity.google/docs/getting-started) (`agy`), signed in. Run `python3 scripts/agy_bridge.py status` to check the sign-in and the remaining weekly quota. It uses Gemini Helium at high effort (`gemini-helium-high`), which `agy`'s own transcripts recorded for every live test on 2026-12-24. That is `agy`'s default, not a setting in the skill, so a new `agy` version can change it. Each receipt's `models_used` names the model that answered. To choose another, pass `--model` with a name from `agy models`, or `--effort`.

`create-verification-skill` and `maintain-verification-skill` need Claude Code, since they launch and drive the app from a shell. Both run only when you invoke them.

`shutdown-when-done` needs Python 3.9+ and the hook in its `reference/install.md`. Without the hook it can't arm.

`teach` works best in Claude Code (CLI or the desktop Code tab), where it can read the repo, run git, and spawn subagents.

## Release

1. Bump the `Version:` line in each changed `SKILL.md` and add an entry to [CHANGELOG.md](CHANGELOG.md) that names each one as `<skill> X.Y.Z`.
2. Run `python scripts/validate_skills.py` and, if `codex_bridge.py` or `agy_bridge.py` changed, that bridge's tests. The CI workflow runs all of them on every pull request to `main`. It fails a skill that changed since the previous tag but kept the same `Version:`.
3. Push a tag such as `v1.3.0`. The release workflow validates the skills, zips each one, and attaches the zips to a GitHub release. `scripts/release_notes.py` writes the top of the release notes: which skills changed since the previous tag and need a re-upload. Run it locally to preview.

## Stop hook

`.claude/settings.json` runs `.claude/hooks/on_stop.py` each time Claude finishes a turn in this repo. If the branch changed a skill, the changelog, or the validator, it runs `scripts/validate_skills.py`. If `codex-delegate` or its tests changed, it also runs that bridge's tests, which take about 30 seconds. It does the same for `antigravity-delegate`, in about 12 seconds. A failure sends Claude back to fix it, up to three times per turn. After that Claude can stop, and you see a warning.

It needs Python 3.9+ and, on Windows, Git Bash. It doesn't replace CI, which runs the same checks on every pull request.

## Scripts

- `scripts/validate_skills.py` checks frontmatter, folder names, version lines, and Cursor-specific leftovers. For each skill changed since the last `v*` tag, it also checks that the newest CHANGELOG entry names the skill's version, as `<skill> X.Y.Z`.
- `scripts/measure_session.py` totals a Claude Code session's tokens per model and compares the cost with an all-Opus baseline.
- `tests/validate_skills/` tests which release tag `validate_skills.py` and `release_notes.py` compare with: `python3 -m unittest discover -s tests/validate_skills`.
- `tests/stop_hook/` tests the Stop hook: `python3 -m unittest discover -s tests/stop_hook`.
- `tests/codex_bridge/` tests `codex_bridge.py` against a fake Codex CLI: `python3 -m unittest discover -s tests/codex_bridge`.
- `tests/agy_bridge/` tests `agy_bridge.py` against a fake `agy`: `python3 -m unittest discover -s tests/agy_bridge`.
