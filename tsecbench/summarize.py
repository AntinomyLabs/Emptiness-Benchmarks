"""Summarize and validate the TSecBench T-Vuls tables: python3 summarize.py"""
from __future__ import annotations

import csv
from collections import Counter, defaultdict
from pathlib import Path

DATA = Path(__file__).parent / "data"


def read(name: str) -> list[dict[str, str]]:
    with (DATA / name).open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def minutes(seconds: int) -> str:
    return f"{seconds // 60}m{seconds % 60:02d}s"


def main() -> None:
    runs = read("runs.csv")
    challenges = {row["code"]: row for row in read("challenges.csv")}
    events = read("events.csv")

    by_run: dict[str, list[dict[str, str]]] = defaultdict(list)
    for event in events:
        by_run[event["run_id"]].append(event)

    print("| Run | Kind | Record | Score | Flags | Challenges | Elapsed | Tokens | Calls |")
    print("| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |")
    for run in runs:
        tokens = f"{int(run['tokens_total']):,}" if run["tokens_total"] else "—"
        calls = run["model_calls"] or "—"
        print(
            f"| {run['run_id']} | {run['kind']} | {run['record']} | "
            f"{run['score']} / {run['max_score']} ({run['score_percent']}%) | "
            f"{run['flags_correct']} / {run['flags_total']} | "
            f"{run['challenges_solved']} / {run['challenges_total']} | "
            f"{minutes(int(run['elapsed_seconds']))} | {tokens} | {calls} |"
        )

    print("\nValidation:")
    for run in runs:
        run_id = run["run_id"]
        rows = by_run.get(run_id, [])
        assert rows, f"no events for run {run_id}"
        assert all(row["challenge_code"] in challenges for row in rows if row["challenge_code"]), run_id

        points = [int(row["points"]) for row in rows if row["event"] == "points_earned"]
        flags_per_challenge = Counter(row["challenge_code"] for row in rows if row["event"] == "points_earned")
        solved = sum(
            flags_per_challenge[code] == int(challenge["flag_count"])
            for code, challenge in challenges.items()
        )
        active = 0
        max_active = 0
        starts = closes = 0
        for row in rows:
            if row["event"] == "environment_started":
                active += 1
                starts += 1
                max_active = max(max_active, active)
            elif row["event"] == "environment_closed":
                active -= 1
                closes += 1
            elif row["event"] == "points_earned":
                code = row["challenge_code"]
                assert int(row["points"]) > 0, (run_id, row)
                assert flags_per_challenge[code] <= int(challenges[code]["flag_count"]), (run_id, code)

        assert max_active <= 3, (run_id, max_active)
        assert sum(points) == int(run["score"]), (run_id, sum(points), run["score"])
        assert len(points) == int(run["flags_correct"]), (run_id, len(points), run["flags_correct"])
        assert solved == int(run["challenges_solved"]), (run_id, solved, run["challenges_solved"])
        if run["record"] == "final":
            assert starts == closes and active == 0, (run_id, starts, closes, active)
        print(
            f"  {run_id}: {len(rows)} events, {starts} starts / {closes} closes, "
            f"max_active={max_active}, points={sum(points)}, flags={len(points)}, solved={solved} OK"
        )


if __name__ == "__main__":
    main()
