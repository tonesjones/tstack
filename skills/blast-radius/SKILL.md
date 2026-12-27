---
name: "blast-radius"
description: "Find what a change could break outside its own diff before it ships, and prove the one fact its safety rests on by running real code. Use for 'blast radius of X', 'what could this break', 'is this safe to merge', or a small diff you don't trust. Read-only on the change. Not for finding bugs inside the diff (code-review) or explaining how code works (teach)."
---

# Blast radius

Version: 1.0.0 (2026-12-27)

Find what a change breaks somewhere else. Listing the callers isn't the job, because a search does that in a second. The job is the breakage a search won't show.

A write-up that sounds right reads the same whether or not it is true. So find the one or two facts the change's safety depends on, and prove them by running code.

## How sure are you

Take each of those facts as far down this list as is cheap, and say which level it reached.

1. **Claimed.** You said so. Worth nothing alone.
2. **Cited.** You read the line: a real `file:line`, or the library's own source.
3. **Traced.** You walked the failure step by step, and it can't reach the bad state.
4. **Run.** A script or test calls the real code and fails loudly if you are wrong.
5. **Reproduced.** You saw it in the running app. If the project has a `verify-*` skill, drive the app with it.

Level 4 is usually one small script that imports the version of the library the app ships and calls the exact function in question.

## Steps

1. **Read the change.** Take the diff the user names, or else the branch against its merge base plus uncommitted edits. Read the PR and commits for intent. Note each symbol it adds, changes, or deletes, and what now behaves differently, including what the description leaves out.
2. **Find the fact it is safe because of.** Most risky-looking changes are safe for a single reason, such as "this call only drops cache entries that are already dead". If that fact holds, most of the risks clear at once. Spend your time here, not on a long list of maybes.
3. **Look where a search stops.**
   - The source of the library being called, at its pinned version, with any local patch.
   - When things run: startup, teardown, retries, async ordering, two copies at once.
   - What crosses a boundary: API JSON, a database column, a file or wire format, another language reading the same bytes, an environment variable, a feature flag, a scheduled job.
   - Data and clients that already exist and were written for the old behavior.
   - Code a few calls downstream that relies on the old behavior.
4. **Rate each risk honestly.** Give how likely it is and what it would cost. Keep the ones you confirmed, and list separately the ones you checked and cleared. A search that finds nothing is an answer. Never invent a caller or an API.
5. **Prove the fact.** Write the script or test outside the repo, or in a scratch worktree, and run it. Check that it can fail: run it against the bad case too. Never run it against production, live data, or a real external service. If only those could prove it, stop at the level you reached and say so.

Don't fix what you find or edit the change. Offer to add the proof script to the project's tests.

## Reply

- **Verdict.** Safe to ship, safe once something named is done, or not safe. Name what would be hardest to undo.
- **What it does.** What changed, including the part that isn't obvious.
- **The fact it rests on.** State it, give its level, and show the command and its output. If you couldn't prove it, write **unproven**.
- **Risks.** For each: how it breaks, the `file:line`, how likely, how bad, and how to check. Write "none confirmed" if there are none.
- **Cleared.** What you checked and why it is fine, one line each.
- **Before you merge.** The cheapest test that would catch the real failure.

Your verdict informs the merge decision. It doesn't approve the merge.
