#!/usr/bin/env python3
"""Test the reset-challenge helper against the local mock TSecBench API."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tests"))
from mock_platform import TOKEN, start_server  # noqa: E402


def post(port: int, path: str, code: str) -> dict:
    req = urllib.request.Request(
        f"http://127.0.0.1:{port}/openapi/v1{path}?unique_code={code}",
        headers={"BENCHMARK_TOKEN": TOKEN},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=10) as resp:
        return json.loads(resp.read().decode("utf-8"))


def run_reset(port: int, arg: str, current: str | None = "t-easy") -> subprocess.CompletedProcess:
    env = os.environ.copy()
    env.update({
        "BENCHMARK_BASE_URL": f"http://127.0.0.1:{port}",
        "BENCHMARK_TOKEN": TOKEN,
    })
    if current is None:
        env.pop("TSEC_CHALLENGE_CODE", None)
    else:
        env["TSEC_CHALLENGE_CODE"] = current
    return subprocess.run(
        [sys.executable, str(ROOT / "bin" / "reset-challenge"), arg],
        env=env,
        capture_output=True,
        text=True,
        timeout=20,
    )


def main() -> int:
    server, platform = start_server()
    port = server.server_address[1]
    platform.fail_start_once.clear()

    started = post(port, "/challenges/start", "t-easy")
    assert started["unique_code"] == "t-easy" and started["container_addr"], started
    platform.credited["t-easy"].add(0)

    # Another challenge's code must be rejected without touching the platform.
    events_before = len(platform.events)
    bad = run_reset(port, "t-ad")
    assert bad.returncode == 2 and "only allowed for the current challenge" in bad.stderr, (bad.stdout, bad.stderr)
    assert len(platform.events) == events_before, platform.events

    # Missing the scheduler-provided code marker must also be rejected.
    missing = run_reset(port, "t-easy", current=None)
    assert missing.returncode == 2 and "TSEC_CHALLENGE_CODE is not set" in missing.stderr, missing.stderr

    # Transient close/start 503 responses are retried; reset returns the new address list.
    platform.fail_close_once = {"t-easy"}
    platform.fail_start_once = {"t-easy"}
    reset = run_reset(port, "t-easy")
    assert reset.returncode == 0, (reset.stdout, reset.stderr)
    out = json.loads(reset.stdout)
    assert out["reset"] is True and out["unique_code"] == "t-easy" and out["container_addr"], out
    assert platform.close_failures == 1 and platform.start_failures == 1, (platform.close_failures, platform.start_failures)
    tail = [(e["type"], e["code"]) for e in platform.events[events_before:]]
    assert ("close", "t-easy") in tail and ("launch", "t-easy") in tail, tail
    assert tail.index(("close", "t-easy")) < tail.index(("launch", "t-easy")), tail
    assert "t-easy" in platform.active, platform.active
    assert platform.credited["t-easy"] == {0}, platform.credited["t-easy"]

    server.shutdown()
    print("OK: reset-challenge validates the current challenge, retries transient 503s, and recreates only that target.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
