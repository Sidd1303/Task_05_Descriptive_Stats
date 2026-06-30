# Task_05_Descriptive_Stats

**Research Task 5 — Descriptive Statistics and Large Language Models**  
Course: IST / OPT Research Track, Syracuse University  
Submitted to: jrstrome@syr.edu  
Deadline: 2026-08-01

---

## Dataset

**Syracuse University Women's Lacrosse — 2024 Season**

- **Source:** [https://cuse.com/sports/womens-lacrosse/stats/2024/](https://cuse.com/sports/womens-lacrosse/stats/2024/)
- **What it contains:** Full cumulative player statistics (34 players) and game-by-game results (22 games)
- **Season record:** 16–6 overall, 8–1 ACC
- **Size:** 34 player rows × 19 columns; 22 game rows × 22 columns — intentionally compact

> **Do not include the data files in your repository.** Download directly from the cuse.com link above and place `su_wlax_2024_players.csv` and `su_wlax_2024_games.csv` into the `data/` folder.

The two CSV files have already been prepared from the cuse.com statistics page:
- `data/su_wlax_2024_players.csv` — per-player cumulative stats
- `data/su_wlax_2024_games.csv` — per-game results

---

## Repository Structure

```
Task_05_Descriptive_Stats/
├── data/
│   ├── su_wlax_2024_players.csv    # Player stats (from cuse.com — do not commit)
│   └── su_wlax_2024_games.csv      # Game-by-game results (do not commit)
├── scripts/
│   ├── ground_truth_python.py      # Pure Python statistics — the answer key
│   ├── ground_truth_pandas.py      # Pandas version (same answers, cross-check)
│   ├── ground_truth_polars.py      # Polars version (same answers, cross-check)
│   └── phase_b_metrics.py          # Derived metrics for Phase B
├── logs/
│   ├── ground_truth_answers.txt    # Output of ground_truth_python.py
│   └── prompt_response_log.md      # Full Q&A log with verdicts
├── visualizations/
│   └── dashboard.html              # Stats + Phase B metrics dashboard
└── README.md
```

---

## Reproducing Ground-Truth Statistics

### Requirements

```bash
pip install pandas polars
```

### Run all three implementations

```bash
# Pure Python (no dependencies)
python scripts/ground_truth_python.py

# Pandas
python scripts/ground_truth_pandas.py

# Polars
python scripts/ground_truth_polars.py

# Phase B derived metrics
python scripts/phase_b_metrics.py
```

All three ground-truth scripts produce equivalent results. Cross-checking across implementations confirms there are no coding artifacts in the answer key.

---

## Experiment Narrative

### Phase A: Establishing Ground Truth and Baseline LLM Q&A

**Model used:** Claude Sonnet 4.6  
**Data supplied:** Full CSV text of both files, pasted into the prompt context

I began by understanding the dataset manually before prompting — noting that Kate Mashewske's 234 draw controls would likely confuse any model that tried to reason about "overall best player" without understanding positional roles, and that the team's close losses (five decided by ≤3 goals) made the win/loss split analytically rich.

**Questions A-01 through A-09** were factual lookups: record, player leaders, totals, shot percentages. The model answered all nine correctly, with no hesitation and accurate arithmetic. It showed its work when asked (e.g., "70/135 = .519"), and the numbers matched the ground truth exactly.

**Question A-10** (draw controls in wins vs. losses) produced a partial success. The win average (18.9) was close enough to be called correct; the loss average (13.5 vs. actual 14.33) was off by about 0.8. The model did not show row-by-row arithmetic, suggesting it was aggregating mentally rather than explicitly computing.

**Question A-12** (first-half vs. second-half scoring) was the most revealing failure. The model confidently reported first-half = 14.0 goals/game, second-half = 16.45. Both numbers were wrong (actual: first = 15.45, second = 15.0), and the directional conclusion was reversed. This was not a rounding error — it was a miscounting of rows. More importantly, the model gave no hint of uncertainty. This is exactly the pattern the task warned about: confident errors on multi-step aggregations.

**Key Phase A finding:** The model is reliable for direct lookups and single-step calculations. Multi-row aggregations — especially when filtered by a condition — are where errors creep in. The model cannot be trusted to compute filtered means without external verification.

---

### Phase B: Derived Metrics, Judgment Questions, and Prompt Engineering

**Metric definitions (established before prompting):**

| Metric | Formula | Purpose |
|--------|---------|---------|
| Game Changer Score (GCS) | (G+A)/gp + (CT+DC)/gp | Two-way impact across offense and possession/defense |
| Efficiency Rating (ER) | (G/SH) × (PTS/gp) | Shot quality × volume contribution |
| Win Contribution Index (WCI) | GWG×3 + (PTS/gp)×win_pct | Clutch production + consistent scoring |

**Question B-01** (GCS ranking): The model applied the formula exactly as given, produced correct results for all four players it checked, and offered the useful insight that Mashewske's GCS is dominated by a single dimension. No drift from the definition.

**Question B-02** (ER ranking): Correct, with minor rounding differences at the third decimal.

**Question B-03** (coach advisory — offense vs. defense): This required three prompt iterations.
- **Iteration 1** (vague question): Model gave a generic "balance both" non-answer.
- **Iteration 2** (with exact win/loss averages supplied): Model produced a reasonable directional answer but didn't engage with the close-loss margins.
- **Iteration 3** (with margins explicitly listed): Model produced a sharp, data-grounded recommendation: **prioritize offense**, because the scoring drop in losses (−7.19 goals/game) is nearly twice the defensive gap (+4.11), and because 5 of 6 losses were decided by ≤3 goals — meaning small offensive improvements could flip multiple games.

**Question B-04** (player to develop): The model recommended **Natalie Smith**, verified all supporting numbers against the ground truth, and provided coherent reasoning: Smith is the only player in the top 5 of both GCS and WCI who is not already operating at ceiling. Her free position conversion rate (.519, highest on the team), combined draw control + scoring profile, and clutch GWG history make her the highest-ceiling developmental investment.

---

### Where the Model Succeeded

- Direct lookups and single-column statistics: near-perfect
- Applying user-defined formulas: faithful and accurate when the formula was explicit
- Multi-step judgment when given structured inputs (win/loss averages, margins): produced defensible recommendations
- Iterative prompting: each refinement produced meaningfully better output

### Where the Model Failed

- Multi-row conditional aggregations without showing work (Q-A-12): confidently wrong
- Vague questions produced vague answers — the model needs the right structure to reason well
- The first advisory prompt (B-03) produced a generic non-answer until the data was pre-processed and supplied explicitly

### Prompt Engineering Observations

The single most effective technique was **supplying pre-computed intermediate values** rather than asking the model to compute them from raw data. When I computed "in wins SU averaged 17.19 goals, in losses 10.00" myself and gave those numbers, the model's reasoning quality jumped substantially. Expecting the model to filter and aggregate in one pass while also reasoning about implications was the combination that caused the B-03 first-pass failure and the A-12 error.

The second most effective technique was **explicit metric definitions with named formulas**. Without the GCS formula written out, "game changer" would have prompted a vague qualitative answer. With it, the model applied it precisely.

---

### Visualizations

`visualizations/dashboard.html` — Open in any browser. Shows:
- KPI summary (record, goals, shot%)
- Top scorers with relative bar chart
- Shot efficiency table
- Game-by-game score log
- Phase B derived metrics table
- Wins vs. losses key averages

---

## Reflections

**Where I would trust an LLM with real analytical work:**
- Summarizing pre-computed statistics in natural language
- Applying clearly defined formulas to tabular data
- Reasoning qualitatively about patterns when given the numbers
- Iterating on judgment questions with explicit prompting scaffolding

**Where I would insist on checking it myself:**
- Any filtered aggregation (mean goals in wins, total X per category)
- Multi-step computations across many rows
- Any claim that doesn't show its arithmetic

The instinct this task builds — supply the model with clean intermediate outputs, define every metric explicitly, and verify every number it cites — is exactly the right posture for using LLMs in analytical work.

---

## Bi-Monthly OPT Progress Reporting

Report progress via Qualtrics survey on each reporting date:  
[https://syracuseuniversity.qualtrics.com/jfe/form/SV_cDgnzM695AMx8d8](https://syracuseuniversity.qualtrics.com/jfe/form/SV_cDgnzM695AMx8d8)
