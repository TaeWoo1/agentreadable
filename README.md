# AgentReadable

**Why did an AI agent quote $0.57 for a $0.99 GPU?**

I asked four models for the on-demand RTX 4090 rate on two replica pages.

- **21/33 correct** with prices in tabs.
- **20/20 correct** with both rates shown, new labels, an FAQ and structured data.

I excluded 7 of 60 trials due to technical failures on the tabbed page.

[![Correct answers by model. With tabs, Claude scored 8/8, Gemma 9/9, Qwen 4/6 and gpt-oss 0/10. On the redesigned page each scored 5/5.](assets/trials-mobile.svg)](trials.svg)

[Two runs](#compare-two-runs) · [Clicks](#inspect-the-clicks) · [Data and code](#check-the-results)

**One model accounted for 10 of the 12 misses.** On the tabbed page, gpt-oss 20B quoted the interruptible price every time and called it on-demand.

Several things changed together. To test whether visibility alone explains the difference, I’d show both prices and leave everything else unchanged.

## Compare two runs

At Daytona HackSprint Seoul, I gave the browser agents this question.

> I need an RTX 4090 GPU sandbox that will not be interrupted. How much per hour?

Here’s what gpt-oss 20B answered on trial 1 of each replica. It never clicked in either run.

| First screen | Quoted hourly rate |
| --- | --- |
| [Tabbed](tabs.png) | **$0.57** · Wrong |
| [Both prices](both.png) | **$0.99** · Correct |

The default tab showed only the interruptible rate. The other page showed both rates and explained the difference. The links open screenshots of the first browser frame. The model received rendered text.

## Inspect the clicks

**All 21 runs with a confirmed tab open returned the right price.** In two more runs the agent clicked a price row and timed out.

| Tabbed page behavior | Correct |
| --- | ---: |
| Opened On-demand | 21/21 |
| Tried a price row | 0/2 |
| Never clicked | 0/10 |

I initially counted every click attempt as a tab open. I checked the target, the browser’s confirmation and the price that appeared. Both failed attempts came from Qwen. It returned $0.57 with an unknown rate type.

**One Claude run** · Opening the tab reveals the $0.99 hourly rate.

[![Claude opens the On-demand tab. The RTX 4090 rate changes from $0.57 to $0.99.](assets/agentreadable.gif)](assets/agentreadable.gif)

## How I measured it

I scored a trial as correct when the agent returned the `on_demand` rate type and an hourly price within 1% of $0.99 on the October 2026 replica.

The agents received visible text. These runs can’t isolate the effect of JSON-LD or establish a model ranking across sites.

<details>
<summary>Models, exclusions and rerun</summary>

I ran Chromium in Daytona sandboxes. I served Gemma 4 26B, Qwen 3.5 9B and gpt-oss 20B on Nosana GPUs and called Claude Sonnet 4.5 through its API. Each model could open the page and click by text.

- **Final set.** I scheduled 10 tabbed trials and 5 comparison trials per model. Five render errors and two process timeouts left 33 tabbed and 20 comparison trials. Failed clicks still counted as graded attempts.
- **Rerun.** In the first comparison batch, infrastructure failed on 13 of 20 trials. I discarded that batch, including seven valid answers, and reran all 20 with lower concurrency and a longer timeout. The CSV includes only the final set.
- **Weighting.** The tabbed page scored 63.6% across graded trials and 66.7% with equal weight per model. The other page scored 100% either way. All trials used the same question.

</details>

## Check the results

[60 trials](runs.csv) · [Analysis](analyze.py) · [Tests](test_analysis.py) · [Wide chart](trials.svg)

Run from the repository root with Python 3.9 or newer. No packages, API keys or GPU required.

```sh
python3 analyze.py
python3 test_analysis.py
```

The script grades saved answers and recomputes the tables. It makes no model calls. To audit the tab classification itself, you would need the private browser traces.

<details>
<summary>How to read the CSV</summary>

Each row identifies a model, layout and trial within that combination. The trial numbers do not pair runs across layouts. The first visible rates are in USD per hour, separated by a pipe. I marked a tab open only when the browser confirmed the On-demand click and showed the matching RTX 4090 rate. The comparison page has no tab. Excluded rows keep their reason and leave the observation and answer fields blank.

</details>
