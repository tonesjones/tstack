# Tokenomics: where the log and lessons live

The routing log and the lessons file belong in the user's `claude-brain` vault, a
private repository, so that local and cloud sessions learn from one record.

| File | In the vault | Without a vault |
|---|---|---|
| Routing log | `50 Claude/Tokenomics/routing-log.md` | `~/.claude/routing-log.md` |
| Lessons | `50 Claude/Tokenomics/routing-lessons.md` | `~/.claude/routing-lessons.md` |

## Find the vault

Stop at the first that works:
1. A `claude-brain` checkout among the session's working directories.
2. On the user's computer: the folder holding the `.claude/scripts/session-start.py`
   that the SessionStart hook in `~/.claude/settings.json` runs.
3. In a cloud session with a tool that attaches repositories (`add_repo`): attach
   the user's `claude-brain` with push access and clone it. The user may get a
   permission prompt. If they decline, don't ask again in this session.

If none works, use the `~/.claude/` files and put any new lesson and log lines in
your reply, because a cloud session's home folder doesn't last.

## Create missing files

Create the folder on first use with `.gitattributes` containing `*.md merge=union`,
so that lines added by two sessions both survive a merge. Start each file with:

```
---
type: log
created: YYYY-MM-DD
tags: [tokenomics]
---
```

The log then holds one Markdown table (the columns in step 7 of `SKILL.md`), and
each run appends rows. The lessons file holds one `- ` line per lesson. Never put
secrets, code, or file contents in either.

## Sync

The vault's own rule is to commit straight to `main`. Commit only this folder.

Before reading or writing:

```
git -C "<vault>" pull --ff-only
```

If that fails, work from the local copy and carry on.

After writing:

```
git -C "<vault>" add -- "50 Claude/Tokenomics"
git -C "<vault>" commit -m "Tokenomics routing log" -- "50 Claude/Tokenomics"
git -C "<vault>" push
```

If the push is rejected, run `git -C "<vault>" pull --rebase --autostash` and push
once more. If that conflicts or the push is refused again, run
`git -C "<vault>" rebase --abort` (if a rebase is open), leave the commit, and tell
the user it wasn't pushed. If the checkout isn't on `main`, don't commit.
