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
    """Dollars for one request, each kind of token at its own price. What was sent and neither came from the cache nor
    went into it is plain input."""
    price, count = PRICES[request["model"]], {kind: int(request[kind]) for kind in KINDS}
    plain = int(request["sent"]) - sum(count[kind] for kind in KINDS[:3])
    into = sum(count[kind] * price[kind] for kind in KINDS[1:3])
    return {"$plain": plain * price["input"] / 1e6, "$cached": count["cached"] * price["cached"] / 1e6,
            "$into_cache": into / 1e6, "$written": count["written"] * price["written"] / 1e6}


def load():
    paid = defaultdict(lambda: defaultdict(float))
    for request in read("requests"):
        for kind, dollars in cost(request).items():
            paid[request["run"], request["trial"]][kind] += dollars
    runs = defaultdict(list)
    for row in read("trials"):
        numbers = {key: int(row[key]) for key in ("requests", "sent", "cached", "written", "passed")}
        numbers["into_cache"] = int(row["cache_write_5m"]) + int(row["cache_write_1h"])
        numbers["plain"] = numbers["sent"] - numbers["cached"] - numbers["into_cache"]
        dollars = paid[row["run"], row["trial"]]
        numbers |= {"task": row["task"], "declined": row["declined"] == "1", "cost": sum(dollars.values())} | dollars
        runs[row["run"]].append(numbers)
    return runs


def mean(rows, key):
    return sum(row[key] for row in rows) / len(rows)


def every_time(rows):
    """The tasks passed on every try, of all tasks. With one try at each task it says nothing new."""
    tasks = defaultdict(list)
    for row in rows:
        tasks[row["task"]].append(row["passed"])
    return f"{sum(map(all, tasks.values()))} of {len(tasks)}" if len(rows) > len(tasks) else "–"


def table(runs):
    counted = {row["run"]: [row for row in runs[row["run"]] if not row["declined"]] for row in RUNS}
    print("| Run | Passed | Tasks passed on every try | Requests | Tokens sent | From the cache | Into the cache | Not cached | Tokens written | Cost |")
    print("| --- |" + " ---: |" * 9)
    for run, rows in counted.items():
        into = f"{mean(rows, 'into_cache'):,.0f}" if mean(rows, "into_cache") else "–"
        print(f"| `{run}` | {sum(row['passed'] for row in rows)} of {len(rows)} | {every_time(rows)} | {mean(rows, 'requests'):.1f}"
              f" | {mean(rows, 'sent'):,.0f} | {mean(rows, 'cached'):,.0f} | {into} | {mean(rows, 'plain'):,.0f}"
              f" | {mean(rows, 'written'):,.0f} | ${mean(rows, 'cost'):.4f} |")
    print("\n| Run | From the cache | Into the cache | Not cached | Written | Cost |")
    print("| --- |" + " ---: |" * 5)
    for run, rows in counted.items():
        parts = (mean(rows, kind) for kind in ("$cached", "$into_cache", "$plain", "$written", "cost"))
        print(f"| `{run}` | " + " | ".join(f"${part:.4f}" if part else "–" for part in parts) + " |")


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
    for key in ("sent", "cached", "written", "requests", "cost"):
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
