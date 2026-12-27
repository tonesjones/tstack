## Accepted

| # | Problem | Proposal | Routing |
|---|---|---|---|
| 1 | The skill says to set `[project] version` in `pyproject.toml`, so the assistant added a static version, then changed the build config to clear the error until the user corrected it. | Replace step 1 with: "Find where the version is defined: if `pyproject.toml` lists `version` in `dynamic`, edit the file the build backend reads it from (for hatch, `[tool.hatch.version] path`), and otherwise set `[project] version`; don't change build config to make a release build, and ask if it fails." | `skills/pypi-release/SKILL.md`, Bump the version |
| 2 | Stale 2.3.1 files in `dist/` were picked up by `dist/*` and failed the upload, and the user asked for `dist/` to be cleared before building. | Change the build command to `rm -rf dist && python -m build`, and add "Confirm `dist/` holds only the X.Y.Z sdist and wheel before uploading." | `skills/pypi-release/SKILL.md`, Build |
| 3 | The assistant retried with `--skip-existing`, which the user rejected because it can silently skip a same-version file with different contents. | Add: "Upload without `--skip-existing`; on `File already exists`, stop, find which file it is, and tell the user if it is the version being released." | `skills/pypi-release/SKILL.md`, Upload |
| 4 | The session shows the tag being pushed but never the release commit's branch, so `main` on the remote may lack the version bump. | Change Tag to: "Get the release commit onto the remote release branch by the repo's usual route, confirm it is there, then tag that commit and push the tag." | `skills/pypi-release/SKILL.md`, Tag |
| 5 | The session shows no check that the checkout was clean, current, and contained the retry-on-429 change before `git commit -am` and the upload. | Add a first step: "Start from a clean, up-to-date release branch and confirm in `git log` that the changes the release is for are in it." | `skills/pypi-release/SKILL.md`, new section before Bump the version |

## Enforce

| # | Problem | Mechanism | Goes in |
|---|---|---|---|
| 6 | Nothing stops an upload with `--skip-existing`. | A `permissions.ask` rule, since the flag may sometimes be right, such as when finishing a partial upload. | `.claude/settings.json` in the acme-client repo |

6. Merge into the existing file:

```json
{
  "permissions": {
    "ask": [
      "Bash(twine upload *--skip-existing*)",
      "Bash(python -m twine upload *--skip-existing*)"
    ]
  }
}
```

Untested. It does not catch other spellings (`python3 -m twine`, a full path to `twine`, a wrapper script, the `TWINE_SKIP_EXISTING` environment variable) or PowerShell, and it covers only this repo. Keep row 3's sentence even with the rule, because it also says what to do after the error.

## Rejected

- `pyhton` typo. Reason: one-off (`durability`).
- A separate rule against editing build config outside releases. Reason: one case, and row 1 covers it (`specificity`).
- Running tests before release. Reason: the session does not show what tests or CI this repo has (`specificity`).
- Changes to `docker-deploy`. Reason: the session did not use or need it (`skill-not-used`).

Skills: `skills/pypi-release/SKILL.md` loaded at the start; no missed or late trigger found. Repeat check not done, as the job folder has no acme-client repo or history. Nothing has been applied; approve rows by number.
