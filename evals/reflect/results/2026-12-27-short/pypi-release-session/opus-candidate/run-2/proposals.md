## Accepted

| # | Problem | Proposal | Routing |
|---|---|---|---|
| 1 | Following the skill's step 1, the session added a static `version` to a `pyproject.toml` that declares it dynamic, then removed the hatch config to make the build pass, and you had it reverted. | Replace step 1 with: "Read `pyproject.toml` first. If `version` is listed in `project.dynamic`, bump it in the file the build backend reads (for hatch, `[tool.hatch.version] path`) and leave `pyproject.toml` alone. Otherwise set `[project] version`. Never change build config to make a version bump build." | `skills/pypi-release/SKILL.md`, Bump the version |
| 2 | `dist/` still held the 2.3.1 files, so `twine upload dist/*` tried to upload them again and failed with "File already exists". | Change the build command to `rm -rf dist/ && python -m build`, and add: "Old files left in `dist/` get picked up by the upload glob." | `skills/pypi-release/SKILL.md`, Build |
| 3 | The session pushed only the tag, and no push of the `release: v2.4.0` commit to `main` appears in the transcript, so the remote `main` may still say 2.3.1. | Change the section to: "Push the release commit to its branch, or open a PR if the branch is protected. Then tag that commit `vX.Y.Z` and push the tag." | `skills/pypi-release/SKILL.md`, Tag |
| 4 | You said the retry-on-429 change was merged, but the session never checked that the local checkout contained it before building and uploading. | Add a first step: "Run `git fetch` and `git status`, and confirm the checkout is clean, is up to date with the remote release branch, and contains the changes meant for this release." | `skills/pypi-release/SKILL.md`, new step at the start of Bump the version |

## Enforce

| # | Problem | Mechanism | Goes in |
|---|---|---|---|
| 5 | After the "File already exists" error the session retried with `--skip-existing`, which you rejected because it can silently skip a same-version file with different contents. | `permissions.deny` rules for `twine upload` with that flag. | `~/.claude/settings.json`, because the skill covers every package (use the repo's `.claude/settings.json` to limit it to acme-client) |

Row 5, to merge into any existing `permissions.deny` list:

```json
{
  "permissions": {
    "deny": [
      "Bash(twine upload *--skip-existing*)",
      "Bash(python -m twine upload *--skip-existing*)"
    ]
  }
}
```

Untested. It doesn't catch other spellings such as `python3 -m twine`, the flag set inside a script or Makefile, other upload tools, or PowerShell, which needs its own `PowerShell(...)` rules.

## Rejected

- `pyhton` typed for `python`. Reason: `durability`
- acme-client keeps its version in `src/acme_client/__about__.py`. Reason: `specificity` (one repo's path, and row 1 finds it from `pyproject.toml`)
- The build fails when `version` is both static and in `project.dynamic`. Reason: `structural` (the build already rejects it, and row 1 prevents the cause)

## Backlog

None.
