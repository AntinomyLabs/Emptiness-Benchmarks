# Emptiness: benchmark data

The numbers behind our report, [Emptiness: a coding agent with one tool](https://antinomylabs.com/research/emptiness-technical-report). [Emptiness](https://github.com/AntinomyLabs/Emptiness) is a small coding agent that gives the model only `bash`. Here is what each of our full benchmark runs did, try by try and request by request, for Emptiness, and for Claude Code and Codex CLI with the same models.

The tasks are not ours. They are the 25 command-line tasks of the [FrontierHarness Arena](https://arena.frontierharness.org/) (`frontier-harness-eval/frontier-harness-eval-lite`), which come from Terminal-Bench. The runs are ours. The Arena has checked one of them, `emptiness-1214-direct-2`, and [ranks it](https://github.com/frontier-harness-eval/arena/issues/135). `emptiness-1017-gateway-3` is [handed in](https://github.com/frontier-harness-eval/arena/issues/139).

## Results

Averages for one try at a task:

| Run | Passed | Tasks passed on every try | Requests | Tokens sent | From the cache | Into the cache | Not cached | Tokens written | Cost |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `emptiness-opus-5.6` | 22 of 23 | – | 4.5 | 38,818 | 27,660 | 11,150 | 9 | 3,808 | $0.1375 |
| `claude-code-opus-5.6` | 20 of 23 | – | 4.4 | 109,585 | 96,412 | 13,165 | 9 | 3,407 | $0.1533 |
| `emptiness-1214-gateway` | 93 of 100 | 21 of 25 | 14.9 | 433,202 | 355,726 | – | 77,475 | 20,387 | $0.0249 |
| `claude-code-1214-gateway` | 88 of 100 | 19 of 25 | 16.4 | 622,342 | 519,652 | – | 102,690 | 19,198 | $0.0285 |
| `codex-1214-gateway` | 90 of 100 | 19 of 25 | 28.8 | 2,168,845 | 2,062,049 | – | 106,796 | 40,844 | $0.0467 |
| `emptiness-1214-direct` | 92 of 100 | 20 of 25 | 15.5 | 495,166 | 480,471 | – | 14,695 | 21,450 | $0.0165 |
| `emptiness-1017-gateway` | 88 of 100 | 19 of 25 | 28.0 | 1,359,290 | 1,269,786 | – | 89,505 | 40,275 | $0.0841 |
| `emptiness-1017-gateway-2` | 87 of 100 | 15 of 25 | 26.3 | 1,210,883 | 1,128,244 | – | 82,639 | 38,330 | $0.0787 |
| `emptiness-1214-gateway-2` | 87 of 100 | 18 of 25 | 14.6 | 480,387 | 459,073 | – | 21,314 | 18,935 | $0.0159 |
| `emptiness-1214-direct-2` | 90 of 100 | 21 of 25 | 14.2 | 560,234 | 545,288 | – | 14,946 | 19,700 | $0.0157 |
| `emptiness-1017-gateway-3` | 92 of 100 | 20 of 25 | 23.1 | 1,017,074 | 989,495 | – | 27,579 | 33,492 | $0.0554 |

1017 and 1214 are versions of DeepSeek V4.1 Flash. *From the cache*, *into the cache* and *not cached* add up to *tokens sent*. DeepSeek has no price for putting tokens into the cache, so they are not counted there. *Tokens written* include the thoughts of the model.

Each kind of token has its own price, and the cost is the sum of the four:

| Run | From the cache | Into the cache | Not cached | Written | Cost |
| --- | ---: | ---: | ---: | ---: | ---: |
| `emptiness-opus-5.6` | $0.0055 | $0.0557 | $0.0000 | $0.0762 | $0.1375 |
| `claude-code-opus-5.6` | $0.0193 | $0.0658 | $0.0000 | $0.0681 | $0.1533 |
| `emptiness-1214-gateway` | $0.0011 | – | $0.0116 | $0.0122 | $0.0249 |
| `claude-code-1214-gateway` | $0.0016 | – | $0.0154 | $0.0115 | $0.0285 |
| `codex-1214-gateway` | $0.0062 | – | $0.0160 | $0.0245 | $0.0467 |
| `emptiness-1214-direct` | $0.0014 | – | $0.0022 | $0.0129 | $0.0165 |
| `emptiness-1017-gateway` | $0.0089 | – | $0.0269 | $0.0483 | $0.0841 |
| `emptiness-1017-gateway-2` | $0.0079 | – | $0.0248 | $0.0460 | $0.0787 |
| `emptiness-1214-gateway-2` | $0.0014 | – | $0.0032 | $0.0114 | $0.0159 |
| `emptiness-1214-direct-2` | $0.0016 | – | $0.0022 | $0.0118 | $0.0157 |
| `emptiness-1017-gateway-3` | $0.0069 | – | $0.0083 | $0.0402 | $0.0554 |

What the comparisons in the report show, and what they do not (the last three runs in the tables came later and are not part of them):

- **Tokens sent:** Emptiness sent 65% fewer than Claude Code with Claude Opus 5.6, and fewer on each of the 23 tasks. With DeepSeek it sent 30% fewer than Claude Code, and 80% fewer than Codex.
- **Tasks passed:** Emptiness passed the most with both models, and with DeepSeek the most tasks on every try, but the gaps are small enough to be chance. Our two later runs with DeepSeek 1214 passed 87 and 90, no more than Claude Code and Codex.
- **Tokens written:** half as many as Codex. 6% and 12% more than Claude Code, which could be chance.
- **Cost:** 47% lower than Codex, which is more than chance. 10% and 13% lower than Claude Code, which could be chance.

We ran Codex with DeepSeek only.

`python3 summarize.py` works all of this out from the tables, with intervals. It needs nothing but Python.

## The data

| File | One row for each |
| --- | --- |
| [`data/runs.csv`](data/runs.csv) | run: harness and version, model, provider, effort, tries at each task |
| [`data/trials.csv`](data/trials.csv) | try at a task (948): passed or not, requests, tokens, minutes |
| [`data/requests.csv`](data/requests.csv) | request to a model (18,396): tokens sent, from the cache, written to the cache, and written by the model |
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

They show that the tasks were the same in all eleven runs, down to the checksum, with Harbor's normal time limits and no automatic retries. The folders are laid out as Harbor makes them, so its viewer opens them:

```shell
uvx --python 3.12 --from harbor==0.30.0 harbor view harbor/claude-code-opus-5.6
```

We changed two things in them: our home folder is written `~`, and in five error messages the text of the task is replaced by `[the task]`. The costs in these files are those that each agent worked out itself, some at other prices than in `prices.csv`.

Two runs are also on Harbor Hub, with every command, output and thought:

| Run | Passed | On Harbor Hub |
| --- | ---: | --- |
| `emptiness-1214-direct-2` | 90 of 100 | [job 3d0cb673](https://hub.harborframework.com/jobs/3d0cb673-b077-4765-914c-32a1c9ee3289) |
| `emptiness-1017-gateway-3` | 92 of 100 | [job 4c56a550](https://hub.harborframework.com/jobs/4c56a550-49d4-4752-bf3c-9bd908b1b18f) |

## Worth knowing

- **Declined tasks.** Anthropic's safety classifiers declined two tasks for Claude Opus 5.6: `vulnerable-secret` and `dna-insert`. Emptiness then handed them to older Claude models, which passed one of the two. They are marked `declined` in `trials.csv` and left out of the results. With them it is 23 of 25. Claude Code was not given these two.
- **Three runs with 1017.** The report uses the first. We had settled before it began that it would count. In the second, five tries ended at once on an error that a bug in Emptiness caused. The third came a week later, with version 0.1.3.
- **Emptiness changed between the runs.** Above all, up to version `b5ab380` it ran only the last command when the model asked for several at once. The last three runs used the releases 0.1.2 (`90dc69c`) and 0.1.3 (`109cf93`), with their web search turned off.
- **Time is recorded, but not among the results.** The runs were made at different times, and the speed of the servers varied: during `emptiness-1214-gateway` the gateway wrote 66 tokens a second in one hour and 237 in another. For what it is worth, Claude Code finished 21 of the 25 tasks sooner than Emptiness with DeepSeek and 17 of the 23 with Claude Opus 5.6, and Codex 15 of the 25. The minutes of every try are in `trials.csv`.
- **The cache depends on the route.** Straight from DeepSeek 97% of what Emptiness sent came from the cache, through the gateway 82% in `emptiness-1214-gateway` and 96% in `emptiness-1214-gateway-2`, six days later. So compare cached tokens and costs only between runs that went the same way.
- **The machines:** `emptiness-1214-direct` ran in Docker on a Mac, three tasks at a time, `emptiness-1214-direct-2` and `emptiness-1017-gateway-3` on machines in the cloud with 8 processors and 16 GB of memory, two at a time, and the others on one with 4 processors and 8 GB, also two at a time.
- **One run had a slowed machine.** During `emptiness-1214-gateway-2` the provider cut the processor time of the machine by about 70%. We found that after 60 tries, 52 of them passed, and decided then that this run would not be our result and that the next one would count whatever it scored. The next one is `emptiness-1214-direct-2`.
- **Two runs were paused.** `emptiness-1214-gateway` was stopped once and went on later. `emptiness-1017-gateway-3` was stopped four times because its machine had become slow, and went on with another one of the same size. Tries that had no grade yet began again, eight of them in the second run. No try with a grade was made again.
- **Another was interrupted.** The company that runs the machine paused it during `codex-1214-gateway`, to move it. One try was unfinished then, `tune-mjcf__PjNZkCc`, with about 12 seconds of its 15 minutes left. By a rule set before we saw any result, it was made again from the beginning, and passed. Counted as failed, Codex would have 89 of 100. The records of the first attempt are in [`harbor/codex-1214-gateway-interrupted`](harbor/codex-1214-gateway-interrupted) and count nowhere.
- **Codex at the effort `max`.** The gateway's list of models ends at `xhigh` for this one, and Codex lowers `max` to that without a word. We gave it the same list with `max` added, so that all three harnesses asked for the same.
- **What is missing.** The transcripts and the output of the tests are not here, because they contain worked solutions to the tasks. For two runs they are on Harbor Hub, see above. Also left out are single tries made to test the setup, and reruns of only the hard tasks, made to look for faults and stopped early.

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

Separately from the 25 FrontierHarness tasks, Emptiness also ran on [TSecBench](https://tsecbench.zc.tencent.com/benchmark) T-Vuls, a closed-book, hosted penetration-testing benchmark: 10 challenges, 17 flags, 7,300 points, and a two-hour limit. The scheduler code, normalized platform events, run metadata, and setup notes of these runs are in the history of this repository, in [`tsecbench/` at commit 2e2abb6](https://github.com/AntinomyLabs/Emptiness-Benchmarks/tree/2e2abb6/tsecbench).

| Run | Score | Flags | Challenges | Elapsed | Tokens |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 73773 | 5000 / 7300 (68.49%) | 12 / 17 | 7 / 10 | 10m04s | 9,716,000 |
| 73782 | 6950 / 7300 (95.21%) | 16 / 17 | 9 / 10 | 43m50s | 24,106,000 |
| 73807 | 5650 / 7300 at export (77.40%) | 14 / 17 | 7 / 10 | 30m38s partial | — |
| 73822 | 6300 / 7300 (86.30%) | 15 / 17 | 9 / 10 | 33m11s | — |
| 73838 | **7300 / 7300 (100%)** | 17 / 17 | 10 / 10 | 42m32s | 19,761,636 |

Run `73838` was rank 7 on the public T-Vuls leaderboard at the time and had the lowest token total among the runs scoring 100% (19,761,636 tokens). T-Vuls is closed-book and does not expose model conversations, so there is only the platform event stream, not transcripts. See its [README](https://github.com/AntinomyLabs/Emptiness-Benchmarks/blob/2e2abb6/tsecbench/README.md) and [`runs.csv`](https://github.com/AntinomyLabs/Emptiness-Benchmarks/blob/2e2abb6/tsecbench/data/runs.csv) for details.

## License

[MIT](LICENSE)
