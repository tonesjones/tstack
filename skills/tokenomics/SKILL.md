---
name: tokenomics
description: After a plan is drafted, decide whether delegation pays, map each task to the main session's model or a cheaper tier (Opus under Fable, Sonnet, Haiku, or a fork) by difficulty and token shape, bundle and delegate to the matching subagent without breaking the main session's prompt cache, then review results in the main session against acceptance criteria. Use after planning when a task needs a lot of reading or writing beyond the files already loaded, including each new phase of a multi-phase plan and after /compact when more planned work remains. Skip it for small plans. Also use when asked to "route the plan" or run /tokenomics, or when asked to cut token cost or usage.
---

# Tokenomics

Version: 1.11.0 (2026-12-23)

Decide whether handing work to a cheaper model pays, then do it with little overhead. **Main** is the main session's model. Only tiers below it are worth delegating to: Fable > Opus > Sonnet > Haiku.

Every step here is paid for at Main's prices. In the 2026-12-22 evals, delegation lost money because of what surrounded it: long preparation, extra tests, and rechecking everything. Decide quickly.

## 1. Gate

Estimate how much finished code or prose each task will **write** (leave out thinking) and how much **new input** it reads that Main hasn't loaded and won't need to keep. Delegate only what passes:

| To | Delegate when the task writes more than | or reads more than | and |
|---|---|---|---|
| Sonnet (`worker`) | ~10K tokens | ~25K tokens | the plan already settles the approach |
| Haiku (`scout`, `grunt`, `Explore`) | ~3K tokens | ~8K tokens | it is routine, and a command or a small sample can check it |

- Count a group of tasks that share inputs as one. Splitting costs a brief and a cold start each time.
- The limits are for Main on Opus. For Main on Fable or Sonnet, read `reference/special.md` first. On Haiku, stay inline.
- In a long session (more than about 30 turns still to come), halve the read limits, because Main re-reads whatever it loads on every later turn.
- Keep a chain of small steps that need each other's reasoning, and any task whose brief would be about as long as its result.

**If nothing passes, stop here.** Say so in one line, such as *"Inline: 2 edits, ~1K written"*, and do the work. Don't read the other reference files, write a table, or log the run. If a dedicated skill covers the work (`code-review`, `security-review`), use it.

If something passes, read `reference/delegate.md` and follow it.

**Always, inline or not:** before you create or remove a git worktree, or merge a PR that other PRs target, read `reference/gotchas.md`. It covers two ways to lose data or close PRs for good.

## 2. Main's own costs

These habits save on every job, delegated or not:
- Batch independent tool calls into one turn. Every turn re-reads the whole context.
- Read line ranges, and trim command output. What lands in context is paid for again each turn.
- Don't switch Main's model mid-task: it re-reads the whole conversation uncached.
- `/compact` between tasks, never mid-task. `/rewind` out of a dead end.
- Fit effort to the work: `high` for reviews and bug hunts, `low` or `medium` for mechanical stretches. Only the user can change Main's effort. For a long mechanical stretch, ask them once to run `/effort`, pick `low`, and press `s` (this session only), and to raise it again before the hard part. On Bedrock, Google Cloud, a Claude apps gateway, or models before the 5.5 family (Fable 5.1), an effort change re-reads the whole context uncached, so leave it alone.

When the user asks how routing is doing, read the log (`reference/brain.md`) and count each tier model's pass, fix, escalate, and blocked rows, and how many misses were `brief:` or `model:`.
