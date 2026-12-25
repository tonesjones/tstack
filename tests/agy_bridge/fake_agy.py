#!/usr/bin/env python3
"""Stand-in for the Antigravity CLI. Records each model call to $FAKE_AGY_CALLS.

The output shapes were recorded from agy 1.6.4 on 2026-12-24: the usage report, the init, step_update and
result events of a successful run, the quota error, an empty answer marked SUCCESS with denied_actions, and
the transcript that agy keeps under the home directory.
In FAKE_AGY_TEXT, {cwd} and {native} stand for the working directory with forward or native slashes.
"""
import json
import os
import sys
import time
from pathlib import Path

argv = sys.argv[1:]
mode = os.environ.get("FAKE_AGY_MODE", "ok")

if argv == ["--version"]:
    print("0.0.0-fake")
    sys.exit(0)
if argv == ["login", "--status"]:
    if mode == "signed-out":
        sys.exit(1)
    print("Signed in as someone@example.com (Google OAuth).")
    sys.exit(0)
if argv[:1] == ["usage"]:
    if mode == "usage-unknown":
        print("something new")
        sys.exit(0)
    left = 0 if mode == "no-quota" else 0.8
    bucket = {"id": "gemini-weekly", "window": "weekly", "remaining_fraction": left,
              "reset_time": "2026-12-27T01:49:38Z"}
    print(json.dumps({"status": "SUCCESS", "command": {"name": "usage", "data": {
        "groups": [{"name": "Gemini Models", "buckets": [bucket]}]}}}))
    sys.exit(0)

if "--input-format" not in argv or "--dangerously-skip-permissions" in argv:
    sys.exit("unexpected arguments")
message = json.loads(sys.stdin.read())
seen = {p.relative_to(".").as_posix(): p.read_text(encoding="utf-8", errors="replace")
        for p in Path(".").rglob("*") if p.is_file()}
with open(os.environ["FAKE_AGY_CALLS"], "a", encoding="utf-8") as f:
    f.write(json.dumps({"argv": argv, "cwd": os.getcwd(), "files": seen,
                        "prompt": message["message"]["content"]}) + "\n")


def emit(event, **body):
    line = {"event": event, "conversation_id": "fake-conversation", event: body}
    sys.stdout.buffer.write((json.dumps(line, ensure_ascii=False) + "\n").encode())
    sys.stdout.flush()


def finish(status="SUCCESS", response="", code=0, **extra):
    emit("result", status=status, response=response, usage={"total_tokens": 12639}, **extra)
    sys.exit(code)


if mode != "no-transcript":
    logs = Path.home() / ".gemini/antigravity-cli/brain/fake-conversation/.system_generated/logs"
    logs.mkdir(parents=True, exist_ok=True)
    rows = [{"source": "USER_EXPLICIT", "type": "USER_INPUT", "content": "gemini-not-this-one"}]
    rows += [{"source": "MODEL", "type": "PLANNER_RESPONSE", "model": m}
             for m in ("gemini-helium-high", "gemini-helium-high", "gemini-other-low")]
    (logs / "transcript_full.jsonl").write_text("\n".join(map(json.dumps, rows)) + "\nnot json\n", encoding="utf-8")

emit("init", cwd=os.getcwd(), tools=["read_file"], permission_mode="request-review")
if mode == "hang":
    time.sleep(60)
for state in ("ACTIVE", "DONE"):
    emit("step_update", step_index=2, state=state, step_type="tool", tool_name="read_file")
if mode == "denied":
    finish(denied_actions=[{"action": "command", "display_name": "Bash"}])
if mode == "denied-partial":
    finish(response="I'll inspect the workspace first.\n",
           denied_actions=[{"action": "command", "display_name": "Bash"}])
if mode == "empty":
    finish()
if mode == "quota-mid-run":
    print('AGY_ERROR: {"status":"RESOURCE_EXHAUSTED","error_code":429,"retryable":true}', file=sys.stderr)
    finish("ERROR", error="Individual quota reached. Resets in 56h17m30s.", code=3)
if mode == "error":
    finish("ERROR", error="unknown model", code=1)
if mode == "error-exit-4":
    finish("ERROR", error="something else", code=4)
if mode == "odd-events":
    print(json.dumps({"event": "step_update", "step_update": ["new shape"]}), flush=True)
if mode == "edits":
    Path("app.py").write_text("changed by agy\n", encoding="utf-8")
text = os.environ.get("FAKE_AGY_TEXT", "app.py:2 high: wrong ✓")
finish(response=text.replace("{cwd}", Path.cwd().as_posix()).replace("{native}", os.getcwd()) + "\n")
