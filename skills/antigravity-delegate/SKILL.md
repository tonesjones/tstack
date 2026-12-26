---
name: antigravity-delegate
description: Get a read-only second opinion from Google Antigravity (Gemini, on the person's own Antigravity sign-in) through its CLI, agy, with Claude checking every finding. Reviews a diff or answers a question about a repository from a throwaway copy, so agy can't edit the checkout. Use only when the person names Antigravity, agy, or Gemini, such as "ask Antigravity", "have Gemini review this diff", or "what's left of my Antigravity quota". Not for general delegation or for saving Claude usage, because the weekly quota is small. Local sessions only.
---

# Antigravity delegate

Version: 1.2.0 (2026-12-26)

You send one bounded, read-only question to Antigravity, check what comes back, and own the result. Everything goes through `scripts/agy_bridge.py` in this skill's directory (`$BRIDGE` below). Run it with `python` on Windows and `python3` elsewhere.

## 1. Check that agy is ready

```bash
python $BRIDGE status   # installed? signed in? how much quota is left? Makes no model call.
```

- If `agy` is missing, the person installs it from [Google's quickstart](https://antigravity.google/docs/getting-started).
- If it isn't signed in, the person runs `agy login` in their own terminal. Never ask for a token, and never read `agy`'s stored credentials. Google's terms allow calling the unmodified CLI from another agent, and forbid using its tokens in other software.
- If the quota is at 0%, tell the person when it resets and stop. The bridge refuses to run.

## 2. Decide whether to send it

Quota is the main limit. These runs were measured on one account on 2026-12-24, with `agy`'s default at the time, Gemini Helium at high effort (`gemini-helium-high`):

| Run | Tokens | Share of the weekly quota | Time |
|---|---|---|---|
| Review of a 2-line change in one 11-line file | 18,000 | about 2% | 21 seconds |
| Review of an 11-file, 53,000-character diff | 98,000 | 12.5% | 108 seconds |

Plan on about eight reviews of the larger size a week. Even a one-word answer uses about 12,000 tokens, so send one well-scoped request, not several small ones, and don't run requests in parallel.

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
- The copy and the diff leave out files with secret-looking names, such as `.env` and `*.pem`, and `agy`'s own config folders, such as `.gemini/`. The copy also leaves out links and files over 2 MB. The receipt's `left_out` lists them. The bridge checks names, not contents, so look for secrets inside ordinary files yourself.
- In the live tests, `agy` read files by path but said it had no tool to list or search them. If a finding could depend on files that the diff doesn't mention, name those files in `--focus` or in the question.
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

- Compare `quota_before` with `quota_after`, and tell the person what the run cost. The report can lag: one run's share rose from 1.7% to 2.1% after its receipt.
- `models_used` lists the models that answered, with the effort in the name, such as `gemini-helium-high`. The bridge reads it from `agy`'s local transcript. An empty list means that the transcript is missing or its format changed. `requested_model` is only what you passed with `--model`.
- If you didn't pass `--model` or `--effort` and `models_used` names a model other than `gemini-helium-high`, `agy`'s default has changed. Tell the person, because the costs in step 2 may no longer hold.
- If `copy_files_changed` isn't empty, `agy` edited the throwaway copy. The checkout is unaffected, but the answer may describe the edited files.

## 5. Check every finding

Treat the answer as a draft. Open each file and line it cites, and drop what doesn't hold. A finding that you and Antigravity reach independently is the strongest kind. Tell the person what you sent, what you confirmed, and what you rejected.

After a diff review (`review`), end your report with these three answers, so the person can decide whether to approve the change. Give them even when nothing was found. If the run didn't exit 0, say first that Antigravity didn't complete the review. Answer for the whole change, and keep each to a sentence or two.

- **What would be hardest to undo?** Name the part of the change that reverting the code wouldn't fix, such as a data migration, deleted data, a published release or a message sent. If a revert undoes all of it, say so.
- **What did you check?** Say which findings and files you checked yourself and which tests you ran, or that you ran none. List apart any claim that rests only on Antigravity's word.
- **What didn't you check?** Include changed files that Antigravity didn't get, because the receipt's `left_out` lists them or `--path` narrowed them out. Include what it said it couldn't verify, which comes at the end of its answer, so read the `final` file if the printed answer was cut. Include behavior that nobody ran.

## Gotchas

- **Default mode edits files.** Without `--mode plan`, `agy -p` changed files with no prompt (1.6.4). Never call `agy -p` in a real checkout, and never pass `--dangerously-skip-permissions`.
- **Plan mode isn't read-only.** It blocks shell commands, but when a prompt asked for a direct file edit, `agy` made it (1.6.4). The throwaway copy is the protection.
- **The copy isn't a sandbox.** Nothing tested stops `agy` from reading other files on the computer by absolute path. Don't point it at a repository you don't trust.
- **Older versions hang.** Users reported `agy -p` hanging or printing nothing when another program starts it, most recently on 1.4.10. Version 1.6.4 answered through a pipe and a redirect. If it comes back, the bridge stops `agy` at the time limit.
