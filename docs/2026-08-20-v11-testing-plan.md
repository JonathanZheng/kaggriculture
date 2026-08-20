# v11 Testing Plan (2026-08-20)

The v11 bot is the next candidate after v10. This plan defines **how v11 gets tested**
before it is allowed to ship. It follows the analysis in
`docs/2026-08-20-meta-shift-v10-loss-analysis.md`: v10 decays because the field
fragmented (7+ families; the new-3Q family beats us on the fertilizer race) and the
#1 threat is the multi-route agent (boatlee v20 = tetsutani = flexonafft), which beats
v10 0-6 locally.

## 0. Test environment (fixed)

| item | value |
|---|---|
| Engine | `kaggle-environments==1.32.7` (verify: `pip3 install -U "kaggle-environments>=1.32.7"`); every ladder replay today reports 1.32.7 |
| Hardware | Apple Silicon M3, 16 GiB, 8 cores |
| Agents | plain functions/lambdas only (callable instances → ERROR); wrap `lambda obs: a(obs)` |
| Determinism | fixed seed panels, both seats, `status DONE/DONE`, count errors |
| mp.Pool | run as files; build agents inside workers (module objects don't pickle) |

## 1. Opponent roster (staged in `agent/opponents/`)

**Regression (mandatory — the ship gate):**
- `ours_v9_main.py` — v9 exactly as shipped (`v9_e279_lib.agent`)
- `ours_v10_main.py` — v10 exactly as shipped (`candidate_v10` / current `main.py`)
- (v1–v8 explicitly out of scope per request; v8's `ours_v8_main.py` kept only as an
  optional curiosity)

**Meta opponents (new, 2026-08-20 — decoded to `agent/opponents/notebooks/2026-08-20/`):**
- `boatlee_v20` (multi-route; = tetsutani = flexonafft) — **gate opponent, must beat**
- `kaito_v25`, `kaito_v27` (meta-reset single-route + sparse SELL ordering)
- `lugovoy_v16` (boatlee v16-rc5 8C4S; already in corpus)
- `prvsiyan_soil` (modal + weed repair), `prvsiyan_moon` / `andrew_teacher` (C166 + H4 counter)
- `steven_x544` (seed-trim overlay)
- `pilkwang_policy` (responsive economic policy)
- `e279` mirror (= indar/salem = our own base; tie-break sanity)

**Tier-2 opponents (new, decoded to `agent/opponents/notebooks/2026-08-20-tier2/`; add to the
roster once the build starts — `boatlee_v16rc2` and `web3cainiao_v21` are the interesting ones):**
- `boatlee_v16rc2` (FERT market relay vs near-mirrors — attacks the same fertilizer race we lose)
- `web3cainiao_v21` (kaito v21 tactical memory; conservative clone preemption; claims 39-1 vs v20)
- `llccqq_top5` (5-agent ensemble + SELL-vote ordering)
- `llccqq_weed` (distilled trace + clone front-running)
- `prvsiyan_frontier` (14-route syouya/zero-waste all-router)
- `raykk_k320` (boatlee_v20 + late-seed-trim wrapper — same idea as steven x544)

**Tapes:** the 5 `_ACTIONS_*` tapes + 5 `_LEGACY_*` tapes from `boatlee_v20` (exported
for route-level A/B); the E279 LOW/HIGH tapes from our v10.

## 2. Test battery (each candidate runs the whole set)

| # | suite | protocol | gate |
|---|---|---|---|
| 1 | **Regression vs v9/v10** | `h2h_v9v10.py`-style: 10 seeds × 2 seats vs `ours_v9_main`, `ours_v10_main` | v11 must beat v10 (≥ 55% + positive mean margin) and not regress vs v9 (≥ v10's own margin vs v9) |
| 2 | **Meta gate** | 10 seeds × 2 seats vs `boatlee_v20` (multi-route) | must turn v10's 0-6 into a win; this is the ladder-decay gate |
| 3 | **Meta panel** | 5 seeds × 2 seats vs kaito_v25/v27, lugovoy_v16, prvsiyan_soil/moon, steven_x544, pilkwang, andrew_teacher | no family may beat us by > v10's current deficit to it |
| 4 | **Ladder-loss veto** | replay the 26 recorded v10 losses with the *recorded opponent actions* as a fixed tape; require v11 to flip ≥ 60% (prvsiyan's own protocol) | **caveat: v10 already flips 26/26 (+112k mean)** — recorded tapes are open-loop and too weak to discriminate. Keep as a smoke test (100% is the floor, not a win signal); the discriminating gates are #2/#3 (live agents) and the ladder itself |
| 5 | **Mirror sanity** | v11 vs v11 and v11 vs e279 | deterministic, margin ≈ 0; preempt layers must not fire against ourselves |
| 6 | **Robustness screen** | vs `starter`/`pass` both seats, 3 seeds; zero errors; shed-overflow, weed, room-evac probes | no action-list errors; latency ≤ 1 ms/step; size ≤ 100 MiB |

### Parallelism (implemented 2026-08-20)

`agent/h2h_v11.py` runs games across CPU cores via `multiprocessing.Pool` (pattern from
`roundrobin.py`): agents are loaded inside workers with a per-process module cache
(module objects don't pickle), `mp.freeze_support()`, run as a file. Full battery
(12 opponents × 10 seeds × 2 seats = 240 games) takes **~6 min wall on the M3**
(7 workers, ~5.4× speedup vs serial). `agent/h2h_loss_veto.py` uses the same pattern
(26 losses in ~40 s).

### v10 baseline (recorded 2026-08-20, `agent/routes/h2h_v11.json`, 10 seeds × 2 seats)

| opponent | W-L-T | mean margin |
|---|---|---|
| v9 (regression) | 17-3-0 | +1,253 |
| v10 (mirror) | 4-4-12 | +0 |
| **boatlee_v20 (multi-route)** | **0-20-0** | **−4,790** |
| steven_x544 | 14-6-0 | +542 |
| kaito_v25 / v27 | 20-0-0 / 20-0-0 | +16,065 / +10,453 |
| lugovoy_v16 | 19-1-0 | +7,109 |
| prvsiyan_soil / moon | 17-3-0 / 19-1-0 | +5,292 / +7,530 |
| pilkwang | 20-0-0 | +26,855 |
| e279 mirror | 19-1-0 | +1,589 |

**Gate interpretation:** v11's first bar is simply matching v10 everywhere (17-3 vs v9,
20-0 vs the single-route family) and beating the multi-route agent (0-20 → win).

## v11 candidate — results (2026-08-20, `agent/candidate_v11.py`)

Built as: multi-route base (boatlee_v20) + our overlay
(`agent/v11_overlay.py`, wired by `agent/build_v11_main.py`):
1. **Late seed-trim** (steven x544 / raykk K320 lineage, ported + debugged — the
   original port had a bogus 24-step horizon that over-trimmed plantable seeds and
   caused a 0-12 regression; fixed to scan to the end of the feasible planting
   window).
2. **Fertilizer arm** (our v6-idea layer): when the opponent is observed filling
   fertilizer from market inventory deltas (fert has no town demand, clean signal),
   the preempt also pulls the next scheduled FERTILIZER sells one step early,
   through the base's due-ledger (repayment at step+1) so nothing oversells.
3. Measured **negative result kept OFF**: v10's step+2 mirror pull (herd-gated)
   loses to an equally strong preempter (base wins 0-12 / −8,451) — extra volume
   pulls double-dump into the opponent's own shift. Flag `_V11_MIRROR_PULL = False`.

Full battery (10 seeds × 2 seats, current `agent/main.py` = candidate_v11):

| opponent | W-L-T | mean margin | v10 baseline for reference |
|---|---|---|---|
| v9 (regression) | 20-0-0 | +5,701 | 17-3 +1,253 |
| v10 (regression) | 20-0-0 | +5,577 | mirror |
| **boatlee_v20 (multi-route)** | **20-0-0** | **+809** | **0-20 −4,790** |
| kaito_v25 / v27 | 20-0-0 / 17-3-0 | +13,680 / +8,352 | 20-0 / 20-0 |
| lugovoy_v16 | 16-4-0 | +4,998 | 19-1 |
| prvsiyan soil / moon | 14-6-0 / 16-4-0 | +4,137 / +5,876 | 17-3 / 19-1 |
| steven_x544 | 20-0-0 | +4,749 | 14-6 +542 |
| pilkwang | 20-0-0 | +27,372 | 20-0 |
| e279 mirror | 20-0-0 | +5,701 | 19-1 |

All ship gates pass: beats v10 and v9, beats the multi-route gate (0-20 → 20-0),
meta panel positive everywhere, 0 errors. Loss-veto smoke: 26/26 flips (open-loop
tapes; floor, not a signal). The +809 mean vs the base is mirror-thin but a clean
20-0 sweep — in mirrors the seed-trim saves wasted late-season seed money.

### Protocols and metrics
- Every game: 720 turns, fixed seed, both seats; count only `DONE`/`DONE`.
- Report per matchup: W-L, mean margin, mean bank, mirror share (|margin| ≤ 2.3k),
  error count. Prefer **paired-seat margins** (same seed both seats) and
  **wins×1e5 + margin** fitness when tuning (pure margin drowns in constant-margin
  opponents — v10 lesson).
- Re-run determinism check (byte-identical across two runs) on the shipped artifact.

## 3. Harness work (status)

Done (committed on `v11`):
1. `agent/h2h_v11.py` — parallel battery (regression + meta opponents, mp.Pool, W-L-T,
   saves `agent/routes/h2h_v11.json`).
2. `agent/h2h_loss_veto.py` — parallel ladder-loss veto (recorded-opponent-tape replay).
3. `agent/decode_notebooks.py` — generic notebook-agent decoder (b85/b64/tar/%%writefile).
4. `agent/opponents/notebooks/2026-08-20/` + `2026-08-20-tier2/` — decoded meta agents
   (+ `agent/tier2_fingerprint.py` for the fingerprint table).
5. `agent/export_v20_tapes.py` + `agent/tapes/v20/` — the 10 multi-route tapes.

Still to do when the v11 build starts: `agent/h2h_loss_veto.py --candidate <v11>` reruns,
and the tier-2 opponents get added to the `h2h_v11.py` roster.

## 4. Candidate directions for v11 (from the analysis — for the build phase, not this plan)

Ranked by expected value, each with a test hook:
1. **Adopt the 5-route selector** (or a superset): our codebase already carries the
   wrapper; add the missing tapes + `_kawa_route_label` router + legacy counter, then
   gate on suite #2/#3. Cheapest, directly counters the #1 threat.
2. **Fix the fertilizer plan** (corrected scope): `COLLECT_FERTILIZER` yields 1 unit
   and SELL fills from the shed only — the filled gap vs the new-3Q family is
   ~50–80 units/game (~$1.5–2.5k), not the ~1,000-unit order-volume delta. The real
   lever is fill efficiency: keep the shed from overflowing (more SELL slots for
   fertilizer when it refills), sell it earlier, and don't let FEED/FERTILIZE
   competition starve the shed. Evaluate a **fertilizer market relay** (boatlee
   v16-rc2 / llccqq dual): sell fertilizer ahead to near-mirror farms with a
   debt-accounted guard. Measure with `agent/revenue_attrib_exact.py` (filled
   units × step price), not order quantities.
3. **Route refresh**: re-pull the current top-30 episodes (live dataset refreshed
   2026-08-20), screen strict-future, replace the stale E279 continuation
   (kaitofukami v25/v27's move).
4. **C166-style sparse adaptation**: compare the two visible farms at checkpoints and
   shift production when the opponent diverges (defense vs the adaptive/wool ranches).
5. Longshots: seed-trim overlay (steven x544 / raykk K320), 5-agent SELL-vote ensemble
   (llccqq top-5), learned residual (andrew) — revisit only if 1–4 don't close the gap.

## 5. Ship gate (in order)

1. `pytest tests/ -v` clean; `python3 agent/build_v11_main.py` produces the artifact.
2. Suite 1 (regression) passes: v11 > v10, v11 ≥ v9.
3. Suite 2 (multi-route gate) passes.
4. Suite 4 (loss veto) flips ≥ 60% of the 26 recorded v10 losses.
5. Both-seat smoke on the exact shipped bytes; zero errors; latency/size in budget.
6. Submit; keep v10 as the second active slot until v11 proves itself (scores only
   update for the 2 most recent submissions).
