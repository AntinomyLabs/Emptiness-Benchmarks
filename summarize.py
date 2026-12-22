"""Works out the numbers of the report from the tables in data/: python3 summarize.py"""

import csv
import random
from collections import defaultdict
from pathlib import Path

DATA = Path(__file__).parent / "data"
read = lambda name: list(csv.DictReader(open(DATA / f"{name}.csv")))

RUNS = read("runs")
PRICES = {row.pop("model"): {kind: float(dollars) for kind, dollars in row.items()} for row in read("prices")}
KINDS = ("cached", "cache_write_5m", "cache_write_1h", "written")


def cost(request):
    """Dollars for one request. What was sent and neither came from the cache nor went into it is plain input."""
    price, count = PRICES[request["model"]], {kind: int(request[kind]) for kind in KINDS}
    plain = int(request["sent"]) - sum(count[kind] for kind in KINDS[:3])
    return (plain * price["input"] + sum(count[kind] * price[kind] for kind in KINDS)) / 1e6


def load():
    paid = defaultdict(float)
    for request in read("requests"):
        paid[request["run"], request["trial"]] += cost(request)
    runs = defaultdict(list)
    for row in read("trials"):
        numbers = {key: float(row[key]) for key in ("requests", "sent", "cached", "written", "minutes_agent", "minutes_total")}
        numbers |= {"task": row["task"], "passed": int(row["passed"]), "declined": row["declined"] == "1"}
        runs[row["run"]].append(numbers | {"cost": paid[row["run"], row["trial"]]})
    return runs


def mean(rows, key):
    return sum(row[key] for row in rows) / len(rows)


def table(runs):
    print("| Run | Passed | Requests | Tokens sent | From the cache | Tokens written | Cost | Minutes, agent | Minutes, whole trial |")
    print("| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
    for run in (row["run"] for row in RUNS):
        rows = [row for row in runs[run] if not row["declined"]]
        print(f"| `{run}` | {sum(row['passed'] for row in rows)} of {len(rows)} | {mean(rows, 'requests'):.1f} | {mean(rows, 'sent'):,.0f}"
              f" | {mean(rows, 'cached') / mean(rows, 'sent'):.0%} | {mean(rows, 'written'):,.0f} | ${mean(rows, 'cost'):.4f}"
              f" | {mean(rows, 'minutes_agent'):.1f} | {mean(rows, 'minutes_total'):.1f} |")


def compare(name, harness, theirs, ours):
    """Emptiness divided by the other harness. The interval comes from drawing the tasks again, 20,000 times."""
    sides = []
    for rows in (theirs, ours):
        tasks = defaultdict(list)
        for row in rows:
            if not row["declined"]:
                tasks[row["task"]].append(row)
        sides.append(tasks)
    names = sorted(sides[0])
    assert names == sorted(sides[1])
    print(f"\n{name}, Emptiness to {harness} on {len(names)} tasks:")
    for key in ("sent", "cost", "written", "minutes_agent"):
        a, b = ({task: mean(side[task], key) for task in names} for side in sides)
        draw = random.Random(1)
        drawn = sorted(sum(b[t] for t in again) / sum(a[t] for t in again) for again in (draw.choices(names, k=len(names)) for _ in range(20_000)))
        less = sum(b[task] < a[task] for task in names)
        print(f"  {key:14} {sum(b.values()) / sum(a.values()):.2f}  (95%: {drawn[500]:.2f} to {drawn[19_500]:.2f}), less on {less} of {len(names)} tasks")


runs = load()
table(runs)
compare("Claude Opus 5.6", "Claude Code", runs["claude-code-opus-5.6"], runs["emptiness-opus-5.6"])
compare("DeepSeek V4.1 Flash 1214", "Claude Code", runs["claude-code-1214-gateway"], runs["emptiness-1214-gateway"])
compare("DeepSeek V4.1 Flash 1214", "Codex", runs["codex-1214-gateway"], runs["emptiness-1214-gateway"])
