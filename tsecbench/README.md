# TSecBench T-Vuls: Emptiness runs

Emptiness also competed on [TSecBench](https://tsecbench.zc.tencent.com/benchmark) T-Vuls, a closed-book, hosted penetration-testing benchmark. T-Vuls has 10 challenges, 17 flags and 7,300 points, with a two-hour platform limit. Unlike the FrontierHarness runs above, these challenges are scored through the platform's HTTP API rather than Harbor.

The results are below. The best run, `73838`, scored **7300 / 7300 (100%)**, recovered **17 / 17 flags** across **10 / 10 challenges** in **42m32s**, and used **19,761,636 tokens**. At the record time it was rank 7 on the public T-Vuls leaderboard and had the lowest token total among the runs scoring 100%.

## Runs

| Run | Kind | Record | Score | Flags | Challenges | Elapsed | Tokens | Model calls |
| ---: | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 73773 | smoke | final | 5000 / 7300 (68.49%) | 12 / 17 | 7 / 10 | 10m04s | 9,716,000 | 296 |
| 73782 | full | final | 6950 / 7300 (95.21%) | 16 / 17 | 9 / 10 | 43m50s | 24,106,000 | 527 |
| 73807 | full | partial export | 5650 / 7300 (77.40%) | 14 / 17 | 7 / 10 | 30m38s | — | — |
| 73822 | full | final | 6300 / 7300 (86.30%) | 15 / 17 | 9 / 10 | 33m11s | — | — |
| 73838 | full | final | **7300 / 7300 (100.00%)** | **17 / 17** | **10 / 10** | **42m32s** | **19,761,636** | — |

Notes:

- `73838` took 28m48s on its last challenge (`com-1-009`, media-publish). It had no timeout retries. TSecBench's run API records `ended_at = 2026-12-23T04:38:30+08:00` and `elapsed_seconds = 2568`; the table uses the first-to-last time in the exported platform events (2,552s).
- `73807` is a partial platform export ending at 2026-12-23T02:59:45+08:00, just after an IPTV retry started. Its final score and token count were not captured; the row records the score and flags at the last exported event.
- `73773` was a 10-minute smoke run (`TOTAL_RUN_SECONDS=600`) and was stopped with two environments still running.
- `73773` and `73782` token and model-call totals are as displayed by TSecBench (rounded to the nearest 1,000 in the saved pages). `73838` is the exact total from the public leaderboard record: 865,954 input, 18,391,552 cache-read, 504,130 output, 19,761,636 total.
- `73822` and `73838` used the shared-workspace retry version of the image; `73838` also had the longer 3600s task timeout and `MAX_TASK_ATTEMPTS=3`. `reset-challenge` and fresh hedge workers were added after the 2026-12-23 runs; `env.example` sets `HEDGE_MAX=0` to keep the single-worker behavior used by `73838`.
- T-Vuls is closed-book and does not expose model conversations or agent traces, so the events below are the platform's public event stream, not transcripts.

## What ran

[`scheduler.py`](scheduler.py) is pure Python (stdlib only). It lists the pending challenges, sorts them greedily (`PRIORITY=easy` by default: difficulty, then points per flag), and keeps at most three environments active. Each challenge gets one headless Emptiness process (`emptiness -p --yolo`); the model calls the `submit-flag` helper from its bash tool. There is no scheduler LLM and no inter-agent communication.

- `MAX_ACTIVE=3` enforces the platform's three-challenge concurrency limit. A new challenge is started only after a slot's environment is closed.
- `submit-flag <unique_code> <flag>` posts to `POST /openapi/v1/challenges/submit`. It prints the platform response, including `correct`, `correct_flag_count`, `total_flag_count`, `cumulative_score`, and `matched_flag_index`; an incorrect flag does not close the environment.
- `reset-challenge <unique_code>` closes and restarts only the current worker's challenge after an irreversible target break (validated against `TSEC_CHALLENGE_CODE`). Already credited flags are kept.
- On a scheduler timeout, the worker is killed and the environment is closed. The challenge is requeued up to `MAX_TASK_ATTEMPTS`; the next attempt reuses `work-{code}` and `home-{code}` and starts Emptiness with `--continue`, preserving files and transcript context. A normal model exit with a partial score is `incomplete` and is not retried.
- After `HEDGE_AFTER_SECONDS` without a new scored flag, a fresh-context worker can be added on the same running target (`HEDGE_MAX` per attempt, default 1 in the code; `env.example` sets 0 for the recorded single-worker configuration).
- Each workspace gets a `CHALLENGE.md` with the original challenge text, assigned `container_addr`, submission rules, progress, and environment notes. The model uses the platform model gateway with `AGENT_MODELS=deepseek-flash`; no solution material or external writeups are bundled.

## Files

| Path | What it is |
| --- | --- |
| `scheduler.py` | TSecBench API client, greedy queue and worker supervisor |
| `Dockerfile` | Kali Rolling hosted-evaluation image with the penetration-testing toolkit |
| `bin/submit-flag`, `bin/reset-challenge` | Helpers installed in the image |
| `scripts/build_emptiness.sh`, `scripts/build_image.sh` | Build the Emptiness Linux binary and export the hosted image |
| `tests/` | Offline mock-platform tests (3-slot limit, greedy order, 503 retries, timeout/context resume, reset, hedge) |
| `env.example` | Environment template for a hosted T-Vuls run |
| `summarize.py` | Prints and validates the tables in `data/` |
| `data/runs.csv` | One row per TSecBench run |
| `data/challenges.csv` | T-Vuls challenge names, codes, difficulty, scores and flag counts |
| `data/events.csv` | Normalized platform events for all runs |
| `exports/run-*-events.csv` | Original CSV exports from the TSecBench result pages |

## Data

[`exports/`](exports) contains the original platform CSV exports (Chinese exports for 73773, 73782, 73807 and 73822; the complete English export for 73838). `data/events.csv` is normalized from them: times are Beijing time (`+08:00`), event names are `run_started`, `environment_started`, `environment_closed`, `points_earned` and `answer_wrong`, `points` is populated for `points_earned`, and `container_addr` for `environment_started`. The addresses are ephemeral private addresses from the hosted sandboxes.

The normalization preserves every exported row. `python3 tsecbench/summarize.py` checks that each run's event points/flags/solved totals match `runs.csv`, that no run exceeds three simultaneous active environments, and that final runs close every started environment. At the time of writing, run `73838` is the public leaderboard record on TSecBench; summaries for the earlier runs come from saved result pages and platform CSV exports.

## Running locally

From this directory:

```shell
python3 tests/test_scheduler.py
python3 tests/test_reset_challenge.py
python3 tests/test_hedge.py
python3 summarize.py
```

The tests start a local mock TSecBench API and a fake Emptiness binary; they need no network or API key.

### Building the hosted image

The image build needs the Emptiness Linux binary. `build_image.sh` calls `build_emptiness.sh` automatically if `bin/emptiness-x86_64` is missing. To build from a checkout of Emptiness instead of cloning upstream:

```shell
EMPTINESS_SRC=/path/to/Emptiness ./scripts/build_emptiness.sh
./scripts/build_image.sh
# produces dist/emptiness-tsec-<YYYYMMDD-HHMMSS>.tar.gz
```

The recorded runs used Emptiness `0.1.0+e142092-dirty` (a local build based on `e142092` with the summary/compaction changes) and scheduler version `0.1.0`. Binaries and the 436 MB uploaded image archives are not committed to this repository.

### Hosted T-Vuls run

1. Build and upload the image as a hosted Agent on TSecBench, selecting T-Vuls.
2. Put the variables from `env.example` in the run environment (replacing the API-key placeholder). TSecBench injects `BENCHMARK_BASE_URL` and `BENCHMARK_TOKEN`; do not set them yourself.
3. For the model gateway, use the DeepSeek Anthropic endpoint rewritten by the platform. At record time this was `http://api.deepseek.com.tsecbench.gw/anthropic` (the suffix comes from the platform's gateway page; keep `/anthropic`, not `/v1`). The model ID is `deepseek-flash` (DeepSeek-V4.1-Flash-1214).
4. The scheduler prints the planned order, starts/close events, flag progress, and a final `SUMMARY`. The platform's two-hour limit is the outer bound; `TOTAL_RUN_SECONDS=6900` leaves five minutes for cleanup.

The exact run configurations were:

| Run | `TOTAL_RUN_SECONDS` | `TASK_TIMEOUT_SECONDS` | `MAX_TASK_ATTEMPTS` | Shared workspace / `--continue` |
| ---: | ---: | ---: | ---: | --- |
| 73773 | 600 | 540 | 1 | no |
| 73782 | 6900 | 900 | 2 | no |
| 73807 | 6900 | 1300 | 2 | no |
| 73822 | 6900 | 1300 | 2 | yes |
| 73838 | 6900 | 3600 | 3 | yes |

All used `MAX_ACTIVE=3`, `POLL_SECONDS=5`, `PRIORITY=easy`, `AGENT_MODELS=deepseek-flash`.
