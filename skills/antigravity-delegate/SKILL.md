---
name: antigravity-delegate
description: Get a read-only second opinion from Google Antigravity (Gemini, on the person's own Antigravity sign-in) through its CLI, agy, with Claude checking every finding. Reviews a diff or answers a question about a repository from a throwaway copy, so agy can't edit the checkout. Use only when the person names Antigravity, agy, or Gemini, such as "ask Antigravity", "have Gemini review this diff", or "what's left of my Antigravity quota". Not for general delegation or for saving Claude usage, because the weekly quota is small. Local sessions only.
---

# Antigravity delegate

Version: 0.1.0 (2026-12-24)

**Draft.** The bridge passes its tests against a fake `agy`, but no real review has succeeded through it yet. Until one has, tell the person this when you use the skill. "Finish the live test" below lists what to check.

You send one bounded, read-only question to Antigravity, check what comes back, and own the result. Everything goes through `scripts/agy_bridge.py` in this skill's directory (`$BRIDGE` below). Run it with `python` on Windows and `python3` elsewhere.

## 1. Check that agy is ready

```bash
python $BRIDGE status   # installed? signed in? how much quota is left? Makes no model call.
```

- If `agy` is missing, the person installs it from [Google's quickstart](https://antigravity.google/docs/getting-started).
- If it isn't signed in, the person runs `agy login` in their own terminal. Never ask for a token, and never read `agy`'s stored credentials. Google's terms allow calling the unmodified CLI from another agent, and forbid using its tokens in other software.
- If the quota is at 0%, tell the person when it resets and stop. The bridge refuses to run.

## 2. Decide whether to send it

Quota is the main limit. On the first day of use, a one-word answer used about 12,000 tokens, and a handful of small prompts reached the weekly limit. Send one well-scoped request, not several small ones, and don't run requests in parallel.

Google may use what you send to improve its products, and its staff and contractors may read it. The person can opt out of the first in Antigravity's settings. Before the first run on a repository, make sure the person knows that its code goes to Google. If the project marks its code or data as private or not for models, don't send it.

## 3. Run it

```bash
python $BRIDGE review --cd <repo> --uncommitted
python $BRIDGE review --cd <repo> --base main --path src/auth --focus "session expiry"
python $BRIDGE review --cd <repo> --commit <sha>
python $BRIDGE run --cd <repo> --prompt-file question.md
```

The bridge copies the repository's files to a temporary folder, runs `agy` there in plan mode, and deletes the folder afterwards.

- `run` and `--uncommitted` copy the working files, without ignored ones. `--base` and `--commit` copy the files of the commit under review.
- The copy and the diff leave out files with secret-looking names, such as `.env` and `*.pem`. The copy also leaves out links, files over 2 MB, and `agy`'s own config folders, such as `.gemini/`. The receipt's `left_out` lists them. The bridge checks names, not contents, so look for secrets inside ordinary files yourself.
- The bridge puts the diff in the prompt, because `agy` can't run `git` in headless mode. It refuses a diff over 100,000 characters. Narrow a large diff with `--path` before you raise `--max-diff`.
- `--model` takes a slug from `agy models`. `--effort` takes `low` to `max`. A cheaper model or a lower effort makes the quota last longer.
- The default time limit is 600 seconds (`--timeout`). For a review that takes more than a minute or two, run the bridge in the background.

There is no write mode and no `resume`. If the person wants Antigravity to write code, tell them this skill doesn't cover it.

## 4. Read the receipt

The bridge prints the answer, then one `--- agy receipt:` JSON line. Check `exit` first, because `agy` itself can report success with an empty answer:

| `exit` | Meaning | What to do |
|---|---|---|
| 0 | `agy` gave a complete answer. | Check the findings (step 5). |
| 3 | The quota ran out, before or during the run. | Tell the person when it resets. Don't retry, even though `agy` marks the error as retryable. |
| 4 | The answer is empty, or `agy` stopped at a blocked tool. | Never report this as "no findings". Read the log. Retry once at most, with a clearer prompt. |
| 124 | The run timed out. | Narrow the task. |
| Other | `agy` failed. `problem` gives the reason. | Report it. |

If the quota is at 0% before the run, the bridge exits with 3 and prints no receipt.

- Compare `quota_before` with `quota_after`, and tell the person what the run cost.
- `requested_model` is what the bridge asked for. `agy` doesn't report which model answered.
- If `copy_files_changed` isn't empty, `agy` edited the throwaway copy. The checkout is unaffected, but the answer may describe the edited files.

## 5. Check every finding

Treat the answer as a draft. Open each file and line it cites, and drop what doesn't hold. A finding that you and Antigravity reach independently is the strongest kind. Tell the person what you sent, what you confirmed, and what you rejected.

## Finish the live test

Do these after the quota resets, starting with one run. Stop if a run uses a large share of the quota.

1. Review a small throwaway repository with two planted bugs. The run must exit with 0 and name both.
2. Confirm that the `result` event in the log has `response`, `usage`, and, after a blocked tool, `denied_actions`. The fake CLI assumes this for `stream-json`. Only the quota error was recorded in that format.
3. Work out from `quota_before` and `quota_after` how many reviews a week the plan allows, and put the number in step 2 of this file.
4. Update the draft note at the top, and set the version to 1.0.0.

## Gotchas

- **Default mode edits files.** Without `--mode plan`, `agy -p` changed files with no prompt (1.6.4). Never call `agy -p` in a real checkout, and never pass `--dangerously-skip-permissions`.
- **Plan mode isn't proven read-only.** In the one test, a blocked shell command stopped the edit. A direct edit with the file tool is untested, so the throwaway copy is the protection.
- **The copy isn't a sandbox.** Nothing tested stops `agy` from reading other files on the computer by absolute path. Don't point it at a repository you don't trust.
- **Older versions hang.** Users reported `agy -p` hanging or printing nothing when another program starts it, most recently on 1.4.10. Version 1.6.4 answered through a pipe and a redirect. If it comes back, the bridge stops `agy` at the time limit.
