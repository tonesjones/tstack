# Tokenomics: delegating

Read this only after a task has passed the gate in `SKILL.md`. Aim for one brief, one report, and one short review per package.

## 1. Look up earlier lessons

Find the vault with `brain.md` and read the lessons file and the last 30 log rows, in one call. If the vault isn't already at hand and this is a single package, skip this.

Count only rows whose `tier model` is the model that tier runs now. If at least two of a (tier, shape) pair's rows, and at least a third of them, show a `model:` cause, route that shape one tier up.

## 2. Pick the tier

| Tier | For work that is | Examples |
|---|---|---|
| **Main** | judgment, design, ambiguous, security-sensitive, or under the gate | architecture, tricky debugging, small fixes in loaded files |
| **Sonnet** (`worker`) | well specified, and needs real reasoning or non-trivial code | a feature to spec, multi-file refactors, debugging without a reproducer |
| **Haiku medium** (`scout`) | routine, and a test or command proves the result | small code changes with a test, fixes with a reproducer |
| **Haiku medium** (`Explore`) | a read-only search with a clear question | "where is X used" |
| **Haiku low** (`grunt`) | mechanical, following a pattern in the brief; no Bash | extraction, classification, renames, boilerplate |

- Between two tiers, take the cheaper one only if the result can be checked objectively.
- Auth, crypto, data deletion, and migrations are **flagged**: Sonnet at minimum, and Main reads the whole diff. Wait for the user's approval before delegating them, unless they already said to proceed.
- Keep a Haiku package under about 60K tokens of reading. Past a 100K prompt it costs 5x per token.
- Read `special.md` for a fork, Codex (only when the user asks for it), or Main on Fable. Read `gotchas.md` for git worktrees, stacked PRs, or a Haiku run that refused or stopped early. For a close call at the gate, read `economics.md`.

Put tasks that share inputs and a tier into one package. Run packages in parallel only when they share no files and speed matters.

**Agent names.** The plugin installs the agents as `tstack:worker`, `tstack:scout`, `tstack:grunt`, and `tstack:Explore`. Use whichever form your agent list shows. A bare `Explore` is the built-in one unless the tstack override is linked into `~/.claude/agents/`.

Tell the user the routing in one line per package: the tasks, the tier, and how you'll check it. No table.

## 3. Write the brief

Aim for under 400 words. The brief is Main's output, the most expensive tokens in the job.

- **Point, don't paste or paraphrase.** Give paths and line ranges, and tell the agent to read the plan or spec itself. A summary of a rule drops its exceptions.
- **Settle only the choices that would change the result** and that the inputs leave open. Leave the rest to the agent, and ask it to list what it chose.
- **List every input up front**, so the agent reads them in one batch.
- **Say what is off-limits**, including the tests that check the work.
- **Name one "done when"** the agent can run. Use the checks the project has. If they cover only part of the spec, also tell the agent to go through the spec line by line and test what they miss.
- **Add each lesson** that matches the package's tier model and shape.
- **Give Haiku agents the project rules they need.** `scout`, `grunt`, and `Explore` start without the user's and the project's `CLAUDE.md`. Name the exact check command, and point to the lines of `CLAUDE.md` that apply. `worker` loads those files itself.
- Name any skill the work needs. `worker` and `scout` can load one; `grunt` and `Explore` can't, so give them the rule.
- **Keep long commands with Main.** An agent's cache expires after 5 minutes. If a command may run longer than about 4 minutes, tell the agent to stop before it and report the exact command. Main runs it and checks the result, and finishes any work left after it. If the command is part of the "done when", name a shorter check for the agent and leave the long one to Main. A planned stop like this isn't `blocked`: log what Main's check shows.

The agent files already hold the report format and the stop rule. If an agent isn't installed under either name, use `general-purpose` with `model` and `effort` set (`worker`, `scout`, and `Explore` medium, `grunt` low), and add: "Report in at most 10 lines, starting with DONE, PARTIAL, or BLOCKED. Stop and report instead of guessing." For searches, don't fall back to the built-in `Explore`, which doesn't run on Haiku. Use `general-purpose` with `model: haiku`.

Run delegated reviews and bug hunts at `effort: high`.

If a test is the "done when" for new behavior and none exists, Main writes a short one first and sees it fail. Don't write a second test suite to check the agent's work.

## 4. Review once, in proportion

The review should cost well under what the task would have cost inline. Pick one:

| Result | Check |
|---|---|
| Tests or a command cover it | Run them yourself. If the package changed a test, fixture, CI or lint config, or check script, read that part of the diff first |
| Code that the tests only partly cover | Run the tests, then read the diff once against the spec |
| Extracted or summarized facts | Check a sample against the source: 10% of the items, at least 5, picked across the whole set. If one is wrong, check that field in every item. If the sample is clean, stop. If the plan says that every value must match, a sample isn't enough: check them all, with a script where you can |
| Search answers (`Explore`) | Read the cited lines for the facts you will use |
| Flagged work | Read the whole diff, looking for the failure |

Don't run a second agent over the same work, and don't recheck what a check already proved.

- **pass**: accept it.
- **fix**: a small correction. Main makes it, or continues the same agent with SendMessage if its report is under 5 minutes old.
- **escalate**: redo it one tier up in a fresh agent, with the brief and the failure reason: Haiku low, Haiku medium, Sonnet, Sonnet at `effort: high`, Main. Do this once; after a second failure Main does it.
- **Turn limit**: `scout`, `grunt`, and `Explore` stop after 25 turns, and their output comes back marked as partial. Check what is finished, then continue the same agent once with SendMessage, naming what is left. If it stops at the limit again, escalate only the unfinished part.
- A safety refusal from Haiku goes to Sonnet with the same brief, and isn't an escalation.

## 5. Log it

Append one row per package to the routing log, in one command with the sync in `brain.md`. Don't log inline work here. If you skipped the vault in step 1, don't attach it now: put the row, and any lesson, in your reply and in the `~/.claude/` files that `brain.md` names.

`| date | project | task ID | shape | main model | tier | tier model | package | result (pass/fix/escalate/blocked) | tokens in/out | turns | notes |`

- `shape`: `read-heavy`, `write-heavy`, `reasoning`, or `touch-up`. `tier`: `sonnet`, `haiku-med`, `haiku-low`, `opus`, `fork`, `codex-luna`, or `codex-sol`. `tier model`: such as `sonnet-5.6`. Tier names the first attempt.
- `blocked` means the agent stopped and reported back.
- For anything but `pass`, start `notes` with the cause: `brief:` (Main could have told it), `model:` (the brief was complete), or `other:` (a refusal, a permission, a wrong test).

For each `brief:` cause, add one line to the lessons file: `- date | tier model | shape | instruction to put in the next brief`. Make it general enough for another task. If a line already covers it, rewrite that line. Keep 20 at most, dropping those for models no tier runs now, then the oldest.
