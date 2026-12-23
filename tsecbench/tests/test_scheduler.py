#!/usr/bin/env python3
"""End-to-end test: local mock TSecBench + fake Emptiness."""
from __future__ import annotations

import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tests"))
from mock_platform import TOKEN, start_server  # noqa: E402


def main() -> int:
    server, platform = start_server()
    port = server.server_address[1]
    with tempfile.TemporaryDirectory(prefix="tsec-emp-test-") as tmp:
        tmp_path = Path(tmp)
        trace = tmp_path / "trace.tsv"
        env = os.environ.copy()
        env.update({
            "BENCHMARK_BASE_URL": f"http://127.0.0.1:{port}",
            "BENCHMARK_TOKEN": TOKEN,
            "EMPTINESS_BIN": str(ROOT / "tests" / "fake_emptiness.py"),
            "EMPTINESS_SERVER_URL": "http://127.0.0.1:9",  # lets scheduler use EMPTINESS_SERVER_MODEL per attempt
            "EMPTINESS_SERVER_API_KEY": "test-key",
            "AGENT_MODELS": "model-a,model-b",
            "MAX_ACTIVE": "3",
            "TASK_TIMEOUT_SECONDS": "1",
            "TOTAL_RUN_SECONDS": "40",
            "POLL_SECONDS": "0.2",
            "MAX_TASK_ATTEMPTS": "2",
            "MIN_TASK_SECONDS": "10",
            "PRIORITY": "easy",
            "LOG_DIR": str(tmp_path / "logs"),
            "WORK_DIR": str(tmp_path / "work"),
            "FAKE_TRACE_FILE": str(trace),
        })
        proc = subprocess.run([sys.executable, str(ROOT / "scheduler.py")], env=env, capture_output=True, text=True, timeout=60)
        print(proc.stdout)
        if proc.stderr:
            print(proc.stderr, file=sys.stderr)
        assert proc.returncode == 0, f"scheduler exit {proc.returncode}"
        assert 2 <= platform.max_active <= 3, f"max active was {platform.max_active}, expected 2..3"
        assert platform.limit_rejections == 0, f"scheduler exceeded active limit {platform.limit_rejections} times"
        assert platform.start_failures == 1, f"expected one simulated start 503, got {platform.start_failures}"
        assert platform.close_failures == 1, f"expected one simulated close 503, got {platform.close_failures}"
        briefs = sorted((tmp_path / "work").glob("work-*/CHALLENGE.md"))
        assert briefs, "no CHALLENGE.md written into worker workspaces"
        for brief in briefs:
            text = brief.read_text()
            assert "Official Challenge Description:" in text and "submit-flag" in text, brief
            assert "correct_flag_count" in text and "total_flag_count" in text, brief
            assert "Kali GNU/Linux" in text and "Preinstalled tools:" in text, brief
            assert "Time budget" in text, brief
            assert "Target recovery:" in text and "reset-challenge " in text, brief
        hard1_briefs = list((tmp_path / "work").glob("work-t-hard1*/CHALLENGE.md"))
        assert len(hard1_briefs) == 1, f"retry must reuse one workspace: {hard1_briefs}"
        assert "Previous attempt:" in hard1_briefs[0].read_text(), hard1_briefs[0]
        # t-med1 simulates a refusal: it is expected to stay incomplete.
        assert len(platform.credited["t-med1"]) == 0
        for code, ch in platform.challenges.items():
            if code == "t-med1":
                continue
            assert len(platform.credited[code]) == ch["flag_count"], f"{code} not solved: {platform.credited[code]}"
        trace_lines = trace.read_text().splitlines()
        print("FAKE TRACE:")
        for line in trace_lines:
            print("  ", line)
        med1_lines = [line for line in trace_lines if line.startswith("t-med1\t")]
        assert len(med1_lines) == 1, f"refusal must not be retried: {med1_lines}"
        hard1_lines = [line for line in trace_lines if line.startswith("t-hard1\t")]
        assert len(hard1_lines) == 2, f"t-hard1 should be killed once and retried: {hard1_lines}"
        hard1_parts = [line.split("\t") for line in hard1_lines]
        assert hard1_parts[0][3] == "new" and hard1_parts[1][3] == "continue", hard1_parts
        assert hard1_parts[0][4] == hard1_parts[1][4] and hard1_parts[0][4], hard1_parts
        # The model pool is used round-robin; no refusal-based switching.
        models_used = {line.split("\t")[1] for line in trace_lines}
        assert {"model-a", "model-b"} <= models_used, f"round-robin models not used: {models_used}"
        med1_launches = sum(1 for e in platform.events if e["type"] == "launch" and e["code"] == "t-med1")
        assert med1_launches == 1, f"t-med1 launched {med1_launches} times (should be once)"
        # Priority: the greedy plan starts with easy tasks, then medium/hard.
        plan_codes = []
        for line in proc.stdout.splitlines():
            m = re.search(r"plan\s+\d+: (\S+) \|", line)
            if m:
                plan_codes.append(m.group(1))
        print("PLAN ORDER:", plan_codes)
        assert plan_codes[:2] == ["t-easy", "t-ad"], plan_codes
        print("OK: scheduler respects 3 slots, greedy priority, no refusal retry/switch, timeout retry in same workspace, and cleanup.")
    server.shutdown()
    return 0


if __name__ == "__main__":
    sys.exit(main())
