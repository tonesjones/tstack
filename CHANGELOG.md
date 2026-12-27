# Changelog

## 1.24.0 (2026-12-27)

- tokenomics 1.15.0: a brief keeps long commands with Main. An agent's cache expires after 5 minutes, so it stops before a command that may run longer than about 4 minutes and reports it. In one real job, a Sonnet `worker` waiting on long commands rewrote its cache twice, about $0.84 of its $1.68 input cost. Not A/B tested.
- shutdown-when-done 1.2.1: the hook no longer blocks a command that only mentions the word, such as a search, a path, or a branch name, or a `grep -E` in a command that also runs PowerShell. Replayed against 23 real false blocks, it passes 15. Most unclear commands stay blocked, and so does any command over 20,000 characters that contains the word. Copy the new folder over the one your hook runs from.
- `scout` removes code, messages, and doc lines that its own change makes unreachable or wrong. On a job rebuilt from a real failure, Haiku passed 10 of 10 runs with the new sentence and 5 of 10 without it.
- Regression evals built from real failures, and a `candidate` arm in `run_ab.py` and the tokenomics runner. Results: `evals/results-2026-12-27.md`.
- scope-audit 1.2.0 and tokenomics 1.16.0: three small rules. Not A/B tested.
  - scope-audit tries to disprove each cut, park, or deletion before reporting it, and records the strongest counter-evidence. If it can't settle whether an item is needed, it marks the item unknown.
  - scope-audit stops looking for candidates after the full inventory and two passes in a row that add none that survive.
  - tokenomics never merges a PR that touches a risky area, such as auth, data deletion, or CI, without the user's explicit approval for that PR. General permission to merge doesn't cover these.
- Add blast-radius 1.0.0, adapted from pstack's skill of the same name. It looks for what a change could break outside its own diff, then proves the fact its safety rests on by running real code. In one try-out, Claude found the same planted breakage without the skill, so its benefit isn't shown yet. The skill folder includes pstack's MIT `LICENSE`.
  - Changes from upstream: it never runs a proof against production or live data, the proof must be able to fail, and the reply opens with a verdict that names what is hardest to undo. It leaves out the multi-model step and `disable-model-invocation: true`.
- reflect 2.1.0: takes in the ideas of pstack's `correct`.
  - It checks the project's history and instruction files for whether a corrected mistake is a repeat. A repeat of a rule that nothing enforces goes to Enforce.
  - For mistakes in code, it tries structure first, then a type, a lint rule or CI check, and a test. Each check must fail on the real past mistake, and then replaces the prose rule.
  - A judgment call or preference that no skill owns can go in the project's `CLAUDE.md`.
- unslop 2.0.0: half the length, with the same pattern numbers. The "Adding soul" section is gone: the skill keeps the writer's own voice, and adds opinions or first person only when asked. It now says to add no fact that isn't in the source, for every pattern. It scored about the same as 1.2.1. The skill folder includes pstack's MIT `LICENSE`.
- technical-writing 1.2.1: points at unslop's patterns by number. A version of 798 words scored worse on Opus and Haiku, so the long one stays.
- The four entries above take ideas from the current pstack plugin (cursor/plugins, MIT). Results: `evals/results-2026-12-27-short-skills.md`.

## 1.23.0 (2026-12-26)

- antigravity-delegate 1.2.0: a diff review's report ends by answering three questions to read before approving: what would be hardest to undo, what was checked, and what wasn't.
- tokenomics 1.12.0: a near miss leaves a trace. When Main keeps a task that is over a Haiku size limit (about 3K tokens written or 8K read), it appends one line with the reason to `~/.claude/routing-declined.md`. Before, "considered and kept" and "the skill never loaded" looked the same afterwards.
  - Smaller work still leaves no line, and the routing log still holds only delegated work. The gate's limits haven't changed.
  - The file stays on one computer. Cloud sessions give the reason in their reply instead.
  - Not A/B tested yet. An eval run on a job that size adds a line to the real file, with the project `work`.
- tokenomics 1.13.0: fixes from a review by Claude and Antigravity.
  - A clean sample no longer overrides a plan that needs every value to be right. If only reading can check such a task, Main keeps it. With 5 wrong facts in 216, the old sample missed all of them 58% of the time.
  - Briefs for `scout`, `grunt`, and `Explore` give the project rules they need, because those agents start without `CLAUDE.md`.
  - The read limits say that they assume a 1-hour cache, and give higher ones for a 5-minute cache (API key, cloud provider, or usage credits). The worked examples now use 1-hour prices.
  - The skill knows the plugin's agent names, such as `tstack:worker`.
  - It says what to do when a Haiku agent stops at its 25-turn limit.
  - The stacked-PR steps run `git fetch origin` before the rebase.
  - Not A/B tested. The sampling change may keep the `incidents` eval job inline.
- tokenomics 1.14.0: a rule for CI and PR steps. Main keeps the commit, push, PR, and merge steps, waits for CI in one call, and sends a failure log to Haiku only when it is too long to search. By estimate, handing one PR's steps to Haiku saves at most $0.03 and costs about $0.06 in overhead. Not A/B tested.

## 1.22.0 (2026-12-24)

- antigravity-delegate 1.1.0: the receipt's `models_used` names the models that answered, read from `agy`'s local transcript. The skill said `agy` doesn't report this. It now also names the default behind its measured costs, `gemini-helium-high`, and says what to do if that default changes.
- `scripts/validate_skills.py` compares uncommitted edits made right after a release with that release's tag. It used the tag before it, so it failed skills you hadn't touched, and passed a skill edited without a new version. `release_notes.py` had the same problem in a local preview.

## 1.21.0 (2026-12-24)

- Add antigravity-delegate 1.0.0. It gets a read-only second opinion from Google Antigravity through its CLI, `agy`, using the person's own sign-in. In live tests it found both bugs planted in a small repository. Its review of this change found real bugs in the bridge, which are fixed here. That 53,000-character diff used 12.5% of the weekly quota.
  - `scripts/agy_bridge.py` runs `agy` in a throwaway copy of the repository, because headless `agy` can edit files without asking, even in plan mode. There is no write mode.
  - The bridge checks the remaining quota without a model call, refuses to run at 0%, and reports the quota before and after each run.
  - An empty answer, or one cut off by a blocked tool, exits with 4. `agy` reports both as `SUCCESS`.
  - Files with secret-looking names stay out of the copy and the diff.
  - The skill triggers only when the person names Antigravity, agy, or Gemini.
  - New tests: `tests/agy_bridge/`, which run the bridge against a fake `agy`. CI, the release workflow, and the Stop hook run them.

## 1.20.0 (2026-12-23)

- reflect 2.0.0: about half the length, with the same output sections, the approval stop, and the Enforce rules.
  - The three lenses are one list of what to look for. The pass for things nobody mentioned (skipped checks, lucky fixes) stays separate. The quota of 3 findings per lens is gone, because it padded the list.
  - Deep mode, which spawned three reviewers, is removed. So are the "when to invoke" rules, which only loaded after the skill was already invoked.
  - Skills from a plugin whose repo you own, such as tstack, are now edited in the repo. The old text said plugin skills couldn't be updated.
  - Not A/B tested yet.
- Add reframe 1.0.0, adapted from the pstack plugin's (cursor/plugins, MIT) skill of the same name. It teaches the expert words for what you're building, borrows terms from neighboring fields, and rewrites your description with them. The skill folder includes pstack's MIT `LICENSE`.
- reframe changes from upstream: it asks for a description when the session has none, and gives no links when it can't open them. It leaves out `disable-model-invocation: true`, because uploaded skills with that setting weren't listed in Claude Code sessions (see teach 1.1.0). The description limits when it triggers instead.
- Agents: fixes from an audit of all four against tokenomics 1.11.0 and the briefs in past transcripts.
  - `worker` and `scout` make minor choices themselves and list them. They stop only when an open choice would change the result. They used to stop on any open choice, which contradicted `delegate.md`.
  - `worker` changes only the files the brief names or the tasks clearly require.
  - `grunt` reports ambiguous items with the choice it made, and any check it couldn't run because it has no Bash.
  - `Explore` keeps its 10-line report unless the brief sets another length or format. The 8 recorded briefs all did.
- shutdown-when-done 1.2.0: the hook also arms on `/tstack:shutdown-when-done <duration>`, the name the plugin gives the skill. Before, it treated that as an ordinary message, so it didn't arm and cancelled a shutdown that was already armed. Copy the new folder over the one your hook runs from.

## 1.19.0 (2026-12-23)

- Removed deslop. Claude Code's built-in `/simplify` covers its job: in a test with planted slop it reported every item, and on two merged PRs it found cleanups where deslop found none. `/simplify` runs four review agents, so it costs far more per run. Run it before opening a larger PR, not on every commit.
- Removed the deslop evals and its trigger prompts. Git history keeps them.
- Removed the usage-meter mod and the `mods/` folder. Git history keeps them.
## 1.18.0 (2026-12-23)

- tokenomics 1.11.0: much less overhead. In the first evals, 1.10.0 cost more on average than Opus alone on every job. In a retest, 1.11.0 cost less than 1.10.0 on every job, and every run passed.
  - `SKILL.md` holds only the gate and Main's own habits. The rest moved to `reference/delegate.md` and `reference/special.md`, which load only when something is delegated.
  - The gate is higher: Sonnet from about 10K tokens of finished code or prose, or 25K read (was 3K or 6K).
  - Inline work is no longer logged, and the routing table is gone.
  - Main reviews once, in proportion: a sample of extracted facts, or one read of the diff. The skill now tells it not to recheck everything or write a second test suite. In the retest, two of three extraction runs still checked every fact, so the rule was made stricter afterwards.
- New `evals/tokenomics` suite: Opus alone against Opus with the skill, on three planned jobs.

## 1.17.0 (2026-12-22)

- tokenomics 1.10.0: routing learns from its own mistakes.
  - Main reads the routing log and a lessons file before it routes. It only wrote the log before.
  - Every `fix`, `escalate`, or `blocked` records whether the brief or the model was at fault. A brief gap becomes an instruction in later briefs; repeated model mistakes route that shape one tier up.
  - The log adds `tier model` and the `blocked` result. Only rows from the model a tier runs now count, so the record starts fresh.
  - The log and lessons live in the private `claude-brain` vault when the session can reach it, so local and cloud sessions share them. `reference/brain.md` covers finding, attaching, and syncing it.

## 1.16.0 (2026-12-22)

Moves rules from prose into checks. Source: "Rethinking Claude Code best practices" (claude.dev, 2026-12-16).

- tokenomics 1.9.0: a subagent can no longer pass a task by editing its test.
  - Main writes or approves the test before it delegates the work, runs it first, and marks it off-limits in the brief.
  - At review, Main reads the diff of any test, fixture, CI or lint config, or check script the package changed. Step 6 used to accept on a passing check alone.
- tokenomics 1.9.1: the description triggers after planning only when a task needs a lot of reading or writing beyond the files already loaded. It used to trigger after every planning session, so small plans loaded the whole skill only to run inline. This matches the global `CLAUDE.md`.
- reflect 1.2.0: a rule that a mechanism can enforce gets a drafted deny rule, hook, or check in a new Enforce section, for approval like any other row. It used to go to Backlog as a note. Backlog now holds only the ones that need design work first.
- Stop hook for this repo (`.claude/hooks/on_stop.py`): Claude can't finish while the skill validator fails, or the bridge tests when `codex-delegate` changed. It gives up after three tries and warns the user. CI runs the hook's tests.

## 1.15.2 (2026-12-22)

Fixes from a prompt audit against Opus 5.6.

- tokenomics 1.8.2:
  - A large share of tokens on subagents isn't a reason to stop for approval. The old line called it "the goal", which pushed delegation past the gate in step 0.
  - If the user asks for Codex and `codex-delegate` isn't available in the session, Main says so and routes without it.
- deslop 1.1.1: the description triggers before a PR only when Haiku wrote some of the code, which matches the eval results and the global `CLAUDE.md`.
- shutdown-when-done 1.1.2: step 3 checks the fallback bundle with `git bundle verify`, because nobody is awake to notice a bad one.

## 1.15.1 (2026-12-21)

- tokenomics 1.8.1:
  - The price, cache, and effort notes cover Opus 5.6 and Sonnet 5.6. They named only the 5.5 models, so the effort rule read as if a `/effort` change on 5.6 dropped the cache. Prices and break-evens are unchanged.
  - For a mechanical stretch, Main asks the user to pick `low` in the `/effort` slider and press `s`, which applies to that session only. A typed `/effort low` is saved as the default for that model.
- usage-meter: corrected prices for Opus 5.6, Fable 5.2, and Mythos 5.2, which used the higher prices of older models, and for Sonnet 5.5 and 5.6 cache reads, which were double. Fable 5 and Mythos 5 cache reads were too low. The per-agent cost estimates change to match.

## 1.15.0 (2026-11-14)

Fixes from a second review of every skill, run on Fable 5.2.

- tokenomics 1.8.0:
  - Codex is off by default. The skill routes to it only when the user asks for Codex in the conversation. An installed, logged-in CLI used to be enough, and the login outlasts a cancelled plan.
  - Opus as a tier under Fable now has a gate (about 3K written or 10K read), a routing-table row, a delegate target, a place in the escalation order, and a break-even note in `reference/economics.md`.
  - "Files already in context" keeps a plan inline only when no task writes past its tier's gate.
  - The routing table no longer waits for approval when more than half the tokens go to subagents. It still waits for flagged tasks.
  - `reference/gotchas.md` has a "Git worktrees and stacked PRs" section. The junction and stacked-PR gotchas used to sit under Codex.
  - Step 5 says which agents can load a skill named in a brief.
- shutdown-when-done 1.1.1: when the session is on the default branch, step 3 creates a branch before it commits and pushes.
- Agents: `worker` and `scout` list the `Skill` tool, so a brief can name a skill for them to load. A spawn in a new session still has to confirm this.

## 1.14.0 (2026-11-10)

- tokenomics 1.7.2: prices updated from Anthropic's model-choice guide and the pricing page. Fable 5.2 replaces Fable 5.1 ($8 / $40, cache read $0.20), and Sonnet 5.5's cache read is $0.10, not $0.20. The Fable gate keeps its 1K / 3K thresholds; its ratio (now 4x Sonnet's output), the per-1K saving ($0.03), and the inline Fable worked example follow the new prices. Also notes that `opusplan` pays a model-switch cold start, how to switch Main's model when it must change, and that the `haiku` alias still means Haiku 4.5 on cloud providers.

## 1.13.0 (2026-10-28)

- tokenomics 1.7.1: before Main repeats or acts on a fact from a Haiku report (an `Explore` answer, a `grunt` extraction or summary), it reads the fact's source, as it already does for Codex results. A wrong fact fails no test, so no later check catches it. Source: Anthropic's sub-agents cookbook, where the orchestrator repeated Haiku's mismatched-period figures. The rest of that review is a watch list in PLAN.md.

## 1.12.0 (2026-10-25)

- tokenomics 1.7.0:
  - The description also triggers at each new plan phase and after `/compact` when planned work remains (from the transcript pass below).
  - Main can't change its own effort, so it asks the user to type `/effort low` for mechanical stretches. It sets effort directly only on subagents (the Agent tool's `effort` parameter) and on other sessions (`set_session_effort`).
  - The routing log line is written after review, so `result` is final, and a log whose header lacks a field gets the current header.
- Add shutdown-when-done 1.1.0: on Windows, a Claude Code desktop session keeps working after the user goes to sleep, then starts a 10-minute cancellable shutdown.
  - `disable-model-invocation: true`. Only the user's typed `/shutdown-when-done <duration>` arms it. The duration is required and capped at 12h.
  - `scripts/shutdown_gate.py` is a PreToolUse and UserPromptSubmit hook. It blocks shutdown, Stop-Computer, Restart-Computer and powrprof unless the arm matches the session, then allows only `shutdown /s /t 600 /c "..."` and `shutdown /a`. It blocks tool edits to the arm file. Any user message disarms and runs `shutdown /a`.
  - `scripts/arm.py` writes, removes and reports the session-bound arm file.
  - Finish sequence: push or bundle, handoff note, no background work, then the shutdown. The skill warns that Windows force-closes other apps.
  - The gate squashes escapes, quotes and concatenation before matching (`shut^down`, `'shut'+'down'`, `Win32Shutdown`), blocks encoded PowerShell, and blocks `.bat`, `.cmd`, `.ps1` and `.vbs` files that contain power commands. In a script file, `-e` counts as an encoded command only when the file also names `powershell` or `pwsh`, so `git cat-file -e` and `grep -E` pass.
  - Arming also starts `scripts/watchdog.py`, a detached backstop. If the session stops before its own shutdown step (an error, a tool outage, a turn that ended), the watchdog starts the same 10-minute shutdown when the arm expires. It exits if the user disarms or re-arms, or if the gate already allowed Claude's shutdown (the gate marks the arm as fired). If the watchdog can't start, the armed line says so and Claude tells the user.
  - A Gotcha covers tool calls that fail with "no verdict" from the auto-mode check: tell the user at once, and spend the remaining attempts on the handoff and the shutdown, not on retrying work.
  - A Gotcha covers a power word in a file name, commit message, or heredoc body, which gets a Bash call denied: rename the file or use the Write tool instead of retrying.
  - `SHUTDOWN_WHEN_DONE_DRYRUN=1` denies even the allowed shutdown and logs it, for a full test run.
  - In Git Bash the commands take a `MSYS_NO_PATHCONV=1` prefix, so `/s` and `/a` aren't rewritten as paths.
  - `reference/install.md` has the hook settings and a test checklist for Windows Sandbox or a VM. `tests/` has pytest tests with synthetic hook JSON and end-to-end runs of the hook script; none runs a shutdown. The fixture blocks `Popen`, so arming in a test can't start a real watchdog, and it disarms after every test so a watchdog started by an end-to-end run exits. One test runs a real detached watchdog in dry run with a 2-second arm.
- Add the `shutdown-when-done on Windows` workflow: runs those tests on a `windows-latest` runner under PowerShell and Git Bash, and checks how Git Bash passes `/s` and `/a`.

Fixes from a pass over 211 skill invocations in past transcripts (`proposals/gotchas-2026-10-25.md` in PR #25):

- deslop 1.1.0: fetch and diff against `origin/main`, because local `main` lags squash merges. Read untracked files too. Stop in one line on a diff with no code.
- codex-delegate 1.3.1:
  - The bridge writes stdout and stderr as UTF-8. On a Windows console code page, a non-ASCII character in Codex's answer used to crash it after the run finished.
  - A Gotcha: tests that write files fail or get skipped in a read-only run, so treat its test results as partial.
- teach 1.1.2: a claim about how another product behaves, or an estimated number, isn't a mechanism sentence. Mark it as inference or check it.
- unslop 1.2.1: when the skill loads before the draft exists, write the draft with its rules and self-audit it before sending.
- scope-audit 1.1.0: with no location given, write the report outside the repo and give its path. In plan mode, the plan gets only the summary.

## 1.11.0 (2026-10-22)

Lessons from Cloudflare's "Obsessive inference optimization" (2026): fewer turns and tokens cut cost more than cheaper tokens did. Release notes now say which skills need a re-upload.

- tokenomics 1.6.0:
  - Briefs list every input up front so the agent reads them in one parallel batch on its first turn. Each extra turn re-reads the agent's whole context.
  - Reviews, security passes, and bug hunts run at `effort: high` on any tier. Cloudflare's medium-to-high change cost about two cents per review for 58% more critical or warning findings.
  - The routing log adds a `turns` column. A (tier, shape) pair that passes but takes many turns needs fuller briefs.
- Agents: `worker`, `scout`, and `grunt` read every input the brief lists in one parallel batch on their first turn.
- codex-delegate 1.3.0:
  - A timeout resumes the thread with a longer `--timeout` and doesn't use up the Luna-to-Sol escalation.
  - Reviews and bug or vulnerability hunts use `--effort high`.
  - A re-review covers only the commits since the last review.
  - Stop a background run you no longer need; it uses ChatGPT plan quota until it ends.
- teach 1.1.1: same content as the teach merged after the v1.10.0 tag (no `disable-model-invocation`). The v1.10.0 zip still had that line under version 1.1.0, so this version tells the two apart.
- New `scripts/release_notes.py`: the release notes start with the skills that changed since the previous tag and a table of every skill's version. The release workflow passes it to `gh release create`.

## 1.10.0 (2026-10-19)

A review of every skill, with tokenomics and codex-delegate first, and a comparison with the current pstack plugin (cursor/plugins, including its generated Claude Code tree).

- tokenomics 1.5.0:
  - Codex (codex-delegate) is a routing tier. It bills the person's ChatGPT plan, so its gate is the brief and the review. Flagged tasks can add a Codex Sol review of the diff. The log takes `codex-luna` and `codex-sol`.
  - A fork (`subagent_type: "fork"`) is a route for work that needs Main's context but produces bulky tool output. Its first request reads Main's cache.
  - New "Main's own costs" section: batch independent tool calls, cap tool output, fit `/effort` to the work, `/compact` between tasks. On Opus 5.5, Sonnet 5.5, Haiku 5.5, and Fable 5.1, an effort change keeps the cache (Claude Code docs, checked 2026-10-19).
  - The Sonnet gate on Fable drops to about 1K written or 3K read, since Fable output costs 5x Sonnet's.
  - The routing table drops the Why and Touches columns, and the task fields are written once, in the brief.
  - The report contract and stop rule live in the agent files, so briefs to `worker`, `scout`, and `grunt` don't repeat them.
  - Escalation adds a rung, Sonnet at `effort: high`, before Main. A fix round within 5 minutes continues the same subagent with SendMessage, so it reads its own warm cache.
  - `reference/economics.md` adds Fable 5.1 prices (cache read $0.25, 0.025x input), the effort, fork, and Codex cost facts, and Fable and Codex worked examples. `reference/gotchas.md` adds a section on agent overrides, skill `model:` frontmatter, the 5-minute subagent cache, and fork costs.
- codex-delegate 1.2.0, and `scripts/codex_bridge.py`:
  - The bridge prints at most 8,000 characters of Codex's final message (`--max-output`) and saves the full text to the receipt's `final` path.
  - `resume` runs in the directory and sandbox its thread started with, read from `~/.codex-bridge/threads/`, because `codex exec resume` has no `--cd` or `--sandbox`. It refuses a directory that no longer exists. It restores a write run's `--add-dir` roots through `sandbox_workspace_write.writable_roots`, merged with the roots in `config.toml` on Python 3.11+. A thread with no record resumes read-only unless you pass `--write`. This replaces the "resume runs in the current directory" Gotcha.
  - New `review` command: Codex's built-in `codex exec review`, forced read-only, with one of `--base`, `--commit`, `--uncommitted`, or custom instructions. Codex rejects instructions combined with a target (checked on codex-cli 0.163.0).
  - Writes (`run --write`, `--sandbox workspace-write`, `--add-dir`, and `resume` into a new `--cd`) refuse a main working tree, a directory outside git, and the checkout the bridge runs from. `--no-worktree-check` waives only a directory truly outside git (not a `.git` directory, a bare repository, or a repository git refuses to read), and only for a write run and its directory.
  - The receipt adds `requested_model` (the recorded one on `resume`), `cwd`, and `final`. `model` comes from the turn the run added, or is null.
  - A timeout, Ctrl-C, SIGTERM, or SIGHUP kills Codex's whole process group, since the npm `codex` is a launcher that spawns the native binary. Output is read on threads, so a daemon Codex started can't hang the bridge. After a timeout the receipt still prints with the thread id.
  - The skill explains the Claude-side cost, asks for compact final messages, and hands bulk claim checks to a Haiku `scout`. It also describes second opinions across two model families and logs runs to the tokenomics routing log.
  - New tests: `tests/codex_bridge/`, which runs the bridge against a fake Codex CLI that enforces the real CLI's argument rules.
- Agents: `worker`, `scout`, and `grunt` stop and report on an unsettled approach, the same error twice, or an unmeetable "done when". Their reports start with DONE, PARTIAL, or BLOCKED.
- teach 1.1.0 drops `disable-model-invocation: true`. The upload accepted it, but Claude Code sessions didn't list the skill, so `/anthropic-skills:teach` reported it as not installed.
- teach 1.1.0 and maintain-verification-skill 1.0.1: subagents are `general-purpose` on Sonnet, not `Explore`. The tstack `Explore` override keeps its 10-line report, its stop-on-judgment rule, and its tools (no Bash, no MCP) even under a `model` override. So the Why investigators couldn't reach MCP, and the How explorers were told to stop early. teach also gets pstack's longer list of framing labels to avoid.
- create-verification-skill 1.1.0: ported from current pstack. Launch must reach a usable state from an empty data dir. A journey whose seed data lacks a precondition fails and isn't weakened. A proof run in a stand-in target lists the setup steps it didn't verify.
- unslop 1.2.0: ported from current pstack. New patterns 32 (mannered prose) and 33 (over-compression). Pattern 26 adds ratchet, evacuate, endgame, and flywheel, and pattern 27 adds the "could this sentence appear in another project's docs" check. pstack dropped patterns 1, 2, 4, 6, and 21 and the Adding soul section. tstack keeps them, since the blog-post eval used them.
- technical-writing 1.2.0: a PR body is a briefing a reviewer reads in under a minute, with logs and tables linked, not pasted (from pstack). It points at unslop patterns 1-33.
- reflect 1.1.1: writes its output to a file when the user asked for one (2026-10-05 eval recommendation).
- deslop 1.0.2: never inline, rename, or remove a function, class, or constant other modules may import (2026-10-05 eval recommendation).
- scope-audit 1.0.1: drives the main workflow with the project's `verify-*` skill when one exists.
- `scripts/validate_skills.py` fails a skill whose frontmatter sets `model`, which would switch the main session's model and re-read the whole conversation uncached.
- The release workflow also runs the bridge tests, and can be started from the Actions tab (`workflow_dispatch`) with a tag to create and release.

## 1.9.2 (2026-10-17)

- tokenomics 1.4.2: the stacked-PRs Gotcha in `reference/gotchas.md` now squash-merges the base and moves each stacked branch with `git rebase --onto origin/main <old-base-branch> <branch>`. The old advice, a plain merge of `main`, replays the base's commits after a squash and conflicts.

## 1.9.1 (2026-10-14)

- create-verification-skill 1.0.1: the description no longer contains `<app>`. The skill upload rejected the 1.9.0 zip with "SKILL.md description cannot contain XML tags".
- `scripts/validate_skills.py` now fails a skill whose description contains `<` or `>`.

## 1.9.0 (2026-10-14)

- codex-delegate 1.1.2: a Gotcha for `--ephemeral`. The bridge reads the receipt's `model` from the Codex session file, and `--ephemeral` doesn't write one, so the receipt shows `"model": null`. The log's `argv` line shows only the requested `-m` model. Leave out `--ephemeral` when you need to check the tier.
- Add create-verification-skill 1.0.0 and maintain-verification-skill 1.0.0, adapted from the pstack plugin's (cursor/plugins, MIT) skills of the same names. Each skill folder includes pstack's MIT `LICENSE`.
  - create-verification-skill writes `.claude/skills/verify-<app>/` with Launch, Doctor, Drive, Evidence, Cleanup, and Helpers sections plus a feature map, then proves it once end to end. The worked feature-map example is unchanged.
  - maintain-verification-skill spawns one `Explore` subagent on Sonnet per feature file, drives every feature live itself, and ends `clean`, `changed` (one PR), or `blocked`.
  - Changes for Claude: the drive recipe must be a rerunnable script, not a browser MCP tool. Servers start with Bash `run_in_background` and a readiness poll. Screenshots are opened with Read before they count as proof. The evidence folder stays out of commits. A new skill folder lists in the next session. The PR step uses `gh` or the GitHub MCP tools. A Reply section and a note on scheduling with a Routine or `/loop` were added.

## 1.8.0 (2026-10-11)

- New `mods/` folder for Claude Code mods, starting with usage-meter 0.1.0.
  - A Usage pane and a band above the prompt show the session cost, the cost of each subagent, cache hits, context use, and a countdown to when the cache expires.
  - A Compact dot says when `/compact` is cheap. Auto-compact runs it once after 55 idle minutes on a context of 150k tokens or more. `/usage-meter auto-compact off` turns that off.
  - **End session and show summary** reports how much of the 5-hour and weekly plan windows the session used.
  - The defaults match a Pro subscription. The README lists the values to change for API pricing.

## 1.7.0 (2026-10-11)

- tokenomics 1.4.1: two Codex and git worktree gotchas in `reference/gotchas.md`.
  - New: never link an ignored data folder into a worktree. On Windows, `git worktree remove` follows the junction and empties the real folder.
  - Reworded: add `< /dev/null` only to a bare `codex exec`, never to a command that already reads a heredoc or a pipe.

## 1.6.0 (2026-10-10)

- tokenomics 1.4.0: two review ideas borrowed from an Opus/Sonnet/Haiku routing diagram.
  - Step 6: when Main reads a diff, it reviews adversarially, assuming the change is wrong, and writes one line per finding.
  - Step 6: subagents stop and report back at three decision points (an approach the brief didn't settle, the same error twice, a "done when" that can't be met). Main answers with a short brief, not its transcript.

## 1.5.0 (2026-10-07)

- codex-delegate 1.1.1: two Gotchas from using the skill in another project. `resume` runs in the current directory, not the original `--cd` worktree, so `cd` into the worktree first. Codex may use a Python without pytest, so run the tests yourself. A third Gotcha points to the worktree and pytest-folder problems in tokenomics `reference/gotchas.md`. Step 2 no longer names a project-specific command.

## 1.4.0 (2026-10-07)

- tokenomics 1.3.0: Haiku 5.5 replaces Haiku 4.5 as the cheapest tier.
  - Haiku runs at two effort levels: medium (the new `scout` agent and `Explore`) and low (`grunt`). The routing table splits Haiku work between them.
  - Planning and ambiguous tasks stay with Main. Debugging goes to `scout` only with a failing test or reproducer.
  - The delegation gate is per tier. Sonnet keeps about 3K written or 6K read. Haiku delegates when the brief is shorter than doing the work, because Haiku 5.5 reads fresh input for half what Main pays to re-read its cache.
  - Haiku packages are capped at about 60K tokens of reading, to stay under Haiku 5.5's 100K-token price band. This replaces the 200K-context rule.
  - A Haiku safety refusal re-runs on Sonnet and doesn't count as the task's escalation.
  - Briefs name any skill the work needs. In the 2026-10-07 trigger eval, Haiku 5.5 loaded the right skill on 37 of 76 prompts, against 69 for Haiku 4.5.
  - The routing log's `tier` takes `haiku-med` and `haiku-low`.
  - `reference/economics.md` has Haiku 5.5 prices for both bands, the 512-token cache minimum, the tokenizer difference, and reworked examples. `reference/gotchas.md` has a Haiku 5.5 section.
- Add the `scout` agent (Haiku, medium effort, with Bash). `grunt` gets `effort: low` and `Explore` gets `effort: medium`.
- `evals/triggers/run_triggers.py` reads the child's output as UTF-8. It crashed on the Windows cp1252 default.
- `evals/aggregate.py` labels `haiku` results as Haiku 5.5 from 2026-10-07 and as Haiku 4.5 before.

## 1.3.0 (2026-10-06)

- Add scope-audit 1.0.0: audits a drifting project against its goal in ten sections (North Star and conflicting goals, what works, feature audit, AI-generated scope creep, lessons, deletion candidates, current state, shortest path to done, Definition of Done, recommendation A to E). It starts with an inventory of open PRs, branches, and stashes, recommends but never closes or deletes without approval, and says when to re-audit: a new direction, all Definition of Done checks passing, or about every 10 merged PRs. Built from a real project audit; the skill keeps the method, not that project's content.
- Add codex-delegate 1.1.0, imported from the uploaded skill with two changes from a reflect pass:
  - Write tasks list the files the worker may change, and keep plan, status, and instruction files (`PLAN.md`, `STATUS.md`, `CLAUDE.md`) off-limits unless editing them is the task.
  - New Gotchas section: an older `codex` on PATH can shadow the one you installed; set `CODEX_BIN` to pick the right binary.

## 1.2.0 (2026-10-05)

- Apply fixes 1, 3, and 5 from the 2026-10-04 skill audit. Fix 4 (tokenomics) is separate.
  - reflect 1.1.0: runs only on "reflect" or "/reflect". After a task with dead ends or corrections it offers to run instead of starting. The description names skill-creator and skill-review for the cases they own. For a skill kept in a source repo such as tstack, edits go to the repo copy with a version bump and a CHANGELOG entry.
  - unslop 1.1.0: parentheses are fine around a full grammatical unit, which matches technical-writing. Scope says technical docs, commit messages, and PR descriptions get the pattern catalog without the Adding soul section.
  - technical-writing 1.1.0: applies unslop's patterns 1-31 and skips Adding soul for reference docs, commit messages, and PR descriptions. Points at unslop for the filler, plain-word, and active-voice swaps instead of repeating them. Refers to "rule 26" by its name, Abstract metaphor nouns. The description and body say to apply it alongside any doc-creation skill.
  - teach 1.0.1: the description says it doesn't quiz and isn't for research reports, to separate it from learn and deep-research.
- `validate_skills.py` fails when a skill changed since the last `v*` tag and the newest CHANGELOG entry doesn't name its `Version:`, as `<skill> X.Y.Z`. The release workflow fetches full history so the check can run.
- Tighten three skill descriptions using trigger-routing evidence from `evals/triggers/` (2026-10-05). Skill bodies are unchanged.
  - deslop 1.0.1: also triggers on pasted code, not only a branch diff.
  - unslop: also triggers when text "sounds robotic, salesy, like marketing copy, or full of filler and buzzwords".
  - technical-writing: names tutorials, how-to guides, and CONTRIBUTING or setup docs, and excludes product UI strings.
- tokenomics 1.2.0: routing is relative to the main session's model instead of assuming Opus.
  - The delegation gate uses numbers: delegate a task above about 3K tokens written or 6K read.
  - Cache TTLs corrected against the Claude Code docs: 1 hour for the main conversation on a subscription, 5 minutes for subagents, 5 minutes for both on API billing.
  - `routing-log.md` defaults to `~/.claude/routing-log.md`, with `project` and `main model` columns.
  - The Codex and worktree Gotchas move to `reference/gotchas.md`.
- Add an `Explore` agent on Haiku that overrides the built-in Explore, which runs on the main session's model.
- unslop 1.1.0: narrow the Scope line from "any prose you write or edit" to explicit edit or de-AI requests plus prose the user will publish, so the wider description doesn't make it fire on every reply. Add a rule against adding facts, steps, or escalation paths that aren't in the source.
- technical-writing 1.1.0: add review checklist item 9, the same no-invented-content rule. In the 2026-10-05 evals, 11 of 12 runs invented a step.
- Add A/B evals for unslop, technical-writing, and reflect, a second deslop fixture with slop the skill doesn't name, Opus 5.5 cells, a blind LLM rubric grader, and a trigger-routing eval. Results: `evals/results-2026-10-05.md`.

## 1.1.0 (2026-10-04)

- Add the `worker` and `grunt` subagents from claude-tokenomics-skill, which is now archived.
- Add `teach`, merged from the pstack plugin's (cursor/plugins) `teach`, `how`, and `why` skills into one skill. Rewritten for Claude: subagent spawns use the Agent tool (`Explore`, Sonnet) in place of Cursor Task slugs and model rules, MCP discovery uses session tool names, the final explanation is written by the main session, and the per-MCP playbooks are condensed into `reference/sources.md`. Behavior changes from the originals: there are no standalone `/how` or `/why` entry points, the structured Why report (What We Found, Competing Hypotheses, Confidence Summary) is replaced by the same confidence tiers worked into the explanation, Why defaults to a narrow git-first pass and widens on demand, and the image-generation step is replaced by an artifact or widget, or an ASCII sketch.
- tokenomics 1.1.0: add a Gotchas section from a session that delegated to Codex in git worktrees. It covers four problems: background `codex exec` waiting on stdin, the Codex sandbox being unable to commit in a worktree, ACL-locked pytest folders blocking `git worktree remove`, and `gh pr merge --delete-branch` closing PRs stacked on the merged branch.
- Note: tokenomics 1.0.0 in this repo matches claude-tokenomics-skill v2.1.0 plus its last uncommitted paragraph ("Inline still means using the right skill").

## 1.0.0 (2026-10-03)

- Import unslop, deslop, technical-writing, reflect, and tokenomics (tokenomics from claude-tokenomics-skill v2.1.0).
- Add a `Version:` line to each `SKILL.md`. Skill contents are otherwise unchanged.
- Add a release workflow that attaches one zip per skill to each `v*` tag.
- Add `scripts/validate_skills.py` and `scripts/measure_session.py`.
