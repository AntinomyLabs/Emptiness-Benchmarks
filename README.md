# Emptiness: benchmark data

The numbers behind our report, [Emptiness: a coding agent with one tool](https://antinomylabs.com/research/emptiness-technical-report). [Emptiness](https://github.com/AntinomyLabs/Emptiness) is a small coding agent that gives the model only `bash`. Here is what each of our full benchmark runs did, try by try and request by request, for Emptiness, and for Claude Code and Codex CLI with the same models.

The tasks are not ours. They are the 25 command-line tasks of the [FrontierHarness Arena](https://arena.frontierharness.org/) (`frontier-harness-eval/frontier-harness-eval-lite`), which come from Terminal-Bench. The runs are ours, and the Arena has not checked them.

## Results

Averages for one try at a task:

| Run | Passed | Requests | Tokens sent | From the cache | Tokens written | Cost | Minutes, agent | Minutes, whole trial |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `emptiness-opus-5.6` | 22 of 23 | 4.5 | 38,818 | 71% | 3,808 | $0.1375 | 1.5 | 1.9 |
| `claude-code-opus-5.6` | 20 of 23 | 4.4 | 109,585 | 88% | 3,407 | $0.1533 | 1.7 | 3.0 |
| `emptiness-1214-gateway` | 93 of 100 | 14.9 | 433,202 | 82% | 20,387 | $0.0249 | 4.6 | 5.1 |
| `claude-code-1214-gateway` | 88 of 100 | 16.4 | 622,342 | 83% | 19,198 | $0.0285 | 3.1 | 4.2 |
| `codex-1214-gateway` | 90 of 100 | 28.8 | 2,168,845 | 95% | 40,844 | $0.0467 | 6.5 | 9.1 |
| `emptiness-1214-direct` | 92 of 100 | 15.5 | 495,166 | 97% | 21,450 | $0.0165 | 4.2 | 5.0 |
| `emptiness-1017-gateway` | 88 of 100 | 28.0 | 1,359,290 | 93% | 40,275 | $0.0841 | 6.9 | 7.4 |
| `emptiness-1017-gateway-2` | 87 of 100 | 26.3 | 1,210,883 | 93% | 38,330 | $0.0787 | 6.9 | 7.4 |

1017 and 1214 are versions of DeepSeek V4.1 Flash.

What the comparisons show, and what they do not:

- **Tokens sent:** Emptiness sent 65% fewer than Claude Code with Claude Opus 5.6, and fewer on each of the 23 tasks. With DeepSeek it sent 30% fewer than Claude Code, and 80% fewer than Codex.
- **Tasks passed:** Emptiness passed the most with both models, but the gaps are small enough to be chance.
- **Cost:** 47% lower than Codex, which is more than chance. 10% and 13% lower than Claude Code, which could be chance.
- **Time:** Claude Code finished most tasks sooner than Emptiness, with either model. Codex took longer than Emptiness on average, because of a few long tasks. On 15 of the 25 it was the faster of the two.

We ran Codex with DeepSeek only.

`python3 summarize.py` works all of this out from the tables, with intervals. It needs nothing but Python.

## The data

| File | One row for each |
| --- | --- |
| [`data/runs.csv`](data/runs.csv) | run: harness and version, model, provider, effort, tries at each task |
| [`data/trials.csv`](data/trials.csv) | try at a task (648): passed or not, requests, tokens, minutes |
| [`data/requests.csv`](data/requests.csv) | request to a model (13,209): tokens sent, from the cache, written to the cache, and written by the model |
| [`data/prices.csv`](data/prices.csv) | model: dollars for a million tokens, as used for the costs above |

- `sent` is everything that went to the model, including what came from the cache (`cached`) and what was put into it (`cache_write_5m`, `cache_write_1h`).
- `minutes_agent` is the agent's own time. `minutes_total` adds setting up the container and checking the result.
- `error` is how Harbor names a try that did not end by itself. Such a try counts like any other.
- The version of Emptiness in `runs.csv` is a commit of its repository.
- DeepSeek is counted at its off-peak prices, whichever way the requests went, and Claude at Anthropic's list prices.

## The records of Harbor

[`harbor/`](harbor) has what [Harbor](https://docs.harborframework.com), the program that ran the tasks, wrote down about each run and each try:

| File | What it says |
| --- | --- |
| `config.json` | how the run was started: tasks, agent, model, effort, time limits |
| `lock.json` | the exact version of Harbor and the digest of each task |
| `result.json` | the grade, the tokens, when each step began and ended, and the error if there was one |

They show that the tasks were the same in all eight runs, down to the checksum, with Harbor's normal time limits and no automatic retries. The folders are laid out as Harbor makes them, so its viewer opens them:

```shell
uvx --python 3.12 --from harbor==0.30.0 harbor view harbor/claude-code-opus-5.6
```

We changed two things in them: our home folder is written `~`, and in five error messages the text of the task is replaced by `[the task]`. The costs in these files are those that each agent worked out itself, some at other prices than in `prices.csv`.

## Worth knowing

- **Declined tasks.** Anthropic's safety classifiers declined two tasks for Claude Opus 5.6: `vulnerable-secret` and `dna-insert`. Emptiness then handed them to older Claude models, which passed one of the two. They are marked `declined` in `trials.csv` and left out of the results. With them it is 23 of 25. Claude Code was not given these two.
- **Two runs with 1017.** The report uses the first. We had settled before it began that it would count. In the second, five tries ended at once on an error that a bug in Emptiness caused.
- **Emptiness changed between the runs.** Above all, up to version `b5ab380` it ran only the last command when the model asked for several at once.
- **The runs were made at different times,** and the speed of the servers varied, so compare minutes with care. `emptiness-1214-direct` ran in Docker on a Mac, three tasks at a time, the others on a Linux machine in the cloud with 4 processors and 8 GB of memory, two at a time.
- **One run was paused.** `emptiness-1214-gateway` was stopped once and went on later. Tries that had no grade yet began again.
- **Another was interrupted.** The company that runs the machine paused it during `codex-1214-gateway`, to move it. One try was unfinished then, `tune-mjcf__PjNZkCc`, with about 12 seconds of its 15 minutes left. By a rule set before we saw any result, it was made again from the beginning, and passed. Counted as failed, Codex would have 89 of 100. The records of the first attempt are in [`harbor/codex-1214-gateway-interrupted`](harbor/codex-1214-gateway-interrupted) and count nowhere.
- **Codex at the effort `max`.** The gateway's list of models ends at `xhigh` for this one, and Codex lowers `max` to that without a word. We gave it the same list with `max` added, so that all three harnesses asked for the same.
- **What is missing.** The transcripts and the output of the tests are not here, because they contain worked solutions to the tasks. Also left out are single tries made to test the setup, and reruns of only the hard tasks, made to look for faults and stopped early.

## Doing it again

Harbor 0.30.0 runs the tasks in Docker. For Claude Code, from this folder:

```shell
export ANTHROPIC_API_KEY=...
curl -O https://raw.githubusercontent.com/AntinomyLabs/Emptiness/main/scripts/arena_rules.md.j2
PYTHONPATH=harness uvx --python 3.12 --from harbor==0.30.0 harbor run -a claude_code_control:Control \
    --ak version=2.1.354 --ak max_budget_usd=3 --ak prompt_template_path=arena_rules.md.j2 \
    -m claude-opus-5-6 --effort high -k 1 -n 2 -d frontier-harness-eval/frontier-harness-eval-lite \
    -x '*/vulnerable-secret' -x '*/dna-insert'
```

[`harness/claude_code_control.py`](harness/claude_code_control.py) is Harbor's own Claude Code with two settings that Emptiness has as well: replies may be up to 128,000 tokens long, and the requests of one task go to the same server of the gateway.

For DeepSeek, set `ANTHROPIC_BASE_URL=https://ai-gateway.vercel.sh` and `ANTHROPIC_AUTH_TOKEN`, and use `-m deepseek/deepseek-v4.1-flash-1214 --skip-model-parsing-and-provider-mapping --effort max -k 4` with version 2.1.308, without the budget and the two `-x`.

For Codex, with a key of the gateway:

```shell
export OPENAI_API_KEY=...
PYTHONPATH=harness uvx --python 3.12 --from harbor==0.30.0 harbor run -a codex_control:Control \
    --ak version=0.179.0 --ak prompt_template_path=arena_rules.md.j2 \
    -m deepseek/deepseek-v4.1-flash-1214 --skip-model-parsing-and-provider-mapping --effort max \
    -k 4 -n 2 -d frontier-harness-eval/frontier-harness-eval-lite
```

[`harness/codex_control.py`](harness/codex_control.py) points Harbor's own Codex to the gateway and gives it the list of models, [`harness/codex_models.json`](harness/codex_models.json). That list is the gateway's own entry for the model, with `max` added.

For Emptiness, see [`scripts/harbor_agent.py`](https://github.com/AntinomyLabs/Emptiness/blob/main/scripts/harbor_agent.py) in its repository.

## TSecBench T-Vuls

Separately from the 25 FrontierHarness tasks, Emptiness also ran on [TSecBench](https://tsecbench.zc.tencent.com/benchmark) T-Vuls, a closed-book, hosted penetration-testing benchmark: 10 challenges, 17 flags, 7,300 points, and a two-hour limit. The scheduler code, normalized platform events, run metadata, and setup notes are in [`tsecbench/`](tsecbench).

| Run | Score | Flags | Challenges | Elapsed | Tokens |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 73773 | 5000 / 7300 (68.49%) | 12 / 17 | 7 / 10 | 10m04s | 9,716,000 |
| 73782 | 6950 / 7300 (95.21%) | 16 / 17 | 9 / 10 | 43m50s | 24,106,000 |
| 73807 | 5650 / 7300 at export (77.40%) | 14 / 17 | 7 / 10 | 30m38s partial | — |
| 73822 | 6300 / 7300 (86.30%) | 15 / 17 | 9 / 10 | 33m11s | — |
| 73838 | **7300 / 7300 (100%)** | 17 / 17 | 10 / 10 | 42m32s | 19,761,636 |

Run `73838` was rank 7 on the public T-Vuls leaderboard at the time and had the lowest token total among the runs scoring 100% (19,761,636 tokens). T-Vuls is closed-book and does not expose model conversations, so the repository contains the platform event stream, not transcripts. See [`tsecbench/README.md`](tsecbench/README.md) and [`tsecbench/data/runs.csv`](tsecbench/data/runs.csv) for details.

## License

[MIT](LICENSE)
