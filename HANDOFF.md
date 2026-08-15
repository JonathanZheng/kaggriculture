# HANDOFF — Kaggriculture Agent Build (2026-08-13)

**Date:** 2026-08-13 (fifth session — ladder collapsed; meta-turnover analysis
COMPLETE; v7 policy-layer build is the next phase)
**Status:** v6 (ResponsiveAgent) SHIPPED + submitted; ladder shows the field
moved past us (v6 1467.2 live, v2 2702.0 frozen). Resume from §7.

---

## 1. Where we are in the big picture

1. **DONE — v1→v3 era (Aug 7-8).** Floor agent → hazard preemption + day-plan
   → engine refresh to 1.32.6. Best ladder: **2702.0** (v2, now FROZEN).
2. **DONE — v5 (Aug 8).** 1.32.6-corrected route_lib + old Aug-6 hazard.
   Locally beats v3, ties v2. Ladder: 1928.4 (now frozen).
3. **DONE — v6 ResponsiveAgent (Aug 8, committed `de7d5bd`).** Non-tape market
   policy: forecast-driven early sells + observed opponent sell model (market
   inventory deltas) + hazard prior + repay bookkeeping + shed-overflow
   safety. `sell_margin=0.20` (sweep optimum). Locally: 11-9 (+98) vs v2/v5,
   10-10 (+205) vs 44/romanrozen, 888-game pool 93.7% 0 errors. **Ladder:
   1467.2 — the field moved, not our wrapper.**
4. **DONE — Ladder-collapse diagnosis (Aug 13, this session).** Pulled all our
   in-play games + the new top-20's freshest games (401 replays in `replay/`).
   The engine config is UNCHANGED (1.32.6, center 24 / shop 4 / turns 24).
   The top-20 turned over completely and the field evolved better EXECUTION
   of the same production skeleton.
5. **IN PROGRESS — v7 policy layer.** The new field's edge is responsive
   execution (daily CARE+FEED, drip-sell milk), which tapes cannot transfer.
   Plan: policy layer on the v22 skeleton — see §7.

## 2. Environment facts (hard-won)

- **Engine:** `kaggle-environments 1.32.6` — confirmed UNCHANGED in current
  replays (townShopSellInterval 4, townCenterSellInterval 24, turnsPerDay 24,
  marketParams empty). **The score decay is NOT an engine change.**
- **Scoring rule (user-confirmed):** only the 2 MOST RECENT submissions are
  "in play"; older scores are FROZEN. Current live: v6 (55344888, 1467.2) and
  "v2 (retry)" (55353890, 1479.7). v5 1928.4 / v3 2381.7 / v2 2702.0 frozen.
- **Leaderboard (2026-08-13):** カワシギ 3238.1, JALKARNA GAUTAM 3155.3,
  researchstudio.site 3143.3, Yusuke Hayashi 3136.8, jasonstillchasin 3118.0,
  Filip Strzałka 3102.1, MalelizarazoP 3100.6, MD. Nazmus Sakib Anik 3096.8,
  Lebxgue. 3069.1, Suda 3057.6, Blue Rain 3054.3, Khanh 3053.9, Furious Monk
  3050.5, Nkosi Ndwandwe 3043.2, Hamed Seyed-allaei 3042.5, vladee 3040.8,
  Steve421471 3039.9, Sergey Kutepov 3037.7, Arda Ceylan 3035.4, Aqib Raza
  3032.0. **NONE of the Aug-8 top-17 remain.**
- **Replay cache:** `replay/` (repo root, gitignored) — 401 episode JSONs
  (12 GB): 229 old pulls (Aug 6-8) + our submissions' games + 40 new top-20
  games. `replay/new_top_manifest.json` lists the new-top pulls.
- **Our team name:** "Jonathan Zheng Jiahao". Episode IDs: v1 era ~9080-9090M,
  v2 ~9083-9093M, v3 ~9093-9095M, v5 ~9096-9103M, v6+v2-retry ~9217-9254M.
- **Engine internals discovered (kaggriculture.py):**
  - Milk/wool/egg yield = base 1 + `pending_care_bonus` (fed+cared days
    accumulate +1) on fed production days, capped by `max_held` (cow 6).
    **Fed+CARED cows yield up to 6 milk per harvest — the care bonus.**
  - `fertilizer_available=True` is set EVERY day for EVERY animal tile
    regardless of feeding → `COLLECT_FERTILIZER` = 1/animal/day.
  - Market orders resolve index-by-index across both players; obs at step t
    = state after step t-1 (sells + town consumption at t-1).
- **Multiprocessing quirk:** mp.Pool scripts must run as FILES; agents must
  be built INSIDE workers (pickling) — see `h2h_aqib.py` pattern.

## 3. What has been built (all in `agent/`)

| File | Purpose |
|---|---|
| `route_lib.py` | RouteAgent: tape replay + repairs + preempt + dayplan + 1.32.6 constants |
| `responsive_lib.py` | **ResponsiveAgent (v6)**: forecast-driven early sells, observed opponent sell model (market inventory deltas), per-item repay, shed-overflow safety, `sell_margin` tunable |
| `main.py` | Shipped v6 agent (65.4 KB, built from candidate_v6m20.py) |
| `build_v6_main.py` | Embeds route_lib+responsive_lib + v22 tape + hazard → `candidate_<tag>.py` + `opponents/ours_<tag>_main.py` (flags: `--margin`, `--shift-window`, `--tag`, `--no-hazard`) |
| `calibrate_v6.py` | Margin sweep vs v2/v5 + full-pool calibration (`--sweep`, `--pool --tag X`) |
| `h2h_v6.py` | Focused A/B harness (`--focus`, `--tag`, `--short`) |
| `h2h_aqib.py` | Worker-local agent building (the working h2h pattern) |
| `pull_top_replays.py` | API discovery: team→submissions→episodes→replay (old top teams) |
| `pull_new_top.py` | Same discovery for the 2026-08-13 top-20 → `replay/` |
| `pull_our_games.py` | Our submissions' recent games → `replay/` |
| `analyze_our_games.py` | Our W/L per opponent, worst losses (head-scan pre-filter for 12 GB) |
| `analyze_meta_shift.py` | Strategy signatures: basin, sell mix, buys, hires, bank (new top / loss opponents / old meta) |
| `analyze_top_play.py` | Field analysis: sell regularity, price position, opponent coupling |
| `tape_vs_adaptive.py` | Tape-vs-adaptive discriminator (cross-game step-jaccard) |
| `adaptive_deepdive.py` | Adaptive-wing deep dive (peak pos, post-dump, crash avoidance) |
| `opponents/` | 5 notebooks + ours_v1/v2/v3/v5/v6m20 regression mirrors |
| `routes/meta_routes/` | 34 old-meta tapes + manifest + `AqibRaza_ep92546369_s0.json` + `kawashigi_ep92537123_s0.json` |

## 4. Key results (numbers that matter)

- **v6 local calibration (Aug 8):** margin sweep vs v2/v5: 0.15→-24,
  **0.20→+98**, 0.25→+78, 0.30→-52, 0.40→-131. Pool (888 games, 93.7%):
  11-9 vs v1(+257)/v2(+98)/v3(+103)/v5(+98), 10-10 (+205) vs 44/romanrozen,
  20-0 all notebooks + 30 live-meta tapes. **Local strength ≠ ladder: v6
  scored 1467.2 live.**
- **Ladder collapse (Aug 13):** our in-play agents lose ~everything 2-26k per
  game (per-opponent rows are almost all 0-1/0-2/0-4). Our banks 30-139k,
  opponents 50-147k. Wins come mostly vs broken/degenerate opponents
  (e.g. Тимофей 165, dentalsoup 41k, James Felipe 11k).
- **AqibRaza tape transfer FAILED:** the 153k live milk-farm's tape is robust
  vs pass (83-122k) but loses mirrors vs our v2/v5/v6 (4-16, -9,295). Live
  strength is responsive execution, NOT the plan. Same lesson as Seb (Aug 6).
- **kawashigi tape (fertilizer farm):** NOT robust (22k vs pass) — fully
  state-dependent.

## 5. The meta-turnover analysis (2026-08-13, READ THIS)

The Aug-13 top-20 runs THREE strategy families:

**F-B — "8c/4s milk-focus" (~70% of top-20; most of our losses).** Same v22
skeleton (5 hires t=1, 2 lands, ~same seeds) BUT:
- **MILK ~425 sold vs our 237** — fed+cared cows yield up to 6/harvest
  (care bonus); Aqib does **957 CARE actions vs our tape's 322**.
- **WHEAT ~450 sold vs our 828** — wheat kept for feed, not sold.
- 36 strawberry tiles vs our 26; 5 melon seeds vs 12; 4 sheep vs 6.
- Milk drip-sold from ~t=230 nearly every step (63 orders).

**F-A — "fertilizer farm" (#1 kawashigi 3238).** 10 cows/4 sheep; collects
1 fertilizer/animal/day and drip-sells ~1,800-2,300 issued units from t=43;
~1,000 wheat sold; moderate milk 279. Consistent 56-80k banks; state-
dependent (tape collapses).

**F-C — "wheat-volume traders"** (Lebxgue 3,818, Kevin Zhao 3,430, ali dzaki
3,244 FERT): massive buy+sell wheat volume. Present but not top-tier.

**Why we lose:** our plan sells 828 wheat (cheap, ~25-45) instead of feeding
it to cows for milk (~160-260); we CARE animals ~3× less than the field; we
drip-sell milk at ~1/3 the field's cadence. Revenue delta ≈ +40k for the
field's milk shift.

## 6. What is committed (git)

- `05f149e` v5 ship; `de7d5bd` v6 responsive agent + analysis scripts +
  SUBMISSIONS.md. Pushed to GitHub.
- UNCOMMITTED (this session): `pull_our_games.py`, `pull_new_top.py`,
  `analyze_our_games.py`, `analyze_meta_shift.py`, `h2h_aqib.py`,
  `AqibRaza_ep92546369_s0.json`, `kawashigi_ep92537123_s0.json`,
  `.gitignore` (`replay/`). `replay/` is gitignored (12 GB).

## 7. Next phase — v7 policy layer (resume plan)

The field's edge is a POLICY, not a plan. Build it as layers on the v22
skeleton (keep hires/land/buildings/production), then A/B each layer:

1. **Care+feed discipline layer:** idle-slot priority CARE > FEED > WATER >
   DIG (extend `_weed_repair`'s idle-slot chain). Target: ~3× CARE actions.
2. **Milk drip-sell layer:** sell MILK every step available from ~day 9.5
   (highest-priority sell item); keep WHEAT for feed (cap wheat sells).
3. **Fertilizer collect+drip-sell:** COLLECT_FERTILIZER on idle slots; sell
   daily from t~43.
4. **Production rebalance (risky):** 4 sheep not 6; more strawberries, fewer
   melons (5 seeds not 12); more late wheat for feed.
5. Validate each layer: h2h vs v2/v5/v6 + pool (10 seeds × 2 seats), then
   `calibrate_v6.py --pool` for the winner, build main.py, submit (2
   remaining today as of Aug 13 ~16:10 UTC; check budget first).
6. Alternative/complement: decode the milk-farm POLICY from traces
   (CARE/FEED rules from Aqib + kawashigi games) rather than tape copying.

## 8. Open questions / risks

- **Why did v6 (local #1) score WORST on the ladder?** Local pool opponents
  are tapes/notebooks of the OLD meta; the ladder pairs vs the NEW meta where
  the milk shift dominates. Local results are only valid within a meta.
- **Tape transfer failure is now documented twice** (Seb, AqibRaza) — do not
  ship a transcribed top-team tape without a live-policy layer.
- **Frozen scores:** only 2 submissions in play; budget submissions carefully
  (v6 + v2-retry are the current live pair).
- **Engine drift:** configs verified identical across Aug 8→13 replays, but
  re-check on future pulls (module_version + town intervals).
- **Competition clock:** ~day 13 of 30.

## 9. Useful commands

```bash
# analysis
python3 agent/analyze_our_games.py            # our W/L vs every opponent
python3 agent/analyze_meta_shift.py           # strategy signatures (3 families)
python3 agent/pull_our_games.py               # refresh our games -> replay/
python3 agent/pull_new_top.py --teams 20 --games 2   # refresh top-20 -> replay/

# v6 A/B + calibration
python3 agent/h2h_v6.py --tag v6m20 --focus   # vs v2/v5/44/romanrozen
python3 agent/calibrate_v6.py --pool --tag v6m20    # full pool calibration
python3 agent/h2h_aqib.py                     # AqibRaza tape vs our agents

# build + submit
python3 agent/build_v6_main.py --tag v6m20 && cp agent/candidate_v6m20.py agent/main.py
kaggle competitions submit kaggriculture -f agent/main.py -m "..."
kaggle competitions submissions kaggriculture # check budget + live scores
```
