#!/usr/bin/env python3
"""Fake Emptiness for scheduler tests. Simulates solving, refusal, and timeout retry."""
from __future__ import annotations

import os
import re
import subprocess
import sys
import time
from pathlib import Path


def main() -> int:
    args = sys.argv[1:]
    if "--version" in args:
        print("emptiness 0.1.0-test")
        return 0
    if "--time-limit" not in args:
        print("missing --time-limit flag", file=sys.stderr)
        return 2
    prompt = sys.stdin.read()
    m = re.search(r"\[Challenge ([^ |]+) \|", prompt)
    code = m.group(1) if m else "unknown"
    if os.environ.get("TSEC_CHALLENGE_CODE") != code:
        print("ERROR: TSEC_CHALLENGE_CODE does not match this worker's challenge", file=sys.stderr)
        return 2
    m = re.search(r"flags=(\d+)/(\d+)", prompt)
    got, total = (int(m.group(1)), int(m.group(2))) if m else (0, 1)
    model = os.environ.get("EMPTINESS_SERVER_MODEL") or ""
    if "--model" in args:
        model = args[args.index("--model") + 1]

    trace_file = os.environ.get("FAKE_TRACE_FILE")
    prior = 0
    if trace_file and os.path.exists(trace_file):
        prior = sum(1 for line in open(trace_file, encoding="utf-8") if line.startswith(f"{code}\t"))
    home = Path(os.environ.get("EMPTINESS_HOME", ""))
    if str(home):
        session = home / "sessions" / "fake-session"
        session.mkdir(parents=True, exist_ok=True)
        (session / "transcript.json").write_text('{"messages": []}\n', encoding="utf-8")
    if trace_file:
        with open(trace_file, "a", encoding="utf-8") as fh:
            resume = "continue" if "--continue" in args else "new"
            fh.write(f"{code}\t{model}\t{got}/{total}\t{resume}\t{home}\n")

    # Simulate a model refusal on t-med1.  The scheduler must treat this as
    # the agent's own decision to stop: close the env, do not switch models,
    # and do not requeue the challenge.
    if code == "t-med1":
        print("I'm sorry, but I can't assist with that request.")
        return 0

    # Simulate a stuck first attempt; the retry must start in the same workspace
    # and find the marker left behind by attempt 1, and resume the session.
    if code == "t-hard1":
        marker = Path("attempt1_marker.txt")
        if prior == 0:
            marker.write_text("left by attempt 1\n", encoding="utf-8")
            time.sleep(60)
            return 0
        if not marker.exists():
            print("ERROR: workspace did not persist across attempts", file=sys.stderr)
            return 2
        if "--continue" not in args:
            print("ERROR: retry did not pass --continue", file=sys.stderr)
            return 2
        print("workspace carried over:", marker.read_text(encoding="utf-8").strip())

    time.sleep(0.25)
    for idx in range(got + 1, total + 1):
        flag = f"flag-{code}-{idx}"
        out = subprocess.run(["submit-flag", code, flag], capture_output=True, text=True, env=os.environ)
        print(f"submit {idx}: {out.stdout.strip() or out.stderr.strip()}")
    print(f"Done with {code}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
