# HANDOFF — Kaggriculture Agent Build (paused)

**Date:** 2026-08-07 (session interrupted mid-run)
**Author:** opencode session (research pipeline + agent build)
**Status:** PAUSED — user requested handoff. Round-robin (`agent/roundrobin.py`) was
aborted mid-run; nothing is committed to git except the initial commit.

---

## 1. Where we are in the big picture

Two completed phases, one in-flight phase:

1. **DONE — Hyperresearch pipeline (16 steps, shipped).** Final report:
   `research/notes/final_report_kaggriculture-agent-training-techniques-ab3404.md`
   (9,303 words, ship gate passed). Committed stack: heuristic day-executor + CMA-ES/CRN
   tuning + day-granular rollout planning + BC warm-start + conditional learned branch.
   Original measurements on this Mac: 774–982 env steps/s, ~13 ms day-rollouts, town
   drains, premium-crash thresholds (~100–300 units).

2. **DONE — Top-meta notebook analysis (6 notebooks).** All six pulled via Kaggle API,
   agents decoded. Key finding: the ladder's top-meta is **route-replay agents** —
   hardcoded 719-step action tapes transcribed from top players' public replays + tiny
   reactive wrappers (weed repair, hand alignment, shed-safe SELL clamp) + one market
   innovation (SELL-slot ranking by price impact `I = q·max(0, p(s)−p(s+q))`). NOTHING
   learned: no RL, no CMA-ES, no MCTS. Analysis note:
   `research/notes/field-techniques-top-meta-notebooks.md`.
   Notebook sources (raw .ipynb) live in
   `/var/folders/9p/xrnlxfm54tnd3h8zqg4pmknw0000gn/T/opencode/kaggriculture-notebooks/`.

3. **IN FLIGHT — Build the floor agent (route replay + improvements).** Phase 0/1 of the
   recommended build re-sequence: (a) pull top replays from the episodes dataset,
   (b) screen routes strict-future, (c) wrap the best route with the field-proven
   wrappers + our upgrades, (d) evaluate head-to-head vs the decoded notebook agents,
   (e) package `main.py` submission.

---

## 2. Environment facts (hard-won)

- **Engine:** `kaggle-environments==1.32.4` installed (matches the notebooks' pinned
  submission engine). The episodes dataset replays were recorded under
  `module_version 1.32.2` in the replay JSON, but even PyPI 1.32.2 does NOT reproduce
  the original games exactly (see §4 blocker). The recording runner ≠ PyPI sdist.
- **Episodes dataset:** downloaded + extracted to `kaggriculture-data/episodes/`
  (`episodes.csv` 8,796 rows, `agents.csv`, `teams.csv`, `replays.parquet` 7,384 rows).
  Only ~37 episodes with rating ≥2880 have replays; newest strong replay is
  ~2026-08-05T23:28 (Aug 6 episodes not yet crawled). Replay JSON has
  `info.seed` = the resolved episode seed (usable for seed-paired eval) and
  `steps[t][seat].action` = full recorded actions. `repack.py` merges raw replays
  verbatim (no content transformation).
- **CRITICAL env.run quirk:** `kaggle_environments` `env.run()` marks agents
  ERROR if passed plain callable *instances* (objects with `__call__`). MUST wrap in
  lambdas: `env.run([lambda o: agent(o), ...])`. This was a silent 0-game bug.
- **v1.32.2 standalone:** PyPI 1.32.2 needs litellm (Rust build — fails on this Mac).
  Workaround: extracted the 1.32.2 env module from the wheel
  (`/var/folders/9p/xrnlxfm54tnd3h8zqg4pmknw0000gn/T/opencode/ke1322wheel/extracted/`)
  and hosted it in the base `Environment` (`kaggle_environments.core.Environment`)
  — runs fine, but does NOT reproduce original games either (engine drift).

## 3. What has been built (all in `agent/`)

| File | Purpose |
|---|---|
| `route_lib.py` | Core library: exact market price fn (`market_price`), `sell_impact`, tape extraction (`extract_tape`), wrappers (`_align_hands`, `_safe_market` shed-clamp, `_impact_rank` SELL-slot reorder, `_terminal_liquidate`), `RouteAgent` (tape + weed repair + safe market + buy-retry + impact rank), `ReplayAgent` (verbatim tape for recorded opponents) |
| `screen.py` | Route extraction + strict-future counterfactual screening (`run_game` has the lambda fix). Picks 8 candidate routes (oldest strong episode per top team), screens vs newest 30 strong episodes (60 seat-games), ranks, saves `routes/best_route.json` + `routes/screen_summary.json`, runs impact ablation |
| `h2h.py` | Head-to-head vs decoded notebook agents, 16 fixed seeds, both seats; impact ablation; saves `routes/head2head.json` |
| `roundrobin.py` | **ABORTED MID-RUN.** Live round-robin of every decoded route wrapped with OUR RouteAgent vs every opponent agent (10 seeds × both seats). Started but user paused; no output saved yet |
| `decode_opponents.py` | Decodes the 6 notebook agents' embedded base85+zlib blobs into `agent/opponents/*_main.py` |
| `opponents/` | boatlee_main.py (v13-r3 preemption), 44_main.py + romanrozen_main.py (identical v22 route+impact artifact, 18,609 bytes), flexonafft_main.py (v13-r3 + adaptive preempt), rahuljiwane_main.py (the 428,598-byte Kaito v21.1 Conditional Memory artifact) |
| `routes/best_route.json` | Currently sub 55281029 (top-1 team, rating 2925) tape from episode 90288225, seat 0 — **see §5: this may not be the route to ship** |

Also: `kaggriculture-data/episodes/` (738 MB dataset), vault notes for the report and
the field-techniques analysis, `.hyperresearch/config.toml` changed (web provider →
crawl4ai), `missing-batch.json` (leftover from an earlier fetch — can be deleted).

## 4. Results so far (numbers that matter)

**Counterfactual strict-future screening** (recorded opponents, 30 episodes × 2 seats):
- sub 55281029 route: **58-2 (96.7%), mean margin +58,624** — dominates.
- sub 55270136: 51-9 (85%) but mean margin −1,567 (wins small, loses big).
- Others: 26-32 to 2-56. 55268865 collapses (3.3%).
- Impact layer on/off: **identical results** in counterfactual replay (opponents can't
  react, so slot-order never matters there).

**Self-consistency check FAILED:** replaying both recorded tapes (even on the 1.32.2
interpreter with the recorded seed) does NOT reproduce the original game
(original 118,770/111,424 → reproduced 80,751/34,599 on 1.32.2; 62,975/2,967 on
1.32.4). Engine drift between the recording runner and PyPI builds. Consequence:
all counterfactual numbers are approximate/relative, not exact. The notebooks
accepted the same limitation ("not an official LB score").

**Live head-to-head (our 55281029 route + wrappers vs notebook agents, 16 seeds × 2
seats, 1.32.4):**
- **0-32 vs EVERY opponent** (44, boatlee, flexonafft, rahuljiwane, romanrozen),
  mean margin ≈ −132k. Our bank ~47k vs their ~180k.
- Root cause (diagnosed, not fixed): our tape's scheduled expansion buys fail on cash
  (e.g., step 73 money=$70 vs COW cost $400; step 121 $301; step 217 $19) → production
  stalls at 2 cows/2 sheep/24 strawberries vs the meta's 8/6/42 → death spiral.
- The cash divergence starts day 9–11: the ~9k melon sale never lands (1–3 melons
  unwatered, harvests drift) — the step-indexed tape can't self-repair water/harvest
  cadence.
- Preemption is NOT the cause: boatlee with preemption disabled wins identically.
  **boatlee's route itself banks 177–198k vs us regardless of our wrapper.**
- Our wrapper upgrades (buy-retry for BUY_ANIMAL/BUY_SEED + weed-under-actor PASS→DIG)
  made it slightly WORSE vs pass (47,019 vs 58,434 before) — the buy-retry fires at
  bad times / disrupts the market queue. Needs tuning or removal.

**Decisive conclusion so far:** route CHOICE dominates wrapper engineering. The
fresher/stronger routes (boatlee v13-r3, v22 roma route — both current top-meta,
Aug 7) out-produce our Aug 5 candidate by 4x live. The counterfactual screening
rewarded routes that break recorded opponents (an artifact), not routes that win live.

## 5. Status update (2026-08-07, second session)

**FLOOR AGENT COMPLETE — `agent/main.py` is the shippable submission.**

What happened this session:
1. **Round-robin (live, full 10 seeds × 2 seats × 5 opponents, parallel):** route_44/
   romanrozen (the v22 roma route) is the winning base: 60-40 (60%), +3,243, bank 116k.
   Our original 55281029 candidate: 0-100 (its counterfactual screening success was an
   artifact of the protocol). boatlee/flexonafft routes: 20-80. rahuljiwane (v21.1): 0-100.
2. **Wrapper ablation (7 configs, parallel):** buy-retry is harmful (60% → 27%);
   safe-market / weed-sweep / terminal are neutral; impact ranking neutral on the
   already-impact-ordered v22 tape.
3. **Two real bugs found & fixed:**
   - `env.run()` on plain callable instances → ERROR (must wrap in lambdas).
   - **One-sided price function**: `market_price` returned `base` below I0, understating
     sell impact for scarce goods → mirror games lost −2,270 vs the original artifact.
     Fixed to the exact two-sided engine function (below/above funcs + targets).
     Mirror margin went −2,270 → −16 (dead tie). This was the decisive fix.
4. **`agent/main.py` generated** (29 KB, stdlib-only): v22 tape embedded zlib+base85 +
   route_lib RouteAgent (impact on, retry off, exact price). Verified:
   - 195,882 bank vs starter/random/pass (matches the artifact's live score);
   - mirror vs the original v22 artifact: margin −24 (behaviorally identical);
   - vs boatlee/flexonafft/rahuljiwane: 20-0 each (+7.5k / +7.7k / +12.5k);
   - TOTAL live validation: **60/100 (60%), +5,512 mean margin, 0 errors**;
   - latency 0.069 ms/turn; DONE status everywhere.
5. **Parallel tooling:** `roundrobin.py` (--short/--seeds/--workers), `wrapper_ablation.py`,
   `validate_main.py` — multiprocessing pool with per-worker module cache. Effective
   speedup ~2.7x (CPU-bound games + M3 thermal throttling).

New artifacts: `agent/routes/v22_route.json`, `agent/routes/roundrobin.json`,
`agent/routes/wrapper_ablation.json`, `agent/build_main.py`, `agent/validate_main.py`,
`agent/main.py`.

## 6. Remaining plan

1. **(Optional) Strict-future counterfactual validation** of main.py on the newest
   episodes (kaitofukami-style dev/outer/post-freeze splits) — live validation above is
   the stronger evidence; counterfactual replay has known engine-drift limitations.
2. **Submit** `agent/main.py` (or a tar.gz with main.py at root) via
   `kaggle competitions submit kaggriculture -f main.py -m "v22 route floor"`.
3. **Differentiator phase** (the actual competitive work): the floor ties the current
   meta; to beat it, run the report's program — CMA-ES tuning of wrapper/route parameters
   + day-granular search — and/or build a genuinely different production basin (the only
   defense against the copy-meta's correlated price crashes). Route refresh pipeline:
   re-pull the episodes dataset daily, re-screen, re-ship (meta decays in days).
4. Keep the second active slot intentionally different from the route family.

## 8. Open questions / risks

- **Route freshness is the meta's lifeblood:** the top-11 changed six teams in one day
  (raykkretzschmar). Any route we ship decays within days — the pipeline to refresh
  (re-pull dataset, re-screen) should be scripted, not manual.
- **Engine parity:** exact replay reproduction is impossible with PyPI engines. All
  evaluations are relative. If the ladder engine changes again, re-verify.
- **buy-retry regression:** diagnose before shipping (check whether retries crowd out
  the tape's scheduled orders, or whether they fire into a saturated market).
- **Uncommitted state:** `agent/`, `research/`, `kaggriculture-data/episodes/`
  (738 MB — probably want to .gitignore the parquet), `.hyperresearch/config.toml`
  change, `missing-batch.json` (stray file) are all uncommitted. Research/ is the
  hyperresearch vault (intentionally untracked so far).
- **Kaggle browser-lane escalations** (6 items) still queued in hyperresearch — not
  relevant to this build, can be drained later via the research browser profile.

## 9. Useful commands

```bash
# re-screen routes (counterfactual) — ~15 min
python3 agent/screen.py

# live round-robin (parallel; --short for debug rounds)
python3 agent/roundrobin.py --short
python3 agent/roundrobin.py --seeds 10

# wrapper-config ablation (parallel)
python3 agent/wrapper_ablation.py --seeds 6

# validate the shipped main.py (parallel, 10 seeds)
python3 agent/validate_main.py

# rebuild main.py from v22 route + route_lib
python3 agent/build_main.py

# head-to-head vs notebook agents — ~15 min
python3 agent/h2h.py

# decode opponents (already done; rerun only if notebook sources change)
python3 agent/decode_opponents.py

# notebook sources (raw)
ls /var/folders/9p/xrnlxfm54tnd3h8zqg4pmknw0000gn/T/opencode/kaggriculture-notebooks/

# 1.32.2 engine interpreter (for parity experiments)
/var/folders/9p/xrnlxfm54tnd3h8zqg4pmknw0000gn/T/opencode/ke1322wheel/extracted/kaggle_environments/envs/kaggriculture/kaggriculture.py
```
