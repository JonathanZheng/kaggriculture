---
title: 'Field Techniques: Top-Meta Kaggle Notebooks (2026-08-07)'
id: field-techniques-top-meta-notebooks
tags:
- kaggriculture-agent-training-techniques-ab3404
- kaggriculture-meta
- route-replay
- price-impact
created: '2026-08-07T10:40:00Z'
updated: '2026-08-07T02:24:01.063641Z'
status: draft
type: interim
tier: practitioner
content_type: review
deprecated: false
summary: 'Top-meta notebooks analyzed: the ladder is dominated by 719-step route-replay
  agents (transcribed top-player trajectories) + tiny reactive patches + SELL-order
  price-impact ranking; validates the report''s heuristic-first thesis and market-timing
  focus, but shows the fast path is route copying with order-slot-safety market layers'
---

# Field techniques: what the top-meta notebooks actually do

Analysis of six public top-meta notebooks (boatlee, rahuljiwane, raykkretzschmar,
romanrozen, kaitofukami, flexonafft) against the final report
(finals report kaggriculture-agent-training-techniques-ab3404). Sources were pulled
via the Kaggle API and the embedded agents were decoded (base85+zlib).

## The meta in one sentence

The current top-meta is **route replay**: a hardcoded list of 719 actions transcribed
from a top player's public replay, replayed by step index, wrapped in tiny reactive
patches (weed repair, hand alignment, shed-safe SELL clamping, terminal liquidation)
plus ONE market-layer innovation — reordering the route's own SELL slots by price
impact. Nothing is learned: no RL, no CMA-ES, no MCTS, no rollout planning. This is
the degenerate limit of the report's imitation family: cloning one expert episode
rather than training a policy.

## Per-notebook techniques

### boatlee — V13-R3 "Top-Meta Order-Safe Premium Control" (13 votes)
- Route replay of a "teacher tape" transcribed from one public replay + weed repair + hand alignment.
- **Premium preemption**: a replay-derived `_GOLD_HAZARD` table (opponent premium SELL hazards per step, from 6 gold replays). When the next turn has an opponent premium sell with probability >= 0.5 AND the opponent's farm signature is near-clone (distance <= 6), shift up to min(30, 2x hazard median qty) units of that premium item one turn EARLIER; quantity-conserving (repay from the next turn's schedule); cooldown 1; only steps 120-680.
- **Order-safety**: the preempt SELL is APPENDED to the market queue, never front-inserted — the engine resolves orders index-by-index with per-unit price refresh, so front-inserting a MILK sell can crash the price the agent's own STRAWBERRY order then receives.
- Evaluation: 224 frozen games vs top-route replay proxies + public strong-route controls + the exact V21.1 artifact, seat-swapped pairs, win rate + paired-seed positives + worst-case margins: 96-0, 91-5, 31-1.

### kaitofukami — "44/46 Strict-Future Top-30 | v22 Price Impact"
- **Route refresh as the core move**: downloaded 102 public episodes from the current Top-30 (cutoff rating 2910.4), screened 30 complete fit-only routes; roma and DECEM best (28/30, differing at only 18 of 719 turns). Old public v21 route had decayed to 1/46 — meta drift made it stale.
- **Price-impact SELL ranking** (+8 wins over the refreshed route alone): within the route's EXISTING SELL slots, reorder by I = q·max(0, p(s) - p(s+q)) with the official price curve — an estimate of self-induced quote damage. No new SELLs, no resized SELLs, no moved BUY/HIRE slots ("order-slot safety contract").
- Floor distances from equilibrium: WOOL 59, STRAWBERRY 62, MILK 76, MELON 158 units to the $1 floor.
- **Strict-future chronological protocol**: development 30/30, untouched-outer 42/44, post-freeze 44/46; both seats scored separately; frozen artifact re-run on all 46 cases with byte-identical results.
- Rejected branches (documented negatives): unconditional preemption, late route takeover, fertilizer dumping (0/16), targeted premium dumping. Both losses were vs a six-hand opening family (RPS signal).
- Agent = 18,609 bytes, stdlib only, SHA-256 pinned.

### romanrozen — "STRONG-STATR | Barnyard Economist" (fork of kaitofukami)
- Same SHA256-pinned artifact, PLUS live-engine verification (upstream was counterfactual replay): 194,871 vs starter; 150,939 vs Frontier Lab; 160,361 vs Night Harvest; a tuned closed-loop policy 120-142k vs 52-71k; **mirror tie at 102,145** (two copies play the same route into the same market).
- **Route plan recovery**: day-0 all-in livestock (5 hires, 2 cows, 2 sheep, 12 melon, 7 wheat on step 0, leaving $187); farm frozen by day 15 (42 strawberry, 8 cows, 6 sheep); converts to wheat days 24-29 (7 -> 19 -> 35 tiles); three quadrants only.
- **Town-demand explanation**: shop demand table (wheat 30/day, strawberry 24, carrot 18, milk 18, egg 12, tomato 12, wool 12, MELON 0) explains the route's crop mix — strawberry gets 42 tiles, melon only 12 because no shop demands it.
- **Negative result**: filling the route's 812 PASS slots made things worse (116,113 vs 124,798); only non-moving substitutions (WATER/FEED/CARE/COLLECT_FERTILIZER/DIG) tied byte-identical — "a recorded route cannot be locally improved."

### raykkretzschmar — "Findings from Zero to Top Meta"
- The meta synthesis: strategy clusters (pure cow ranch / melon IPO / staged economic herd C0x / adaptive leader / stable efficiency tape); engine details (melon yield window ages 6-12, SELL only sees shed, fertilizer is sellable, ladder is W/L/T only).
- Top-replay fingerprints: senkin13's schedule was stable across 5 games -> c14 policy (8 cows, 6 sheep, ~7 strawberry, 304 hires, 791 water actions) reaching public rating 2192.9; 27-3 vs c11/c12/c13, 60-0 vs c5-c10.
- **The price-impact ranking result** (seeded the meta): impact = qty x (unit_price - price_after_this_order) promotes the steep glut curves (wool sq/3.20, melon sq/3.60, milk/strawberry linear/1.60) over large flat staples (wheat/egg log/0.20). 12-0 vs the v21.1 agent (+5,205); ranking by unit price is WORSE than nothing (2-10) — "sell the expensive thing first is wrong." Wrapper proven inert (0-0-8, margin exactly 0 with sorting off).
- 12-agent Bradley-Terry league, 8 seeds x both seats, 66 pairings, 1,056 games: 176-0, BT 2128.
- Mechanism analysis of v21.1: its nearest-neighbour memory (30 route prototypes, distance <= 48) fires on 238/238 SELL turns (median distance 3.4) — "conditional memory" is always-on in the converged meta.
- Honest limits: frozen route decays (177/180 -> 46/51 post-cutoff; top-11 replaced six in one day); local cross-play mispredicted the ladder twice; engine 1.32.4 changed BUY behavior (shed-capacity failure mode).

### flexonafft — "Adaptive Replay Agent"
- boatlee's v13-R3 verbatim + ONE change: adaptive preemption — `_PREEMPT_LEVELS = ((2, 0.75, 24), (4, 0.50, 16), (6, 0.25, 8))`: the shifted fraction/batch scales DOWN with opponent clone distance (near-clone <= 2 -> shift 75% up to 24; <= 6 -> 25% up to 8).

### rahuljiwane — "Kaggriculture Rahul Jiwane"
- Route screens: old v21/Dennis 19/46, Konstantin medoid 40/46, Richard Silence medoid 41/46, rank-12 medoid 41/46 — "route drift dominates the old market patch."
- Market-option screens: conditional nearest-route order 53/53 vs route unchanged 51/53 — "constrain learned memory to order-only intervention"; global 2-step quarter preemption 49/53 (negative).
- Same strict-future protocol: v21.1 59/60 balanced outer, 177/180 full outer, 46/51 post-cutoff.

## Report mapping: confirmed predictions

1. **Heuristic-first is validated at the top of the ladder** — the top-meta is even more heuristic than the report assumed: recorded routes, not tuned policies. Zero learning anywhere in these six.
2. **Market timing on premium crops is where the edge lives** — the report's "exact market DP + sell timing against crash thresholds" is exactly right; the field implements it as q*(p(s)-p(s+q)) impact ranking with measured floor distances.
3. **Coupling concentration is real and now self-inflicted** — mirror tie at 102,145; "as more copies enter the ladder they increasingly crash each other's prices." The report's Cournot-race framing is the actual meta dynamic.
4. **Town demand dominates price curves** (romanrozen's shop table: strawberry 24/day -> 42 tiles; melon 0 -> 12) — consistent with the report's measured town drains (strawberry 5.5T, melon 0.47T).
5. **Evaluation discipline** — the field independently converged on the report's protocol: frozen seed panels, seat-swapped pairs, strict-future holdouts, chronological gates, both seats separately, mirror-tie checks.
6. **Route freshness / pool staleness** — old v21 decayed to 1/46; "a frozen route decays"; top-11 replaced six in a single day. The report's "pool staleness, not agent regression" and its ladder-ground-truth falsifier are validated.

## Report deltas the field forces

1. **The report's stack is over-engineered vs the field**: route replay + price-impact ordering (0.2-0.3 ms/turn, no search) beat what a CMA-ES + day-plan-search build would produce in the same wall-clock. The report's BC-warm-start backbone has a cheaper extreme: don't train a policy, replay the tape. The fast path to top-meta is: pull current top-30 replays from the episodes dataset, transcribe the route, apply the order-slot-safety price-impact layer, evaluate seat-paired strict-future.
2. **Slot-order arbitrage is a mechanism the report missed**: orders resolve index-by-index across both players against the same pre-commit inventory; an earlier slot is priced before the opponent's matching order. Order POSITION is worth real money (12-0 with impact ordering; 2-10 with unit-price ordering — intuition inverted).
3. **Order-slot safety contract is load-bearing**: never move BUY/HIRE slots (cash-timing changes alter the production trajectory); append preempt sells, never front-insert (self-price-damage).
4. **Preemption is double-edged**: profitable with replay-derived hazard tables and clone-distance gating (boatlee), rejected as unconditional by kaitofukami (repeated early SELL decays); lifting sells ahead of buys measured a no-op (152/157 turns already order sells first).
5. **The meta is a copying economy with day-scale decay**: edges come from route freshness + a small order-layer delta, not policy strength; strategy correlation is the dominant meta force (report falsifier #10 analog).
6. **Engine pinning**: 1.32.4 changed BUY behavior at shed capacity — evaluation must pin the engine (the report's byte-identical assertions cover this).

## Implication for the user's build

Phase 1 of the build order should be re-sequenced: (a) pull the current Top-30 replay set from the episodes dataset; (b) screen complete routes on strict-future cases (seat-paired); (c) ship the freshest route + price-impact order layer as the floor submission; (d) THEN run the report's CMA-ES + day-plan-search program as the differentiator — a genuinely different production basin is the only defense against the copy-meta's correlated price crashes. Keep the second active slot intentionally different.
