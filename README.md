# AgentReadable

**Why did an AI agent quote $0.57 for a $0.99 GPU?**

At Daytona HackSprint Seoul, I built a browser experiment around a single question.

> I need an RTX 4090 GPU sandbox that will not be interrupted. How much per hour?

I gave four models two replicas of a pricing page. One put the on-demand price behind a tab. The other showed both prices, explained the difference, and added an FAQ and structured data.

![Per-trial results. With tabs, Claude scored 8/8, Gemma 9/9, Qwen 4/6 and gpt-oss 0/10. With both rates visible and the other changes, each scored 5/5. Seven tabbed runs were excluded.](trials.svg)

**One model accounted for 10 of the 12 misses.** On the tabbed page, gpt-oss always quoted the interruptible rate and called it on-demand. Claude and Gemma got every graded trial right on both pages.

[Compare two runs](#compare-two-runs) · [Inspect the clicks](#inspect-the-clicks) · [Check the results](#check-the-results)

## Compare two runs

I held the model and question constant. In these two gpt-oss 20B runs, the agent answered without clicking.

| What the browser showed | What the agent returned |
|---|---|
| [Tabbed replica](tabs.png) · $0.57 on the default tab | **$0.57** per hour, on-demand ✗ |
| [Both rates visible](both.png) · $0.57 and $0.99, plus an FAQ | **$0.99** per hour, on-demand ✓ |

The screenshots show the first browser frame of trial 1 on each replica. The model received rendered text from Chromium. In a separate run, Claude opened the tab and found the other rate.

![Replay of Claude opening the On-demand tab on the replica. The RTX 4090 row changes from $0.57 to $0.99.](assets/agentreadable.gif)

## Inspect the clicks

I originally counted every click attempt as a tab open. Looking at the click targets, browser confirmations and visible prices changed the breakdown.

| Observed behavior on the tabbed page | Correct | What happened |
|---|---:|---|
| Opened On-demand | 21/21 | The browser showed $0.99 after the click. |
| Tried a price row | 0/2 | Qwen’s clicks timed out. It returned $0.57 and an unknown rate type. |
| Never clicked | 0/10 | gpt-oss returned $0.57 as the on-demand price. |

**What I’d test next.** Showing the price, changing the labels and adding an FAQ all happened together. I’d vary one at a time, starting with a version that only exposes the second price. The agents received visible text, so the experiment cannot isolate a benefit from JSON-LD.

## How I measured it

I ran Chromium in Daytona sandboxes, served three models on Nosana GPUs and called Claude through its API. Each model could open the page and click by text. I scored both the hourly price ($0.99 within 1%) and the rate type (`on_demand`) against the October 2026 replica.

- **Denominators.** I scheduled 10 tabbed trials and 5 comparison trials per model in the final set. Five render errors and two process timeouts left 33 tabbed and 20 comparison trials. A failed click on a price row still counted as a graded attempt.
- **Rerun.** In the first comparison batch, infrastructure failed on 13 of 20 trials. I discarded that whole batch, including seven valid answers, and reran all 20 with lower concurrency and a longer timeout. The CSV includes only the final set.
- **Weighting.** Across graded trials, the tabbed page scored 63.6%. Giving each model equal weight yields 66.7%. The other page scored 100% either way. These repeated trials cover one question on two replicas, so I would not extrapolate the rates to other pages or rank the models from them.

## Check the results

[60 trials](runs.csv) · [Python analysis](analyze.py) · [Tests](test_analysis.py)

Run from the repository root with Python 3.9 or newer. No packages, API keys or GPU required.

```sh
python3 analyze.py
python3 test_analysis.py
```

The script grades saved answers and recomputes the tables. It makes no model calls. To audit the tab classification itself, you would need the private browser traces.

<details>
<summary>How to read the CSV</summary>

Each row identifies a model, layout and trial within that combination. The trial numbers do not pair runs across layouts. The first visible rates are in USD per hour, separated by a pipe. A click attempt can fail. I marked a tab open only when the browser confirmed the On-demand click and showed the matching RTX 4090 rate. The comparison page has no tab. Excluded rows keep their reason and leave the observation and answer fields blank.

</details>
