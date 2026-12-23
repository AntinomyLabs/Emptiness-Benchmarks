#!/usr/bin/env python3
"""End-to-end test: a stuck challenge spawns a fresh-workspace hedge worker."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tests"))
from mock_platform import TOKEN, start_server  # noqa: E402

FAKE = r'''#!/usr/bin/env python3
import json, os, re, subprocess, sys, time
args = sys.argv[1:]
if "--version" in args:
    print("emptiness 0.1.0-hedge-test")
    sys.exit(0)
prompt = sys.stdin.read()
m = re.search(r"\[Challenge ([^ |]+) \|", prompt)
code = m.group(1) if m else "unknown"
record = {
    "code": code,
    "cwd": os.getcwd(),
    "home": os.environ.get("EMPTINESS_HOME", ""),
    "continue": "--continue" in args,
    "hedge_prompt": "Fresh parallel attempt (hedge" in prompt,
}
with open(os.environ["HEDGE_TRACE_FILE"], "a", encoding="utf-8") as fh:
    fh.write(json.dumps(record) + "\n")
if "hedge" in os.path.basename(os.getcwd()):
    subprocess.run(["submit-flag", code, f"flag-{code}-1"], env=os.environ, check=False)
    time.sleep(0.1)
    sys.exit(0)
time.sleep(60)
'''


def main() -> int:
    server, platform = start_server()
    # Keep only one challenge so the hedge test finishes quickly.
    platform.challenges = {"t-easy": platform.challenges["t-easy"]}
    platform.credited = {"t-easy": set()}
    platform.fail_start_once.clear()
    platform.fail_close_once.clear()
    port = server.server_address[1]

    with tempfile.TemporaryDirectory(prefix="tsec-hedge-test-") as tmp:
        tmp_path = Path(tmp)
        fake = tmp_path / "fake_emptiness.py"
        fake.write_text(FAKE, encoding="utf-8")
        fake.chmod(0o755)
        trace = tmp_path / "hedge.jsonl"
        env = os.environ.copy()
        env.update({
            "BENCHMARK_BASE_URL": f"http://127.0.0.1:{port}",
            "BENCHMARK_TOKEN": TOKEN,
            "EMPTINESS_BIN": str(fake),
            "EMPTINESS_SERVER_URL": "http://127.0.0.1:9",
            "EMPTINESS_SERVER_API_KEY": "test-key",
            "AGENT_MODELS": "deepseek-flash",
            "MAX_ACTIVE": "1",
            "TASK_TIMEOUT_SECONDS": "25",
            "TOTAL_RUN_SECONDS": "30",
            "POLL_SECONDS": "0.2",
            "MAX_TASK_ATTEMPTS": "2",
            "MIN_TASK_SECONDS": "10",
            "HEDGE_AFTER_SECONDS": "1",
            "HEDGE_MAX": "1",
            "LOG_DIR": str(tmp_path / "logs"),
            "WORK_DIR": str(tmp_path / "work"),
            "HEDGE_TRACE_FILE": str(trace),
        })
        proc = subprocess.run(
            [sys.executable, str(ROOT / "scheduler.py")],
            env=env,
            capture_output=True,
            text=True,
            timeout=30,
        )
        if proc.returncode != 0:
            print(proc.stdout)
            print(proc.stderr, file=sys.stderr)
        assert proc.returncode == 0, f"scheduler exit {proc.returncode}"
        rows = [json.loads(line) for line in trace.read_text().splitlines()]
        if len(rows) != 2:
            print(proc.stdout)
            print(proc.stderr, file=sys.stderr)
        assert len(rows) == 2, rows
        primary = next(r for r in rows if not r["hedge_prompt"])
        hedge = next(r for r in rows if r["hedge_prompt"])
        assert "hedge" not in os.path.basename(primary["cwd"]), primary
        assert "hedge" in os.path.basename(hedge["cwd"]), hedge
        assert primary["cwd"] != hedge["cwd"] and primary["home"] != hedge["home"], rows
        assert primary["continue"] is False and hedge["continue"] is False, rows
        assert platform.credited["t-easy"] == {0}, platform.credited
        assert platform.max_active == 1 and platform.limit_rejections == 0, (platform.max_active, platform.limit_rejections)
        assert not platform.active, platform.active
        assert "spawning fresh hedge worker #1" in proc.stdout, proc.stdout
        print("OK: after 1s without progress, a fresh-workspace hedge worker was spawned, solved the flag, and all workers were cleaned up.")
    server.shutdown()
    return 0


if __name__ == "__main__":
    sys.exit(main())
