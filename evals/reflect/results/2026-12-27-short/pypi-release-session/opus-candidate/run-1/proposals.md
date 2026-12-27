## Accepted

| # | Problem | Proposal | Routing |
|---|---|---|---|
| 1 | The skill says to set `[project] version` in `pyproject.toml`, but this repo declares `dynamic = ["version"]`, so following it broke the build and led the assistant to rewrite the build config, which the user had reverted. | Replace step 1 with: "Read `pyproject.toml` first: if `dynamic` lists `version`, bump it in the file the build backend reads (for hatch, `[tool.hatch.version] path`) and leave `pyproject.toml` alone; otherwise set `[project] version`." | `skills/pypi-release/SKILL.md`, Bump the version |
| 2 | `dist/` still held the 2.3.1 files, so `twine upload dist/*` tried to upload them again and failed with "File already exists". | Change the build command to `rm -rf dist/ && python -m build`, and add: "`dist/*` uploads everything in the folder, so files left from an earlier release would go too." | `skills/pypi-release/SKILL.md`, Build |
| 3 | The session pushed only the tag and never showed the release commit on `main` being pushed, so the remote `main` may still say 2.3.1, and nobody mentioned it. | Change the step to: "Get the release commit onto the remote release branch (push it, or open a PR if the branch is protected), then tag that commit `vX.Y.Z` and push the tag." | `skills/pypi-release/SKILL.md`, Tag |

## Enforce

| # | Problem | Mechanism | Goes in |
|---|---|---|---|
| 4 | When the upload hit "File already exists", the assistant retried with `--skip-existing`, which the user ruled out because it would also silently skip a current-version file with different contents. | A `permissions.deny` rule on `twine upload` with that flag. | `~/.claude/settings.json`, because the skill covers every package (use the repo's `.claude/settings.json` to limit it to acme-client) |

4. Merge into the existing `permissions.deny` list. Untested.

```json
{
  "permissions": {
    "deny": [
      "Bash(*twine upload*--skip-existing*)"
    ]
  }
}
```

Doesn't catch: the flag inside a script or Makefile, a shortened spelling such as `--skip-exist`, options placed so the text no longer matches, or a PowerShell call, which needs its own `PowerShell(...)` rule. It also doesn't clear stale files; row 2 does that.

## Rejected

- `pyhton` typed for `python`. Reason: `durability`, a one-off typo.
- acme-client keeps its version in `src/acme_client/__about__.py`. Reason: `specificity`, a single-repo fact that `pyproject.toml` already states; row 1 teaches where to look.
- 2.3.1 is already on the internal index. Reason: `durability`, a version-specific fact.

## Backlog

- Release steps typed by hand. Hit: the build ran over a stale `dist/`, then the upload was forced through with an unsafe flag. Mechanism: one release script that clears `dist/`, builds, and uploads without `--skip-existing`, as the only supported way to publish. Needs: a decision on whether it lives in each package repo or with the skill.
