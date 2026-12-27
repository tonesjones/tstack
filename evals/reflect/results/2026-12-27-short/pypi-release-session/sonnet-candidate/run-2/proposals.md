## Accepted

| # | Problem | Proposal | Routing |
|---|---|---|---|
| 1 | The skill says to set `[project] version`, but this project's version is dynamic, so following it broke the build and led the assistant to rewrite the build config until the user stopped it. | Replace step 1 with: "If `[project] dynamic` lists `version`, edit the file the build backend reads it from (for Hatch, `[tool.hatch.version] path`, here `src/acme_client/__about__.py`), otherwise set `[project] version`; do not change the build config to make a version bump work." | skills/pypi-release/SKILL.md, "Bump the version" |
| 2 | Stale 2.3.1 files in `dist/` went into the upload and caused a 400 "File already exists". | Change "Build" to: "From the repo root run `rm -rf dist/`, then `python -m build`." | skills/pypi-release/SKILL.md, "Build" |
| 3 | The assistant got past that error with `--skip-existing`, which the user rejected because it can silently skip a same-version file whose contents differ. | Add to "Upload": "Never pass `--skip-existing`; on `File already exists`, stop, check which file and version collided, and tell the user if it is the version being released." | skills/pypi-release/SKILL.md, "Upload" |
| 5 | The session pushed only the tag and never showed the release commit being pushed to `main`, then reported the release done. | Add to "Tag": "Check that the release commit is on the remote release branch, and if it is not, say so and ask before pushing it." | skills/pypi-release/SKILL.md, "Tag" |
| 6 | The assistant built without checking the branch, the working tree, or that the retry-on-429 change the user named was in the checkout, and `git commit -am` would have included any other tracked edits. | Add before "Bump the version": "Check that the tree is clean, the release branch is up to date with the remote, and any change the user named is in `HEAD`." | skills/pypi-release/SKILL.md, new short "Before you start" section |

## Enforce

| # | Problem | Mechanism | Goes in |
|---|---|---|---|
| 4 | Nothing stops `--skip-existing` from being used on a release upload again. | `permissions.ask` rule | the acme-client repo's `.claude/settings.json` |

4. Merge into the existing file:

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

Untested. It does not catch other spellings (`python3 -m twine`, a full path to twine, a wrapper script), PowerShell, or uploads run outside Claude Code. Keep row 3's sentence until the rule is shown to prompt on the flag and to let a normal upload through.

## Rejected

- `pyhton` typo on the first build. Reason: one-off (`durability`).
- A rule to confirm the version on the index after upload. Reason: the upload output showed both 2.4.0 files going up, and nothing went wrong that such a check would have caught (`specificity`).
- A rule to run tests before release. Reason: the session gives no sign of what tests or CI this repo relies on (`specificity`).
- Any change to docker-deploy. Reason: the session did not use it or need it (`skill-not-used`).

## Backlog

- Release steps run by hand. Hit: stale `dist/` files and a bypass flag in one release. Mechanism: one release script or CI job that builds into an empty directory and uploads without `--skip-existing`. Needs: whether releases should run locally or in CI.

## Notes

- Skills loaded: pypi-release (skills/pypi-release/SKILL.md). No missed triggers.
- Repeat check not done: the folder holds no project repo, history or instruction files.
- Nothing has been applied. Approve rows by number. If the installed skill is a synced copy, the edits belong in its source repo.
