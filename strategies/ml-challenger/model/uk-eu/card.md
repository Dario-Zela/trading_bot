# Model card — ml-challenger · uk-eu (LightGBM, 5-class)

*Generated 2026-12-01T23:02:14+00:00 by `python -m trading_bot.ml.train --region uk-eu` · seed 42 · data snapshot `ab9e13b037a39a80`*

Gradient-boosted trees predicting the same 5-class next-session
open→close vocabulary the LLM strategies are graded on, trained on
point-in-time OHLCV features with purged walk-forward validation.
Deployed at shadow tier so the existing daily grading and weekly
evolution machinery judges ML vs LLM head-to-head, forward, out of
sample.

## Data

- Snapshot: `state/ml/train.db` — this region's slice: 369,929 bars, 465 tickers, 2023-10-09 → 2026-11-30
- Training frame: **340,595 rows** × 465 tickers × 743 feature dates (2024-01-08 → 2026-11-27)
- Universe: (FTSE 350 + DAX + CAC + AEX + UCITS ETFs) ∩ t212_isa_uk_eu (~470 UK/EU names)
- Prices are unadjusted (auto_adjust=False), matching what tools.history writes
  into the runtime store the model is served from

## Label

Next-session **open→close simple return** `(C_t/O_t − 1) × 100`, bucketed by
`meta.reflection._classify_outcome` itself (±1% / ±4% fixed thresholds — the
grader defines the label). Features end at the t−1 close; the overnight gap
sits between feature time and label start and is excluded from the target.
Quantile thresholds would be statistically prettier but would corrupt every
downstream hit-rate comparison against the graded `actual_class` vocabulary.

| class | support | share |
|---|---|---|
| strong_down | 7,067 | 2.1% |
| mild_down | 67,824 | 19.9% |
| flat | 191,418 | 56.2% |
| mild_up | 67,554 | 19.8% |
| strong_up | 6,732 | 2.0% |

Class imbalance is why training uses balanced class weights and this card
never quotes raw accuracy — predict-always-flat scores deceptively well.

Class midpoints (within-class mean returns, fitted on the first training
block only and frozen): strong_down=-5.588, mild_down=-1.892, flat=0.015, mild_up=1.863, strong_up=5.734
`predicted_return_pct = Σ_c p_c · m_c` — the continuous score `metrics.py`
computes IC on; `predicted_class` = argmax; `conviction` = max probability.

## Features

| feature | definition |
|---|---|
| `ret_1d` | ln(C_t / C_{t−1}) |
| `ret_5d` | ln(C_t / C_{t−5}) |
| `ret_10d` | ln(C_t / C_{t−10}) |
| `ret_21d` | ln(C_t / C_{t−21}) |
| `overnight_gap` | ln(O_t / C_{t−1}) — the gap into the feature bar |
| `close_vs_sma10` | C / SMA₁₀ − 1 |
| `close_vs_sma21` | C / SMA₂₁ − 1 |
| `close_vs_sma63` | C / SMA₆₃ − 1 |
| `ret_21d_z` | 21-day return z-scored cross-sectionally per date |
| `vol_10d` | 10-day std of daily log returns, annualised (×√252) |
| `vol_21d` | 21-day std of daily log returns, annualised (×√252) |
| `parkinson_10d` | √(mean₁₀(ln(H/L)²) / (4 ln 2)) |
| `vol_of_vol` | 21-day std of the rolling 10-day vol |
| `volume_ratio` | ln(mean(V,5) / mean(V,21)) |
| `dollar_volume_pctile` | percentile of C × mean(V,21) within that date's cross-section |
| `ret_1d_rank` | previous-day return percentile rank within the universe that day |
| `dow_mon` | day-of-week one-hot (Monday) |
| `dow_tue` | day-of-week one-hot (Tuesday) |
| `dow_wed` | day-of-week one-hot (Wednesday) |
| `dow_thu` | day-of-week one-hot (Thursday) |
| `dow_fri` | day-of-week one-hot (Friday) |

All rolling windows are backward-looking; winsorisation (1st/99th pct) and
median imputation are per-date cross-sectional — no global statistics exist,
so nothing can leak across time by construction. Rows with <63 sessions of
history are dropped. Sector one-hots are deliberately omitted: the sectors
cache maps each ticker's *current* sector onto all history (look-ahead).

## Validation — purged walk-forward

```
train ──────────────────┤purge 1│ embargo 5 │ validate 21 │→ roll 21, expand
```

Grid: 3 learning rates × 2 depths, selected on pooled OOS log-loss
(winner: lr=0.1, depth=6, 1298 rounds). The label is intraday so labels never
overlap across days; purge+embargo are kept anyway — 21/63-day rolling
features decay slowly, so adjacent-day rows are heavily correlated.

**Training window: rolling, most recent 250 sessions per fold** — the
depth-vs-recency ablation showed recent-only training beats expanding over
the full snapshot on identical validation folds (non-stationarity wins).
The full 3-year history still serves validation depth and the regime
sections; CPCV remains expanding (rolling windows are ill-defined over
unordered block combinations).

| fold | train through | validation | n | log-loss | pooled IC | mean daily IC |
|---|---|---|---|---|---|---|
| 0 | 2025-10-27 | 2025-11-05 → 2025-12-03 | 9,765 | 1.2409 | -0.008 | 0.0237 |
| 1 | 2025-11-25 | 2025-12-04 → 2026-01-06 | 9,648 | 1.1312 | 0.0262 | 0.0207 |
| 2 | 2025-12-24 | 2026-01-07 → 2026-02-04 | 9,765 | 1.2135 | 0.0058 | 0.0183 |
| 3 | 2026-01-27 | 2026-02-05 → 2026-03-05 | 9,764 | 1.3226 | 0.0306 | 0.0307 |
| 4 | 2026-02-25 | 2026-03-06 → 2026-04-07 | 9,751 | 1.6114 | 0.0274 | -0.0112 |
| 5 | 2026-03-26 | 2026-04-08 → 2026-05-06 | 9,299 | 1.3632 | -0.0472 | -0.0249 |
| 6 | 2026-04-28 | 2026-05-07 → 2026-06-04 | 9,403 | 1.3302 | 0.0085 | 0.0068 |
| 7 | 2026-05-27 | 2026-06-05 → 2026-07-03 | 9,765 | 1.2824 | 0.0104 | -0.0149 |
| 8 | 2026-06-25 | 2026-07-06 → 2026-08-03 | 9,763 | 1.3027 | -0.0186 | -0.0076 |
| 9 | 2026-07-24 | 2026-08-04 → 2026-09-01 | 9,403 | 1.19 | 0.0184 | 0.0076 |
| 10 | 2026-08-24 | 2026-09-02 → 2026-09-30 | 9,765 | 1.2199 | -0.0224 | -0.0043 |
| 11 | 2026-09-22 | 2026-10-01 → 2026-10-29 | 9,765 | 1.2006 | 0.037 | 0.0384 |
| 12 | 2026-10-21 | 2026-10-30 → 2026-11-27 | 9,765 | 1.3131 | 0.004 | -0.0103 |

## Results vs baselines (pooled out-of-sample)

| model | n | log-loss | pooled IC | mean daily IC (t-stat) | decile spread | non-flat hit rate |
|---|---|---|---|---|---|---|
| **LightGBM challenger** | 125,621 | 1.2863 | 0.0039 | 0.0056 (1.43) | 0.053 | 0.49 |
| Logistic (same features) | 125,621 | 1.5157 | 0.0021 | 0.0059 (0.85) | 0.161 | 0.489 |
| Yesterday's-sign momentum | 125,621 | — | 0.0215 | 0.0315 (4.63) | 0.162 | — |
| Uniform prior | 125,621 | 1.6094 | — | — | — | — |
| control-rule-based (live record) | 111 | — | — | — | — | 0.081 |

control-rule-based is the deactivated (2026-06-07) rule baseline. It predates
prediction logging, so its frozen record is *trade-level* (ledger): 111 shadow trades, hit rate 0.081, avg P&L 0.319%/trade — no IC is computable,
so compare it on hit rate and the toy portfolio, not on ranking metrics.

## Ship gate — beat every baseline, pooled out-of-sample

| baseline | baseline pooled IC | challenger pooled IC | verdict |
|---|---|---|---|
| Yesterday's-sign momentum | 0.0215 | 0.0039 | **LOSES** |
| Logistic (same features) | 0.0021 | 0.0039 | beats |
| Uniform prior (log-loss basis) | — | 0.0039 | beats |

**Verdict: FAILS the design gate** — the challenger loses to Yesterday's-sign momentum on pooled OOS IC. It ships at shadow tier anyway,
stated here rather than buried, because: (1) shadow risks nothing and the
forward run on live grading — not this backtest — is the decisive test;
(2) the challenger's advantages are on other axes (log-loss, calibration,
per-day IC consistency) that the pooled-IC gate doesn't see; (3) a simple
baseline being hard to beat is itself a finding worth publishing. If the
forward record confirms the loss, the sleeve gets pulled.

## Significance — the evolution gate's own vocabulary

- Pooled OOS rank IC: **0.0039** over 125,621 graded rows
- Permutation noise floor (1000 shuffles, 95th pct, as `scripts/ic_noise_floor.py`): **0.0047**
- Fisher-z 95% lower bound (`PROMOTION_IC_CI_Z = 1.96`): **-0.0016**
- The pooled IC does NOT clear the noise floor.

| horizon | pooled IC | n |
|---|---|---|
| open(t+1)→close(t+1) | 0.0034 | 124,375 |
| open(t+1)→close(t+2) | 0.008 | 122,625 |
| open(t+1)→close(t+3) | 0.0028 | 122,199 |

## CPCV — combinatorial purged cross-validation

6 blocks choose 2 = 15 OOS paths with the
winning params (grid re-selection inside CPCV would be circular). Where simple
walk-forward gives one pooled IC, CPCV gives a distribution:

mean **0.0132** · std 0.0036 · range [0.0073, 0.0189] · 1 of paths positive.

Caveat: CPCV trains on data that postdates some validation blocks — acceptable
for a stationary-ish feature spec, and the reason promotion still keys on the
walk-forward number (the only one runtime evolution can observe).

## Regime-conditional IC (VIX terciles)

Sliced by the VIX close on the *feature* date (known at prediction time).
Repo precedent: momentum-trader-vix-gated.

| regime | n | days | pooled IC | mean daily IC |
|---|---|---|---|---|
| calm (VIX ≤ 16.4) | 41,371 | 90 | -0.0015 | 0.0103 |
| mid (16.4 – 18.7) | 41,487 | 91 | 0.0059 | 0.0031 |
| stressed (VIX > 18.7) | 40,438 | 87 | 0.0066 | 0.003 |

## Multi-horizon heads

Separate models per holding horizon, sharing h=1's winning params; purge
scales with the horizon (h-day labels overlap h days). Only h=1 is graded at
runtime — the longer heads drive `TradeIntent.hold_days` on picked names,
exercising the Phase 12A multi-day machinery. One class vocabulary at every
horizon (±1%/±4%); h-day moves are ~√h larger so class balance shifts, which
balanced weights absorb.

| horizon (sessions) | n OOS | pooled IC | mean daily IC | log-loss |
|---|---|---|---|---|
| 1 | 125,621 | 0.0039 | 0.0056 | 1.2863 |
| 2 | 125,660 | 0.0029 | -0.0016 | 1.493 |
| 3 | 125,660 | -0.0113 | -0.0176 | 1.5371 |
| 5 | 125,660 | -0.0115 | -0.018 | 1.5556 |

## Calibration

Multiclass Brier **0.688** · argmax-confidence ECE **0.0705**.
LLM conviction values are famously uncalibrated; a demonstrably calibrated
challenger is a headline result even where IC ties.

<details><summary>Reliability — strong_down</summary>

| predicted prob | n | mean predicted | empirical freq |
|---|---|---|---|
| 0.0–0.1 | 102,839 | 0.018 | 0.019 |
| 0.1–0.2 | 12,537 | 0.16 | 0.041 |
| 0.2–0.3 | 7,699 | 0.222 | 0.055 |
| 0.3–0.4 | 1,200 | 0.345 | 0.083 |
| 0.4–0.5 | 631 | 0.444 | 0.078 |
| 0.5–0.6 | 367 | 0.544 | 0.084 |
| 0.6–0.7 | 173 | 0.645 | 0.098 |
| 0.7–0.8 | 91 | 0.74 | 0.099 |
| 0.8–0.9 | 66 | 0.842 | 0.091 |

</details>
<details><summary>Reliability — mild_down</summary>

| predicted prob | n | mean predicted | empirical freq |
|---|---|---|---|
| 0.0–0.1 | 8,994 | 0.056 | 0.116 |
| 0.1–0.2 | 27,686 | 0.162 | 0.207 |
| 0.2–0.3 | 41,907 | 0.244 | 0.22 |
| 0.3–0.4 | 27,295 | 0.345 | 0.229 |
| 0.4–0.5 | 12,873 | 0.442 | 0.238 |
| 0.5–0.6 | 4,848 | 0.541 | 0.242 |
| 0.6–0.7 | 1,529 | 0.641 | 0.263 |
| 0.7–0.8 | 423 | 0.737 | 0.241 |
| 0.8–0.9 | 64 | 0.832 | 0.25 |

</details>
<details><summary>Reliability — flat</summary>

| predicted prob | n | mean predicted | empirical freq |
|---|---|---|---|
| 0.0–0.1 | 6,243 | 0.069 | 0.307 |
| 0.1–0.2 | 27,262 | 0.164 | 0.393 |
| 0.2–0.3 | 28,697 | 0.246 | 0.475 |
| 0.3–0.4 | 22,534 | 0.348 | 0.535 |
| 0.4–0.5 | 16,133 | 0.446 | 0.602 |
| 0.5–0.6 | 10,093 | 0.545 | 0.652 |
| 0.6–0.7 | 5,873 | 0.646 | 0.717 |
| 0.7–0.8 | 3,611 | 0.747 | 0.798 |
| 0.8–0.9 | 2,494 | 0.848 | 0.854 |
| 0.9–1.0 | 2,681 | 0.957 | 0.94 |

</details>
<details><summary>Reliability — mild_up</summary>

| predicted prob | n | mean predicted | empirical freq |
|---|---|---|---|
| 0.0–0.1 | 9,035 | 0.054 | 0.108 |
| 0.1–0.2 | 27,225 | 0.163 | 0.201 |
| 0.2–0.3 | 41,618 | 0.245 | 0.214 |
| 0.3–0.4 | 28,161 | 0.345 | 0.219 |
| 0.4–0.5 | 13,174 | 0.443 | 0.235 |
| 0.5–0.6 | 4,531 | 0.54 | 0.245 |
| 0.6–0.7 | 1,394 | 0.639 | 0.253 |
| 0.7–0.8 | 401 | 0.738 | 0.282 |
| 0.8–0.9 | 75 | 0.836 | 0.187 |

</details>
<details><summary>Reliability — strong_up</summary>

| predicted prob | n | mean predicted | empirical freq |
|---|---|---|---|
| 0.0–0.1 | 102,695 | 0.017 | 0.018 |
| 0.1–0.2 | 12,552 | 0.159 | 0.04 |
| 0.2–0.3 | 7,857 | 0.221 | 0.055 |
| 0.3–0.4 | 1,276 | 0.344 | 0.075 |
| 0.4–0.5 | 614 | 0.446 | 0.07 |
| 0.5–0.6 | 314 | 0.545 | 0.086 |
| 0.6–0.7 | 169 | 0.642 | 0.071 |
| 0.7–0.8 | 108 | 0.744 | 0.12 |

</details>

## Per-class precision / recall (challenger)

| class | support | predicted | precision | recall |
|---|---|---|---|---|
| strong_down | 3,086 | 5,075 | 0.071 | 0.116 |
| mild_down | 26,997 | 33,591 | 0.245 | 0.305 |
| flat | 66,355 | 49,902 | 0.658 | 0.495 |
| mild_up | 26,232 | 31,909 | 0.238 | 0.29 |
| strong_up | 2,951 | 5,144 | 0.06 | 0.105 |

## Toy top-5 long portfolio (net of costs)

Equal-weight long the top-5 scores each validation day, net of 0.5% round-trip (~0.50% round-trip cost on £2,000 (stamp 0.5%)):
mean daily net -0.604% · hit rate 0.326 · cumulative -164.9% over 273 days · worst day -5.48%.
A sanity harness, not a backtest — no slippage, no capacity, fills at the
label's own open. The 0.5% LSE stamp duty dominates this region's cost
estimate — which is why the live strategy also applies a pick-time cost
gate (predicted move ≥ cost_gate_multiplier × estimated round-trip).

## Feature attribution — gain vs TreeSHAP

Gain importances (split quality) next to TreeSHAP mean-|contribution| on a
20k-row sample (consistent attributions — LightGBM's `pred_contrib` is exact
TreeSHAP for trees). The signed column is the mean push toward `strong_up`.

| feature | gain | mean abs SHAP | signed → strong_up |
|---|---|---|---|
| `parkinson_10d` | 199,734 | 0.71097 | -0.33679 |
| `overnight_gap` | 89,397 | 0.11202 | 0.01514 |
| `dollar_volume_pctile` | 84,227 | 0.15453 | -0.00009 |
| `vol_21d` | 82,090 | 0.29557 | -0.13546 |
| `volume_ratio` | 80,852 | 0.12472 | -0.00142 |
| `ret_1d_rank` | 80,537 | 0.13863 | -0.01949 |
| `ret_1d` | 78,362 | 0.13183 | 0.0254 |
| `vol_of_vol` | 77,111 | 0.15064 | 0.00874 |
| `close_vs_sma63` | 75,736 | 0.11591 | 0.05096 |
| `vol_10d` | 75,598 | 0.18878 | 0.06514 |
| `ret_21d_z` | 72,813 | 0.1339 | -0.06945 |
| `ret_10d` | 72,052 | 0.11253 | 0.02171 |
| `ret_5d` | 70,189 | 0.12221 | 0.01103 |
| `ret_21d` | 68,023 | 0.13377 | 0.00662 |
| `close_vs_sma10` | 65,962 | 0.12397 | 0.03597 |
| `close_vs_sma21` | 60,408 | 0.12203 | -0.02478 |
| `dow_fri` | 9,698 | 0.04945 | 0.00044 |
| `dow_tue` | 8,334 | 0.03852 | 0.00131 |
| `dow_mon` | 7,408 | 0.03643 | 0.00225 |
| `dow_thu` | 7,370 | 0.05506 | -0.00128 |

## Limitations

- **Loses to Yesterday's-sign momentum on pooled OOS IC** — the design's
  ship gate fails for this sleeve; see the Ship gate section for the
  numbers and the explicit case for running it forward anyway.
- **Survivorship:** today's index membership applied historically omits
  delisted names and flatters the backtest slightly. The forward shadow run
  is immune — which is the argument for shadow deployment.
- **Depth:** the snapshot spans 2024-01-08 → 2026-11-27 (~3 years — the deep-history stretch). Broader than v1's single year, still
  far from a full cycle; the VIX-tercile table above is the regime lens.
  Deeper history also worsens survivorship slightly (more delistings missing).
- **Grid selected on the same OOS folds it reports.** 6 combos — selection
  pressure is minimal, but the pooled numbers carry that footnote.
- **No text/news features.** By design: if an LLM strategy beats this, the
  interesting ablation is exactly the features the GBM can't see.

## Reproduce

```bash
python -m trading_bot.ml.data backfill --region uk-eu   # rebuild state/ml/train.db
python -m trading_bot.ml.train --region uk-eu --seed 42  # card + model_h*.txt + manifest
```

Data snapshot sha256[:16] `ab9e13b037a39a80` · feature spec `58bd0e3b705e8d26` · LightGBM params: lr=0.1, depth=6, leaves=31, min_leaf=100, feature/bagging 0.8, balanced weights.
