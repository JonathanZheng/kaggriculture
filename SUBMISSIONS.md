# Submission Log — Kaggriculture

Chronological record of every competition submission, what changed, local
evidence, and ladder outcome. Companion to `TESTING.md` (harness + results)
and `HANDOFF.md` (session state).

## Timeline

| # | ref | date (UTC) | content | local evidence before ship | ladder score |
|---|-----|-----------|---------|---------------------------|--------------|
| 1 | 55327558 | 2026-08-07 15:00 | **v22 route floor** (`main.py` 29 KB): 719-step v22 roma tape + RouteAgent (impact ranking, safe market, weed repair, terminal; buy-retry OFF) | 60/100 vs 5 decoded notebooks, +5,512; mirror tie ±24 vs v22 artifact; 0.069 ms/step | 2063.2 |
| 2 | 55331960 | 2026-08-07 18:57 | **+ hazard preemption (tuned) + day-plan shift** (47.6 KB): `gold_hazard.json` built from Aug-6 top-10 tapes (130 steps/177 cells), boatlee-style preempt (CMA-tuned: threshold 0.27, fraction 2.5, batch 42, cooldown 2, clone-dist 11), price-trajectory day-plan (horizon 12, margin 0.05) | 96/100 vs notebooks (+5,889); 116/120 extended pool (96.7%); mirror −36 vs 44 artifact; 0.072 ms/step | **2710.2** (was 2718.6 at first reading; rating drifted down as more ladder games landed) |
| 3 | 55340398 | 2026-08-08 04:07 | **fresh 1.32.6 hazard + engine refresh** (47.3 KB): ladder moved to `kaggle-environments 1.32.6` (town-center demand halved: 1/item per 24 steps, shops drawn with replacement, PLACE/DROP on locked-adjacent tiles); 34 fresh Aug-8 tapes from 17 current top teams; hazard rebuilt (60 steps/89 cells, support n≈30); pool now includes robust meta tapes as live opponents | 90/100 vs notebooks (+4,269); 98.7% (758/768) on fresh extended pool vs old floor 94.8% | PENDING |
| 4 | — | 2026-08-08 16:05 | **v6 responsive market policy** (65.4 KB): `ResponsiveAgent` — tape production + scheduled sells as the FLOOR, with forecast-driven early sells (exact price fn + town demand + observed opponent sell model from market inventory deltas + hazard prior), per-item repay bookkeeping, shed-overflow safety, `sell_margin=0.20` (margin-sweep optimum: 0.15→−24, 0.20→+98, 0.25→+78, 0.30→−52) | 888-game pool 93.7% 0 errors: 11-9 (+98) vs v2/v5, 11-9 (+257) vs v1, 10-10 (+205) vs 44/romanrozen, 20-0 all notebooks + all 30 live-meta tapes | PENDING |

## What each submission shipped

### 1. 55327558 — v22 route floor
- Route: `routes/v22_route.json` (kaitofukami's v22 Price-Impact artifact tape, team roma, ep 90473746 s0).
- Wrapper: `route_lib.py` RouteAgent — exact two-sided `market_price` (the
  decisive fix: one-sided price understated sell impact, mirror margin −2,270 →
  −16), SELL-slot impact ranking (observed price as p0), shed-safe clamping,
  weed/water/feed repair, terminal liquidation.
- Ladder: 2063.2 after ~41 games on engine 1.32.5 (68% win rate at the time).

### 2. 55331960 — preemption + day-plan (the +650-point jump)
- **Hazard preemption** (boatlee's v13-r3 mechanism reimplemented): `build_hazard.py`
  aggregates premium SELLs per step from the meta tapes →
  `{step: [[item, prob, median_qty, support]]}`; `_preempt_shift` sells a bounded
  part of the next scheduled SELL one turn early when the hazard prior predicts
  an opponent dump at step+1 and clone-distance says same-basin; `_repay_shift`
  reduces the scheduled SELL by the same quantity (quantity-conserving).
- **Day-plan shift**: `_dayplan_shift` forecasts the price trajectory over a
  12-step horizon (exact price fn + town demand from obs + own planned sells +
  hazard prior) and pre-sells when the first planned SELL would clear ≥5% worse
  than now. Single-due bookkeeping (only items at the earliest planned step shift).
- **CMA-ES tuning** (`tune_cma.py`, 96 evals, flat-parallel, wins×1e5+margin
  fitness): converged on more-aggressive-than-boatlee preemption params.
- Ladder: 2710.2. Climbed from 2063 → 2718.6 as ladder games accumulated, then
  settled at 2710 after ~181 total games.

### 3. 55340398 — engine refresh (in progress)
- **Ladder engine moved to 1.32.6** (detected via pulled replays; PyPI upgraded
  locally). Economy change: town center consumes 1/item every 24 steps (was
  day-scaled 1/2/4 every 12), shops unlock with replacement (max 8 instances),
  PLACE/DROP resolves on locked-adjacent shed tiles. v22 floor bank drops
  195,882 → 136,172 vs pass under the new economy.
- **Meta refresh**: `pull_top_replays.py` now discovers team → submissions →
  episodes via the live API (works for teams absent from the dataset crawl);
  34 fresh tapes from the current top-17 (all 1.32.6). Top-20 converged to one
  shared robust route family (8 cows/6 sheep/~375 wheat buys, ~288 wheat +
  320 strawberry sells) — 7+ teams run byte-level copies. Only Seb remains a
  fragile responsive-policy outlier.
- Hazard table rebuilt from the fresh tapes (support n≈30 vs n≈6 before).
- Extended pool now evaluates robust current-meta tapes as **live** opponents
  (deduped) in addition to the 5 decoded notebooks + counterfactual tapes.

## Ladder investigation (2026-08-08, 181 games pulled)

Pulled all episodes of submissions 1-2 and analyzed every game:

- **Record: 116W-48L-17T.** 1.32.5 era (41 games): 28W-11L-2T (68%), mean
  margin +16,830. 1.32.6 era (140 games): 88W-37L-15T (63%), mean margin
  +5,017, **median +259 — razor-thin mirror territory**.
- **Losses vs the copy-meta family: 12 of 48.** Teams like Pawan Rama Mali,
  Kun Zhang, koren sabag, Nick Styles, daoviet play the same 8c/6s tape we
  beat 6-0 (+33,844) locally, yet beat us on the ladder — their live agents run
  their own tuned wrappers, which our open-loop tape opponents don't replicate.
  This is why local sims overstate strength: the tapes collapse open-loop
  (Winter Lamb: 5,200 locally vs 150,016 live).
- **Structural losses**: Winter Lamb (−16,050; 10c/9s milk/wool basin),
  カワシギ (−5,654/−5,319; 6c/12s fertilizer-heavy, 819–844 fertilizer sells).
- **Tiny-margin mirror losses** (Chloe −562/−531/−700, Pawan −665): exactly
  what preemption should win; the shipped agent carried the *old* hazard table.

### 4. — v6 responsive market policy (submitted 2026-08-08 16:05 UTC)
- **Field analysis first** (2026-08-08, 229 ladder replays): the top-20 runs
  fixed-schedule tape agents — identical sell schedules across games
  (step-jaccard ~1.0), identical quantities regardless of unlocked-shop demand,
  sells hit whatever price exists, zero dump avoidance. The only reactive
  elements in the field are state-driven (Kaileh57/Ueddy/Jince drip feed
  buying; Seb's state-conditioned production). Nobody times sells or counters
  opponent dumps — that is the gap v6 targets.
- **ResponsiveAgent** (`agent/responsive_lib.py`): keeps the v22 production
  plan and scheduled sells as the floor; adds an **early-shift-only sell
  overlay** — when the forecast (exact price fn + deterministic town demand +
  opponent sell model + hazard prior) says the price after our sale now is
  ≥ `sell_margin` above the best future price, sell part of a scheduled sell
  early, repaid at the scheduled step (per-item due bookkeeping) so we never
  oversell. Opponent sell model is **observed in-game** from market inventory
  deltas (opp_sold = −dInv − town consumption − our sells) — adapts to any
  opponent basin without the static hazard table. Shed-overflow force-sell
  protects the drip-sell guarantee the plan relied on.
- **Margin calibration** vs v2/v5 (10 seeds × 2 seats each): 0.15→9-11 (−24),
  **0.20→11-9 (+98)**, 0.25→11-9 (+78), 0.30→11-9 (−52), 0.40→11-9 (−131).
  Dump-window-only gating discarded (0-20, −22k — fires constantly in mirrors).
- Pool calibration (888 games, 0 errors, 93.7%): 11-9 vs v1 (+257)/v2 (+98)/
  v3 (+103)/v5 (+98); 10-10 (+205) vs 44/romanrozen; 20-0 vs all 5 weak
  notebooks and all 30 live-meta tapes (+28k…+44k).

## Key files

```
agent/main.py                  shipped single-file agent (rebuild: build_v6_main.py --tag v6m20, copy)
agent/route_lib.py             RouteAgent + preemption + day-plan + 1.32.6 forecast
agent/responsive_lib.py        ResponsiveAgent: forecast-driven early sells + observed opponent model
agent/build_v6_main.py         embeds route_lib+responsive_lib + v22 tape + hazard (--margin/--shift-window)
agent/calibrate_v6.py          margin sweep vs v2/v5 + full-pool calibration
agent/h2h_v6.py                focused A/B harness (--focus, --tag)
agent/analyze_top_play.py      field analysis: sell schedule regularity, price position, coupling
agent/tape_vs_adaptive.py      tape-vs-adaptive discriminator (cross-game step-jaccard)
agent/adaptive_deepdive.py     adaptive-wing deep dive (peak pos, post-dump, crash avoidance)
agent/build_main.py            embeds v22 tape + tuned config + hazard table
agent/pull_top_replays.py      API discovery: team->submissions->episodes->replay
agent/build_hazard.py          premium-SELL hazard prior from meta tapes
agent/screen_meta.py           robustness screen of meta tapes (live pool gate)
agent/extended_pool.py         combined pool: notebooks live + meta live + cf
agent/tune_cma.py              CMA-ES wrapper tuning (flat-parallel fitness)
agent/routes/gold_hazard.json  {step: [[item, prob, median_qty, support]]}
agent/routes/tuned_config.json shipped RouteAgent config
agent/routes/pool_v6m20.json   v6m20 full-pool calibration results
agent/routes/meta_routes/      34 fresh top-team tapes + manifest
agent/routes/meta_screen.json  robustness classification
```
