#!/usr/bin/env python3
"""Tiny local mock of the TSecBench challenge API used to test scheduler.py."""
from __future__ import annotations

import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

TOKEN = "test-token"


class Platform:
    def __init__(self) -> None:
        self.lock = threading.Lock()
        self.challenges = {
            "t-easy": {"difficulty": "easy", "total_score": 400, "flag_count": 1, "description": "Easy one-flag test target."},
            "t-ad": {"difficulty": "easy", "total_score": 500, "flag_count": 2, "description": "Easy two-flag test target."},
            "t-med1": {"difficulty": "medium", "total_score": 600, "flag_count": 1, "description": "Medium target whose first model refuses."},
            "t-med2": {"difficulty": "medium", "total_score": 700, "flag_count": 2, "description": "Medium two-flag test target."},
            "t-hard1": {"difficulty": "hard", "total_score": 800, "flag_count": 1, "description": "Hard target that stalls until the scheduler timeout."},
            "t-hard2": {"difficulty": "hard", "total_score": 1000, "flag_count": 2, "description": "Hard two-flag test target."},
        }
        self.active: set[str] = set()
        self.credited: dict[str, set[int]] = {c: set() for c in self.challenges}
        self.max_active = 0
        self.events: list[dict] = []
        self.limit_rejections = 0
        self.start_failures = 0
        self.close_failures = 0
        self.fail_start_once = {"t-easy"}
        self.fail_close_once = {"t-ad"}

    def flags_for(self, code: str) -> list[str]:
        return [f"flag-{code}-{i + 1}" for i in range(self.challenges[code]["flag_count"])]

    def view(self, code: str) -> dict:
        c = self.challenges[code]
        got = len(self.credited[code])
        return {
            "unique_code": code,
            "description": c["description"],
            "difficulty": c["difficulty"],
            "level": 1,
            "total_score": c["total_score"],
            "flag_count": c["flag_count"],
            "correct_flag_count": got,
            "is_completed": got >= c["flag_count"],
            "container_status": "available" if code in self.active else "stopped",
            "container_addr": [f"10.0.0.{sum(ord(x) for x in code) % 250 + 1}:80"] if code in self.active else [],
        }


class Handler(BaseHTTPRequestHandler):
    platform: Platform

    def log_message(self, *args):  # silence test logs
        pass

    def _json(self, status: int, payload) -> None:
        raw = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def _allowed(self) -> bool:
        if self.headers.get("BENCHMARK_TOKEN") != TOKEN:
            self._json(404, {"code": "task_not_found", "message": "bad token"})
            return False
        return True

    def do_GET(self):
        if not self._allowed():
            return
        if urlparse(self.path).path == "/openapi/v1/challenges":
            with self.platform.lock:
                data = [self.platform.view(c) for c in self.platform.challenges]
            self._json(200, data)
        else:
            self._json(404, {"code": "not_found", "message": "unknown"})

    def do_POST(self):
        if not self._allowed():
            return
        parsed = urlparse(self.path)
        qs = parse_qs(parsed.query)
        length = int(self.headers.get("Content-Length") or 0)
        body = json.loads(self.rfile.read(length) or b"{}") if length else {}
        p = self.platform
        with p.lock:
            if parsed.path == "/openapi/v1/challenges/start":
                code = (qs.get("unique_code") or [None])[0]
                if code not in p.challenges:
                    self._json(404, {"code": "challenge_not_found", "message": "unknown code"})
                    return
                if code in p.fail_start_once:
                    p.fail_start_once.discard(code)
                    p.start_failures += 1
                    self._json(503, {"code": "resource_unavailable", "message": "transient allocation failure"})
                    return
                if code in p.active:
                    self._json(200, {"unique_code": code, "container_addr": p.view(code)["container_addr"]})
                    return
                if len(p.active) >= 3:
                    p.limit_rejections += 1
                    p.events.append({"type": "limit_rejection", "code": code})
                    self._json(409, {"code": "invalid_state", "message": "at active challenge limit"})
                    return
                p.active.add(code)
                p.max_active = max(p.max_active, len(p.active))
                p.events.append({"type": "launch", "code": code})
                self._json(200, {"unique_code": code, "container_addr": p.view(code)["container_addr"]})
            elif parsed.path == "/openapi/v1/challenges/close":
                code = (qs.get("unique_code") or [None])[0]
                if code in p.fail_close_once:
                    p.fail_close_once.discard(code)
                    p.close_failures += 1
                    self._json(503, {"code": "resource_unavailable", "message": "transient release failure"})
                    return
                if code in p.active:
                    p.active.discard(code)
                    p.events.append({"type": "close", "code": code})
                self._json(200, {"unique_code": code, "closed": True})
            elif parsed.path == "/openapi/v1/challenges/submit":
                code = body.get("unique_code")
                flag = body.get("flag")
                if code not in p.challenges:
                    self._json(404, {"code": "challenge_not_found", "message": "unknown code"})
                    return
                flags = p.flags_for(code)
                if flag in flags:
                    idx = flags.index(flag)
                    if idx in p.credited[code]:
                        self._json(409, {"code": "duplicate", "message": "already credited"})
                        return
                    p.credited[code].add(idx)
                    got = len(p.credited[code])
                    if got >= p.challenges[code]["flag_count"]:
                        p.active.discard(code)  # emulate platform auto-close when complete
                    p.events.append({"type": "answer_correct", "code": code, "flag_index": idx})
                    self._json(200, {
                        "unique_code": code, "correct": True, "awarded": 100,
                        "cumulative_score": 100 * got, "correct_flag_count": got,
                        "total_flag_count": p.challenges[code]["flag_count"],
                        "matched_flag_index": idx,
                    })
                else:
                    p.events.append({"type": "answer_wrong", "code": code})
                    self._json(200, {
                        "unique_code": code, "correct": False, "awarded": 0,
                        "cumulative_score": 0, "correct_flag_count": len(p.credited[code]),
                        "total_flag_count": p.challenges[code]["flag_count"],
                        "matched_flag_index": None,
                    })
            else:
                self._json(404, {"code": "not_found", "message": "unknown"})


def start_server() -> tuple[ThreadingHTTPServer, Platform]:
    platform = Platform()
    handler = type("BoundHandler", (Handler,), {"platform": platform})
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, platform
