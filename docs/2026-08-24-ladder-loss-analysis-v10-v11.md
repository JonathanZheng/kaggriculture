# Ladder Loss Analysis: v10 & v11 (2026-08-24)

**Data:** 140 v10 games + 100 v11 games pulled from Kaggle (submissions 55568120 /
55642802, episodes through 2026-08-24 02:25, cached in `replay/`), plus the 5
newest public notebooks by score order (pulled + decoded 2026-08-24).

## TL;DR

1. **The decay is real, accelerating, and meta-driven** (engine still 1.32.7):
   v10 overall 32W-108L (mean −3,850); v11 overall 48W-52L (+320) — but the
   **newest window (Aug 21-24) is v11 15W-37L, v10 6W-34L**. Public scores:
   v9 2460.6, v10 2169.8, v11 1997.7 (all three decaying).
2. **v10's losses are mostly the 3Q-family takeover** (new-3Q: 11W-63L) — the
   E279 2-tape agent is obsolete against the 5-route 3Q field. v11 (multi-route
   base) fixed that: new-3Q 20W-32L, E279 15W-1L, kawashigi 6W-3L, farmville
   6W-5L.
3. **v11's two remaining holes:**
   - **new-3Q mirrors 20W-32L** — same-family fights decided by preempt timing
     + the late-game money cascade (premium schedules are byte-identical until
     day ~18, then diverge). Market-level; our layer is roughly neutral/slightly
     negative there (see §4).
   - **C8S4-elzandi family 0W-8L (−3k..−16.6k)** — the C11S4 "premium-lead"
     farms: sell STRAWBERRY **47-48 steps earlier** and produce **+46% more
     strawberry** (432 vs 296 units) plus a milk stream 2-3× denser (M34/day vs
     M6). This is a **production-level (route) difference** — no market-layer
     tweak can close it.
   - Plus occasional blowouts vs the cow-max (C15S0, −20.8k), sheep ranches
     (C5S17, −16.6k), and wheat-dumpers (C6S9 WHEAT 5,924 orders, −3.9k).
4. **Is our market analysis sufficient?** For the *same-family mirror battles*
   yes — the preempt/due/impact-ordering are the decisive weapon there, but the
   record is slightly negative (the fert arm fires 60×/game vs mirrors and the
   v11's own ablation showed extra-volume pulls lose to an equally strong
   preempter). For the *cross-family battles* (premium-lead, ranches, cow-max)
   the market layer is **irrelevant** — those losses are tape/route-level and
   need a **route portfolio + public-state switching** (the top notebooks' move).
5. **The top notebooks have already moved there**: kaitofukami v43 (sparse shop
   hybrid — 3 routes + delayed yarn detection + an EGG market-maker expert,
   disabled), boatlee v21-r1 (public-state route portfolio: 4 agents + H4
   opening counter + step-217 opponent-spend market overlay + BAKERY regime),
   stevenleehans x544 (now ships a **frozen ridge ML milk-supply model** with a
   learned threshold). v21-r1 ≡ andrewsokolovsky breaking-the-tie (byte-identical,
   deduped).

---

## 1. The v10 story (140 games: 32W-108L, mean −3,850)

By opponent family:

| family | W-L | note |
|---|---|---|
| new-3Q (2932fert) | 11-63 | the 5-route 3Q field (boatlee v20-style) — the E279 tape loses on the fertilizer race + premium timing |
| E279 mirror | 10-19 | same-family coin flips; the 3Q-family's E279-likes beat our E279 |
| C9S4-farmville | 2-13 | the sheep/milk farms |
| kawashigi-C6S8 | 5-5 | even |
| C8S4-elzandi | 4-6 | |
| other | 0-2 | |

Newest-40-games window: 6W-34L — the decay accelerated (the premium-lead and
ranch families landed Aug 21-24). Representative losses: OceanMix C11S4
−16,646; Seb C5S17 −16,623; Johnson Chishimba C5S10 −11,487; The Wolf of Wheat
Street −10,807.

## 2. The v11 story (100 games: 48W-52L, mean +320)

By opponent family:

| family | W-L | note |
|---|---|---|
| new-3Q | 20-32 | the remaining market-level hole (was 11-63 for v10 — the base fixed most of it) |
| E279 mirror | 15-1 | the multi-route base crushes our old 2-tape family |
| C9S4-farmville | 6-5 | |
| kawashigi | 6-3 | |
| C8S4-elzandi | 0-8 | **the premium-lead hole** |
| other | 1-3 | cow-max −20.8k, wheat-dumper −3.9k |

Newest-52-games window: 15W-37L — the decay applies to the v11 too.

## 3. Why the losses happen (deep-dives)

### 3.1 The new-3Q mirrors (market-level coin flips)

ep 97858794 (iamlonely, −8,326): premium sell orders are **identical to the
opponent's through day 17** (same tape family + same preempt → same schedule,
e.g. d6 W12/W12, d8 M12/M12, d15 S0/M18/W6 both sides). The divergence starts
day 18 (the money cascade: one side's earlier sell shifts the tape's
money-gated buys → production drifts → the late premium dumps land at different
prices). These are ~lottery games; the v11 loses 32 of 52.

### 3.2 The C11S4 premium-lead (production-level)

ep 98086796 (Ueddy, −12,034), 98080143 (aashka, −15,489), 97947506 (OceanMix,
−16,646), 98036642 (Napier1550, −9,393): the opponent (11 cows, 4 sheep):
- STRAWBERRY first-sell **47 steps earlier** than our tape; MELON −9.
- Strawberry throughput **432 units vs our 296** (+46%).
- Milk stream **2-3× denser from day 14-24** (M32-34/day vs our M6/day).
- Fert collects *lower* (243 vs 297) — they skip the fertilizer race entirely.
Their +12-16k = the strawberry/milk production gap × the better prices from
selling first. **No preempt/due/impact-ordering response exists for this** — it
is a route/tape-level difference (their route grows strawberry-first and milks
hard; our tape's strawberry is a late-game extra).

### 3.3 The specializations (blowouts)

- **Cow-max** ep 98029776 (MinerUNLEASHED, −20,820): C15S0 — 25 BUY_ANIMAL
  orders through step 259 (C13 by day 10), then a real milk stream (M105-221/
  day vs our M6-30) + massive WHEAT/strawberry/fert order volume. Production-
  level.
- **Sheep ranches** ep 97979464 (Seb, C5S17, −16,623): 17-sheep wool/milk
  ranch. Production-level.
- **Wheat-dumpers** ep 97959099 (C6S9, WHEAT 5,924 order units, −3,896):
  volume-level.

## 4. Is our market analysis sufficient?

What our market layer does: preempt (sell the tape's scheduled premium/fert
sells 1 step early, due-ledgered), price-impact SELL ordering, weed repair,
fert arm (opponent-observed fert dumps), seed-trim (v11).

**Where it matters — the mirrors — it is slightly negative.** The v11's fert arm
fires ~60×/game vs same-family opponents (both sides dump fertilizer; our arm
pulls ours earlier into their dump → price crash for both; the v11's own
ablation of the step+2 mirror pull measured the same mechanism as a −8,451
regression). The mirror record (20-32) is the market layer's net — the
preempt/impact-ordering win some, the arm loses some, the cascade decides.

**Where it does not matter — the cross-family losses — the market layer is
irrelevant.** The premium-lead (C11S4), the ranches (C5S17), the cow-max
(C15S0) beat us at the *production* level: their routes produce more of the
right items 47 steps earlier. No market-order tweak closes a 432-vs-296
strawberry gap.

**Conclusion:** the market analysis is sufficient for the last meta (mirror-
dominated Aug-13-16) but not for this one. The current top notebooks have
already moved to **production-layer adaptation**: boatlee v21-r1's public-state
route portfolio and kaitofukami v43's sparse shop hybrid both switch *routes*
(not sell orders) from public state. That is the missing layer.

## 5. Top-10 open notebooks by score order (deduped, 2026-08-24 pull)

The kernels API sorts by the site's own score order (top of the leaderboard
matches the notebook authors: Ryo Hasegawa 3122.9, Subramanya 2997.0, Crop
Dusta 2986.6, MiMi 2945.6, Kaito Fukami 2924.5, ...). Pulled the new/updated
ones; byte-identical duplicates collapsed (verified by sha1).

### NEW agents (decoded to `agent/opponents/notebooks/2026-08-24/`)

**1. kaitofukami/103-128-fresh-public-v43-sparse-shop-hybrid** (63,309 B,
sha256 69f06a80…, Kaito Fukami = #5 ladder 2924.5). The #1 by score order.
- **Sparse shop router**: 3 routes (default/yarn_first/yarn_second), yarn
  decisions delayed to step 88 / 153 (sparse checkpoints — later than the
  v20's immediate first-2-shops check).
- **"Climb-safe"**: ALL route children are advanced every turn (not just the
  selected one) so weed-repair state stays synchronized across a late route
  switch.
- **v23 planner stack**: open-loop tape + 8-step weed replay + impact SELL
  ordering + **demand-recovery urgency** (sells items whose post-sale market
  inventory stays above 10k first — urgency ∝ recovery days) + terminal
  liquidation at 718.
- **Engine-regime aware**: `regime_from_configuration` — different sell
  ordering under the announced PR #1394 "rebalance" regime; explicit statement
  that route-switching and quantity MPC were ablated (did not improve wins).
- **v24 EGG market-maker expert** (built, disabled in the shipped config):
  reserve-safe one-tick round trips (buy EGG, sell next step), cash reserve
  2500, feed-days reserve 2.0, mirror-distance guard (threshold 2.0, streak
  48). The infra is ready if the bakery meta returns.

**2. boatlee/v21-r1-public-state-route-portfolio** (158,309 B, sha1
548016ae6d — **≡ andrewsokolovsky/kaggriculture-breaking-the-tie, byte-
identical**; boatlee = the v20 family). The route-portfolio answer to the
fragmented field:
- **4 agents advanced every turn**: `moon` (the 5-tape multi-route base),
  `mutoy` (single-tape), `munib_base` + `munib_fr` (the fertilizer-relay
  front).
- **Public-state switching signals**: (a) step-1 H4-opening counter (opponent
  hires ≥ 4, money ≤ 20 → mutoy); (b) deferred first-2-shops gate at step 144
  + opponent-money gate; (c) **step-217 opponent-spend signal** (opponent
  money dropped ≥ 100 in one turn → enable the market overlay); (d) first-
  action-divergence → munib before step 200; (e) **BAKERY×3 shop regime →
  munib**; (f) first-3-shops table (empty in this build → moon).
- **Market overlay**: `_apply_market_delta` mixes the munib-front's SELL-
  quantity deltas into the chosen agent's action (the fert-relay front-run,
  debt-accounted through the due ledger).
- The portfolio = boatlee's answer to the C11S4/premium-lead field (the moon
  route + munib relay + mutoy anti-H4).

**3. stevenleehans/kaggriculture-x544-nah-i-d-win** (144,768 B, updated
08-21). Diff vs the Aug-20 version:
- x540 → **x562** (restructured seed-trim agent) + a new **x036 frozen ridge
  milk-supply model** (`x036_supply_model.py` — "Generated frozen X030 milk
  ridge model, do not hand edit"): a **trained ML model** over public farm
  features (money, hires, hand slots, farmer pos, quadrants, tile grid) with a
  learned decision threshold 28.87 and clone-distance cutoff 6. The only
  notebook shipping a learned model in the sell/timing loop.

**4. bruceqdu/my-2026-08-04-high-score-pipeline** (133,270 B, Aug-04 — old,
low priority): single fixed route (TRACE_ACTIONS replay) + terminal
liquidation + pending-action dedupe. No new technique.

### Dedupe table (top score order → identity)

| score-order position | notebook | identity |
|---|---|---|
| 1 | kaitofukami v43 sparse shop hybrid | **NEW** |
| 2 | boatlee v16-rc5 8C4S | = our `lugovoy_v16_agent.py` (byte-identical) |
| 3 | kaitofukami v25 | analysed Aug-20 |
| 4 | denizeryilmaz v111 | fork of v16-rc5 |
| 5 | raykkretzschmar findings | analysis notebook |
| 6 | boatlee v16-rc5-r5a | v16-rc5 + livestock recovery |
| 7 | boatlee v14 clone preemption | analysed Aug-15 |
| 8 | bruceqdu pipeline | NEW but old/trivial |
| 9 | kaitofukami v21.1 | analysed |
| 10 | boatlee v17-r1-rc2 | = our E279 base lineage |
| 11 | boatlee v20 multi-route | analysed Aug-20 (our v11's base) |
| 12 | raykk rank-your-agent | v20 fork (seed-trim wrapper) |
| 13 | web3cainiao v21 | analysed tier-2 |
| 14 | **boatlee v21-r1** | **NEW** (≡ breaking-the-tie) |
| 15 | **stevenleehans x544** | **NEW** (x562 + ML supply model) |
| ... | andrewsokolovsky breaking-the-tie | dupe of v21-r1 (sha1-identical) |

## 6. What this means for the next agent

1. **Beat the 3Q mirrors** (the largest hole, 32 losses): gate the fert arm on
   non-mirror herds (the v10.5 herd-gate pattern — the mirror-pull ablation
   says extra volume vs an equal preempter is negative); keep the seed-trim.
2. **Add production-layer adaptation for the premium-lead/ranch/cow-max
   families** (the 0-8 + blowout losses): the v21-r1 public-state portfolio is
   the proven pattern — route switching on public signals (H4 opening,
   opponent-spend, shop regimes), plus a strawberry-first route for the C11S4
   field (the elzandi-family counter = a route that leads strawberry by ~2
   days).
3. **Adopt the v43-style all-children-every-turn sync** if more routes are
   added (makes late switches safe).
4. Watch for the engine PR #1394 rebalance regime (v43 already ships a
   dual-regime path).
5. Validation gap: the local battery roster (Aug-20) lacks the C11S4
   premium-lead, the ranches, and the cow-max — add decoded versions of
   OceanMix/Ueddy-class agents + v21-r1 + v43 to the meta panel.

## Supporting files

- `agent/analyze_ladder_v10v11.py` — the split analyzer (family classifier,
  per-loss deep rows, sell-timing shifts, fert-filled counts).
- `replay/*.json` — 279 pulled games (gitignored).
- `notebooks/new/` + `notebooks/new_decoded/` — pulled + decoded notebooks;
  copies staged at `agent/opponents/notebooks/2026-08-24/`.
