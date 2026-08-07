# Testing — Kaggriculture agent build

What was tested, how, and with what results. Companion to `HANDOFF.md` (session
state) and `agent/main.py` (the shipped floor submission).

## Test environment

| Item | Value |
|---|---|
| Engine | `kaggle-environments==1.32.4` (the notebooks' pinned submission engine) |
| Hardware | Apple Silicon M3, 16 GiB, 8 cores |
| Replay corpus | `kaggriculture-data/episodes/` (738 MB, refreshed 2026-08-07): 8,796 episodes, 7,384 replays; ~37 replays with rating ≥ 2880 |
| Opponents | 5 decoded top-meta notebook agents: `44` (v22 route+impact artifact), `boatlee` (v13-r3 preemption), `flexonafft` (v13-r3 adaptive), `rahuljiwane` (v21.1 conditional memory), `romanrozen` (v22, identical to 44) |

## Test harness

| Script | Purpose |
|---|---|
| `agent/screen.py` | Counterfactual strict-future route screening (recorded opponents, seat-paired, chronological exclusion) |
| `agent/roundrobin.py` | Live round-robin: every route (wrapped) vs every opponent, fixed seeds, both seats, multiprocessing parallel (`--short` = 3 seeds, `--seeds N`) |
| `agent/wrapper_ablation.py` | Wrapper-config ablation on the winning route (7 configs, parallel) |
| `agent/validate_main.py` | Final validation of the shipped `agent/main.py` vs all opponents (10 seeds × both seats, parallel) |
| `agent/h2h.py` | Original head-to-head harness (superseded by roundrobin) |

Key protocol details (validated by use):
- Every game: 720 turns, fixed seed, both seats (seat 0 and seat 1), status must be `DONE`/`DONE` to count.
- **Known quirk:** `kaggle_environments.env.run()` marks plain callable *instances* as ERROR — agents must be wrapped in lambdas. This caused a silent 0-game bug before the fix.
- Parallel speedup ~2.7x on the M3 (games are CPU-bound; thermal throttling limits scaling).

## What was tested and results

### 1. Route extraction & counterfactual screening (screen.py)

8 candidate routes transcribed from top-30 teams' oldest strong episodes; each
screened against 30 strong recorded episodes (60 seat-games), with strict-future
exclusion (cases created before the candidate's episode are dropped).

| Route (submission) | Wins | Win rate | Mean margin |
|---|---|---|---|
| 55281029 (top-1 team) | 58-2 | 96.7% | +58,624 |
| 55270136 | 51-9 | 85.0% | −1,567 |
| 55278782 | 35-23 | 58.3% | −4,572 |
| 55276916 | 35-23 | 58.3% | −4,572 |
| 55265706 / 55272198 / 55272312 | 26-32 | 43.3% | −5,011 |
| 55268865 | 2-56 | 3.3% | −5,479 |

**Lesson learned (important):** the counterfactual protocol rewarded routes that
break *recorded* (non-reactive) opponents — an artifact. The same 55281029 route
scored 0-100 in live round-robin. Route selection must be done against **live**
opponents.

### 2. Self-consistency check (replay fidelity) — FAILED, documented limitation

Replaying both recorded tapes of episode 90288225 on the recorded seed does NOT
reproduce the original game (original 118,770/111,424 → reproduced 80,751/34,599
on PyPI 1.32.2; 62,975/2,967 on 1.32.4). The recording runner differs from both
PyPI builds (engine drift); `repack.py` merges replays verbatim. **All
counterfactual numbers are relative, not exact** — the notebooks accepted the
same limitation ("not an official LB score").

### 3. Live round-robin (roundrobin.py, full 10 seeds × 2 seats × 5 opponents = 200 games/route)

| Route (wrapped) | Wins | Win rate | Mean margin | Mean bank |
|---|---|---|---|---|
| **route_44 / route_romanrozen (v22)** | **60-40** | **60.0%** | **+3,243** | 116,178 |
| route_boatlee / route_flexonafft | 20-80 | 20.0% | −5,421 | 109,368 |
| route_rahuljiwane (v21.1) | 0-100 | 0.0% | −9,164 | 107,152 |
| ours_55281029 | 0-100 | 0.0% | −131,597 | 47,053 |

**Verdict: the v22 roma route is the winning base route.**

### 4. Wrapper-config ablation (wrapper_ablation.py, v22 route, 6 seeds × 2 seats × 5 opponents = 60 games/config)

| Config | Wins | Win rate | Mean margin | Bank |
|---|---|---|---|---|
| default (impact+safe+weed+terminal) | 36-24 | 60.0% | +3,032 | 122,409 |
| no-impact | 36-24 | 60.0% | +4,160 | 121,617 |
| no-safe-market | 36-24 | 60.0% | +3,032 | 122,409 |
| no-weed-sweep | 36-24 | 60.0% | +3,032 | 122,409 |
| no-terminal | 36-24 | 60.0% | +3,032 | 122,409 |
| **retry-on** | **16-44** | **26.7%** | **−5,026** | 112,714 |
| minimal (impact only) | 36-24 | 60.0% | +3,032 | 122,409 |

**Verdict: buy-retry is harmful (kept off); safe-market / weed-sweep / terminal
are neutral (kept for robustness); impact ranking kept.**

### 5. Differential mirror test vs the original v22 artifact (the decisive bug hunt)

Our wrapper vs the original `44` agent on the same tape (mirror games), 6 seeds ×
both seats = 12 games:

| Wrapper version | vs original-44 |
|---|---|
| one-sided price function (bug) | 0/12, margin **−2,270** |
| after fix: exact two-sided price | 0/12, margin **−16** |

Root cause: `market_price` returned `base` for inventory below I0, understating
sell impact for scarce goods and misordering SELL slots (first divergence observed
at step 119: FERTILIZER-vs-WHEAT order). Fixed to the engine's exact two-sided
function (below/above shape + target per resource). Mirror margin −2,270 → −16
(dead tie; ±16 is rounding noise in tie ordering).

### 6. Shipped artifact validation (validate_main.py, agent/main.py, 10 seeds × both seats = 100 games)

| Opponent | Wins | Mean margin |
|---|---|---|
| 44_main (v22, mirror family) | 0-20 | −45 (mirror tie) |
| romanrozen_main (v22, mirror family) | 0-20 | −45 (mirror tie) |
| boatlee_main (v13-r3 preemption) | 20-0 | +7,462 |
| flexonafft_main (v13-r3 adaptive) | 20-0 | +7,737 |
| rahuljiwane_main (v21.1) | 20-0 | +12,450 |
| **TOTAL** | **60/100 (60.0%)** | **+5,512** |

Errors: 0. Deterministic (identical results across repeated runs).

Baselines: 195,882 bank vs `starter`, `random`, `pass` on both seats (matches the
v22 artifact's own live score of ~194,871).

Performance: one-turn latency mean 0.069 ms, p95 0.075 ms (budget: 1,000 ms).
Package size: 29 KB (budget: 100 MiB).

### 7. Submission validation (live Kaggle box)

Submission `55327558`, validation episode `90738993`:
- Both seats `DONE`; mirror tie **102,145 vs 102,145** — exactly the mirror bank
  the v22 route family produces (romanrozen measured the same 102,145 tie).
- Public score 600.0 = the entry rating for a new submission; zero ladder games
  played yet. Rating moves only as ladder games accumulate.

### 8. Current-meta robustness screen (screen_meta.py, 10 tapes × 3 seeds vs pass)

All 10 current-meta tapes (Wufang Hong, Seb, sleepyai, THUNDER, Keito — pulled
2026-08-06 via `kaggle competitions replay`, 1.32.4) are **fragile** open-loop:
best THUNDER ~21k, most 1.2–5.4k, far under the 60k threshold. Confirms the top
agents are responsive policies; their tapes are NOT reusable as routes. They
remain usable as counterfactual (recorded-seed) opponents.

### 9. Hazard preemption (C+D) + day-plan shift (F) + CMA-ES tuning (E)

New `extended_pool.py` benchmark: 5 live notebook opponents (10 round seeds × 2
seats) + 10 current-meta tapes counterfactual (recorded seed × 2 seats).

| Config | Live wins | Total (120 games) | Clone-match margin |
|---|---|---|---|
| shipped floor (v22, impact only) | 60/100 (mirror ties −45 vs 44/romanrozen) | 80/120 (66.7%) | −45 |
| + preemption (hazard table from meta tapes) | 96/100 | 116/120 (96.7%) | +149 |
| + CMA-ES tuned params (threshold 0.27, fraction 2.5, batch 42, cooldown 2, clone 11) | 96/100 | 116/120 (96.7%) | +149 |
| **+ dayplan shift (horizon 12, margin 0.05)** | **96/100** | **116/120 (96.7%)** | **+1,157** |

Final `agent/main.py` (rebuilt 2026-08-07, 47.6 KB, preempt+dayplan on):
- validate_main.py: **96/100 (96.0%), mean margin +5,889, 0 errors** (was 60/100,
  +5,512).
- Mirror vs the 44 artifact on seed 90286817: 111,872 vs 111,836 (margin −36,
  dead tie — behaviorally identical).
- One-turn latency mean 0.072 ms (budget 1,000 ms).
- cf leg unchanged (2-0 vs every meta tape).

Mechanism notes:
- **Hazard table** (`routes/gold_hazard.json`): premium SELL events aggregated
  from the 10 meta tapes per step → `{step: [[item, prob, median_qty, support]]}`
  (130 steps, 177 cells). `build_hazard.py` regenerates it.
- **Preemption** (boatlee's v13-r3 reimplemented): when the hazard prior predicts
  an opponent premium dump at step+1 and clone-distance says same-basin, sell a
  bounded part of the next scheduled SELL one turn early; the scheduled SELL is
  reduced by the same quantity next step (quantity-conserving).
- **Day-plan shift** (own design): over a 12-step horizon, forecast the price
  trajectory (exact price fn + town demand schedule from the obs + our planned
  sells + hazard prior) and pre-sell when the first planned SELL would clear at
  ≥5% worse price than now. Only items at the earliest planned step are shifted
  (single-due bookkeeping — shifting items at different steps would oversell).
- **CMA-ES** (`tune_cma.py`, 96 evals, flat-parallel fitness over the live pool):
  converged to slightly-more-aggressive-than-boatlee preemption params; wins*1e5
  + margin fitness (pure-margin fitness drowns the clone signal in constant
  boatlee/flexonafft margins).

## Known limitations

1. **Engine drift:** exact replay reproduction of recorded episodes is impossible
   with PyPI engine builds (recording runner ≠ 1.32.2/1.32.4). All evaluations are
   relative; re-verify if the ladder engine changes.
2. **Counterfactual replay ≠ live strength** (see §1): screening must use live
   opponents.
3. **Route decay:** the meta changes in days (top-11 replaced six teams in one day
   per raykkretzschmar). The floor must be refreshed by re-pulling the episodes
   dataset, re-screening, re-shipping.
4. **Opponent set:** the 5 decoded notebook agents are strong but a snapshot;
   the ladder contains other families (e.g., six-hand openings that beat the v22
   route in 2 of 46 strict-future cases per kaitofukami).

## How to reproduce

```bash
python3 agent/screen.py                 # counterfactual route screening (~15 min)
python3 agent/roundrobin.py --short     # live round-robin, debug round (parallel)
python3 agent/roundrobin.py --seeds 10  # full round (parallel, ~15 min)
python3 agent/wrapper_ablation.py --seeds 6   # wrapper config ablation (parallel)
python3 agent/validate_main.py          # shipped-artifact validation (parallel)
python3 agent/build_main.py             # rebuild agent/main.py from v22 route + route_lib
python3 agent/pull_top_replays.py --teams 10 --games 2   # refresh meta tapes (cached)
python3 agent/screen_meta.py            # robustness screen of the meta tapes
python3 agent/build_hazard.py           # rebuild gold_hazard.json from meta tapes
python3 agent/extended_pool.py --seeds 10               # extended-pool benchmark
python3 agent/extended_pool.py --seeds 3 --config '{"preempt": true}'  # config A/B
python3 agent/tune_cma.py --gens 6 --lambda 16          # CMA-ES wrapper tuning (~45 min)
```
