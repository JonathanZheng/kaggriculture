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

**Tapes:** the 5 `_ACTIONS_*` tapes + 5 `_LEGACY_*` tapes from `boatlee_v20` (exported
for route-level A/B); the E279 LOW/HIGH tapes from our v10.

## 2. Test battery (each candidate runs the whole set)

| # | suite | protocol | gate |
|---|---|---|---|
| 1 | **Regression vs v9/v10** | `h2h_v9v10.py`-style: 10 seeds × 2 seats vs `ours_v9_main`, `ours_v10_main` | v11 must beat v10 (≥ 55% + positive mean margin) and not regress vs v9 (≥ v10's own margin vs v9) |
| 2 | **Meta gate** | 10 seeds × 2 seats vs `boatlee_v20` (multi-route) | must turn v10's 0-6 into a win; this is the ladder-decay gate |
| 3 | **Meta panel** | 5 seeds × 2 seats vs kaito_v25/v27, lugovoy_v16, prvsiyan_soil/moon, steven_x544, pilkwang, andrew_teacher | no family may beat us by > v10's current deficit to it |
| 4 | **Ladder-loss veto** | replay the 26 recorded v10 losses with the *recorded opponent actions* as a fixed tape; require v11 to flip ≥ 60% (prvsiyan's own protocol) | flips recorded losses, not just fresh games |
| 5 | **Mirror sanity** | v11 vs v11 and v11 vs e279 | deterministic, margin ≈ 0; preempt layers must not fire against ourselves |
| 6 | **Robustness screen** | vs `starter`/`pass` both seats, 3 seeds; zero errors; shed-overflow, weed, room-evac probes | no action-list errors; latency ≤ 1 ms/step; size ≤ 100 MiB |

### Protocols and metrics
- Every game: 720 turns, fixed seed, both seats; count only `DONE`/`DONE`.
- Report per matchup: W-L, mean margin, mean bank, mirror share (|margin| ≤ 2.3k),
  error count. Prefer **paired-seat margins** (same seed both seats) and
  **wins×1e5 + margin** fitness when tuning (pure margin drowns in constant-margin
  opponents — v10 lesson).
- Re-run determinism check (byte-identical across two runs) on the shipped artifact.

## 3. Harness work needed (commit with the plan)

1. `agent/h2h_v11.py` — v11-vs-all battery (extends `h2h_v10.py` with the 2026-08-20
   opponents and the mandatory v9/v10 regression pair).
2. `agent/analyze_v10_losses.py` — committed version of the audit script used for the
   analysis (signatures, family classification, fertilizer race trace, per-item
   revenue attribution) so the veto suite can reuse it.
3. `agent/export_v20_tapes.py` — export the 10 tapes from boatlee_v20 to
   `agent/tapes/v20/` for route-level A/B.
4. `agent/h2h_loss_veto.py` — ladder-loss veto harness (recorded opponent tape replay).

## 4. Candidate directions for v11 (from the analysis — for the build phase, not this plan)

Ranked by expected value, each with a test hook:
1. **Adopt the 5-route selector** (or a superset): our codebase already carries the
   wrapper; add the missing tapes + `_kawa_route_label` router + legacy counter, then
   gate on suite #2/#3. Cheapest, directly counters the #1 threat.
2. **Fix the fertilizer plan**: new-3Q harvests ~1,000 more units; investigate
   collect-schedule + SELL-slot allocation (route-level A/B on exported tapes;
   attribute revenue per item per game).
3. **Route refresh**: re-pull the current top-30 episodes (live dataset refreshed
   2026-08-20), screen strict-future, replace the stale E279 continuation
   (kaitofukami v25/v27's move).
4. **C166-style sparse adaptation**: compare the two visible farms at checkpoints and
   shift production when the opponent diverges (defense vs the adaptive/wool ranches).
5. Longshots: seed-trim overlay (steven), learned residual (andrew) — revisit only if
   1–3 don't close the gap.

## 5. Ship gate (in order)

1. `pytest tests/ -v` clean; `python3 agent/build_v11_main.py` produces the artifact.
2. Suite 1 (regression) passes: v11 > v10, v11 ≥ v9.
3. Suite 2 (multi-route gate) passes.
4. Suite 4 (loss veto) flips ≥ 60% of the 26 recorded v10 losses.
5. Both-seat smoke on the exact shipped bytes; zero errors; latency/size in budget.
6. Submit; keep v10 as the second active slot until v11 proves itself (scores only
   update for the 2 most recent submissions).
