# Meta Shift & v10 Loss Analysis (2026-08-20)

**Branch:** `v11` (analysis of the current meta before v11 work begins)
**Data:** 40 most recent v10 ladder games (submission 55568120, pulled 2026-08-20),
24 recent top-team games (Aug 17–19), live episodes dataset `georgymamarin/kaggriculture-episodes`
(refreshed 2026-08-20 03:10 UTC), public leaderboard, and 14 top public notebooks.

## TL;DR

1. **v10 is decaying because the meta fragmented, not because the engine moved.**
   Every pulled game is engine 1.32.7 (same as when v10 shipped). The field went from
   one-family mirrors (Aug 13–16: the 10C4S tape family) to **seven+ distinct families**
   (Aug 17–20). Our last 40 games: **14W-26L (35%), mean margin −2,196**; public score
   slid from ~2700 to 2519.8.
2. **The dominant new family beats us on fertilizer — but the earlier numbers were
   order-quantity artifacts.** `COLLECT_FERTILIZER` yields exactly 1 unit/action and
   SELL fills only from the shed, so a tape "selling 2,932 fertilizer" with ~300
   collects is mostly *unfilled order volume*. Filled fertilizer per player per game
   is ~200–320 units (verified against market inventory deltas in local engine runs);
   the real gap vs the new-3Q family is ~50–80 units/game (~$1.5–2.5k), plus earlier
   premium sell timing. The corrected per-item attribution tool is
   `agent/revenue_attrib_exact.py`; the seed-90288225 matchup shows v10 257u vs
   multi-route 325u filled.
3. **The top notebooks confirm the shift.** boatlee V20 / tetsutani / flexonafft all ship
   the *same* multi-route agent: our v17/E279 codebase + **5 route tapes + a shop-draw
   router**. Our v10 has only 2 tapes and a narrower router. Locally, **v10 vs the
   multi-route agent is 0-6 (−4,834 mean)** — the ladder loss reproduces.
4. **Notebook score-ordered list (top new ones analysed, see §5):** most of the score-top
   notebooks were already in our corpus; the genuinely new ones are
   boatlee/v20-adaptive-r1, kaitofukami v25/v27, flexonafft multi-route, tetsutani
   adaptive, prvsiyan soil/moon, stevenleehans x544, pilkwang policy, andrewsokolovsky
   breaking-the-tie, salemali7 (the last is byte-identical to our E279 base).
5. **Technique coverage vs v10:** we already use price-impact SELL ordering, a (narrow)
   shop-draw YARN router, preemption + mirror-demand, weed repair, room evac. We do NOT
   have: 5-route selection, the legacy-layout anti-mirror counter, the newer fertilizer-
   maxed 3Q tapes, the C166 sparse-checkpoint farm adaptation, the learned-residual
   (ML) layer, or a route refresh to the current meta.

---

## 1. What changed in the meta

### 1.1 Engine: no change since v10 shipped

All 40 v10 games and all 24 top-team games report `module_version 1.32.7` — the same
engine v10 was built against (hinge curves for carrot/tomato/egg; 1.32.6's town-center
sell interval was already in). The decay is strategic, not mechanical.

### 1.2 Ladder: from one family to a fragmented field

`daily_stats.csv` bank history (median winner bank):

| date | median winner bank | note |
|---|---|---|
| 08-06 | 123,800 | 1.32.6-era peak |
| 08-08 | 82,771 | engine 1.32.6 demand halving lands |
| 08-09 | 84,994 | |
| 08-10 → 08-19 | 87,400 → 91,327 | plateau, ~25% below the peak |

Current leaderboard top (2026-08-20): Ryo Hasegawa 3160.6, tetsuya 3096.6, Arman
Tuganbaev 3043.2, Crop Dusta 3012.8, カワシギ 2984.3, Izzoudine 2979.4… we are 162nd.

Signatures of the current field (Aug 17–19 games, sell fingerprints):

| Family | sell fingerprint (FERT/WHEAT/MILK/STRAW/WOOL/MELON) | players |
|---|---|---|
| **new-3Q "premium lead"** | **2932/856/279/274/120/72** | Khalid, u, Rayk Kretzschmar, WeAreFarmers, Eddy Despradel, brightest66, Gekkotron, alban, JAZ COLD HORN, Leonardo Viola10, … (and the boatlee_v20 10C4S/8C6S/6C8S-3Q tapes) |
| E279 (ours) | 1906/1138/320/254/150/120 | us, Ueddy, InformaBook2, Kostiantyn, Xiaowenhao404 (top-8!) |
| C6S8 kawashigi | 1735/1465/189/255/271/120 | Izzoudine (top-5), We are Charlie Brown, Umataro Tenma |
| C8S4 Elzandi | 300/479/320/300/154/126 | Elzandi Irfan Zikra, dpquoc, Ayaan Ghosh (hires 264) |
| C9S4 Farmville | 235/455/241/286/132/114 | TTANE, Farmville, Desert Fox88, Krasnov Daniil, Lester Leong (hires 262) |
| WOOL ranches | wool 300–404, hires 300+ | Arman Tuganbaev (C7S12/C8S10), Subramanya N (C4S15, +carrot) |
| Adaptive | switches basins per game (carrot/tomato/wool) | Crop Dusta / Farmer Dell (C12S2…C3S16), tetsuya (C10S6, fertC 411) |

The 8-13 era's "ranks 2–20 are mirror matches" is gone: the top-20 now spans 7+ families,
and the top notebooks (boatlee V20, tetsutani) explicitly select among 5 routes by shop
draw.

### 1.3 The fertilizer race (corrected 2026-08-20 — filled units, not order volume)

**Correction:** the original claim of ≈+$33–37k/game from fertilizer was an
order-quantity artifact. The engine sells fertilizer only from the shed, and
`COLLECT_FERTILIZER` yields exactly 1 unit per successful collect (an animal tile,
once per day). Order quantities in action logs are NOT filled quantities. Verified
on local engine runs (`agent/revenue_attrib_exact.py`): filled fertilizer per
player is ~200–320 units/game, and the market inventory delta matches the sum of
both players' fills (~478–493 units across both players on 1.32.7; the earlier
"cumulative fert sold 2,999 vs 1,906" trace counted SELL *order* quantities).

What is still true:
- The fertilizer race is real but small: the new-3Q family fills ~50–80 more units
  per game (e.g. seed 90288225: 325 vs 257) and sells its premium items 1–2 steps
  earlier — worth ~$1.5–2.5k, not $30k+.
- Fertilizer has no town demand; its price decays with inventory and hits the $1
  floor — the first to dump captures the better prices.
- The order-volume difference (2,932 vs 1,906 SELL orders) still matters at the
  ORDER level: more fertilizer SELL slots = more chances to fill whenever the shed
  refills, and slot position affects the price the first units get. Second-order.

The dominant loss drivers are elsewhere (see §1.4): mirror coin-flips at low bank
(both agents crash each other's prices) and the adaptive/multi-route families.

### 1.4 What the losses look like (40-game audit)

- 26 losses; 8 are mirrors (|margin| ≤ 2.3k, same-family coin flips — preempt timing and
  shop draw decide). Even our wins are thin: mean win +2,200, mean loss −4,300.
- 12 losses vs the new-3Q family (FERT 2932): −2,228 … −13,827 — the fertilizer race +
  earlier premium sells (their WOOL/STRAWBERRY shifts are 1–2 steps ahead of ours).
- 4 losses vs C6S8 kawashigi variants (−87 … −12,794, e.g. Ryo Hasegawa −10,051).
- 2 losses vs wool/adaptive families (dupakdungking −7,591, Jinx JK −12,794).
- Loss bank levels range 38.7k–136.4k: in low-bank games both agents crash each other's
  prices (near-identical basins); in high-bank games the opponent's extra fertilizer is
  the whole story.

v10's production is a fixed tape: farm actions (WATER 947 / FEED 321 / CARE 318 /
COLLECT_FERTILIZER 306 / PLANT 187) are identical across every game; only the market
preempt tweaks sell timing (MILK 319↔328, WOOL 146↔150). All adaptation is in the
market layer — the production plan has no response to the shop draw except the
2-way E279 router.

---

## 2. Notebook comparison (sorted by public score)

The Kaggle kernels API does not expose numeric notebook scores; the list below is the
API's `scoreDescending` order (the site's own sort). We show votes and the author's
team ladder score as proxies. "Analysed" = decoded + technique-extracted in this or a
previous session (files in `agent/opponents/notebooks/` and
`agent/opponents/notebooks/2026-08-20/`).

| # | notebook | votes | verdict |
|---|---|---|---|
| 1 | boatlee/v16-rc5 (8C4S premium lead) | 187 | **already had**: byte-identical to our `lugovoy_v16_agent.py` |
| 2 | kaitofukami/v25 meta reset | 101 | **new — analysed**: sheep-first route + sparse SELL ordering, no preempt |
| 3 | denizeryilmaz/v111 (8C4S) | 18 | fork of #1 |
| 5 | boatlee/v16-rc5-r5a | 14 | #1 + livestock-placement recovery |
| 6 | boatlee/v14 clone preemption | 65 | analysed in Aug-15 session (boatlee v13-r3 lineage) |
| 7 | **boatlee/v20-adaptive-r1 multi-route** | 41 | **new — analysed: the meta agent** (see §3) |
| 21 | flexonafft multi-route | 77 | byte-identical to v20 |
| 22 | indarkarhana read-the-market | 68 | byte-identical to our `e279_moe_agent.py` |
| 26 | stevenleehans/x544 | 12 | **new — analysed**: market-only seed-trim overlay |
| 27 | kaitofukami/v27 midgame reset | 166 | **new — analysed**: v23 opening + Ezzzzzekki continuation |
| 29 | salemali7/+3000 | 48 | byte-identical to our E279/E283 base |
| 31 | tetsutani/adaptive farming | 124 | byte-identical to boatlee v20 (rank-1 team) |
| 37 | prvsiyan/soil (V16 modal + weed) | 79 | **new — analysed**: modal route from 10 JALKARNA replays + live weed repair |
| 41 | prvsiyan/moon (C166) | 76 | **new — analysed**: route + sparse-checkpoint farm adaptation + H4 front-run counter |
| — | andrewsokolovsky/breaking-the-tie | 65 | **new — analysed**: C166 teacher + learned BC residual (only ML notebook) |
| — | pilkwang/structured economic policy | 95 | **new — analysed**: full responsive economic policy (2015 lines) |

### Tier-2 sweep (2026-08-20, decoded by subagent → `agent/opponents/notebooks/2026-08-20-tier2/`)

| notebook | technique class | verdict |
|---|---|---|
| boatlee/v16-rc2 near-mirror-market-relay | **FERT market relay** sold 3 turns ahead to near-mirror farms (debt-accounted guard) | NEW — attacks the exact fertilizer race we lose; claims 20-0-4 vs Kaito v27 |
| web3cainiao v21 tactical-memory | Kaito v21 medoid route + 490-entry market-memory hazard + conservative clone preempt | NEW for us (older than v25/v27); claims live 39-1 vs v20 |
| llccqq top-5-meta-ensemble | **5-agent ensemble + SELL-vote reordering** (consensus SELL priority) | NEW technique |
| llccqq weedproof-clone-market | distilled real-game trace + clone front-running + adaptive pricing | NEW-ish |
| prvsiyan frontier-lab strategy-improvement | **14-route syouya/zero-waste all-router** (feature router, 406 KB) | NEW technique |
| raykkretzschmar rank-your-agent | eval/ranking harness; ships boatlee_v20 + K320 late-seed-trim wrapper | fork of boatlee_v20 (seed-trim = steven x544 idea) |
| tetsutani read-the-town | boatlee_v20 + early WOOL premium preempt + guards | fork of boatlee_v20 |
| llccqq dual-market-relay | v16-rc2 fork + two-tier FERT relay (3/4-turn) | fork |
| kunaldesale 2026-v1 / ttv1, reyhanksatria | boatlee_v20 / E279 re-published verbatim | forks (byte-identical) |

New sell fingerprints found: v21 tape `237/190/229/267/164/132`, syouya/zero-waste
`273/855/235/309/190/123`, high-economy trace family `~445/1100/700/650/375/225`.

---

## 3. The multi-route agent (boatlee v20 = tetsutani = flexonafft) — the #1 threat

Byte-identical agent (sha1 `5c2063b5…`), 148 KB, exported `agent(obs, configuration=None)`.

- **5 route tapes + 5 legacy tapes**: 10C4S-3Q, 8C6S-3Q, 6C8S-3Q, 6C12S-4Q-first-yarn,
  6C12S-4Q-second-yarn (plus `_LEGACY_*` variants for the anti-mirror fallback).
- **Router** (`_kawa_route_label`, decided from the first 3 unlocked shops):
  - YARN_STORE first shop → 6C12S-4Q first-yarn
  - YARN_STORE in first 2 → 6C12S-4Q second-yarn
  - YARN_STORE in first 3 → 6C8S-3Q
  - milk-support shop (PIZZA/ICE_CREAM/SMOOTHIE) in first 3 → 10C4S-3Q
  - else → 8C6S-3Q
- **Legacy-layout counter** (`_kawa_use_legacy_layout`): at step 24–72, if the opponent's
  farm matches the exact signature {5 WHEAT, 5 MELON, 1 COW, 4 SHEEP, 0 PASTURE,
  money ≤ 12} (the "H4" opening), switch to the legacy tapes.
- Carries the full v17/E279 wrapper set: preempt + repay, impact SELL ordering, weed
  repair, r5/md family counters, room evac, feed guard.

Tape solo signatures (ours for comparison):

| tape | FERT | WHEAT | MILK | STRAW | WOOL | MELON | solo bank |
|---|---|---|---|---|---|---|---|
| new 10C4S-3Q | 2932 | 856 | 279 | 274 | 120 | 72 | 125,137 |
| new 8C6S-3Q / 6C8S-3Q | 2932 | 856 | 279 | 274 | 120 | 72 | 112–93k |
| new 6C12S-4Q first-yarn | 2701 | 1196 | 189 | 271 | 266 | 72 | 146,255 |
| new 6C12S-4Q second-yarn | 2024 | 1641 | 189 | 216 | 270 | 120 | 149,604 |
| **our E279 10C4S-3Q** | **1906** | **1138** | **320** | **254** | **150** | **120** | **159,809** |

The new 3Q tapes are exactly the ladder's "new-3Q" family (FERT 2932) that beats us.
Our v10 is the E279 subset of this same codebase (2 tapes, 2-way YARN router at
step 168); the meta moved to the 5-route version.

**Local probe (3 seeds × 2 seats, current `agent/main.py`):**

| matchup | W-L | mean margin |
|---|---|---|
| v10 vs boatlee_v20 (multi-route) | **0-6** | **−4,834** |
| v10 vs steven_x544 | 2-4 | −1,909 |
| v10 vs kaito_v25 | 6-0 | +17,506 |
| v10 vs kaito_v27 | 6-0 | +13,743 |
| v10 vs lugovoy_v16 (8C4S) | 6-0 | +10,949 |
| v10 vs prvsiyan_soil / moon / andrew | 6-0 | +9.0k / +11.6k |
| v10 vs pilkwang | 6-0 | +24,737 |
| v10 vs indar (= our e279) | 6-0 | +570 |

The ladder's #1 problem reproduces locally against the multi-route agent.

---

## 4. Did we use those techniques?

| Technique (notebook) | in v10? |
|---|---|
| Price-impact SELL-slot ordering (kaitofukami v21.1/v25/v27, raykkretzschmar) | ✅ `_impact_score` + `_rank_sell_slots` |
| Shop-draw route selection (boatlee v20, tetsutani) | ⚠️ narrow only: 2 tapes, HIGH only when YARN_STORE in first 2 |
| Premium preemption (boatlee v13-r3) | ✅ + mirror-demand extension |
| Weed repair (kaitofukami v20, boatlee, prvsiyan_soil) | ✅ state-free 8-step replay |
| Midgame/late-game route refresh (kaitofukami v25/v27) | ❌ route frozen since E279 (Aug-13 donor) |
| Fertilizer-maxed 3Q market plan (new meta) | ❌ our tape sells ~1,000 fewer fert units |
| Fertilizer market relay vs near-mirrors (boatlee v16-rc2) | ❌ |
| 5-route + legacy anti-mirror counter (boatlee v20) | ❌ |
| Multi-agent SELL-vote ordering (llccqq top-5) | ❌ |
| Sparse-checkpoint farm adaptation vs mirror (prvsiyan C166) | ❌ |
| Seed-buy trimming beyond feasible window (steven x544) | ❌ |
| Learned residual layer / ML (andrewsokolovsky) | ❌ (heuristics + tape only) |
| Full responsive economic policy (pilkwang) | ⚠️ explored in v7–v8, abandoned for the tape+preempt route |

---

## 5. Supporting files

- `agent/opponents/notebooks/2026-08-20/*.py` — decoded agents for the new notebooks
  (kaito_v25/v27, boatlee_v20 = tetsutani = flexonafft, prvsiyan soil/moon,
  steven x544, andrew teacher, pilkwang policy, indar/salem = e279).
- `agent/h2h_v11_probe.py` — probe battery (v10 vs new opponents).
- Replays: `replay/9*.json` (40 v10 games + 38 top-team games, gitignored).
