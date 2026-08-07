# HANDOFF — Kaggriculture Agent Build (paused mid top-replay improvement session)

**Date:** 2026-08-07 (third session — paused for chat compaction; resume from §7)
**Status:** FLOOR AGENT SHIPPED (`agent/main.py`); top-replay improvement phase IN PROGRESS.

---

## 1. Where we are in the big picture

1. **DONE — Hyperresearch pipeline (16 steps, shipped).** Final report:
   `research/notes/final_report_kaggriculture-agent-training-techniques-ab3404.md`
   (9,303 words, ship gate passed). Committed stack: heuristic day-executor + CMA-ES/CRN
   tuning + day-granular rollout planning + BC warm-start + conditional learned branch.
   Original measurements on this Mac: 774–982 env steps/s, ~13 ms day-rollouts, town
   drains, premium-crash thresholds (~100–300 units).

2. **DONE — Top-meta notebook analysis (6 notebooks).** The ladder's top-meta is
   **route-replay agents**: hardcoded 719-step action tapes transcribed from top players'
   public replays + tiny reactive wrappers + SELL-slot ranking by price impact
   `I = q·max(0, p(s)−p(s+q))`. NOTHING learned. Note:
   `research/notes/field-techniques-top-meta-notebooks.md`. Notebook sources:
   `/var/folders/9p/xrnlxfm54tnd3h8zqg4pmknw0000gn/T/opencode/kaggriculture-notebooks/`.

3. **DONE — Floor agent shipped (`agent/main.py`).** v22 roma route + our RouteAgent
   wrapper (exact two-sided price function). Validated: 195,882 vs starter, mirror-ties
   the v22 artifact (±24), 60/100 vs 5 decoded opponents (+5,512 mean margin), 0.069
   ms/turn, 29 KB. Submitted as submission `55327558`; public score was 600 (entry
   rating — validation self-play only at the time; ladder games accumulate after).

4. **IN PROGRESS — Top-replay improvement phase** (this session, user approved:
   implement ALL planned changes A–F; EXTEND the decoded notebook opponents, do not
   replace them). See §5–§7.

## 2. Environment facts (hard-won)

- **Engine:** `kaggle-environments==1.32.4` (the notebooks' pinned submission engine).
  The episodes dataset replays were recorded under `module_version 1.32.2`; API-pulled
  replays report 1.32.4. **Engine drift is real**: even replaying BOTH recorded tapes on
  the recorded seed does NOT reproduce the original game (Seb's ep 90298548: 1,332/1,559
  reproduced vs 116,115/111,664 original). All evaluations are RELATIVE, not exact.
- **Episodes dataset:** `kaggriculture-data/episodes/` (738 MB zip, extracted). 8,796
  episodes, 7,384 replays. Replays only up to ~2026-08-05T23:28 for strong episodes
  (crawl lag). `episodes.csv` HAS Aug 6 episode IDs (usable with the API below).
- **API unlock (important):** `kaggle competitions replay <episode_id>` downloads ANY
  public episode by ID — works for episodes not yet in the dataset crawl. Pulled Aug 6
  games directly. Cached at `kaggriculture-data/episodes/pulled/<episode_id>.json`.
- **`env.run()` quirk:** plain callable instances ERROR — wrap agents in lambdas.
- **Multiprocessing quirk (NEW):** scripts using `mp.Pool` MUST be run as FILES
  (`python3 agent/xxx.py`). Running via heredoc (`python3 << EOF`) breaks spawn
  (workers try to re-import `<stdin>` → FileNotFoundError spam). This aborted the
  robustness screen; re-run as a file.
- **pycma installed:** `pip install cma` → cma 4.4.4 (for step E). scipy 1.16.1 available.
- **1.32.2 standalone:** PyPI 1.32.2 needs litellm (Rust build, fails); the 1.32.2 env
  module extracted to
  `/var/folders/9p/xrnlxfm54tnd3h8zqg4pmknw0000gn/T/opencode/ke1322wheel/extracted/`
  runs via `kaggle_environments.core.Environment` but does NOT reproduce originals either.
- **Current leaderboard (Aug 7):** Wufang Hong 3146.2, Seb (allegedly) 3121.6, sleepyai
  3112.1, venks 3109.6, THUNDER THUNDER 3099.7, Keito 3065.0, Leon Christians 3063.5,
  Aastik Rajan15 3054.4, Vishodhan 3046.7, JeovaAnderson 3046.4, manual player 3042.0,
  Auxileon 3040.2, somewhere after ~3092 (crawl), OceanMix 3037.9, Burhan Ul Tayyab 3034.4.

## 3. What has been built (all in `agent/`)

| File | Purpose |
|---|---|
| `route_lib.py` | Core library: exact two-sided `market_price` (below/above funcs+targets), `sell_impact`, `extract_tape`, wrappers (`_align_hands`, `_safe_market`, `_impact_rank` using OBSERVED price as p0, `_terminal_liquidate`, `_feed_insurance`), `RouteAgent` (NEW flags this session: `water_repair`, `feed_repair`, `feed_insurance` — idle-slot WATER>FEED>DIG priority + market-side wheat-buy when animals hungry; `retry_buys` default OFF — measured harmful), `ReplayAgent` |
| `main.py` | Shipped floor submission (29 KB, stdlib-only): v22 tape embedded zlib+base85 + route_lib source + `agent()` wrapper. **NOT yet rebuilt with the new repair flags — rebuild at the end** |
| `build_main.py` | Generates main.py from route_lib + `routes/v22_route.json` (single source of truth — no drift) |
| `screen.py` | Counterfactual strict-future screening; `run_game()` (lambda fix) used everywhere |
| `roundrobin.py` | Live round-robin, parallel (`--short`=3 seeds, `--seeds N`, `--workers`); routes by tape or module path |
| `wrapper_ablation.py` | Wrapper-config ablation (7 configs, parallel) |
| `validate_main.py` | Final validation of shipped main.py vs all opponents (10 seeds × 2 seats, parallel) |
| `h2h.py` | Original head-to-head (superseded by roundrobin) |
| `decode_opponents.py` | Decoded 6 notebook agents → `opponents/*_main.py` (boatlee, 44, romanrozen, flexonafft, rahuljiwane) |
| `pull_top_replays.py` | NEW: pull current top teams' replays via API with caching; extract seat tapes → `routes/meta_routes/`; manifest.json with rating/seed/bank/module_version |
| `meta_pool.py` | NEW: current-meta eval pool — `load_all()`, `live_agent(entry)` (RouteAgent+repairs), `counterfactual_agent(entry)` (ReplayAgent), `robustness_screen(entries, seeds, threshold=60k)` (parallel; worker `_robust_one` is module-level — pickling), `live_opponents()` (only robust tapes) |
| `routes/` | `best_route.json` (55281029 — superseded), `v22_route.json` (THE base), `meta_routes/` (10 top-team tapes + manifest), screen/roundrobin/ablation/head2head JSONs, `WufangHong_*_s*.json` + `Seb_*_s*.json` (6 earlier extraction artifacts) |

## 4. Key results so far (numbers that matter)

- **Counterfactual screening** was misleading: 55281029 route 58-2 (96.7%) counterfactual
  but **0-100 live**. Route selection must use LIVE opponents.
- **Live round-robin (10 seeds × 2 seats × 5 opponents):** v22 route wins 60-40 (+3,243);
  boatlee/flexonafft 20-80; rahuljiwane 0-100; our 55281029 0-100.
- **Wrapper ablation:** buy-retry harmful (60%→27%); safe/weed/terminal neutral.
- **One-sided price function bug:** mirror margin −2,270 → **−16** after exact two-sided
  fix (decisive).
- **Shipped main.py validation:** 195,882 vs baselines; mirror −24 vs original v22
  artifact; 20-0 each vs boatlee/flexonafft/rahuljiwane; TOTAL 60/100, +5,512, 0 errors.
- **Submission:** `55327558`; validation episode 90738993 mirror tie 102,145/102,145
  (the expected v22-family mirror bank); public score 600 = entry rating.

## 5. Third session — top-replay exploration findings (READ THIS)

User task: "explore the replays of the top few players in the current leaderboard; how
can we use them to further improve our model" → approved: implement ALL of A–F, extend
(not replace) the decoded notebook opponents.

**Findings:**

1. **The meta has moved past our v22 base.** Wufang Hong (3146) and Seb (3121) run
   different production basins: Seb = **12 cows** (v22: 8), sells only **62 wheat vs
   v22's 828**, more milk (292 vs 237) and fertilizer (315 vs 233), **six hires at t1 +
   six more at t25** (the "six-hand opening family" kaitofukami found beating v22),
   constant BUY_PRODUCT WHEAT feed purchases. Wufang Hong = wheat-light too (180 vs 828),
   similar animal build (8c/6s). Structural diff vs v22: 719/719 steps differ.
2. **CRITICAL INSIGHT: top players' LIVE agents are responsive policies — their tapes
   are NOT reusable open-loop.** Seb's Aug 6 tape (ep 90298548, pulled via API) collapses
   to **4,916 vs `pass`** on ANY seed — even both-tapes-on-original-seed gives
   1,332/1,559 vs the original 116,115/111,664. Repairs (feed/water insurance) did NOT
   rescue it (4,994→4,916). The v22 floor is robust BECAUSE its basin self-sufficient
   (wheat covers feed); aggressive basins need the live policy's state-dependent logic.
   **Consequence: don't copy tapes — learn decision RULES from many traces, and keep
   the v22 floor's robustness as the base.**
3. **API unlock verified:** `kaggle competitions replay <episode_id>` works for any
   public episode (pulled Seb's Aug 6 1.32.4 game). Cached pulls in
   `kaggriculture-data/episodes/pulled/`.
4. 10 meta routes extracted (Wufang Hong ×2, Seb ×2, sleepyai ×2, THUNDER ×2, Keito ×2)
   → `agent/routes/meta_routes/` + manifest.json (banks are now correctly read from
   `steps[-1][seat].reward`; picker prefers most-recent strong games).

**Bugs found & fixed this session:**
- `pull_top_replays.py`: (a) shared `/tmp` + `glob[-1]` returned the wrong replay for
  every ID → fixed with per-call `TemporaryDirectory`; (b) picker chose old best-rated
  games → fixed to recent-first-then-highest-rated; (c) bank read from replay `rewards`
  (wrong) → `steps[-1][seat].reward`.
- `meta_pool.py`: pool worker must be module-level (pickling).

## 6. Implemented so far this session (uncommitted)

- **B (partial):** RouteAgent repair wrappers in `route_lib.py` — `water_repair`,
  `feed_repair` (idle-slot WATER>FEED>DIG), `feed_insurance` (market-side wheat buy when
  `consecutive_unfed>=1` and shed+inventory short). Verified: does NOT rescue Seb's
  fragile tape (not the collapse cause) — may still help edge cases on robust tapes
  (unverified).
- **A (infra):** `pull_top_replays.py` + `meta_pool.py` + 10 meta routes + cached pulls.
  **Robustness screen NOT yet run to completion** (the abort was the heredoc+spawn issue;
  run it as a FILE next).

## 7. Resume plan (exact next steps, in order)

1. **Run the robustness screen as a FILE** (never heredoc with mp.Pool):
   write `agent/screen_meta.py` (or run inline in a file) →
   `robustness_screen(load_all(), (90288225, 90289073, 90286817), threshold=60_000)` →
   classify the 10 meta tapes ROBUST vs fragile.
2. **Build the EXTENDED eval pool**: decoded notebook opponents (5: 44, boatlee,
   flexonafft, rahuljiwane, romanrozen) + robust meta tapes (live mode) + all meta
   tapes (counterfactual mode). Add a pool module/CLI that returns the combined list.
3. **Baseline re-measure**: current `main.py` vs the extended pool (roundrobin-style,
   file-run, parallel) — establishes the bar every change must beat.
4. **C+D — hazard tables + preemption** (from top traces): aggregate per-product SELL
   events per step across the pulled top replays + dataset strong replays →
   `_GOLD_HAZARD`-style table {step: [[item, probability, median_qty]]} (boatlee's
   mechanism). Implement hazard-gated premium preemption in RouteAgent (clone-distance
   gated, quantity-conserving repay, order-slot safety, cooldown, step window), tuned
   defaults from boatlee (threshold 0.5, fraction 2.0, max batch 30, cooldown 1, window
   120–680, max clone distance 6). Save table as a JSON asset loaded by main.py.
5. **E — CMA-ES tuning** (pycma 4.4.4 installed): tune wrapper params (preemption
   threshold/fraction/batch/cooldown/window/clone-distance, impact on/off, terminal
   on/off, feed_insurance on/off) against the extended pool, fixed seeds, parallel
   fitness (win rate primary, margin secondary). Start with ~8 params, λ≈16, ~40–60
   evals (~1–2 h at ~30 s/eval parallel).
6. **F — day-plan search overlay**: morning market-basket re-planner using the exact
   price function — for each premium product compare sell-now vs sell-later revenue
   (price trajectory = price fn + town demand + our planned sells); bounded quantity
   shifts respecting order-slot safety; evaluate vs pool.
7. **Rebuild + validate + ship**: `python3 agent/build_main.py` (embeds final route_lib
   + v22 tape + hazard table), validate vs extended pool (validate_main.py extended),
   latency/status checks, update `TESTING.md`, commit conventional commits
   (feat:/docs:/refactor:), push. Submit when confident; keep slot 2 intentionally
   different (e.g., a robust meta tape with repairs).
8. **Refresh discipline**: re-pull top replays daily (dataset refresh ~00:43 UTC + API
   pulls by episode ID) — the meta decays in days.

## 8. Open questions / risks

- **Route fragility vs live strength:** tapes from the top are context-bound; the pool
  and any "improvement" must be validated LIVE, not just counterfactually.
- **Engine parity:** relative evaluations only (drift between recording runner and PyPI
  builds; even both-tape replays fail to reproduce originals).
- **Seb's live policy is beating the meta with a 12-cow milk-flood basin we cannot
  tape-copy** — the differentiator must be RULES (responsive feed/buy/sell logic)
  learned from traces, or a basin that beats it live.
- **Committed state:** `agent/route_lib.py` modified, `meta_pool.py`, `pull_top_replays.py`,
  `routes/meta_routes/`, 6 Seb/Wufang route JSONs, `TESTING.md` are UNCOMMITTED.
  `kaggriculture-data/` is gitignored (incl. `pulled/` cache — re-downloadable).
- **Kaggle browser-lane escalations** (6 items) queued in hyperresearch — irrelevant to
  this build.
- **Competition clock:** ~day 8 of 30; submission rate 5/day, 2 active slots.

## 9. Useful commands

```bash
# live round-robin (parallel; ALWAYS run as a file, never heredoc)
python3 agent/roundrobin.py --short
python3 agent/roundrobin.py --seeds 10

# wrapper-config ablation (parallel)
python3 agent/wrapper_ablation.py --seeds 6

# validate the shipped main.py (parallel, 10 seeds)
python3 agent/validate_main.py

# pull current top teams' replays (cached in kaggriculture-data/episodes/pulled/)
python3 agent/pull_top_replays.py --teams 10 --games 2

# meta pool: load_all / robustness_screen / live_opponents (import from agent.meta_pool)

# rebuild main.py from route_lib + v22 route
python3 agent/build_main.py

# submit
kaggle competitions submit kaggriculture -f agent/main.py -m "..."

# pull any public episode by ID (no dataset wait)
kaggle competitions replay <episode_id>

# notebook sources (raw) + 1.32.2 engine interpreter
ls /var/folders/9p/xrnlxfm54tnd3h8zqg4pmknw0000gn/T/opencode/kaggriculture-notebooks/
/var/folders/9p/xrnlxfm54tnd3h8zqg4pmknw0000gn/T/opencode/ke1322wheel/extracted/kaggle_environments/envs/kaggriculture/kaggriculture.py
```
