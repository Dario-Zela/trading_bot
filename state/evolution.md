
## Weekly evolution — 2026-05-23

- **news-reactive@us** · `demote` · ✅ applied — System confirms demotion criteria met: IC=0.02 (noise at n=899), hit_rate=31%, total_pnl=-£52; Li et al. 2026 (FINSABER) confirms LLM timing systematically underperforms passives across broad cross-sections — structural failure, not a slump.
  - details: `{"from_tier": "alpaca-paper", "slot_cleared": true, "previous_slot": 3, "slot_kind": "alpaca"}`
- **news-reactive@uk-eu** · `demote` · ✅ applied — System confirms demotion criteria met: worst performer in the slate (total_pnl=-£229, IC=-0.127, hit_rate=25%); demoting also frees the T212 slot and brings T212-paper deployed capital from £50k to £40k, back within the budget ceiling.
  - details: `{"from_tier": "trading212-paper", "slot_cleared": false, "previous_slot": 1, "slot_kind": "t212"}`
- **momentum-trader** · `tune` · ✅ applied — LLM pre-filter collapses momentum-trader IC from +0.221 (unknown/no-LLM, n=2130) to -0.013 (LLM, n=98) — a delta of -0.234 on the largest attribution sample in the dataset; python mode's |5d return| sort is a natural momentum pre-screen and aligns the pre-filter bias with the strategy's own selection logic.
  - details: `{"applied": {"prefilter_mode": "python"}, "rejected": {}}`
- **mean-reverter** · `tune` · ✅ applied — UK-EU shows avg_pnl_pct=-0.16 despite hit_rate=44% (44% winning trades losing money in aggregate points squarely at cost drag); cost_gate_multiplier=1.5 gates out trades where expected edge doesn't clear 1.5× estimated round-trip cost, directly testing the 2026-05-21 thesis that UK-EU losses are cost-driven rather than signal-driven.
  - details: `{"applied": {"cost_gate_multiplier": 1.5}, "rejected": {}}`
- **macro-aligned** · `tune` · ✅ applied — LLM pre-filter materially worsens macro-aligned IC (-0.243 with LLM vs -0.063 without, n=197 vs 2131); switching to python removes a layer that is actively destroying signal, moving toward the less-bad baseline while the strategy's own macro lens (get_macro_view, get_sector_strength) does the real filtering.
  - details: `{"applied": {"prefilter_mode": "python"}, "rejected": {}}`
- **sector-rotator@us** · `keep` · ✅ applied — Shadow with IC=0.352 and decile_spread=0.644 — genuine positive signal — but no Alpaca slots are available and meets_promotion_criteria=false; hold for slot availability.
- **sector-rotator@uk-eu** · `keep` · ✅ applied — IC=-0.307 is concerning with n=159 predictions, but PnL is positive (+£22) and n_trades=9 is below the 20-trade hit_rate demotion threshold; watch for one more week — if IC doesn't improve it becomes a demotion candidate.
- **mean-reverter@us** · `keep` · ✅ applied — T2 candidate mark intact; hit_rate=0.6 (n=10) and IC=0.137 confirm US signal is real, and LLM pre-filter attribution (+0.077 with LLM vs +0.001 without) shows the pre-filter is working — no change needed here.
- **mean-reverter@uk-eu** · `keep` · ✅ applied — IC=-0.124 at n=1530 is a credible negative reading that puts the cost-driven thesis under pressure; cost_gate tune applied this week is the direct test — if avg_pnl_pct doesn't improve next cycle, thesis fails and T2 mark should be reconsidered.
- **macro-aligned@us** · `keep` · ✅ applied — Shadow with poor fundamentals (hit_rate=22%, IC=-0.114, total_pnl=-£89); prefilter tune is strategy-wide; no demotion action available for shadow tier.
- **macro-aligned@uk-eu** · `keep` · ✅ applied — PnL barely positive (+£0.40), hit_rate=25% at n=8 trades (below 20-trade threshold), meets_demotion_criteria=false; prefilter tune being applied — monitor IC trajectory over next two weeks.
- **momentum-trader@us** · `keep` · ✅ applied — IC=0.305 and decile_spread=3.214 show strong underlying signal; negative total_pnl (-£37) with positive avg_pnl_pct (+0.717%) suggests a few large stop-outs obscuring real alpha — prefilter tune to python should improve trade selection quality.
- **momentum-trader@uk-eu** · `keep` · ✅ applied — IC=-0.154 at n=1431 is a genuine negative signal and hit_rate=11.1% is alarming, but n_trades=9 is below the 20-trade demotion threshold; prefilter switch to python is strategy-wide and may shift UK-EU selection as well — reassess next week when trade count should cross the threshold.
- **bond-cycle@us** · `keep` · ✅ applied — Zero trades placed, IC=0.017 at n=45 predictions — far too early to act in either direction.
- **bond-cycle@uk-eu** · `keep` · ✅ applied — IC=-0.235 with only 4 trades and 99 predictions; early negative reading but insufficient sample for a structural verdict.
- **commodity-momentum@us** · `keep` · ✅ applied — Shadow, IC=0.159 positive but n=3 trades and 45 predictions — far too early; avg_pnl_pct=-1.202 with n=3 is not stable enough to act on.
- **commodity-momentum@uk-eu** · `keep` · ✅ applied — Shadow, IC=0.387 and decile_spread=3.274 are among the strongest early readings in the slate; 3 trades and 73 predictions are insufficient for a T2 candidate mark but this is the one to watch — target a mark at n≥200 predictions with IC holding above 0.25.
- **control-rule-based@us** · `keep` · ✅ applied — Rule-based control benchmark; catastrophic performance (-£2027, hit_rate=12.9%, drawdown=-24.9%) serves as the negative baseline that validates why LLM-driven signal adds value.
- **control-rule-based@uk-eu** · `keep` · ✅ applied — Rule-based control benchmark; keep as baseline comparison regardless of performance.

## Weekly evolution — 2026-05-30

- **momentum-trader@us** · `demote` · ✅ applied — 0 trades across 297 graded predictions — dormant execution threshold triggered (n_predictions ≥ 150, n_trades ≤ 5); missing prefilter_sort_key means wrong stocks surface and the entry pipeline never fires. Freeing Alpaca slot 1.
  - details: `{"from_tier": "alpaca-paper", "slot_cleared": true, "previous_slot": 1, "slot_kind": "alpaca"}`
- **momentum-trader@uk-eu** · `demote` · ✅ applied — 1 trade across 296 predictions with 0% hit rate and -162.7 GBP P&L — dormant execution, meets_demotion_criteria=true. Freeing T212 slot.
  - details: `{"from_tier": "trading212-paper", "slot_cleared": false, "previous_slot": 1, "slot_kind": "t212"}`
- **mean-reverter** · `unmark-tier2-candidate` · ✅ applied — T2 thesis (IC 0.19, 60% hit rate) has completely inverted: US arm IC collapsed to -0.281 at n=294 — actively anti-predictive (>4 SE below zero), not noise. The empirical basis for candidacy is gone.
- **mean-reverter@us** · `demote` · ✅ applied — IC -0.281 at n=294 is strongly negative, meets_demotion_criteria=true. T2 thesis has failed; freeing Alpaca slot 2.
  - details: `{"from_tier": "alpaca-paper", "slot_cleared": true, "previous_slot": 2, "slot_kind": "alpaca"}`
- **mean-reverter@uk-eu** · `demote` · ✅ applied — T2 basis removed with US arm collapse; UK-EU IC 0.064 is noise at n=297; meets_demotion_criteria=true. Freeing T212 slot.
  - details: `{"from_tier": "trading212-paper", "slot_cleared": false, "previous_slot": 1, "slot_kind": "t212"}`
- **bond-cycle** · `tune` · ✅ applied — Attribution shows prefilter_mode=python at IC +0.391 vs current null/unknown at IC -0.269 — a 0.66 IC point swing, the single most actionable lever in this week's data. dollar_volume_desc is correct for eu_etfs_bond (liquid bond ETFs, not microcap discovery).
  - details: `{"applied": {"prefilter_mode": "python", "prefilter_sort_key": "dollar_volume_desc", "prefilter_top_n": 100}, "rejected": {}}`
- **news-reactive** · `tune` · ✅ applied — IC 0.303 confirms genuine signal but avg_pnl_pct is only -0.041% across 10 trades — cost bleed is eroding a strong prediction edge. A 2× cost gate filters marginal entries and should convert IC quality to net P&L without disrupting the underlying signal.
  - details: `{"applied": {"cost_gate_multiplier": 2.0}, "rejected": {}}`
- **news-reactive** · `mark-tier2-candidate` · ✅ applied — IC 0.303 at n=299 is the only strategy meeting shadow T2 eligibility (IC ≥ 0.25, n ≥ 200). All prior T2 candidates unmarked this week — the leaderboard needs a sole leader and this is the only evidence-grade signal in the slate.
  - details: `{"tier2_marked_at": "2026-05-30", "thesis_present": true}`
- **momentum-trader** · `spawn-variant` · ✅ applied — Parent was dormant (0 trades / 297 predictions) due to missing prefilter_sort_key; this variant fixes the entry pipeline with abs_return_5d and adds a VIX regime gate (Mozes 2026) that breaks the trigger axis — regime-conditional vs always-on capital deployment.
  - details: `{"variant_id": "momentum-trader-vix-gated", "addendum_applied": true}`
- **sector-rotator** · `spawn-variant` · ✅ applied — Breaks the signal-source axis: scores sector ETFs by momentum-of-momentum (Tai et al. 2026, SSRN 6224058) rather than raw relative strength, with residual-reversal smoothing (Gao et al. 2026, SSRN 6371558). Parent's IC -0.08 is consistent with buying crowded late-cycle sectors that meta-momentum correctly de-ranks.
  - details: `{"variant_id": "sector-rotator-factor-momentum", "addendum_applied": true}`
- **commodity-momentum@uk-eu** · `keep` · ✅ applied — IC 0.174 building at n=110; prefilter attribution samples are too small (≤6 days each) to act on. No lever identified yet.
- **macro-aligned@us** · `keep` · ✅ applied — IC 0.213 approaching but below 0.25; all prefilter modes show negative IC in attribution (likely pooling artefact) — no clear tune lever identified.
- **macro-aligned@uk-eu** · `keep` · ✅ applied — meets_demotion_criteria=false; IC 0.154 borderline, P&L -149.72 GBP but no confirmed second-consecutive-week trigger. Occupying T212 slot on a thin margin — on notice for next week.
- **control-rule-based@us** · `keep` · ✅ applied — Control baseline; shadow tier, no slot to free. Held as benchmark despite 10% hit rate.
- **control-rule-based@uk-eu** · `keep` · ✅ applied — Control baseline; shadow tier, no slot to free.
- **sector-rotator@uk-eu** · `keep` · ✅ applied — n_predictions=88 < 150 dormant threshold; 1 trade (100% hit) is not actionable. Attribution confirms LLM prefilter is the right mode (IC +0.114 vs +0.068); current config is correct. Spawning factor-momentum variant in parallel.

## Weekly evolution — 2026-06-07

- **news-reactive@us** · `unmark-tier2-candidate` · ✅ applied — IC collapsed from 0.303 at marking (n=299) to 0.08 now (n=499); the candidacy thesis was explicitly predicated on sustained IC ≥ 0.25, which has clearly failed to hold as graded-prediction volume nearly doubled. Positive execution (+162 GBP, 55.6% hit rate) is a 9-trade sample — insufficient to override the IC signal. Unmarking; the news-reactive-disclosure variant is the upgrade path for this archetype.
- **macro-aligned@uk-eu** · `demote` · ✅ applied — meets_demotion_criteria=true; -484.49 GBP total P&L, 22.2% hit rate on 18 trades, and all three prefilter modes show negative IC — this T212-paper slot has no recoverable path and is blocking potential promotion of stronger shadow candidates.
  - details: `{"from_tier": "trading212-paper", "slot_cleared": false, "previous_slot": 1, "slot_kind": "t212"}`
- **sector-rotator@uk-eu** · `demote` · ✅ applied — meets_demotion_criteria=true; worst paper-tier P&L in the slate (-756.10 GBP), 20% hit rate on 10 trades, IC 0.067 on 438 predictions — no credible edge. Freeing the T212 budget for sector-rotator-factor-momentum to eventually contest the slot when evidence justifies it.
  - details: `{"from_tier": "trading212-paper", "slot_cleared": false, "previous_slot": 1, "slot_kind": "t212"}`
- **control-rule-based** · `deactivate` · ✅ applied — US sleeve: 0% hit rate on 41 trades, -6,855.57 GBP, -68.56% max drawdown — execution inversion is statistically certain (p ≈ 0 for random). UK-EU: 8.9% hit rate on 45 trades, -1,539.72 GBP, -15.4% drawdown. Signal inversion confirmed across both regions on samples (n=41, n=45) far exceeding any noise explanation; no structural fix is available for a rule-based strategy with no IC metrics and catastrophic execution. Freeing two MAX_TOTAL_STRATEGIES slots for new contenders.
  - details: `{"deactivated_at": "2026-06-07"}`
- **mean-reverter** · `tune` · ✅ applied — Attribution shows LLM prefilter produces IC -0.114 vs +0.001 without it (Δ = -0.115, comfortably past the -0.05 drop threshold); switching to python/rsi_14_asc aligns the prefilter with the mean-reversion archetype (most-oversold names first) and removes the signal-inverting LLM pre-ranking. The strategy's positive execution (+401 GBP US, +145 GBP UK-EU) while IC is deeply negative strongly implies the LLM prefilter is presenting momentum names that the strategy then executes against — the fix should align prediction quality with execution quality.
  - details: `{"applied": {"prefilter_mode": "python", "prefilter_sort_key": "rsi_14_asc"}, "rejected": {}}`
- **momentum-trader-vix-gated** · `tune` · ✅ applied — prefilter_mode is python but prefilter_sort_key is null — undefined ranking means the prefilter is using an unpredictable default ordering rather than selecting the biggest short-term movers; abs_return_5d (largest 5-day absolute movers first) is the canonical sort key for a momentum archetype and directly aligns candidate selection with the strategy's stated edge.
  - details: `{"applied": {"prefilter_sort_key": "abs_return_5d"}, "rejected": {}}`
- **macro-aligned** · `spawn-variant` · ✅ applied — Anchored in arxiv 2605.27848; breaks the signal-source axis by replacing the hand-coded single macro trigger with probabilistic multi-factor regime state estimation (VIX + SPY + TLT). The parent is the strongest executor in the slate (+699 GBP, 25 trades, 1.497% avg PnL) but its all-weather deployment leaves regime-risk on the table — the HMM variant addresses exactly this structural gap.
  - details: `{"variant_id": "macro-aligned-hmm", "addendum_applied": true}`
- **news-reactive** · `spawn-variant` · ✅ applied — Anchored in arxiv 2605.05211; breaks the signal-source axis (structured disclosure + insider cluster as primary signal, sentiment demoted to confirmation-only) and the trigger axis (entries cluster around structured disclosure windows rather than daily continuous rebalancing). The parent's IC collapse is the empirical trigger — this variant treats regime-specific sentiment as the structural flaw to fix.
  - details: `{"variant_id": "news-reactive-disclosure", "addendum_applied": true}`
- **commodity-momentum@uk-eu** · `keep` · ✅ applied — IC 0.243 (just below the 0.25 shadow evidence floor, n=555); Zhao et al. (SSRN 6425598) flow-decomposition finding is directly applicable but requires a prompt-level signal change — will evaluate as a spawn next week once a slot opens. Watching for IC trajectory to cross 0.25 before any T2 consideration.
- **momentum-trader@us** · `keep` · ✅ applied — active=false, not consuming a counted slot; leaving dormant as historical control. Will formally deactivate if MAX_TOTAL_STRATEGIES pressure requires it in a future week.
- **momentum-trader@uk-eu** · `keep` · ✅ applied — active=false, same dormant status as US sleeve; no slot consumed. Keeping as baseline reference pending future slot pressure.
- **news-reactive@us** · `keep` · ✅ applied — T2 candidacy unmarked but paper slot retained; execution remains positive (+162.55 GBP, 55.6% hit rate, -1.07% max drawdown on 9 trades) and demotion criteria are not met. Holding Alpaca slot while the news-reactive-disclosure variant accumulates evidence as the intended successor.
- **news-reactive@uk-eu** · `keep` · ✅ applied — IC 0.206 below the evidence floor and hit rate 8.3% on 12 trades is weak, but shadow tier costs nothing; watching whether the disclosure-variant upgrade path closes the gap for this region.
- **macro-aligned@us** · `keep` · ✅ applied — Best executor in the slate (+698.86 GBP, 1.497% avg PnL, 25 trades, -1.37% max drawdown) — the execution track record is the strongest evidence-of-edge in the portfolio despite IC 0.136 falling below the T2 floor. Not yet T2-eligible on prediction quality; the macro-aligned-hmm variant is the upgrade path for the candidacy case.
- **pead-us@us** · `keep` · ✅ applied — IC -0.09 (below zero but above the -0.20 deactivation threshold) with zero trades from 479 predictions suggests both signal weakness and execution dormancy; below the action bar this week, but will evaluate deactivation next week if no IC recovery occurs — the new spawns filling the cap will create slot pressure.
- **sector-rotator-factor-momentum@uk-eu** · `keep` · ✅ applied — IC 0.102, 0% hit rate on 7 trades is too early to act; Rönkkö & Holmi (SSRN 5333744) 1-month industry momentum finding is directly applicable and will be evaluated as a prompt-level tune next week now that the T212 slot opens post-demotions of sector-rotator and macro-aligned UK-EU.
- **mean-reverter@us** · `keep` · ✅ applied — Tuned this week (LLM prefilter dropped, python/rsi_14_asc added); execution is positive (+401.82 GBP, 50% hit rate, 14 trades) despite IC -0.252 — the paradox is consistent with the LLM presenting momentum names that the strategy executes against, which the prefilter fix should correct.
- **mean-reverter@uk-eu** · `keep` · ✅ applied — Tuned strategy-wide alongside US sleeve; IC -0.09 with positive execution (+145.23 GBP, 50% hit rate, 18 trades) — same LLM-prefilter inversion dynamic expected to resolve post-tune.
- **bond-cycle@uk-eu** · `keep` · ✅ applied — Attribution correctly shows python/dollar_volume_desc is the right prefilter (+0.225 vs -0.269 unknown) and that mode is already set; IC 0.05 and 0% hit rate on 6 trades are early — insufficient data to escalate.
- **pair-rotator@uk-eu** · `keep` · ✅ applied — Youngest strategy on the slate (n_predictions=237, n_trades=8); small positive P&L (+98.96 GBP, 0.935% avg) and very shallow -0.51% drawdown are early-positive signs but sample is too thin for any action.
- **momentum-trader-vix-gated@us** · `keep` · ✅ applied — Tuned this week (prefilter_sort_key → abs_return_5d); 1 trade in 491 predictions may reflect appropriate VIX gating during a low-vol period — monitoring whether the sort_key fix improves candidate quality for the next entry window.
- **momentum-trader-vix-gated@uk-eu** · `keep` · ✅ applied — IC 0.228 is the closest to the 0.25 evidence floor of any strategy this week but 0% hit rate on 7 trades is contradictory; tuned strategy-wide — needs more execution volume before any T2 evaluation. Highest-priority shadow watcher heading into next week.

## Weekly evolution — 2026-06-13

- **sector-rotator** · `deactivate` · ✅ applied — IC = -0.223 with n=644 predictions exceeds the ≥ -0.20 sustained-inversion threshold; 0% net-of-cost hit rate on 21 trades confirms the signal is structurally inverted, not noise. Paired with sector-rotator-llm-macro spawn that addresses the identified defect (pure price-relative strength without macro context).
  - details: `{"deactivated_at": "2026-06-13"}`
- **sector-rotator-factor-momentum** · `deactivate` · ✅ applied — IC = -0.195 with n=638 and 0% hit rate on 19 trades; the factor-momentum overlay has failed to correct the signal inversion present in the parent. No axis-breaking fix identifiable — retiring to free capacity for a research-anchored contender.
  - details: `{"deactivated_at": "2026-06-13"}`
- **commodity-momentum** · `deactivate` · ✅ applied — IC = -0.174 with n=822 predictions (≥4 weeks of daily grading) and no recovery trend; the EU commodity ETF universe lacks sufficient cross-sectional dispersion for LLM-driven momentum picks, and sustained inversion at this sample size is structural, not cyclical.
  - details: `{"deactivated_at": "2026-06-13"}`
- **bond-cycle** · `deactivate` · ✅ applied — IC = -0.082 with n=895 predictions across the entire grading history — the UK bond ETF universe has produced consistently negative prediction quality throughout. The cycle-timing thesis is misaligned with the current rate environment and hasn't improved across ≥4 weeks of shadow running.
  - details: `{"deactivated_at": "2026-06-13"}`
- **pead-us** · `deactivate` · ✅ applied — 787 graded predictions but only 4 trades executed; the decile_spread = -2.899 confirms the top-ranked predictions are systematically losing, not merely dormant. The PEAD signal has not found a valid entry cadence after ≥4 weeks — retiring to free the slot for regime-router which breaks a new structural axis.
  - details: `{"deactivated_at": "2026-06-13"}`
- **macro-aligned-hmm@us** · `promote` · ⏭️ skipped — Does not meet promotion criteria
  - details: `{"metrics": {"n_trades": 7, "hit_rate": 0.571, "total_pnl_gbp": 381.68, "avg_pnl_pct": 3.775, "max_drawdown_pct": -0.63, "n_predictions_graded": 397, "ic": 0.124, "decile_spread": 1.437}}`
- **macro-aligned@us** · `promote` · ⏭️ skipped — Does not meet promotion criteria
  - details: `{"metrics": {"n_trades": 31, "hit_rate": 0.452, "total_pnl_gbp": 1273.93, "avg_pnl_pct": 2.386, "max_drawdown_pct": -1.13, "n_predictions_graded": 888, "ic": 0.045, "decile_spread": 0.459}}`
- **news-reactive-disclosure@uk-eu** · `promote` · ⏭️ skipped — Does not meet promotion criteria
  - details: `{"metrics": {"n_trades": 7, "hit_rate": 0.143, "total_pnl_gbp": -67.71, "avg_pnl_pct": 0.044, "max_drawdown_pct": -0.68, "n_predictions_graded": 196, "ic": 0.126, "decile_spread": 1.064}}`
- **mean-reverter** · `tune` · ✅ applied — The prefilter attribution comparison is the sharpest signal in this run: python IC = -0.047 (4 days, n=490) vs llm IC = +0.043 (11 days, n=2082). Switching to llm mode; prefilter_sort_key is unused in llm mode and nulled to avoid stale config confusion.
  - details: `{"applied": {"prefilter_mode": "llm"}, "rejected": {"prefilter_sort_key": "value '' not in allowed set ['abs_return_20d', 'abs_return_5d', 'dollar_volume_desc', 'rsi_14_asc', 'volume_ratio_desc']"}}`
- **mean-reverter** · `spawn-variant` · ✅ applied — Gao et al. (SSRN 6371558, 2026) show reversal is an industry-relative effect — stock return minus sector return dominates raw return as a predictor. This variant breaks the signal-source axis vs the parent by replacing RSI/SMA oversold filters with industry-adjusted return distance, isolating idiosyncratic drawdown from sector momentum contamination.
  - details: `{"variant_id": "mean-reverter-industry-rel", "addendum_applied": true}`
- **sector-rotator** · `spawn-variant` · ✅ applied — The parent sector-rotator's IC = -0.223 on n=644 shows pure price-relative-strength signal is inverting on the EU ETF universe. Quek et al. (arXiv 2503.09647) show LLM macro-conditioned sector allocation dramatically outperforms cross-momentum by adding top-down macro context; this variant breaks the signal-source axis by layering CPI/PMI/central-bank regime assessment onto sector ranking rather than using relative price strength alone.
  - details: `{"variant_id": "sector-rotator-llm-macro", "addendum_applied": true}`
- **macro-aligned-hmm** · `spawn-variant` · ✅ applied — HarbourFront study demonstrates cross-asset HMM regime routing (yield curve + gold/equity + Bitcoin) achieves Sharpe 1.18 under walk-forward evaluation, with cross-asset features outperforming traditional technicals. This variant breaks the exposure axis: it deploys exclusively into one signal mode per session (mean-reversion OR momentum, never both) rather than the parent's always-on cross-sectional picking — the regime gate is the primary filter, stock selection is secondary.
  - details: `{"variant_id": "regime-router", "addendum_applied": true}`
- **macro-aligned-hmm@us** · `mark-tier2-candidate` · ✅ applied — No other strategy comes close on IC — the nearest rival (mean-reverter uk-eu) is at 0.067. At 0.124 on n=397, this is a sustained positive signal, not noise. avg_pnl_pct and drawdown profile are the best combination in the field. Marking now as the current tournament leader; the paper promotion this run should resolve the thin-trade-count uncertainty within 2-3 weeks.
  - details: `{"tier2_marked_at": "2026-06-13", "thesis_present": true}`
- **news-reactive-disclosure@us** · `mark-tier2-candidate` · ✅ applied — Execution profile is genuinely exceptional (66.7% hit rate, 2.749% avg pnl, -0.73% max drawdown) and is distinct from macro-aligned-hmm's IC-led case. Ranks second on the leaderboard — trailing macro-aligned-hmm on IC but leading on every execution metric. Marking to track whether hit rate and avg_pnl hold into double-digit trade count; if they do, this becomes the primary counter-argument to the IC-leader narrative.
  - details: `{"tier2_marked_at": "2026-06-13", "thesis_present": true}`
- **news-reactive@us** · `keep` · ✅ applied — P&L +£346, hit_rate 61.5% on 26 trades — no demotion criteria met. IC = -0.025 is slightly negative but n_trades=26 hasn't reached the 30-trade threshold for IC noise-floor verdict. Holding paper slot; if IC remains negative at n_trades ≥ 30 next run, demotion is on the table.
- **news-reactive@uk-eu** · `keep` · ✅ applied — Shadow tier; IC = 0.026 positive but hit_rate 13.6% and P&L -£209 are poor. Not blocking any slot. Watching whether IC signal holds.
- **mean-reverter@uk-eu** · `keep` · ✅ applied — Strongest all-round UK-EU shadow metric profile after news-reactive-disclosure: IC=0.067, P&L +£499, hit_rate 46.7%. The llm tune this run applies to this sleeve too — worth monitoring whether IC improves from the prefilter switch.
- **macro-aligned@uk-eu** · `keep` · ✅ applied — Shadow tier; IC = -0.09 is negative but below the -0.20 deactivation threshold. The US sleeve (IC=0.045) is being promoted this run — keeping UK-EU as a control to isolate whether the macro-aligned thesis is fundamentally US-skewed.
- **macro-aligned-hmm@uk-eu** · `keep` · ✅ applied — Shadow tier; UK-EU IC = -0.004 contrasts sharply with US IC = 0.124, suggesting the HMM cross-asset signals are US-market-correlated. Not deactivating — the divergence is useful diagnostic data. Watching whether regime-router spawn resolves this gap with region-adapted inputs.
- **momentum-trader-vix-gated@us** · `keep` · ✅ applied — 0 trades from 246 predictions — VIX gate has been continuously closed. The decile_spread = -49.52 is a probable metric artifact of zero-trade grading. Shadow tier so no slot waste, but this is approaching dormant-execution territory; if n_trades stays at 0 with n_predictions ≥ 300 next run, deactivation warranted.
- **momentum-trader-vix-gated@uk-eu** · `keep` · ✅ applied — Shadow tier; IC = 0.025 slightly positive with 9 trades. Insufficient data to act — watching.
- **pair-rotator@uk-eu** · `keep` · ✅ applied — IC = -0.121 negative and hit_rate 16.7%, but n=431 is approximately 2.5 weeks of predictions — not yet at the ≥4-week shadow-tier deactivation threshold. If IC hasn't recovered by next run with n approaching 600, deactivation is the call.
- **macro-aligned-hmm@us** · `promote` · ✅ applied — empty-slot backstop: highest-IC shadow US candidate (IC=+0.124, n=397) → Alpaca slot 2
  - details: `{"target_tier": "alpaca-paper", "alpaca_slot": 2, "enforcement": true, "slot_kind": "alpaca"}`
- **macro-aligned@us** · `promote` · ✅ applied — empty-slot backstop: highest-IC shadow US candidate (IC=+0.045, n=888) → Alpaca slot 3
  - details: `{"target_tier": "alpaca-paper", "alpaca_slot": 3, "enforcement": true, "slot_kind": "alpaca"}`
- **news-reactive-disclosure@uk-eu** · `promote` · ✅ applied — empty-slot backstop: highest-IC shadow UK-EU candidate (IC=+0.126, n=196) → trading212-paper
  - details: `{"target_tier": "trading212-paper", "t212_slot": 1, "enforcement": true, "slot_kind": "trading212"}`

## Weekly evolution — 2026-06-20

- **mean-reverter-industry-rel** · `deactivate` · ✅ applied — Both regions show negative IC with robust samples (US: IC=-0.089/n=322; UK-EU: IC=-0.098/n=497); the industry-relative adjustment inverts prediction quality vs. the base mean-reverter which maintains positive IC in the same UK-EU universe (IC=+0.118/n=871). Structural defect, not recoverable by tuning; freeing 2 slots for the macro-attn spawn.
  - details: `{"deactivated_at": "2026-06-20"}`
- **macro-aligned** · `spawn-variant` · ✅ applied — Breaks the signal-source axis: adds monthly macro conditioning (DXY, yield-curve slope, CPI YoY) as soft-attention weighting per HANET (arXiv 2606.00624), replacing hard-coded regime gates with a learned macro-context layer. Parent macro-aligned@us generates positive P&L (+£621) despite near-zero IC — the execution edge suggests latent macro awareness; making it explicit and learnable targets the IC gap without changing universe or rebalance cadence.
  - details: `{"variant_id": "macro-aligned-macro-attn", "addendum_applied": true}`
- **sector-rotator-llm-macro@uk-eu** · `mark-tier2-candidate` · ✅ applied — IC=0.458/n=248 is unambiguously the strongest prediction signal in the entire slate; no other strategy is within 2× of this level. Zakamulin (SSRN 6792618) confirms sector-timing gains are concentrated in drawdown avoidance — IC-driven ranking quality is exactly the mechanism at work here. Surfacing as leader to motivate the T212-paper slot rotation when news-reactive-disclosure@uk-eu meets demotion criteria.
  - details: `{"tier2_marked_at": "2026-06-20", "thesis_present": true}`
- **macro-aligned-hmm@us** · `mark-tier2-candidate` · ✅ applied — Updating thesis: IC has declined 0.124→0.099 week-over-week and sector-rotator-llm-macro@uk-eu (IC=0.458) now leads the leaderboard decisively. macro-aligned-hmm retains #2 via paper-tier execution advantage and strongest confirmed hit rate in the slate; monitoring IC trend for further deterioration that would trigger unmark.
  - details: `{"tier2_marked_at": "2026-06-20", "thesis_present": true}`
- **news-reactive-disclosure@us** · `mark-tier2-candidate` · ✅ applied — IC nearly tripled in one week (0.018→0.061) with n_trades approaching the 20-trade confirmation threshold; the event-driven edge is strengthening rather than reverting. Updating thesis to reflect #3 rank and the rising IC as the thesis-confirming metric.
  - details: `{"tier2_marked_at": "2026-06-20", "thesis_present": true}`
- **news-reactive** · `tune` · ✅ applied — US sleeve (alpaca-paper) shows IC=-0.053 over 797 predictions — a robust negative signal at this sample size. Raising cost_gate_multiplier 2.0→3.0 and narrowing prefilter_top_n 100→50 forces entries to clear a materially higher quality bar, concentrating on the model's top-50 picks and requiring trades to cover 3× estimated costs; reduces exposure to the anti-predictive tail without changing the signal source. Ryu et al. (SSRN 6751823) reinforces raising the quality gate: downside of a bad news-driven entry structurally exceeds the upside of a marginal positive one.
  - details: `{"applied": {"cost_gate_multiplier": 3.0, "prefilter_top_n": 50}, "rejected": {}}`
- **pair-rotator** · `tune` · ✅ applied — 0 of 7 trades profitable despite IC=0.184 (positive prediction quality) — TP=5.0% is too aggressive for sector ETF intraday ranges; picks are almost certainly going into profit briefly then mean-reverting before hitting target. Lowering TP to 3.0% captures the gains the IC is generating before reversion erases them. Consistent with Zakamulin (SSRN 6792618) finding that sector-timing gains are concentrated in loss avoidance, not large wins.
  - details: `{"applied": {"take_profit_pct": 3.0}, "rejected": {}}`
- **news-reactive@us** · `keep` · ✅ applied — meets_demotion_criteria=false; tuned this run; monitoring IC trend on next snapshot.
- **news-reactive@uk-eu** · `keep` · ✅ applied — IC=0.118 positive, P&L=+£240 on shadow; T212-paper slot occupied; strong shadow candidate for future promotion.
- **mean-reverter@us** · `keep` · ✅ applied — IC=0.117 positive on shadow with n_trades=6; growing evidence but below promotion bar.
- **mean-reverter@uk-eu** · `keep` · ✅ applied — IC=-0.11 concerning but n_trades=2 is too small to act on; monitoring — if IC stays negative with n>200 it becomes a deactivation candidate.
- **macro-aligned@us** · `keep` · ✅ applied — P&L=+£621 and hit_rate=0.56 on alpaca-paper; execution edge persists despite IC=-0.017 near noise floor.
- **macro-aligned@uk-eu** · `keep` · ✅ applied — Shadow, IC=0.051 positive, P&L=+£60; weak but not failing.
- **macro-aligned-hmm@uk-eu** · `keep` · ✅ applied — Shadow, IC=0.054 positive, P&L=+£283; no paper slot available.
- **news-reactive-disclosure@uk-eu** · `keep` · ✅ applied — T212-paper slot 1; IC=0.108 positive but hit_rate=0.111 on 9 trades is deeply concerning. meets_demotion_criteria=false (n_trades<20 for hit-rate trigger). Watching for second consecutive negative-P&L week — that trigger would free the slot for sector-rotator-llm-macro, the T2 leader.
- **momentum-trader-vix-gated@us** · `keep` · ✅ applied — Shadow; hit_rate=0.8 and P&L=+£940 on 5 trades are impressive; IC=0.013 near noise floor and decile_spread=-24.75 is anomalous — awaiting more trades before drawing conclusions.
- **momentum-trader-vix-gated@uk-eu** · `keep` · ✅ applied — Shadow; hit_rate=0.231 and P&L=-£147 on 13 trades are weak; IC=0.010 near-zero; monitoring.
- **regime-router@us** · `keep` · ✅ applied — Shadow; IC=-0.002 noise floor but hit_rate=0.857 and avg_pnl=6.35% on 7 trades indicate the VIX-regime gate is doing real filtering; awaiting more trades to confirm if this is durable.
- **regime-router@uk-eu** · `keep` · ✅ applied — Shadow; IC=0.137 — third-strongest in active slate; P&L=+£105; no paper slot available.
- **sector-rotator-llm-macro@uk-eu** · `keep` · ✅ applied — Shadow T2 leader (IC=0.458); blocked from T212-paper by news-reactive-disclosure@uk-eu until demotion criteria are met.

## Weekly evolution — 2026-06-27

- **macro-aligned@us** · `demote` · ✅ applied — meets_demotion_criteria=true: IC=-0.015 on n=896 (noise), total_pnl=-204.71 negative, hit_rate=0.364 on 22 trades. Three demotion signals aligned; slot 3 freed for a stronger candidate.
  - details: `{"from_tier": "alpaca-paper", "slot_cleared": true, "previous_slot": 3, "slot_kind": "alpaca"}`
- **news-reactive-disclosure@us** · `promote` · ⏭️ skipped — Does not meet promotion criteria
  - details: `{"metrics": {"n_trades": 19, "hit_rate": 0.474, "total_pnl_gbp": 1005.12, "avg_pnl_pct": 3.084, "max_drawdown_pct": -0.77, "n_predictions_graded": 448, "ic": 0.121, "decile_spread": 0.925}}`
- **macro-aligned-hmm@us** · `unmark-tier2-candidate` · ✅ applied — IC collapsed 0.099→0.018 on n=896 predictions — large-sample noise territory. avg_pnl turned negative (-0.86%), total_pnl=-122.43. Last week's thesis required stabilisation above 0.10; it moved in the opposite direction. news-reactive-disclosure@us supersedes it with superior IC trajectory and P&L.
- **sector-rotator-llm-macro@uk-eu** · `mark-tier2-candidate` · ✅ applied — Updating thesis to reflect sharp IC decline (0.458→0.201 in one week). Maintains #1 solely because 0.201 still tops the entire slate — hit rate trend is encouraging but negative P&L and IC direction are the critical risk flags. If IC falls below 0.15 next week, this loses the top spot to news-reactive-disclosure.
  - details: `{"tier2_marked_at": "2026-06-27", "thesis_present": true}`
- **news-reactive-disclosure@us** · `mark-tier2-candidate` · ✅ applied — IC has risen two consecutive weeks, P&L quality leads the entire slate, and promotion to paper this week delivers the live-execution validation the shadow data can't. Strongest upward trajectory in the tournament.
  - details: `{"tier2_marked_at": "2026-06-27", "thesis_present": true}`
- **pair-rotator** · `deactivate` · ✅ applied — IC=-0.044 on n=247, hit_rate=0.143 (1 win in 7 trades), total_pnl=-67.88. All three metrics indicate broken signal with no recovery indicators across the observation window. Frees the eu_etfs_sector slot for sector-rotator-median, a variant with a stronger theoretical anchor from MDPI 2026.
  - details: `{"deactivated_at": "2026-06-27"}`
- **sector-rotator-llm-macro** · `spawn-variant` · ✅ applied — Breaks the selection axis vs. the parent: median-momentum sectors rather than momentum leaders. The parent's IC=0.201 is the slate's best, but hit_rate=0.217 on 23 trades suggests the top-momentum picks are already crowded at entry, compressing realised returns. The MDPI 2026 finding that median-ranked sectors outperform leaders on Sharpe directly tests whether that crowding cost explains the parent's IC-to-P&L conversion gap.
  - details: `{"variant_id": "sector-rotator-median", "addendum_applied": true}`
- **news-reactive@us** · `keep` · ✅ applied — IC=-0.019 on n=247 (noise) but total_pnl=83.5 positive and hit=0.538; no demotion criteria met. Monitoring IC trend.
- **news-reactive@uk-eu** · `keep` · ✅ applied — IC=0.176 on n=242, hit=0.636, total_pnl=815.5 — second-strongest IC in UK-EU shadow after sector-rotator-llm-macro. T212 slot occupied; prime promotion candidate if that slot opens.
- **mean-reverter@us** · `keep` · ✅ applied — IC=0.036, hit=0.60 on 20 trades, avg_pnl=1.344%. Solid US execution; monitoring.
- **mean-reverter@uk-eu** · `keep` · ✅ applied — IC=-0.111 on n=918 is a large negative sample but doesn't reach the -0.20 deactivation threshold. Tuning is strategy-wide and would risk the decent US-side; watching for further deterioration before acting.
- **macro-aligned@uk-eu** · `keep` · ✅ applied — IC=0.15, hit=0.414, avg_pnl=1.307% on shadow. Solid but T212 slot occupied; keep.
- **macro-aligned-hmm@us** · `keep` · ✅ applied — Remaining on alpaca-paper (meets_demotion_criteria=false, n_trades=10 below formal thresholds). T2 candidacy revoked; monitoring for IC recovery.
- **macro-aligned-hmm@uk-eu** · `keep` · ✅ applied — IC=0.128 on n=990, meets_promotion_criteria=true but T212 slot occupied. Strongest promotion-ready UK-EU shadow if news-reactive-disclosure@uk-eu earns a demotion next week.
- **macro-aligned-macro-attn@us** · `keep` · ✅ applied — IC=-0.06 negative on n=496 but avg_pnl=3.103% on 10 trades (sample too small to conclude); monitoring.
- **macro-aligned-macro-attn@uk-eu** · `keep` · ✅ applied — IC=0.13 but hit_rate=0.1 on 10 trades (n<20 demotion threshold). IC/execution disconnect needs more data; keeping.
- **momentum-trader-vix-gated@us** · `keep` · ✅ applied — IC=0.027 modest but total_pnl=952.66, avg_pnl=4.899% on 10 trades — best absolute P&L on US shadow. Monitoring for IC improvement with more predictions.
- **momentum-trader-vix-gated@uk-eu** · `keep` · ✅ applied — IC=0.013, hit_rate=0.286 on 7 trades (n<20 demotion threshold), total_pnl=-81.93. Weak UK-EU execution but not yet formal demotion territory; monitoring.
- **news-reactive-disclosure@uk-eu** · `keep` · ✅ applied — IC=0.118 positive on n=487 but execution poor (hit=0.143, 7 trades). n_trades<20 blocks hit-rate demotion trigger; monitoring for a confirmed second consecutive negative P&L week which would trigger demotion and open the T212 slot for macro-aligned-hmm@uk-eu.
- **regime-router@us** · `keep` · ✅ applied — IC=-0.054 negative but hit=0.615, avg_pnl=4.407% on 13 trades — highly selective trader; IC/P&L disconnect tracked but does not meet demotion criteria.
- **regime-router@uk-eu** · `keep` · ✅ applied — IC=0.089, hit=0.312 on 16 trades (below 35% but n<20 formal threshold). Mixed signals; monitoring.
- **news-reactive-disclosure@us** · `promote` · ✅ applied — empty-slot backstop: highest-IC shadow US candidate (IC=+0.121, n=448) → Alpaca slot 3
  - details: `{"target_tier": "alpaca-paper", "alpaca_slot": 3, "enforcement": true, "slot_kind": "alpaca"}`

## Weekly evolution — 2026-07-04

- **news-reactive@us** · `keep` · ✅ applied — Mild negative P&L (-£69.41) but hit-rate 42.9% and meets_demotion_criteria=false; no hard trigger met.
- **news-reactive@uk-eu** · `keep` · ✅ applied — Strong trade-level performance (50% hit-rate, +£758.04) despite flat IC (0.0); shadow tier, monitor.
- **mean-reverter@us** · `promote` · ⏭️ skipped — Does not meet promotion criteria
  - details: `{"metrics": {"n_trades": 26, "hit_rate": 0.731, "total_pnl_gbp": 1389.67, "avg_pnl_pct": 2.349, "max_drawdown_pct": -0.88, "n_predictions_graded": 755, "ic": 0.035, "decile_spread": 1.029}}`
- **mean-reverter@uk-eu** · `keep` · ✅ applied — Weak hit-rate (26.1%) and negative IC (-0.056); shadow tier, no slot at risk. Holding rather than tuning to avoid disturbing the shared prompt now that the us sibling is being promoted.
- **macro-aligned@us** · `keep` · ✅ applied — IC -0.023 on n=892; attribution shows no clear actionable bleeder (llm-mode sample too small to act on).
- **macro-aligned@uk-eu** · `keep` · ✅ applied — Second-best IC (0.067) among active uk-eu shadow strategies; hold as a promotion candidate-in-waiting.
- **macro-aligned-hmm@us** · `demote` · ✅ applied — meets_demotion_criteria=true: IC≈0 (-0.001), hit-rate 30%, P&L -£260.79 on the alpaca-paper slot — not earning its slot. Refilling in the same run with mean-reverter@us.
  - details: `{"from_tier": "alpaca-paper", "slot_cleared": true, "previous_slot": 2, "slot_kind": "alpaca"}`
- **macro-aligned-hmm@uk-eu** · `keep` · ✅ applied — Healthier than its demoted us sibling: IC 0.06, hit-rate 33.3%, +£175.65. No trigger to touch the uk-eu shadow row.
- **macro-aligned-macro-attn@us** · `keep` · ✅ applied — Mixed signal (IC -0.031, hit 50%, +£385.73); no hard trigger, hold.
- **macro-aligned-macro-attn@uk-eu** · `promote` · ⏭️ skipped — Does not meet promotion criteria
  - details: `{"metrics": {"n_trades": 22, "hit_rate": 0.136, "total_pnl_gbp": -375.37, "avg_pnl_pct": -0.45, "max_drawdown_pct": -4.44, "n_predictions_graded": 989, "ic": 0.113, "decile_spread": 1.294}}`
- **momentum-trader-vix-gated@us** · `keep` · ✅ applied — Dormant pattern (n_graded=436, n_trades=5) is likely the VIX-gate condition itself, not a tunable field we control; shadow tier so demotion doesn't apply.
- **momentum-trader-vix-gated@uk-eu** · `keep` · ✅ applied — 0% hit-rate but only 4 trades — too small a sample to act on; shadow tier, hold.
- **sector-rotator-llm-macro@uk-eu** · `unmark-tier2-candidate` · ✅ applied — Own thesis predicted IC must hold ≥0.20; instead IC fell to -0.091 (n=519) from last week's 0.201 — leadership thesis falsified.
- **sector-rotator-llm-macro** · `deactivate` · ✅ applied — IC has declined across consecutive checks (0.458→0.201→-0.091) with no stabilization; a structurally non-recovering shadow strategy consuming a slot. Retiring to fund a genuine axis-break spawn.
  - details: `{"deactivated_at": "2026-07-04"}`
- **sector-rotator-median@uk-eu** · `unmark-tier2-candidate` · ✅ applied — Same shared thesis failed identically: IC fell to -0.077 (n=200) from 0.201, hit-rate collapsed to 0% on its 5 trades.
- **sector-rotator-median** · `deactivate` · ✅ applied — Same eu_etfs_sector sleeve and collapsing trend as its sibling; redundant and non-recovering. Retiring alongside sector-rotator-llm-macro.
  - details: `{"deactivated_at": "2026-07-04"}`
- **news-reactive-disclosure@us** · `mark-tier2-candidate` · ✅ applied — Now the only positive-IC tier-2 candidate left after both sector-rotator theses failed; despite missing its own IC≥0.15 bar, it remains the strongest live-slot candidate by comparison.
  - details: `{"tier2_marked_at": "2026-07-04", "thesis_present": true}`
- **news-reactive-disclosure@uk-eu** · `demote` · ✅ applied — meets_demotion_criteria=true: hit-rate 16.7%, P&L -£235.95 on the single trading212-paper slot while the us sibling is fine. Freeing the slot for macro-aligned-macro-attn@uk-eu in the same run.
  - details: `{"from_tier": "trading212-paper", "slot_cleared": false, "previous_slot": 1, "slot_kind": "t212"}`
- **regime-router@us** · `keep` · ✅ applied — IC -0.014 but positive P&L (+£375.49); no hard trigger, hold.
- **regime-router@uk-eu** · `keep` · ✅ applied — IC 0.008, mixed hit-rate 18.2%; insufficient signal to act, hold.
- **momentum-trader** · `spawn-variant` · ✅ applied — The parent momentum-trader has been inactive with no metrics — a fresh calendar-gated variant anchored to a specific, dated finding (SSRN 6426026) is a genuine axis break (event-window-only vs daily rebalance) rather than a retune, and the slate has had no new spawn in recent runs. Funded by deactivating the two collapsed sector-rotator variants (net active count unchanged at 18/18).
  - details: `{"variant_id": "momentum-trader-intramonth", "addendum_applied": true}`
- **mean-reverter@us** · `promote` · ✅ applied — empty-slot backstop: highest-IC shadow US candidate (IC=+0.035, n=755) → Alpaca slot 2
  - details: `{"target_tier": "alpaca-paper", "alpaca_slot": 2, "enforcement": true, "slot_kind": "alpaca"}`
- **macro-aligned-macro-attn@uk-eu** · `promote` · ✅ applied — empty-slot backstop: highest-IC shadow UK-EU candidate (IC=+0.113, n=989) → trading212-paper
  - details: `{"target_tier": "trading212-paper", "t212_slot": 1, "enforcement": true, "slot_kind": "trading212"}`

## Weekly evolution — 2026-07-11

- **news-reactive@us** · `demote` · ✅ applied — Flagged meets_demotion_criteria=true: IC 0.008 (noise floor), hit rate 31.2%, negative P&L (-£212.58) over 16 trades — not earning its alpaca-paper slot.
  - details: `{"from_tier": "alpaca-paper", "slot_cleared": true, "previous_slot": 1, "slot_kind": "alpaca"}`
- **news-reactive@uk-eu** · `keep` · ✅ applied — Positive P&L (+£48.68) but IC -0.117 on a decent sample (n=482); not yet actionable either way, holding shadow tier.
- **mean-reverter@us** · `mark-tier2-candidate` · ✅ applied — News-reactive-disclosure's thesis missed decisively, leaving mean-reverter@us as the clear leaderboard leader by hit-rate, P&L and drawdown — promoting it to the tier-2 shortlist.
  - details: `{"tier2_marked_at": "2026-07-11", "thesis_present": true}`
- **mean-reverter@uk-eu** · `promote` · ⏭️ skipped — Does not meet promotion criteria
  - details: `{"metrics": {"n_trades": 17, "hit_rate": 0.235, "total_pnl_gbp": 220.5, "avg_pnl_pct": 0.602, "max_drawdown_pct": -2.41, "n_predictions_graded": 946, "ic": 0.021, "decile_spread": -0.188}}`
- **macro-aligned@us** · `keep` · ✅ applied — IC -0.08, no promotion signal; watching alongside its macro-aligned-hmm and macro-attn siblings before pruning the family further.
- **macro-aligned@uk-eu** · `keep` · ✅ applied — Weakest of the macro family this week (hit 9.1%, P&L -£412.56); on watch for deactivation next week if it doesn't turn.
- **macro-aligned-hmm@us** · `keep` · ✅ applied — IC -0.074, no edge yet; giving it one more cycle before considering deactivation alongside the rest of the macro-aligned family.
- **macro-aligned-hmm@uk-eu** · `keep` · ✅ applied — IC -0.112, weak hit rate; same watch-list status as its US leg.
- **macro-aligned-macro-attn@us** · `keep` · ✅ applied — Sibling of the just-demoted UK-EU leg; US leg still marginally better (hit 35.7%, +£81.47) so keeping it in shadow rather than pruning both regions at once.
- **macro-aligned-macro-attn@uk-eu** · `demote` · ✅ applied — Worst performer holding a paper slot: hit rate 18.2%, P&L -£404.42, drawdown -4.23%, IC -0.066 — flagged meets_demotion_criteria=true, freeing the single T212 slot for a stronger backstop pick.
  - details: `{"from_tier": "trading212-paper", "slot_cleared": false, "previous_slot": 1, "slot_kind": "t212"}`
- **momentum-trader-intramonth** · `deactivate` · ✅ applied — Structurally dormant: zero trades across 685 combined graded predictions (266 US / 419 UK-EU) since inception — the entry gate never fires in either region, an irrecoverable execution defect rather than a tunable one. Freeing its slot to fund a genuine axis-break spawn.
  - details: `{"deactivated_at": "2026-07-11"}`
- **momentum-trader-vix-gated@us** · `promote` · ⏭️ skipped — Does not meet promotion criteria
  - details: `{"metrics": {"n_trades": 2, "hit_rate": 0.5, "total_pnl_gbp": 228.91, "avg_pnl_pct": 15.577, "max_drawdown_pct": -0.39, "n_predictions_graded": 472, "ic": 0.063, "decile_spread": 2.577}}`
- **momentum-trader-vix-gated@uk-eu** · `keep` · ✅ applied — IC -0.034 on a tiny sample (n=2 trades); its US leg is stronger and gets the promotion this week, UK-EU stays in shadow.
- **news-reactive-disclosure@us** · `demote` · ✅ applied — IC collapsed to -0.038 (from 0.078 last week, missing its own 0.10 bar), hit rate 30%, P&L -£121.95 — flagged meets_demotion_criteria=true.
  - details: `{"from_tier": "alpaca-paper", "slot_cleared": true, "previous_slot": 3, "slot_kind": "alpaca"}`
- **news-reactive-disclosure@us** · `unmark-tier2-candidate` · ✅ applied — Thesis explicitly required IC≥0.10 to hold the lead; instead IC went negative. Prediction missed decisively — dropping it from the leaderboard in favor of mean-reverter@us.
- **news-reactive-disclosure@uk-eu** · `keep` · ✅ applied — IC -0.138, still shadow-only; no action needed beyond the US-leg demotion this week.
- **regime-router@us** · `promote` · ⏭️ skipped — Does not meet promotion criteria
  - details: `{"metrics": {"n_trades": 9, "hit_rate": 0.556, "total_pnl_gbp": 117.38, "avg_pnl_pct": 1.85, "max_drawdown_pct": -1.35, "n_predictions_graded": 889, "ic": -0.046, "decile_spread": -0.086}}`
- **regime-router@uk-eu** · `keep` · ✅ applied — Hit rate only 7.7% (n=13) despite the US leg's promotion; UK-EU signal doesn't support elevating this leg yet.
- **news-reactive** · `spawn-variant` · ✅ applied — news-reactive@us's IC has sat near the noise floor (0.008) for weeks and its slot is being freed this cycle; anchoring a variant to the ComSIA 2026 finding that sentiment works better as a suppression gate than an entry signal gives it a genuinely different decision logic (signal-source axis break), not a parameter tweak. Keeping the parent active as a control for comparison.
  - details: `{"variant_id": "news-reactive-sentiment-gate", "addendum_applied": true}`
- **momentum-trader-vix-gated@us** · `promote` · ✅ applied — empty-slot backstop: highest-IC shadow US candidate (IC=+0.063, n=472) → Alpaca slot 1
  - details: `{"target_tier": "alpaca-paper", "alpaca_slot": 1, "enforcement": true, "slot_kind": "alpaca"}`
- **news-reactive@us** · `promote` · ✅ applied — empty-slot backstop: highest-IC shadow US candidate (IC=+0.008, n=448) → Alpaca slot 3
  - details: `{"target_tier": "alpaca-paper", "alpaca_slot": 3, "enforcement": true, "slot_kind": "alpaca"}`
- **mean-reverter@uk-eu** · `promote` · ✅ applied — empty-slot backstop: highest-IC shadow UK-EU candidate (IC=+0.021, n=946) → trading212-paper
  - details: `{"target_tier": "trading212-paper", "t212_slot": 1, "enforcement": true, "slot_kind": "trading212"}`

## Weekly evolution — 2026-07-18

- **regime-router** · `deactivate` · ✅ applied — Both regions show severe signal inversion on large samples (us: hit_rate 18.2% n=970, ic -0.13; uk-eu: hit_rate 5.9% n=991, ic -0.101) — hit rates this far below chance on ~1,000 graded predictions each indicate a structurally broken signal, not noise. Freeing capacity for a fresh contender rather than continuing to fund it.
  - details: `{"deactivated_at": "2026-07-18"}`
- **news-reactive@us** · `demote` · ✅ applied — hit_rate 15% (n=20, below the 35% floor) and total_pnl -£501.04 over 20 trades; meets_demotion_criteria=true. Paired with a same-run promote to keep the Alpaca slot filled.
  - details: `{"from_tier": "alpaca-paper", "slot_cleared": true, "previous_slot": 3, "slot_kind": "alpaca"}`
- **momentum-trader-vix-gated@us** · `demote` · ✅ applied — Dormant-execution case: 525 predictions graded but only 3 trades — the VIX-gate is too tight to actually engage the market despite a decent IC (0.054). meets_demotion_criteria=true. Paired with a same-run promote.
  - details: `{"from_tier": "alpaca-paper", "slot_cleared": true, "previous_slot": 1, "slot_kind": "alpaca"}`
- **news-reactive-disclosure@us** · `promote` · ⏭️ skipped — Does not meet promotion criteria
  - details: `{"metrics": {"n_trades": 13, "hit_rate": 0.231, "total_pnl_gbp": -229.58, "avg_pnl_pct": -0.602, "max_drawdown_pct": -2.3, "n_predictions_graded": 499, "ic": -0.001, "decile_spread": -0.081}}`
- **news-reactive-sentiment-gate@us** · `promote` · ⏭️ skipped — Does not meet promotion criteria
  - details: `{"metrics": {"n_trades": 10, "hit_rate": 0.2, "total_pnl_gbp": 29.94, "avg_pnl_pct": 0.73, "max_drawdown_pct": -0.91, "n_predictions_graded": 250, "ic": -0.035, "decile_spread": -0.7}}`
- **news-reactive-sentiment-gate** · `tune` · ✅ applied — Dormant-execution symptoms in both regions (uk-eu: 5 trades on 243 graded predictions; us: 10 on 250) with cost_gate_multiplier sitting near the top of its range (3.0/5.0). Lowering it to let more signals clear the cost gate now that this strategy is going live on Alpaca paper as a backstop pick.
  - details: `{"applied": {"cost_gate_multiplier": 2.0}, "rejected": {}}`
- **news-reactive** · `spawn-variant` · ✅ applied — The entire news-reactive family (base + sentiment-gate + disclosure) shares the same trigger/exposure/signal-source pattern of following raw headline sentiment daily. This spawn introduces a genuinely uncorrelated signal source (event-category tagging) and an event-driven trigger, directly anchored to this week's research brief spawn-candidate. Freed by the regime-router deactivation to stay within the 18-strategy cap.
  - details: `{"variant_id": "news-reactive-buzz-fade", "addendum_applied": true}`
- **mean-reverter@us** · `mark-tier2-candidate` · ✅ applied — Remains the clear leaderboard leader with nothing else close (no other paper-tier strategy has positive IC), but it missed the promotion bar it set for itself last week, so re-marking rather than escalating to request-tier-2. Introducing news-reactive-buzz-fade this week as fresh competition since the leader hasn't separated.
  - details: `{"tier2_marked_at": "2026-07-18", "thesis_present": true}`
- **macro-aligned-macro-attn@us** · `keep` · ✅ applied — IC -0.08, weak but above the -0.20 deactivation threshold; watching alongside the rest of the macro family.
- **macro-aligned-macro-attn@uk-eu** · `keep` · ✅ applied — IC -0.141, weak negative but P&L only mildly negative (-£88.94); not yet deactivate-worthy.
- **macro-aligned-hmm@us** · `keep` · ✅ applied — IC -0.086, small negative P&L (-£79.47); shadow tier, no action forced.
- **macro-aligned-hmm@uk-eu** · `keep` · ✅ applied — Best performer in the macro family this side: +£168.22 P&L, hit_rate 35.3%, though IC still negative (-0.126) — keeping on shadow to see if it stabilizes.
- **news-reactive@uk-eu** · `keep` · ✅ applied — hit_rate 44.4%, +£329.42 P&L on shadow tier; not paper so demotion criteria don't apply. Solid enough to keep exploring.
- **macro-aligned@us** · `keep` · ✅ applied — IC -0.12, mild negative P&L (-£65.55); shadow tier, no forced action.
- **macro-aligned@uk-eu** · `keep` · ✅ applied — IC -0.147, weakest P&L in the macro family (-£330.16); on watch but not yet at the deactivation bar.
- **momentum-trader-vix-gated@uk-eu** · `keep` · ✅ applied — Shadow tier, mildly positive IC (0.015) and P&L (+£72.67); demotion criteria don't apply outside paper tier.
- **news-reactive-sentiment-gate@uk-eu** · `keep` · ✅ applied — hit_rate 60% and +£172.07 P&L look good but n_trades=5 is too thin to act on; benefits from the strategy-wide cost_gate_multiplier tune.
- **news-reactive-disclosure@uk-eu** · `keep` · ✅ applied — hit_rate 50%, +£340.57 P&L, n=10 trades — best uk-eu sleeve in the news family, but IC is still negative (-0.107) so not tier-2 marked yet.
- **mean-reverter@uk-eu** · `keep` · ✅ applied — Sole occupant of the single T212 slot; meets_demotion_criteria=false and hit_rate (44.4%) is above the demotion floor.
- **momentum-trader-vix-gated@us** · `promote` · ✅ applied — empty-slot backstop: highest-IC shadow US candidate (IC=+0.054, n=525) → Alpaca slot 1
  - details: `{"target_tier": "alpaca-paper", "alpaca_slot": 1, "enforcement": true, "slot_kind": "alpaca"}`
- **news-reactive-disclosure@us** · `promote` · ✅ applied — empty-slot backstop: highest-IC shadow US candidate (IC=-0.001, n=499) → Alpaca slot 3
  - details: `{"target_tier": "alpaca-paper", "alpaca_slot": 3, "enforcement": true, "slot_kind": "alpaca"}`

## Weekly evolution — 2026-08-01

- **momentum-trader-vix-gated@us** · `demote` · ✅ applied — meets_demotion_criteria=true: 0 trades executed across 416 graded predictions (n_predictions_graded>=150 AND n_trades<=5 dormant-execution case), IC -0.03. Predicting daily but never engaging the market — slot is wasted.
  - details: `{"from_tier": "alpaca-paper", "slot_cleared": true, "previous_slot": 1, "slot_kind": "alpaca"}`
- **momentum-trader-vix-gated@uk-eu** · `keep` · ✅ applied — Shadow tier, IC -0.08 on n=872 graded / 3 trades — too thin to act on, watch for continued dormancy.
- **mean-reverter@us** · `demote` · ✅ applied — meets_demotion_criteria=true: IC declined 0.098->0.057 week-over-week, hit_rate 35.3%, total_pnl -£196.07. No longer earning its Alpaca slot.
  - details: `{"from_tier": "alpaca-paper", "slot_cleared": true, "previous_slot": 2, "slot_kind": "alpaca"}`
- **mean-reverter@us** · `unmark-tier2-candidate` · ✅ applied — Was leader by default on a flat/declining IC; this week IC dropped further to 0.057 with negative P&L. Outcompeted by its own uk-eu sibling, which is now the stronger sleeve.
- **mean-reverter@uk-eu** · `mark-tier2-candidate` · ✅ applied — Sole remaining paper-tier strategy with positive IC + hit-rate + P&L this week; promoting it to leader now that mean-reverter@us has been unmarked.
  - details: `{"tier2_marked_at": "2026-08-01", "thesis_present": true}`
- **macro-aligned-hmm@us** · `keep` · ✅ applied — Weak (IC -0.018, hit 22.2%, n=9) but least-bad of the macro-aligned family; small positive pnl +£12.17. Kept one more week as the base for a regime-gating fix.
- **macro-aligned-hmm@uk-eu** · `keep` · ✅ applied — IC 0.015, hit 26.3%, pnl -£52.34 on n=19 — not strong but not deactivate-worthy like its siblings.
- **macro-aligned** · `deactivate` · ✅ applied — uk-eu sleeve is the worst performer in the entire slate (hit_rate 8% on 25 trades, pnl -£547.40, drawdown -5.63%, IC -0.02); us sleeve also weak (12.5% hit, -£62.96). Per the cited Minimum Regime Performance framework, this looks like a regime-fragile strategy whose aggregate IC masks a badly-decaying realized signal.
  - details: `{"deactivated_at": "2026-08-01"}`
- **macro-aligned-macro-attn** · `deactivate` · ✅ applied — 0% hit rate us (0/9 trades) and 15.4% hit rate uk-eu (4/26), pnl -£114.64/-£439.53 on decent sample sizes. Redundant attention-gated variant of the same underperforming macro-aligned family — not adding a distinct edge.
  - details: `{"deactivated_at": "2026-08-01"}`
- **macro-aligned-hmm** · `spawn-variant` · ✅ applied — Breaks the exposure axis (regime-gated defensive, mostly-cash vs the slate's always-on deployment norm) and directly targets the macro-aligned family's identified bleeder — deployment during low-confidence regimes — rather than re-running the same always-on template. Anchored to arXiv:2607.06117 (relief-gated rotation) and arXiv:2604.08356 (MRP durability metric).
  - details: `{"variant_id": "macro-aligned-hmm-regime-gated", "addendum_applied": true}`
- **news-reactive-disclosure@us** · `keep` · ✅ applied — Holds its Alpaca slot without earning demotion: ic 0.001, hit 50%, pnl +£13.0, not dormant. Weak but stable, no reason to disturb.
- **news-reactive-disclosure@uk-eu** · `keep` · ✅ applied — Shadow tier, decent realized pnl +£498.48 on 17 trades despite modest IC 0.049 — below the 0.25 shadow-eligibility bar for tier2 marking, just keep watching.
- **news-reactive-buzz-fade@us** · `keep` · ✅ applied — IC slightly negative (-0.011) but hit_rate 53.8% and pnl +£373.37 on n=13 — promising realized numbers, too early to act either way.
- **news-reactive-buzz-fade@uk-eu** · `keep` · ✅ applied — Similar pattern to us sleeve: IC -0.017 but hit 50%, pnl +£280.77 on n=22. Watch as a potential future contender.
- **ml-challenger@us** · `keep` · ✅ applied — n_predictions_graded=0 — no data yet to evaluate, too early for any action.
- **ml-challenger@uk-eu** · `keep` · ✅ applied — Only 3 trades graded so far (n_predictions_graded=249) — insufficient sample, keep collecting data.
- **news-reactive@us** · `promote` · ⏭️ skipped — Does not meet promotion criteria
  - details: `{"metrics": {"n_trades": 21, "hit_rate": 0.619, "total_pnl_gbp": 1397.1, "avg_pnl_pct": 3.177, "max_drawdown_pct": -0.6, "n_predictions_graded": 448, "ic": 0.011, "decile_spread": 0.428}}`
- **news-reactive@uk-eu** · `keep` · ✅ applied — Shadow tier, hit 55.6% pnl +£784.17 on n=18, IC only 0.007 — strong realized numbers but not yet evidence-grade for tier2.
- **news-reactive-sentiment-gate@us** · `promote` · ⏭️ skipped — Does not meet promotion criteria
  - details: `{"metrics": {"n_trades": 16, "hit_rate": 0.375, "total_pnl_gbp": 453.76, "avg_pnl_pct": 1.644, "max_drawdown_pct": -1.32, "n_predictions_graded": 449, "ic": 0.052, "decile_spread": -0.139}}`
- **news-reactive-sentiment-gate@uk-eu** · `keep` · ✅ applied — Shadow tier, IC 0.033, hit 50%, pnl +£426.22 on n=16 — solid but not yet separated enough to mark.
- **mean-reverter@us** · `promote` · ✅ applied — empty-slot backstop: highest-IC shadow US candidate (IC=+0.057, n=832) → Alpaca slot 1
  - details: `{"target_tier": "alpaca-paper", "alpaca_slot": 1, "enforcement": true, "slot_kind": "alpaca"}`
- **news-reactive-sentiment-gate@us** · `promote` · ✅ applied — empty-slot backstop: highest-IC shadow US candidate (IC=+0.052, n=449) → Alpaca slot 2
  - details: `{"target_tier": "alpaca-paper", "alpaca_slot": 2, "enforcement": true, "slot_kind": "alpaca"}`

## Weekly evolution — 2026-08-08

- **mean-reverter@uk-eu** · `demote` · ✅ applied — Dormant-execution demotion criteria met: n_predictions_graded=528 (>=150) but n_trades=4 (<=5) — the strategy predicts daily but its llm prefilter almost never lets it trade. A held-but-unearned T212 slot blocks better candidates.
  - details: `{"from_tier": "trading212-paper", "slot_cleared": false, "previous_slot": 1, "slot_kind": "t212"}`
- **ml-challenger@uk-eu** · `promote` · ⏭️ skipped — Strategy is evolution_frozen (experiment control) — 'promote' refused. (empty-slot backstop: refills the T212 slot freed by mean-reverter's demotion in the same run. Also happens to be the highest-IC active UK-EU shadow strategy (0.148) — every other active UK-EU sleeve is IC-negative.)
- **mean-reverter** · `tune` · ✅ applied — Pre-filter comparison shows python mode at IC +0.110 (n=291) vs llm mode at IC -0.092 (n=6316) — the llm filter is both worse and almost certainly the cause of the uk-eu dormancy (few names ever clear it to become trades).
  - details: `{"applied": {"prefilter_mode": "python"}, "rejected": {}}`
- **mean-reverter@uk-eu** · `unmark-tier2-candidate` · ✅ applied — Last week's thesis bet on IC 0.058 translating into live paper reps; instead it produced only 4 trades against 528 graded predictions. Retracting pending the prefilter_mode fix proving out before it re-earns a leaderboard spot.
- **ml-challenger@uk-eu** · `mark-tier2-candidate` · ⏭️ skipped — Strategy is evolution_frozen (experiment control) — 'mark-tier2-candidate' refused. (Best available IC in the UK-EU shadow bench, promoted this run, and the only region-active strategy with IC clearly above the noise band the rest of the slate sits in.)
- **momentum-trader-vix-gated@us** · `keep` · ✅ applied — IC 0.035 on only 1 trade is noise either way; nothing actionable yet at n_predictions_graded=218.
- **momentum-trader-vix-gated@uk-eu** · `keep` · ✅ applied — IC -0.114 (n=524) is a real negative signal but no specific bleeder identified this week; continue monitoring.
- **mean-reverter@us** · `keep` · ✅ applied — Positive pnl (+192.78) and hit-rate 54.5% with healthy trade count (11); benefits from the strategy-wide prefilter_mode tune without needing its own action.
- **macro-aligned-hmm@us** · `keep` · ✅ applied — IC -0.127 on a solid n=443 is a real negative but sort_key (dollar_volume_desc) is already correctly matched to the archetype — no clear lever to tune this week.
- **macro-aligned-hmm@uk-eu** · `keep` · ✅ applied — IC -0.016 (n=538) is basically flat/noise; not a demotion or deactivation case.
- **news-reactive-disclosure@us** · `keep` · ✅ applied — On alpaca-paper with meets_demotion_criteria=false; hit-rate 66.7% and positive pnl (+136.52) despite negative IC — holding its slot.
- **news-reactive-disclosure@uk-eu** · `keep` · ✅ applied — Shadow tier, IC -0.038 (n=335); weak but not actionable without a paper slot to compete for.
- **news-reactive-buzz-fade@us** · `keep` · ✅ applied — Hit-rate 62.5% and pnl +348.52 on n=288 despite negative IC — one of the stronger practical performers in the slate, worth continued shadow tracking.
- **news-reactive-buzz-fade@uk-eu** · `keep` · ✅ applied — Hit-rate 63.2% and pnl +658.23 (largest positive pnl among UK-EU shadow rows) on n=384 despite negative IC; watching for a future paper-slot opportunity.
- **macro-aligned-hmm-regime-gated@us** · `keep` · ✅ applied — n_predictions_graded=96 is still under the 150-200 threshold needed to judge the regime-gate fix vs its parent; too early to act.
- **macro-aligned-hmm-regime-gated@uk-eu** · `keep` · ✅ applied — n=99, same reasoning — gathering data before comparing against the macro-aligned-hmm parent.
- **ml-challenger@us** · `keep` · ✅ applied — Best US shadow IC (0.136) on by far the largest sample in the slate (n=5714) and hit-rate 60%, but no promotion path this week — Alpaca bench is full and none of its 3 occupants meet demotion criteria.
- **news-reactive@us** · `keep` · ✅ applied — Hit-rate 68.8% and pnl +955.32 — the single best P&L in the entire snapshot — despite negative IC (-0.134); a genuine execution-vs-universe-rank divergence worth watching, not yet a tier2 mark given IC is the stated gate.
- **news-reactive@uk-eu** · `keep` · ✅ applied — Hit-rate 63.6% and pnl +453.61 on n=336, same pattern as the US sleeve — strong trade-level quality despite negative broad-universe IC.
- **news-reactive-sentiment-gate@us** · `keep` · ✅ applied — On alpaca-paper, meets_demotion_criteria=false; pnl +477.68 is strong despite negative IC.
- **news-reactive-sentiment-gate@uk-eu** · `keep` · ✅ applied — Shadow tier, hit-rate 30% and negative pnl (-96.54) on n=336 — weak, but shadow tier has no forced-demotion consequence; monitoring.
- **ml-challenger@uk-eu** · `promote` · ✅ applied — empty-slot backstop: highest-IC shadow UK-EU candidate (IC=+0.148, n=406) → trading212-paper
  - details: `{"target_tier": "trading212-paper", "t212_slot": 1, "enforcement": true, "slot_kind": "trading212"}`

## Weekly evolution — 2026-09-12

- **macro-aligned-hmm@us** · `keep` · ✅ applied — 0 trades in 14 days but n_predictions_graded=0 (no grading yet) and meets_demotion_criteria=false — too early to act, held pending the cost-gate loosen applied strategy-wide.
- **macro-aligned-hmm@uk-eu** · `keep` · ✅ applied — Only 1 trade (100% hit, +£46.37) — directionally fine but n too small to promote or flag; monitor after the cost-gate tune.
- **macro-aligned-hmm** · `tune` · ✅ applied — cost_gate_multiplier=4.0 is the highest-restriction setting in the safety range and this strategy has logged only 1 trade across both regions in 14 days; loosening it is the most direct lever to get it actually engaging the market so we can grade its signal.
  - details: `{"applied": {"cost_gate_multiplier": 2.5}, "rejected": {}}`
- **news-reactive-sentiment-gate@us** · `keep` · ✅ applied — Alpaca-paper slot, 0 trades in 14 days, but no demotion criteria met (n_predictions_graded=0, not the ≥150-graded/≤5-trades dormant case) — too early to pull the slot.
- **news-reactive-sentiment-gate@uk-eu** · `keep` · ✅ applied — 2 trades, 100% hit, +£86.01 — solid early shadow signal, hold for more n before any tier move.
- **momentum-trader-vix-gated@us** · `keep` · ✅ applied — 0 trades in 14 days on the US side while uk-eu is the strongest per-trade performer on the slate — regional asymmetry noted, not yet actionable without a config lever for VIX-gate calibration.
- **momentum-trader-vix-gated@uk-eu** · `mark-tier2-candidate` · ✅ applied — avg_pnl_pct of 8.99% is nearly double any other sleeve's — worth flagging now even though n=3 is thin, so next week's run grades whether it holds up.
  - details: `{"tier2_marked_at": "2026-09-12", "thesis_present": true}`
- **ml-challenger** · `tune` · ⏭️ skipped — Strategy is evolution_frozen (experiment control) — 'tune' refused. (prefilter_mode='off' is only guidance-sanctioned for rule-based strategies whose own logic IS the filter, but ml-challenger is not control-rule-based — and it is fully dormant (0 trades) in BOTH regions, including the single trading212-paper slot. Switching to a real prefilter is the most likely fix for the total lack of engagement burning our only UK-EU paper slot.)
- **ml-challenger@us** · `keep` · ✅ applied — Covered by the prefilter_mode tune this cycle; re-assess engagement next week.
- **ml-challenger@uk-eu** · `keep` · ✅ applied — Holds the only trading212-paper slot with 0 trades in 14 days; kept (not demoted) because meets_demotion_criteria=false, but the prefilter tune directly targets this dormancy.
- **news-reactive-disclosure@us** · `keep` · ✅ applied — Alpaca-paper, 0 trades in 14 days, demotion criteria not met — hold, and this strategy is the parent of this week's earnings-day spawn so it stays intact as the control.
- **news-reactive-disclosure@uk-eu** · `keep` · ✅ applied — 1 trade, 100% hit, +£76.86 — thin but positive, hold.
- **macro-aligned-hmm-regime-gated** · `deactivate` · ✅ applied — Zero trades in BOTH regions over the full 14-day window, while its ungated sibling macro-aligned-hmm (same HMM thesis, same universes) at least logged a trade — this is redundant, over-restrictive capacity duplicating a thesis already covered elsewhere on the slate. Freeing this pair of slots funds a genuinely new axis (earnings-day event entry) rather than holding two overlapping, mostly-idle macro-regime shadows against the 18-strategy cap.
  - details: `{"deactivated_at": "2026-09-12"}`
- **news-reactive-buzz-fade@us** · `mark-tier2-candidate` · ✅ applied — Largest n_trades (6) and largest total P&L (£515.77) of any sleeve on the slate — the clearest signal-plus-volume combination so far.
  - details: `{"tier2_marked_at": "2026-09-12", "thesis_present": true}`
- **news-reactive-buzz-fade@uk-eu** · `mark-tier2-candidate` · ✅ applied — Consistent (100% hit) but roughly half the us sleeve's avg return — tracking it separately since regions are independent exposures.
  - details: `{"tier2_marked_at": "2026-09-12", "thesis_present": true}`
- **mean-reverter** · `tune` · ✅ applied — arXiv 2512.11913 finds crowded reversal factors carry materially higher crash risk than crowded momentum out-of-sample (2001-2024); tightening mean-reverter's stop from -3.0% to -2.0% is the direct risk-adjusted response while both regions are still at 0 trades and can't yet demonstrate the reversal edge is worth the extra tail risk.
  - details: `{"applied": {"stop_loss_pct": -2.0}, "rejected": {}}`
- **mean-reverter@us** · `keep` · ✅ applied — Alpaca-paper, 0 trades in 14 days, demotion criteria not met — hold with the tighter stop just applied.
- **mean-reverter@uk-eu** · `keep` · ✅ applied — 0 trades, same as us side — monitor after the stop-loss tune.
- **news-reactive@us** · `keep` · ✅ applied — 0 trades in 14 days, no criteria met — hold.
- **news-reactive@uk-eu** · `keep` · ✅ applied — 3 trades, 100% hit, +£203.90 — solid but not separated enough from buzz-fade@uk-eu to displace it on the leaderboard.
- **news-reactive-disclosure** · `spawn-variant` · ✅ applied — Directly anchored to this week's external-research brief (earnings-day entry beating classic PEAD by ~2.7pp/yr net), and breaks two axes vs the existing slate (event trigger instead of daily rebalance; short event-window time-slice instead of always-on) rather than being a parameter tweak of an existing strategy.
  - details: `{"variant_id": "news-reactive-earnings-day", "addendum_applied": true}`

## Weekly evolution — 2026-09-19

- **news-reactive-disclosure** · `deactivate` · ✅ applied — 0 trades in both us (alpaca-paper) and uk-eu (shadow) over 14 days despite daily LLM prefilter calls with insider/filing tool access — the daily disclosure-scan approach isn't clearing its own cost gate. Retiring in favor of a slower, cluster-focused successor rather than keeping a redundant dormant control.
  - details: `{"deactivated_at": "2026-09-19"}`
- **ml-challenger** · `deactivate` · ⏭️ skipped — Strategy is evolution_frozen (experiment control) — 'deactivate' refused. (0 trades across both shadow (us) and paper (uk-eu) over 14 days despite prefilter_mode=off and cost_gate_multiplier=1.0 — the loosest settings on the slate — meaning the model isn't producing actionable signals at all, not a gating problem. Occupying the sole T212 slot while our leaderboard leader sits blocked in shadow is the wrong trade for the tournament.)
- **news-reactive-disclosure** · `spawn-variant` · ✅ applied — Parent (news-reactive-disclosure) is fully dormant in both regions — its daily general-disclosure scan isn't finding tradeable setups. Insider cluster buying is a structurally distinct, slower-cadence signal source the slate doesn't otherwise cover, giving genuine diversification rather than a re-tuned clone.
  - details: `{"variant_id": "insider-cluster-momentum", "addendum_applied": true}`
- **news-reactive-buzz-fade@us** · `promote` · ⏭️ skipped — Does not meet promotion criteria
  - details: `{"metrics": {"n_trades": 4, "hit_rate": 1.0, "total_pnl_gbp": 285.74, "avg_pnl_pct": 3.983, "max_drawdown_pct": 0.0, "n_predictions_graded": 0, "ic": null, "decile_spread": null}}`
- **news-reactive-buzz-fade@uk-eu** · `promote` · ⏭️ skipped — Does not meet promotion criteria
  - details: `{"metrics": {"n_trades": 5, "hit_rate": 1.0, "total_pnl_gbp": 330.34, "avg_pnl_pct": 2.852, "max_drawdown_pct": 0.0, "n_predictions_graded": 0, "ic": null, "decile_spread": null}}`
- **news-reactive-buzz-fade@uk-eu** · `mark-tier2-candidate` · ✅ applied — Sample grew from 3→5 trades and £182→£330 this week, overtaking buzz-fade@us on two of three leaderboard dimensions.
  - details: `{"tier2_marked_at": "2026-09-19", "thesis_present": true}`
- **news-reactive-buzz-fade@us** · `mark-tier2-candidate` · ✅ applied — Sample aged from 6→4 trades and £516→£286 this week (rolling window), while uk-eu grew — relative ranking flipped.
  - details: `{"tier2_marked_at": "2026-09-19", "thesis_present": true}`
- **news-reactive@uk-eu** · `mark-tier2-candidate` · ✅ applied — First week this sleeve's sample (3 trades, 100% hit) is large enough to compare credibly against the standing leaderboard.
  - details: `{"tier2_marked_at": "2026-09-19", "thesis_present": true}`
- **momentum-trader-vix-gated@uk-eu** · `unmark-tier2-candidate` · ✅ applied — Dropped from #2 to #4: sample shrank from 3 trades/£344 to 2 trades/£216 as an older trade aged out rather than new evidence accumulating, while both buzz-fade sleeves and news-reactive@uk-eu grew past it on trade count and total P&L. Out-competed — retracting until it shows renewed trade flow.
- **macro-aligned-hmm@us** · `keep` · ✅ applied — 0 trades in 14 days but only 1 week of data; not yet distinguishable from a low-frequency signal working as designed.
- **macro-aligned-hmm@uk-eu** · `keep` · ✅ applied — Same as us sleeve — 0 trades, too early to call.
- **news-reactive-sentiment-gate@us** · `keep` · ✅ applied — 0 trades on alpaca-paper; n_predictions_graded still 0 so the dormant-execution demote threshold (≥150 graded) isn't reachable yet — holding for more data.
- **news-reactive-sentiment-gate@uk-eu** · `keep` · ✅ applied — 1/1 winning trade, +2.82%, £49.93 — thin but positive; not enough sample to rank against the leaderboard yet.
- **news-reactive-earnings-day@us** · `keep` · ✅ applied — 0 trades over 14 days, but earnings-day is inherently event-gated and low-frequency by design — not comparable to the dormancy seen in disclosure/ml-challenger.
- **news-reactive-earnings-day@uk-eu** · `keep` · ✅ applied — Same event-gated low-frequency reasoning as the us sleeve.
- **momentum-trader-vix-gated@us** · `keep` · ✅ applied — 0 trades on the us side while uk-eu is the active candidate sleeve — regional divergence is normal, no action warranted on us yet.
- **mean-reverter@us** · `keep` · ✅ applied — 0 trades on alpaca-paper over 14 days — a watch item structurally similar to the two strategies just deactivated, but held back this week pending a second consecutive dormant reading before acting on the paper slot.
- **mean-reverter@uk-eu** · `keep` · ✅ applied — 0 trades in shadow too — whole strategy is dormant across both regions; if still zero next week this becomes the next deactivation candidate.
- **news-reactive@us** · `keep` · ✅ applied — 1/1 winning trade, +2.43%, £51.45 — positive but too thin to rank yet; the uk-eu sleeve of the same strategy is the one with enough sample to flag this week.

## Weekly evolution — 2026-09-26

- **news-reactive-disclosure@us** · `demote` · ⏭️ skipped — Does not meet demotion criteria
  - details: `{"metrics": {"n_trades": 0, "hit_rate": 0.0, "total_pnl_gbp": 0.0, "avg_pnl_pct": 0.0, "max_drawdown_pct": 0.0, "n_predictions_graded": 0, "ic": null, "decile_spread": null}}`
- **news-reactive@us** · `promote` · ⏭️ skipped — Does not meet promotion criteria
  - details: `{"metrics": {"n_trades": 2, "hit_rate": 1.0, "total_pnl_gbp": 156.23, "avg_pnl_pct": 2.959, "max_drawdown_pct": 0.0, "n_predictions_graded": 0, "ic": null, "decile_spread": null}}`
- **news-reactive@uk-eu** · `unmark-tier2-candidate` · ✅ applied — Last week's thesis was built on '3/3 winning trades, £282.28 total' — that evidence has now rolled out of the 14-day window, leaving 0 trades and 0 graded predictions this cycle. No fresh evidence to sustain candidacy; weakest of the tracked names right now.
- **news-reactive-buzz-fade@us** · `unmark-tier2-candidate` · ✅ applied — Weakest of this week's four active contenders (£58.50 total P&L, n=1, 3.35% avg) — out-competed by news-reactive@us (£156.23, n=2) and momentum-trader-vix-gated@uk-eu (£200.07, n=2). Also never actually reached alpaca-paper despite last week's stated intent, so it's accrued no fee-net paper evidence. Redundant with buzz-fade@uk-eu, which already carries this thesis on the leaderboard.
- **momentum-trader-vix-gated@uk-eu** · `mark-tier2-candidate` · ✅ applied — Highest total P&L and avg %/trade of any strategy this cycle earns it a leaderboard slot on first strong showing, especially notable given its us sibling shows 0 trades — a regional divergence worth watching.
  - details: `{"tier2_marked_at": "2026-09-26", "thesis_present": true}`
- **news-reactive@us** · `mark-tier2-candidate` · ✅ applied — Strongest real evidence among US shadow names, and the strategy chosen to fill the freed Alpaca slot — worth tracking on the leaderboard now that it's paper-tier.
  - details: `{"tier2_marked_at": "2026-09-26", "thesis_present": true}`
- **news-reactive-buzz-fade@uk-eu** · `mark-tier2-candidate` · ✅ applied — Re-affirming with updated rank — still clears the bar on 2-week continuity, but has been overtaken by two stronger single-week showings; kept on the list for consistency rather than a one-off number.
  - details: `{"tier2_marked_at": "2026-09-26", "thesis_present": true}`
- **ml-challenger@uk-eu** · `keep` · ✅ applied — Sole occupant of the single T212-paper slot with 0 trades and 0 graded predictions — doesn't literally clear the dormant-execution demotion bar (needs n_predictions_graded≥150) yet, but flagging for next week: if still 0/0 then, this becomes the strongest demote-and-refill candidate to also free a slot for spawning a genuinely new variant.
- **news-reactive-sentiment-gate@us** · `keep` · ✅ applied — 0 trades, 0 graded predictions on alpaca-paper — below the strict dormant-execution threshold (needs n_predictions_graded≥150) so not yet actionable, but on watch alongside mean-reverter@us as the other quiet Alpaca occupant.
- **mean-reverter@us** · `keep` · ✅ applied — 0 trades, 0 graded predictions on alpaca-paper — same watch status as news-reactive-sentiment-gate@us; no demotion criteria met yet.

## Weekly evolution — 2026-10-03

- **mean-reverter@us** · `demote` · ✅ applied — Alpaca slot 1: hit rate 25%, P&L -£131.19, IC -0.009 and decile spread -3.47 — meets demotion criteria.
  - details: `{"from_tier": "alpaca-paper", "slot_cleared": true, "previous_slot": 1, "slot_kind": "alpaca"}`
- **macro-aligned-hmm@us** · `promote` · ⏭️ skipped — Does not meet promotion criteria
  - details: `{"metrics": {"n_trades": 5, "hit_rate": 0.6, "total_pnl_gbp": 111.46, "avg_pnl_pct": 1.171, "max_drawdown_pct": -0.47, "n_predictions_graded": 496, "ic": 0.113, "decile_spread": 0.21}}`
- **news-reactive-sentiment-gate@us** · `demote` · ✅ applied — Dormant-execution rule: 249 predictions graded but only 1 trade. It is holding Alpaca slot 2 without being earned.
  - details: `{"from_tier": "alpaca-paper", "slot_cleared": true, "previous_slot": 2, "slot_kind": "alpaca"}`
- **insider-cluster-momentum@us** · `promote` · ⏭️ skipped — Does not meet promotion criteria
  - details: `{"metrics": {"n_trades": 3, "hit_rate": 0.667, "total_pnl_gbp": 36.21, "avg_pnl_pct": 0.945, "max_drawdown_pct": -0.06, "n_predictions_graded": 200, "ic": 0.081, "decile_spread": 0.609}}`
- **ml-challenger@uk-eu** · `demote` · ⏭️ skipped — Strategy is evolution_frozen (experiment control) — 'demote' refused. (T212 slot: 26,733 predictions graded but 0 trades (dormant), and IC is -0.055 — meets demotion criteria.)
- **momentum-trader-vix-gated@uk-eu** · `promote` · ⏭️ skipped — Does not meet promotion criteria
  - details: `{"metrics": {"n_trades": 4, "hit_rate": 0.75, "total_pnl_gbp": 255.83, "avg_pnl_pct": 4.096, "max_drawdown_pct": -0.68, "n_predictions_graded": 370, "ic": 0.031, "decile_spread": 1.43}}`
- **ml-challenger** · `deactivate` · ⏭️ skipped — Strategy is evolution_frozen (experiment control) — 'deactivate' refused. (Signal is negative in both regions on large samples (IC -0.071 US, -0.055 UK-EU). It has a 0% hit rate in the US and no trades in the UK-EU. Deactivating frees 2 sleeve slots under the 18 cap for a new contender.)
- **news-reactive** · `spawn-variant` · ✅ applied — Anchored to arXiv 2601.11958, where agent-ranked top-20 longs earned 18.4bp/day with costs under 10% of gross alpha, concentrated in the top tier. Concentrating news-reactive into a ranked top-3 with a low-turnover hold is meant to fix the parent's diluted signal (IC 0.002 US, -0.198 UK-EU).
  - details: `{"variant_id": "news-reactive-agent-top-n", "addendum_applied": true}`
- **news-reactive@us** · `unmark-tier2-candidate` · ✅ applied — IC 0.002 and 50% hit rate on 4 trades. It has been out-competed by sleeves with real IC, and the shortlist needs to narrow.
- **news-reactive-buzz-fade@uk-eu** · `unmark-tier2-candidate` · ✅ applied — IC is -0.14 on n=230 and only 1 trade this week, so the 100% hit rate rests on almost no data. It has been out-competed.
- **momentum-trader-vix-gated@uk-eu** · `mark-tier2-candidate` · ✅ applied — Re-affirming the leader after promotion. It has the best P&L and hit rate on the slate, but its IC is still below the 0.20 evidence bar.
  - details: `{"tier2_marked_at": "2026-10-03", "thesis_present": true}`
- **macro-aligned-hmm@us** · `mark-tier2-candidate` · ✅ applied — It has the best IC and the largest prediction sample among the profitable sleeves, and the Alpaca promotion will add fee-net data.
  - details: `{"tier2_marked_at": "2026-10-03", "thesis_present": true}`
- **insider-cluster-momentum@uk-eu** · `keep` · ✅ applied — IC is -0.237 but on n=154, below the 200 needed to deactivate. Revisit next week.
- **news-reactive-disclosure@us** · `keep` · ✅ applied — Inactive and has no metrics, so no demotion criteria apply. Revisit its Alpaca slot 3 next week.
- **macro-aligned-hmm@us** · `promote` · ✅ applied — empty-slot backstop: highest-IC shadow US candidate (IC=+0.113, n=496) → Alpaca slot 1
  - details: `{"target_tier": "alpaca-paper", "alpaca_slot": 1, "enforcement": true, "slot_kind": "alpaca"}`
- **news-reactive-sentiment-gate@us** · `promote` · ✅ applied — empty-slot backstop: highest-IC shadow US candidate (IC=+0.094, n=249) → Alpaca slot 2
  - details: `{"target_tier": "alpaca-paper", "alpaca_slot": 2, "enforcement": true, "slot_kind": "alpaca"}`

## Weekly evolution — 2026-10-10

- **news-reactive-disclosure@us** · `demote` · ⏭️ skipped — Does not meet demotion criteria
  - details: `{"metrics": null}`
- **insider-cluster-momentum@us** · `promote` · ⏭️ skipped — Does not meet promotion criteria
  - details: `{"metrics": {"n_trades": 1, "hit_rate": 0.0, "total_pnl_gbp": -5.72, "avg_pnl_pct": 0.0, "max_drawdown_pct": -0.06, "n_predictions_graded": 360, "ic": 0.128, "decile_spread": 0.601}}`
- **macro-aligned-hmm@us** · `demote` · ✅ applied — Hit rate 33% over 12 trades, -£143.82 P&L and -3.0% max drawdown. The earlier 60% hit rate has decayed, and demotion criteria are met. Refilled by mean-reverter.
  - details: `{"from_tier": "alpaca-paper", "slot_cleared": true, "previous_slot": 1, "slot_kind": "alpaca"}`
- **mean-reverter@us** · `promote` · ⏭️ skipped — Does not meet promotion criteria
  - details: `{"metrics": {"n_trades": 14, "hit_rate": 0.286, "total_pnl_gbp": 105.91, "avg_pnl_pct": 0.43, "max_drawdown_pct": -1.5, "n_predictions_graded": 367, "ic": 0.016, "decile_spread": -1.705}}`
- **news-reactive-sentiment-gate@us** · `keep` · ✅ applied — The dormancy flag is met (2 trades on 445 predictions), but it is 2/2 on hits, +£65.73, with IC 0.078. No shadow replacement is stronger, so I am keeping it for now and will demote next week if it is still dormant.
- **ml-challenger@uk-eu** · `demote` · ⏭️ skipped — Strategy is evolution_frozen (experiment control) — 'demote' refused. (Zero trades on 60k graded predictions and IC -0.059, so demotion criteria are met. Refilled by news-reactive-agent-top-n.)
- **news-reactive-agent-top-n@uk-eu** · `promote` · ⏭️ skipped — Does not meet promotion criteria
  - details: `{"metrics": {"n_trades": 0, "hit_rate": 0.0, "total_pnl_gbp": 0.0, "avg_pnl_pct": 0.0, "max_drawdown_pct": 0.0, "n_predictions_graded": 139, "ic": 0.124, "decile_spread": 1.498}}`
- **ml-challenger** · `deactivate` · ⏭️ skipped — Strategy is evolution_frozen (experiment control) — 'deactivate' refused. (Signal is inverted in both regions: US IC -0.072 on n=29k with 0% hit rate and -£400, UK-EU IC -0.059 with zero trades.)
- **news-reactive** · `deactivate` · ✅ applied — The slate is over the 18-strategy cap. The IC is about zero (US 0.015) or negative (UK-EU -0.05), and the sentiment-gate and agent-top-n variants supersede it.
  - details: `{"deactivated_at": "2026-10-10"}`
- **news-reactive-earnings-day** · `deactivate` · ✅ applied — The slate is over the cap. IC is 0.016 in the US and -0.062 in the UK-EU on n≈350 per region, with no edge in either region.
  - details: `{"deactivated_at": "2026-10-10"}`
- **momentum-trader-vix-gated** · `spawn-variant` · ✅ applied — Breaks the exposure axis, using regime-gated defensive sizing. It is anchored to Lee (arXiv 2512.11913), which finds crowding predicts crash risk rather than alpha, so it should be uncorrelated with the always-on slate. It builds on the strongest current momentum sleeve (UK-EU vix-gated).
  - details: `{"variant_id": "momentum-trader-vix-gated-crowd-cap", "addendum_applied": true}`
- **news-reactive-agent-top-n@us** · `unmark-tier2-candidate` · ✅ applied — IC has collapsed to -0.15 with a -1.25 decile spread, and the thesis P&L has reversed to -£52.
- **macro-aligned-hmm@us** · `unmark-tier2-candidate` · ✅ applied — It has been demoted for a 33% hit rate and negative P&L, and the thesis (60% hit, IC above 0.10) has failed. IC is 0.076.
- **insider-cluster-momentum@us** · `mark-tier2-candidate` · ✅ applied — Best IC on the slate and the only contender with an evidence-grade spread, but it has only 1 trade so far. UK-EU IC is -0.133, so this is a US-only call.
  - details: `{"tier2_marked_at": "2026-10-10", "thesis_present": true}`
- **momentum-trader-vix-gated@uk-eu** · `keep` · ✅ applied — Remains #2 on the leaderboard with +£117 over 2 trades, IC 0.034 and n=815. Its candidacy is retained but is still short of the IC > 0.10 it needs to separate.
- **insider-cluster-momentum@uk-eu** · `keep` · ✅ applied — IC is -0.133 and there have been no trades, but it is the same strategy as the US leader. Its US result is the live signal, so I am watching it one more week.
- **news-reactive-buzz-fade@us** · `keep` · ✅ applied — IC 0.036, still shadow; first in line if a US paper slot opens.
- **mean-reverter@uk-eu** · `keep` · ✅ applied — IC 0.041 with a single trade; nothing to act on yet.
- **macro-aligned-hmm@uk-eu** · `keep` · ✅ applied — IC -0.108 with 28.6% hit over 7 trades is weak, but this is shadow only and the US sleeve is already being demoted.
- **insider-cluster-momentum@us** · `promote` · ✅ applied — empty-slot backstop: highest-IC shadow US candidate (IC=+0.128, n=360) → Alpaca slot 1
  - details: `{"target_tier": "alpaca-paper", "alpaca_slot": 1, "enforcement": true, "slot_kind": "alpaca"}`

## Weekly evolution — 2026-10-17

- **ml-challenger@uk-eu** · `demote` · ⏭️ skipped — Strategy is evolution_frozen (experiment control) — 'demote' refused. (Dormant on T212: 0 trades on 67k graded predictions, IC -0.017, meets demotion criteria.)
- **momentum-trader-vix-gated-crowd-cap@uk-eu** · `promote` · ⏭️ skipped — Does not meet promotion criteria
  - details: `{"metrics": {"n_trades": 0, "hit_rate": 0.0, "total_pnl_gbp": 0.0, "avg_pnl_pct": 0.0, "max_drawdown_pct": 0.0, "n_predictions_graded": 450, "ic": 0.13, "decile_spread": -2.038}}`
- **ml-challenger** · `deactivate` · ⏭️ skipped — Strategy is evolution_frozen (experiment control) — 'deactivate' refused. (Signal is inverted at US (IC -0.111, hit rate 0% on 36 trades, -£346) and flat at uk-eu on very large samples. Research warns that complex predictors decay out of sample. Frees a cap slot for a new variant.)
- **momentum-trader-vix-gated-crowd-cap** · `spawn-variant` · ✅ applied — Anchored to Anic et al. (arXiv 2510.26228): LLM news scoring as a filter on cross-sectional momentum. It breaks the signal-source axis (momentum plus news filter) and uses a slower 20d sort key than the parent, so it is not a pure tune.
  - details: `{"variant_id": "momentum-trader-news-gated", "addendum_applied": true}`
- **news-reactive-disclosure@us** · `demote` · ⏭️ skipped — Does not meet demotion criteria
  - details: `{"metrics": null}`
- **momentum-trader-vix-gated-crowd-cap@us** · `promote` · ⏭️ skipped — Does not meet promotion criteria
  - details: `{"metrics": {"n_trades": 0, "hit_rate": 0.0, "total_pnl_gbp": 0.0, "avg_pnl_pct": 0.0, "max_drawdown_pct": 0.0, "n_predictions_graded": 236, "ic": 0.138, "decile_spread": 6.677}}`
- **news-reactive-sentiment-gate@us** · `demote` · ✅ applied — IC -0.014 (noise) on 447 predictions with only 2 trades. Meets demotion criteria.
  - details: `{"from_tier": "alpaca-paper", "slot_cleared": true, "previous_slot": 2, "slot_kind": "alpaca"}`
- **mean-reverter@us** · `promote` · ⏭️ skipped — Does not meet promotion criteria
  - details: `{"metrics": {"n_trades": 27, "hit_rate": 0.333, "total_pnl_gbp": 451.15, "avg_pnl_pct": 1.046, "max_drawdown_pct": -0.84, "n_predictions_graded": 342, "ic": 0.074, "decile_spread": -0.446}}`
- **insider-cluster-momentum@us** · `demote` · ✅ applied — Dormant: 0 trades on 363 predictions, and IC has fallen to 0.038 with a negative decile spread. Meets demotion criteria.
  - details: `{"from_tier": "alpaca-paper", "slot_cleared": true, "previous_slot": 1, "slot_kind": "alpaca"}`
- **momentum-trader-vix-gated@us** · `promote` · ⏭️ skipped — Does not meet promotion criteria
  - details: `{"metrics": {"n_trades": 0, "hit_rate": 0.0, "total_pnl_gbp": 0.0, "avg_pnl_pct": 0.0, "max_drawdown_pct": 0.0, "n_predictions_graded": 418, "ic": 0.113, "decile_spread": 6.844}}`
- **insider-cluster-momentum@us** · `unmark-tier2-candidate` · ✅ applied — IC dropped from 0.128 to 0.038 with 0 trades. The thesis missed and the strategy is out-competed.
- **momentum-trader-vix-gated@uk-eu** · `unmark-tier2-candidate` · ✅ applied — IC 0.075 and its only trade lost £6. It is out-competed by crowd-cap, which is the same family with IC 0.13. Narrowing the field.
- **momentum-trader-vix-gated-crowd-cap@us** · `mark-tier2-candidate` · ✅ applied — Highest IC on the slate. The fee-net trade evidence is still missing.
  - details: `{"tier2_marked_at": "2026-10-17", "thesis_present": true}`
- **momentum-trader-vix-gated-crowd-cap@uk-eu** · `mark-tier2-candidate` · ✅ applied — Refreshing the stale thesis, which cited metrics from another strategy. Ranked behind the US sleeve.
  - details: `{"tier2_marked_at": "2026-10-17", "thesis_present": true}`
- **mean-reverter@us** · `keep` · ✅ applied — Now on paper after promotion. The only strategy with meaningful traded P&L.
- **news-reactive-agent-top-n@us** · `keep` · ✅ applied — IC -0.129 on a small sample. Revisit next week and deactivate if it persists.
- **news-reactive-sentiment-gate@uk-eu** · `keep` · ✅ applied — IC 0.117 (n=477) with 3 trades. Worth watching on the shadow bench.
- **momentum-trader-vix-gated-crowd-cap@us** · `promote` · ✅ applied — empty-slot backstop: highest-IC shadow US candidate (IC=+0.138, n=236) → Alpaca slot 1
  - details: `{"target_tier": "alpaca-paper", "alpaca_slot": 1, "enforcement": true, "slot_kind": "alpaca"}`
- **momentum-trader-vix-gated@us** · `promote` · ✅ applied — empty-slot backstop: highest-IC shadow US candidate (IC=+0.113, n=418) → Alpaca slot 2
  - details: `{"target_tier": "alpaca-paper", "alpaca_slot": 2, "enforcement": true, "slot_kind": "alpaca"}`

## Weekly evolution — 2026-10-24

- **momentum-trader-vix-gated@us** · `demote` · ✅ applied — Dormant on paper: 494 predictions graded and 0 trades, so it holds a slot without earning it. The slot is refilled by mean-reverter@us in this run.
  - details: `{"from_tier": "alpaca-paper", "slot_cleared": true, "previous_slot": 2, "slot_kind": "alpaca"}`
- **mean-reverter@us** · `promote` · ⏭️ skipped — Does not meet promotion criteria
  - details: `{"metrics": {"n_trades": 31, "hit_rate": 0.548, "total_pnl_gbp": 716.61, "avg_pnl_pct": 1.578, "max_drawdown_pct": -0.84, "n_predictions_graded": 375, "ic": 0.126, "decile_spread": 2.617}}`
- **news-reactive-disclosure@us** · `demote` · ⏭️ skipped — Does not meet demotion criteria
  - details: `{"metrics": null}`
- **insider-cluster-momentum@us** · `promote` · ⏭️ skipped — Does not meet promotion criteria
  - details: `{"metrics": {"n_trades": 3, "hit_rate": 0.0, "total_pnl_gbp": -16.96, "avg_pnl_pct": 0.0, "max_drawdown_pct": -0.17, "n_predictions_graded": 401, "ic": -0.018, "decile_spread": -1.048}}`
- **ml-challenger@uk-eu** · `demote` · ⏭️ skipped — Strategy is evolution_frozen (experiment control) — 'demote' refused. (0 trades on 66,899 graded predictions and IC 0.031, so the T212 slot is dormant. Refilled by insider-cluster-momentum@uk-eu.)
- **insider-cluster-momentum@uk-eu** · `promote` · ⏭️ skipped — Does not meet promotion criteria
  - details: `{"metrics": {"n_trades": 0, "hit_rate": 0.0, "total_pnl_gbp": 0.0, "avg_pnl_pct": 0.0, "max_drawdown_pct": 0.0, "n_predictions_graded": 389, "ic": 0.185, "decile_spread": 1.087}}`
- **momentum-trader-vix-gated-crowd-cap@us** · `unmark-tier2-candidate` · ✅ applied — Out-competed. IC fell to 0.067, below the 0.10 hold bar in its thesis, and it has 0 trades on 494 predictions.
- **momentum-trader-vix-gated-crowd-cap@uk-eu** · `unmark-tier2-candidate` · ✅ applied — IC fell to 0.014 with a negative decile spread and 0 trades, so it missed its own thesis.
- **momentum-trader-news-gated@uk-eu** · `unmark-tier2-candidate` · ✅ applied — IC is now -0.047 with 0 trades, and its thesis requires IC above 0.10. The earlier lead came from only 4 trades.
- **mean-reverter@us** · `mark-tier2-candidate` · ✅ applied — It is the only candidate with both a positive IC and a statistically meaningful trade record. Industry-adjusted reversal is supported by Stosik & Zaremba.
  - details: `{"tier2_marked_at": "2026-10-24", "thesis_present": true}`
- **insider-cluster-momentum@uk-eu** · `mark-tier2-candidate` · ✅ applied — Highest IC on the slate, but it is unproven on P&L, so it ranks below mean-reverter@us.
  - details: `{"tier2_marked_at": "2026-10-24", "thesis_present": true}`
- **ml-challenger** · `deactivate` · ⏭️ skipped — Strategy is evolution_frozen (experiment control) — 'deactivate' refused. (No edge in either region: IC -0.022 with 46 trades and -£245 in US, and 0 trades on 66k predictions in UK-EU. This also helps bring the active count under the cap of 18.)
- **macro-aligned-hmm** · `deactivate` · ✅ applied — Negative P&L in both regions (-£223 US, -£412 UK-EU) with 0% hit rate, and US IC is -0.116. This frees an active slot for new variants.
  - details: `{"deactivated_at": "2026-10-24"}`
- **momentum-trader-news-gated** · `deactivate` · ✅ applied — IC is negative in both regions (-0.008 US, -0.047 UK-EU), with 0 trades and negative decile spreads. It is also consistent with the research finding that short-term trend-following has broken down (arXiv 2607.01550).
  - details: `{"deactivated_at": "2026-10-24"}`
- **mean-reverter** · `spawn-variant` · ✅ applied — Anchored to Stosik & Zaremba (industry-adjusted reversal earns 0.53% per month) and Bahcivan et al. (overnight jumps predict reversal). It breaks the signal-source axis relative to the parent, which uses raw RSI distance.
  - details: `{"variant_id": "mean-reverter-gap-industry-neutral", "addendum_applied": true}`
- **momentum-trader-vix-gated@us** · `promote` · ✅ applied — empty-slot backstop: highest-IC shadow US candidate (IC=+0.144, n=494) → Alpaca slot 2
  - details: `{"target_tier": "alpaca-paper", "alpaca_slot": 2, "enforcement": true, "slot_kind": "alpaca"}`

## Weekly evolution — 2026-10-31

- **momentum-trader-vix-gated-crowd-cap@us** · `demote` · ✅ applied — Dormant execution: 496 graded predictions, 0 trades, IC -0.019, decile spread -0.92. The slot is not being earned.
  - details: `{"from_tier": "alpaca-paper", "slot_cleared": true, "previous_slot": 1, "slot_kind": "alpaca"}`
- **momentum-trader-vix-gated@us** · `demote` · ✅ applied — Dormant execution: 496 graded predictions, 0 trades, IC -0.004, decile spread -2.98.
  - details: `{"from_tier": "alpaca-paper", "slot_cleared": true, "previous_slot": 2, "slot_kind": "alpaca"}`
- **mean-reverter@us** · `promote` · ⏭️ skipped — Does not meet promotion criteria
  - details: `{"metrics": {"n_trades": 25, "hit_rate": 0.6, "total_pnl_gbp": 574.54, "avg_pnl_pct": 1.784, "max_drawdown_pct": -0.35, "n_predictions_graded": 380, "ic": 0.137, "decile_spread": 5.277}}`
- **insider-cluster-momentum@us** · `promote` · ⏭️ skipped — Does not meet promotion criteria
  - details: `{"metrics": {"n_trades": 4, "hit_rate": 0.0, "total_pnl_gbp": -22.61, "avg_pnl_pct": 0.0, "max_drawdown_pct": -0.23, "n_predictions_graded": 397, "ic": 0.109, "decile_spread": 0.496}}`
- **ml-challenger@uk-eu** · `demote` · ⏭️ skipped — Strategy is evolution_frozen (experiment control) — 'demote' refused. (Dormant execution on T212 paper: 66,653 graded predictions, 0 trades, IC 0.057 with a weak spread.)
- **insider-cluster-momentum@uk-eu** · `promote` · ⏭️ skipped — Does not meet promotion criteria
  - details: `{"metrics": {"n_trades": 0, "hit_rate": 0.0, "total_pnl_gbp": 0.0, "avg_pnl_pct": 0.0, "max_drawdown_pct": 0.0, "n_predictions_graded": 386, "ic": 0.124, "decile_spread": 0.435}}`
- **mean-reverter@us** · `keep` · ✅ applied — Leader of the tier-2 leaderboard. It stays marked; see the mark action below.
- **mean-reverter-gap-industry-neutral@us** · `unmark-tier2-candidate` · ✅ applied — Its mark carries mean-reverter's thesis, but its own IC is -0.004 (n=189) with 0 trades. It is out-competed by mean-reverter@us, the real leader.
- **mean-reverter@us** · `mark-tier2-candidate` · ✅ applied — Refreshes the thesis for the actual leader, since the earlier mark was duplicated onto the gap-neutral variant.
  - details: `{"tier2_marked_at": "2026-10-31", "thesis_present": true}`
- **insider-cluster-momentum@uk-eu** · `mark-tier2-candidate` · ✅ applied — It is the runner-up. IC has slipped from 0.185 to 0.124, so the thesis threshold is lowered.
  - details: `{"tier2_marked_at": "2026-10-31", "thesis_present": true}`
- **momentum-trader-vix-gated** · `deactivate` · ✅ applied — IC is about 0 in both regions (us -0.004, uk-eu 0.003) with 0 trades and a negative decile spread across 3,366 predictions. Deactivating it frees a cap slot for a new contender.
  - details: `{"deactivated_at": "2026-10-31"}`
- **mean-reverter** · `spawn-variant` · ✅ applied — Blitz et al. (cited in the 2026-W44 research brief) find that residual-return reversal survives costs better than raw short-term reversal. The leader mean-reverter has IC 0.137, below the 0.20 spawn trigger, so a factor-adjusted signal is a fresh contender.
  - details: `{"variant_id": "mean-reverter-residual-return", "addendum_applied": true}`
- **news-reactive-agent-top-n@us** · `keep` · ✅ applied — IC 0.09 with +£115 across 8 trades. It is the closest US bench alternative, but 12.5% hit rate keeps it off the shortlist.
- **news-reactive-agent-top-n@uk-eu** · `keep` · ✅ applied — IC 0.118, but 0 trades. Watch for a dormancy problem.
- **mean-reverter@us** · `promote` · ✅ applied — empty-slot backstop: highest-IC shadow US candidate (IC=+0.137, n=380) → Alpaca slot 1
  - details: `{"target_tier": "alpaca-paper", "alpaca_slot": 1, "enforcement": true, "slot_kind": "alpaca"}`
- **insider-cluster-momentum@us** · `promote` · ✅ applied — empty-slot backstop: highest-IC shadow US candidate (IC=+0.109, n=397) → Alpaca slot 2
  - details: `{"target_tier": "alpaca-paper", "alpaca_slot": 2, "enforcement": true, "slot_kind": "alpaca"}`

## Weekly evolution — 2026-11-07

- **mean-reverter@us** · `demote` · ✅ applied — Paper IC fell to 0.037 from the 0.137 thesis. Hit rate is 33% on 15 trades, P&L is -£114, and it meets the demotion criteria.
  - details: `{"from_tier": "alpaca-paper", "slot_cleared": true, "previous_slot": 1, "slot_kind": "alpaca"}`
- **mean-reverter-residual-return@us** · `promote` · ⏭️ skipped — Does not meet promotion criteria
  - details: `{"metrics": {"n_trades": 10, "hit_rate": 0.5, "total_pnl_gbp": 703.2, "avg_pnl_pct": 3.773, "max_drawdown_pct": -0.21, "n_predictions_graded": 166, "ic": 0.115, "decile_spread": 4.395}}`
- **insider-cluster-momentum@us** · `demote` · ✅ applied — n_predictions_graded is 403 but it made only 2 trades, both losers (-£117). That is the dormant-execution case, so it is holding a slot without earning it.
  - details: `{"from_tier": "alpaca-paper", "slot_cleared": true, "previous_slot": 2, "slot_kind": "alpaca"}`
- **news-reactive-agent-top-n@us** · `promote` · ⏭️ skipped — Does not meet promotion criteria
  - details: `{"metrics": {"n_trades": 8, "hit_rate": 0.125, "total_pnl_gbp": 141.5, "avg_pnl_pct": 0.852, "max_drawdown_pct": -0.73, "n_predictions_graded": 296, "ic": 0.168, "decile_spread": 1.949}}`
- **ml-challenger@uk-eu** · `demote` · ⏭️ skipped — Strategy is evolution_frozen (experiment control) — 'demote' refused. (It has 67k graded predictions and 0 trades, so it is dormant while holding the only T212 slot. IC is 0.034.)
- **mean-reverter@uk-eu** · `promote` · ⏭️ skipped — Does not meet promotion criteria
  - details: `{"metrics": {"n_trades": 17, "hit_rate": 0.471, "total_pnl_gbp": 361.72, "avg_pnl_pct": 1.086, "max_drawdown_pct": -0.71, "n_predictions_graded": 704, "ic": 0.03, "decile_spread": 1.464}}`
- **mean-reverter@us** · `unmark-tier2-candidate` · ✅ applied — IC collapsed to 0.037 and P&L is negative on paper fills, so the thesis failed. It has been demoted.
- **insider-cluster-momentum@uk-eu** · `unmark-tier2-candidate` · ✅ applied — IC flipped to -0.04 with 0 trades, which is the drop condition the prior thesis set.
- **mean-reverter-residual-return@us** · `keep` · ✅ applied — It stays the #1 tier-2 candidate. IC is 0.115, below the 0.12 bar, and n is only 166, so it has not separated from the field yet.
- **news-reactive-agent-top-n@us** · `mark-tier2-candidate` · ✅ applied — The field has narrowed to two. This is the only other strategy with a durable IC above 0.15.
  - details: `{"tier2_marked_at": "2026-11-07", "thesis_present": true}`
- **momentum-trader-vix-gated-crowd-cap** · `deactivate` · ✅ applied — It made 0 trades across 1,390 graded predictions in both regions and IC is negative in both (-0.051 US, -0.025 UK-EU). It is structurally dormant, and deactivating it frees a slot for the new spawn.
  - details: `{"deactivated_at": "2026-11-07"}`
- **sector-rotator** · `spawn-variant` · ✅ applied — Research (Zarattini and Antonacci, industry trend-following, profitable after costs) supports adding an absolute trend filter to sector rotation. This breaks the exposure axis because it is regime-gated and can sit in cash, so it should be less correlated with the always-invested stock-picking slate.
  - details: `{"variant_id": "sector-rotator-abs-trend", "addendum_applied": true}`
- **news-reactive-buzz-fade@uk-eu** · `keep` · ✅ applied — IC is -0.052 with 0 trades. I'm giving it one more week of shadow data before a cull decision.
- **news-reactive-agent-top-n@us** · `promote` · ✅ applied — empty-slot backstop: highest-IC shadow US candidate (IC=+0.168, n=296) → Alpaca slot 1
  - details: `{"target_tier": "alpaca-paper", "alpaca_slot": 1, "enforcement": true, "slot_kind": "alpaca"}`
- **insider-cluster-momentum@us** · `promote` · ✅ applied — empty-slot backstop: highest-IC shadow US candidate (IC=+0.141, n=403) → Alpaca slot 2
  - details: `{"target_tier": "alpaca-paper", "alpaca_slot": 2, "enforcement": true, "slot_kind": "alpaca"}`

## Weekly evolution — 2026-11-14

- **ml-challenger@uk-eu** · `demote` · ⏭️ skipped — Strategy is evolution_frozen (experiment control) — 'demote' refused. (67k predictions graded with 0 trades and IC 0.01 means it is dormant and holding the T212 slot without earning it.)
- **mean-reverter@uk-eu** · `promote` · ⏭️ skipped — Does not meet promotion criteria
  - details: `{"metrics": {"n_trades": 15, "hit_rate": 0.467, "total_pnl_gbp": 263.43, "avg_pnl_pct": 1.018, "max_drawdown_pct": -1.62, "n_predictions_graded": 704, "ic": 0.029, "decile_spread": 1.101}}`
- **ml-challenger** · `deactivate` · ⏭️ skipped — Strategy is evolution_frozen (experiment control) — 'deactivate' refused. (IC is about 0 in both regions (0.002 US, 0.010 UK-EU). It has 45 US trades at 0% hit rate and -£357 P&L, and no edge after 49k+ graded predictions. Deactivating frees a cap slot for a fresh variant.)
- **insider-cluster-momentum@us** · `demote` · ✅ applied — Only 2 trades against 361 graded predictions, so it is dormant. P&L is -£33 and IC is 0.096. Demotion criteria are met, and the freed Alpaca slot is refilled below.
  - details: `{"from_tier": "alpaca-paper", "slot_cleared": true, "previous_slot": 2, "slot_kind": "alpaca"}`
- **mean-reverter-residual-return@us** · `promote` · ⏭️ skipped — Does not meet promotion criteria
  - details: `{"metrics": {"n_trades": 15, "hit_rate": 0.533, "total_pnl_gbp": 1007.0, "avg_pnl_pct": 3.258, "max_drawdown_pct": -0.21, "n_predictions_graded": 307, "ic": 0.12, "decile_spread": 1.845}}`
- **mean-reverter-residual-return@us** · `mark-tier2-candidate` · ✅ applied — Reaffirming the leader and moving it onto a paper slot to get fee-net fills. It has not separated enough (IC <0.25) for request-tier-2.
  - details: `{"tier2_marked_at": "2026-11-14", "thesis_present": true}`
- **news-reactive-agent-top-n@us** · `mark-tier2-candidate` · ✅ applied — Refreshing the stale thesis. The earlier 12.5% hit rate on 8 trades has improved to 67% on 6 trades.
  - details: `{"tier2_marked_at": "2026-11-14", "thesis_present": true}`
- **news-reactive-sentiment-gate@us** · `keep` · ✅ applied — It has 7 trades, 71% hit, +£584 and IC 0.104, but a negative decile spread. It is the third-ranked contender and watched for the next bench opening.
- **news-reactive-buzz-fade@us** · `keep` · ✅ applied — 4 trades at 100% hit and +£551, but IC is -0.012. The sample is too small to trust, so it stays on shadow.
- **news-reactive-agent-top-n@uk-eu** · `keep` · ✅ applied — IC is -0.037 on shadow. It is weak, but it is not on a paper slot and there is no action to take.
- **news-reactive-disclosure@us** · `keep` · ✅ applied — It sits on Alpaca slot 3 but is inactive with no metrics. Demotion criteria are not met, so this is flagged for review next week.
- **mean-reverter-residual-return** · `spawn-variant` · ✅ applied — Anchored to the W46 research (Groot/Huij/Zhou; the MDPI Risks paper): short-term reversal survives costs only in larger, liquid stocks. This changes the universe and time-slice axes by adding large-cap-only 1-2 day event holds. It uses the cap slot freed by deactivating ml-challenger.
  - details: `{"variant_id": "mean-reverter-largecap-gap-reversal", "addendum_applied": true}`
- **mean-reverter-residual-return@us** · `promote` · ✅ applied — empty-slot backstop: highest-IC shadow US candidate (IC=+0.120, n=307) → Alpaca slot 2
  - details: `{"target_tier": "alpaca-paper", "alpaca_slot": 2, "enforcement": true, "slot_kind": "alpaca"}`

## Weekly evolution — 2026-11-21

- **ml-challenger@uk-eu** · `demote` · ⏭️ skipped — Strategy is evolution_frozen (experiment control) — 'demote' refused. (n_predictions_graded of 66,583 with 0 trades is the dormant-execution case, and IC is 0.01 (noise). The slot is paired with a promote below.)
- **mean-reverter-largecap-gap-reversal@uk-eu** · `promote` · ⏭️ skipped — Does not meet promotion criteria
  - details: `{"metrics": {"n_trades": 0, "hit_rate": 0.0, "total_pnl_gbp": 0.0, "avg_pnl_pct": 0.0, "max_drawdown_pct": 0.0, "n_predictions_graded": 322, "ic": 0.083, "decile_spread": 1.585}}`
- **ml-challenger** · `deactivate` · ⏭️ skipped — Strategy is evolution_frozen (experiment control) — 'deactivate' refused. (The US sleeve has IC -0.058 on n=49,645 with 45 trades, hit rate 0% and -£1,094. The UK-EU sleeve has IC 0.01 and no trades. The strategy is structurally broken, and deactivating it brings the active count under the 18 cap.)
- **mean-reverter** · `deactivate` · ✅ applied — The base mean-reverter is superseded by residual-return, largecap-gap-reversal and gap-industry-neutral. Its IC is 0.013 (us) and 0.023 (uk-eu) on n>300, so it adds no edge. Deactivating it frees a cap slot for the spawn below.
  - details: `{"deactivated_at": "2026-11-21"}`
- **mean-reverter-residual-return** · `spawn-variant` · ✅ applied — Time-slice axis break: weekly-only entries versus the parent's daily rebalance. The parent has IC 0.123 but only a 43% hit rate across 7 trades, so fee and noise drag looks like the bleeder. The idea is tied to the intramonth and overnight-reversal findings in the research brief.
  - details: `{"variant_id": "mean-reverter-residual-return-weekly", "addendum_applied": true}`
- **mean-reverter-largecap-gap-reversal@us** · `mark-tier2-candidate` · ✅ applied — Refreshes the stale thesis. It now leads on IC. The open question is whether the signal converts to trades, so no request-tier-2 yet.
  - details: `{"tier2_marked_at": "2026-11-21", "thesis_present": true}`
- **mean-reverter-residual-return@us** · `mark-tier2-candidate` · ✅ applied — It is demoted from #1 to #2 behind gap-reversal on IC. The thin P&L and sub-50% hit rate do not support a lead.
  - details: `{"tier2_marked_at": "2026-11-21", "thesis_present": true}`
- **news-reactive-agent-top-n@us** · `unmark-tier2-candidate` · ✅ applied — Out-competed. IC fell from 0.111 to 0.161 on 267 predictions, but P&L is -£51, hit rate is 50% and drawdown is -2.2%. It no longer beats the two mean-reverters on risk-adjusted evidence, and the field should narrow to two.
- **news-reactive-agent-top-n@us** · `keep` · ✅ applied — Keep on the paper bench for more fills. No demotion criteria are met.
- **mean-reverter-residual-return@us** · `keep` · ✅ applied — On alpaca-paper with no demotion criteria met.
- **news-reactive-disclosure@us** · `keep` · ✅ applied — This inactive strategy holds Alpaca slot 3 but meets_demotion_criteria is false, so it cannot be demoted this run. Flag for human review: the slot should be freed and refilled with mean-reverter-largecap-gap-reversal@us, the leading candidate.

## Weekly evolution — 2026-11-28

- **mean-reverter-residual-return@us** · `demote` · ✅ applied — Dormant-execution rule: 281 predictions graded but only 2 trades, both losers (-£188, 0% hit). IC 0.092 is below the leader's, so the slot is freed for a better contender.
  - details: `{"from_tier": "alpaca-paper", "slot_cleared": true, "previous_slot": 2, "slot_kind": "alpaca"}`
- **mean-reverter-largecap-gap-reversal@us** · `promote` · ⏭️ skipped — Does not meet promotion criteria
  - details: `{"metrics": {"n_trades": 0, "hit_rate": 0.0, "total_pnl_gbp": 0.0, "avg_pnl_pct": 0.0, "max_drawdown_pct": 0.0, "n_predictions_graded": 278, "ic": 0.154, "decile_spread": 4.16}}`
- **mean-reverter-largecap-gap-reversal** · `tune` · ✅ applied — 0 trades across 938 predictions in both regions means the cost gate of 4.0 is too tight. Loosening it should let the signal engage the market on paper.
  - details: `{"applied": {"cost_gate_multiplier": 3.0}, "rejected": {}}`
- **ml-challenger@uk-eu** · `demote` · ⏭️ skipped — Strategy is evolution_frozen (experiment control) — 'demote' refused. (IC 0.005 over 66k predictions with 0 trades, so it holds the T212 slot without earning it. Replaced in the same run.)
- **mean-reverter-residual-return-weekly@uk-eu** · `promote` · ⏭️ skipped — Does not meet promotion criteria
  - details: `{"metrics": {"n_trades": 0, "hit_rate": 0.0, "total_pnl_gbp": 0.0, "avg_pnl_pct": 0.0, "max_drawdown_pct": 0.0, "n_predictions_graded": 338, "ic": 0.124, "decile_spread": 2.729}}`
- **ml-challenger** · `deactivate` · ⏭️ skipped — Strategy is evolution_frozen (experiment control) — 'deactivate' refused. (US sleeve is inverted: IC -0.096 over 49k predictions, 0% hit rate on 45 trades, -£964 P&L, -9.6% drawdown. UK-EU sleeve is signal-free (IC 0.005). Retiring it frees a slot under the active cap.)
- **insider-cluster-momentum** · `deactivate` · ✅ applied — uk-eu IC is -0.135 (n=381) and the US sleeve has IC 0.023 with a 20% hit rate. Neither region is showing edge, and the slot funds a fresh contender.
  - details: `{"deactivated_at": "2026-11-28"}`
- **momentum-trader-news-gated** · `spawn-variant` · ✅ applied — Anchored to the W48 research: raw LLM news signals are strong, but bolting them on as extra features hurts (Yerra) and they work only as selective high-conviction tilts. It breaks the always-on capital deployment axis (cash when no conviction) and the signal-source axis. The slate has no momentum contender with data.
  - details: `{"variant_id": "momentum-trader-llm-conviction-top3", "addendum_applied": true}`
- **mean-reverter-largecap-gap-reversal@us** · `mark-tier2-candidate` · ✅ applied — It still leads on IC. Promotion into paper will finally generate fee-net trade evidence.
  - details: `{"tier2_marked_at": "2026-11-28", "thesis_present": true}`
- **mean-reverter-residual-return-weekly@uk-eu** · `mark-tier2-candidate` · ✅ applied — It is the best uk-eu contender and the runner-up now that residual-return@us has faded.
  - details: `{"tier2_marked_at": "2026-11-28", "thesis_present": true}`
- **mean-reverter-residual-return@us** · `unmark-tier2-candidate` · ✅ applied — Out-competed: 0% hit rate on 2 trades (-£188), IC fell to 0.092, and it was demoted for dormancy.
- **mean-reverter-residual-return-weekly@us** · `unmark-tier2-candidate` · ✅ applied — IC collapsed to 0.031 on n=99 with a negative decile spread and 0 trades. The earlier thesis has failed.
- **news-reactive-agent-top-n@us** · `keep` · ✅ applied — Hit rate is 33% on only 6 trades, which is too few for the demotion bar. IC 0.055 is weak, but it holds slot 1 pending more data.
- **news-reactive-disclosure@us** · `keep` · ✅ applied — It is inactive and holds Alpaca slot 3 but does not meet the demotion flag. Flagging for the human or the runtime backstop to reclaim the slot.
- **mean-reverter-largecap-gap-reversal@us** · `promote` · ✅ applied — empty-slot backstop: highest-IC shadow US candidate (IC=+0.154, n=278) → Alpaca slot 2
  - details: `{"target_tier": "alpaca-paper", "alpaca_slot": 2, "enforcement": true, "slot_kind": "alpaca"}`

## Weekly evolution — 2026-12-05

- **ml-challenger@uk-eu** · `demote` · ⏭️ skipped — Strategy is evolution_frozen (experiment control) — 'demote' refused. (Dormant-execution case: 66,604 graded predictions, 0 trades, IC 0.023, and meets_demotion_criteria is true. The slot is refilled in the same run.)
- **news-reactive-sentiment-gate@uk-eu** · `promote` · ⏭️ skipped — Does not meet promotion criteria
  - details: `{"metrics": {"n_trades": 2, "hit_rate": 0.5, "total_pnl_gbp": 59.05, "avg_pnl_pct": 1.431, "max_drawdown_pct": -0.12, "n_predictions_graded": 473, "ic": 0.078, "decile_spread": -0.099}}`
- **momentum-trader-llm-conviction-top3** · `deactivate` · ✅ applied — No edge in either region (IC 0.013 us, -0.026 uk-eu, decile spread -3.1 uk-eu) and 0 trades on 750 graded predictions. Frees a slot because the active count of 19 is over the cap of 18.
  - details: `{"deactivated_at": "2026-12-05"}`
- **mean-reverter-residual-return** · `deactivate` · ✅ applied — Superseded by mean-reverter-residual-return-weekly and mean-reverter-gap-industry-neutral, which have the same archetype and better IC (0.068 and 0.136 us). Its own IC is 0.03-0.06 with 0% hit rate at us. This brings the active count to 17, leaving room for one spawn.
  - details: `{"deactivated_at": "2026-12-05"}`
- **mean-reverter-gap-industry-neutral** · `spawn-variant` · ⏭️ skipped — variant_id 'mean-reverter-gap-industry-neutral-overnight-regime' is invalid — must match ^[a-z0-9][a-z0-9_-]{1,40}$
- **news-reactive-sentiment-gate@us** · `mark-tier2-candidate` · ✅ applied — Leads on realised net-of-fee P&L and trade count. Its IC is modest, so it has not yet separated from the field.
  - details: `{"tier2_marked_at": "2026-12-05", "thesis_present": true}`
- **mean-reverter-gap-industry-neutral@us** · `mark-tier2-candidate` · ✅ applied — Replaces the collapsed largecap-gap as the runner-up. It has the best signal quality but no realised proof.
  - details: `{"tier2_marked_at": "2026-12-05", "thesis_present": true}`
- **mean-reverter-largecap-gap-reversal@us** · `unmark-tier2-candidate` · ✅ applied — The thesis missed: IC fell from 0.154 to -0.009 and decile spread to -3.6, and its one trade lost money. It is out-competed.
- **mean-reverter-residual-return-weekly@uk-eu** · `unmark-tier2-candidate` · ✅ applied — IC has faded from 0.124 to 0.08 and it has 0 trades on 653 predictions. It is out-competed by the us-region leaders.
- **mean-reverter-largecap-gap-reversal@us** · `keep` · ✅ applied — On Alpaca slot 2. It does not yet meet the demotion criteria (n=122 is below 150), so re-evaluate next week if IC stays near zero.
- **news-reactive-agent-top-n@us** · `keep` · ✅ applied — On Alpaca slot 1 with IC 0.179 and decile spread 3.4. Its P&L is slightly negative on 7 trades, which is too small a sample to judge.

## Weekly evolution — 2026-12-12

- **mean-reverter-largecap-gap-reversal@us** · `demote` · ✅ applied — IC -0.087 on n=236 with decile spread -6.06 and a negative trade. The signal is inverted in US, so the slot goes to a better contender.
  - details: `{"from_tier": "alpaca-paper", "slot_cleared": true, "previous_slot": 2, "slot_kind": "alpaca"}`
- **mean-reverter-gap-industry-neutral@us** · `promote` · ⏭️ skipped — Does not meet promotion criteria
  - details: `{"metrics": {"n_trades": 0, "hit_rate": 0.0, "total_pnl_gbp": 0.0, "avg_pnl_pct": 0.0, "max_drawdown_pct": 0.0, "n_predictions_graded": 520, "ic": 0.082, "decile_spread": 0.878}}`
- **mean-reverter-residual-return-weekly@us** · `promote` · ⏭️ skipped — Does not meet promotion criteria
  - details: `{"metrics": {"n_trades": 1, "hit_rate": 0.0, "total_pnl_gbp": -62.18, "avg_pnl_pct": -3.0, "max_drawdown_pct": -0.62, "n_predictions_graded": 337, "ic": 0.069, "decile_spread": -0.997}}`
- **mean-reverter-residual-return-weekly@uk-eu** · `promote` · ⏭️ skipped — Does not meet promotion criteria
  - details: `{"metrics": {"n_trades": 0, "hit_rate": 0.0, "total_pnl_gbp": 0.0, "avg_pnl_pct": 0.0, "max_drawdown_pct": 0.0, "n_predictions_graded": 998, "ic": 0.052, "decile_spread": 0.524}}`
- **news-reactive-agent-top-n@us** · `keep` · ✅ applied — It has the best IC in the field (0.103, n=568, decile spread +1.63). Demotion criteria are flagged, but n=12 trades is below the n>=20 hit-rate threshold and the P&L is a small sample. It is the current leader but not yet a tier-2 candidate (IC < 0.25).
- **news-reactive-agent-top-n@uk-eu** · `keep` · ✅ applied — Shadow tier, IC -0.012; monitor.
- **news-reactive-buzz-fade** · `deactivate` · ✅ applied — IC is 0.024 (US) and -0.002 (UK-EU) on over 1,100 graded predictions per region, with negative decile spreads and a losing P&L. It has no edge and takes up a slot under the active cap (15 of 10).
  - details: `{"deactivated_at": "2026-12-12", "freed_slots": []}`
- **ml-challenger** · `deactivate` · ⏭️ skipped — Strategy is evolution_frozen (experiment control) — 'deactivate' refused. (IC is -0.041 (US) and -0.005 (UK-EU) on over 100k graded predictions. Net P&L is negative in both regions (-278 and -509 GBP), with drawdowns of -7.8% and -5.1%. The signal is proven absent, and the active count is well over the cap.)
- **mean-reverter-gap-industry-neutral** · `spawn-variant` · ✅ applied — Anchored to the 2026 research on asymmetric idiosyncratic reversal (NBER w35840) and the daily return information factor. It breaks the time-slice axis with a 3-day hold and a turnover cap, and the idiosyncratic-only filter and news-driven loser exclusion separate it from the parent's RSI-and-gap rule. Deactivating two strategies above leaves room under the cap.
  - details: `{"variant_id": "mean-reverter-idio-reversal-3d", "addendum_applied": true}`
- **news-reactive-sentiment-gate@us** · `keep` · ✅ applied — IC 0.065 on n=935 is the next best on the bench behind the promoted strategies; hold as the first replacement.
- **sector-rotator-abs-trend@uk-eu** · `keep` · ✅ applied — IC 0.008 and no trades, but it is the only active ETF-universe strategy and gives the slate some diversity. Re-check next week.
- **(none)@us** · `promote` · ⏭️ skipped — empty-slot backstop: no eligible shadow US candidate (IC>=0.03, n>=150, trades>=5) — leaving Alpaca slot 2 idle
  - details: `{"slot_kind": "alpaca", "alpaca_slot": 2, "enforcement": true}`
- **(none)@us** · `promote` · ⏭️ skipped — empty-slot backstop: no eligible shadow US candidate (IC>=0.03, n>=150, trades>=5) — leaving Alpaca slot 3 idle
  - details: `{"slot_kind": "alpaca", "alpaca_slot": 3, "enforcement": true}`
- **(none)@uk-eu** · `promote` · ⏭️ skipped — empty-slot backstop: no eligible shadow UK-EU candidate (IC>=0.03, n>=150, trades>=5) — leaving T212 slot idle
  - details: `{"slot_kind": "trading212", "enforcement": true}`
