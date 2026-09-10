# v17 gap analysis: v16 (Shop0909+E182) vs v15 (AD)

Date: 2026-09-09. Ledger = monkeypatched engine `_commit_unit`/`_do_hire`/
`_do_buy_land` logs every money transaction with player attribution; audit:
ledger net + 3000 start == final bank EXACTLY (both seats, both seeds).

## Where the ~19k/game comes from (seed 90288225, gap +15,735)

| | v15 | v16 |
|---|---|---|
| BUY_PRODUCT WHEAT | 419 units, -16,417 | 128 units, -4,337 |
| HIRE | 270 hands, -6,334 (avg 23.5) | 276 hands, -4,973 (avg 18.0) |
| MILK sold | 153 @ avg 168.8 | 191 @ avg 177.5 |
| CARROT sold | 24 units | 84 units |
| FERTILIZER sold | 282 | 344 |
| days 0-9 net | -355 | -254 |
| days 10-19 net | 51,757 | 65,802  <- whole gap materializes here |
| days 20-29 net | 50,948 | 52,537 |

v16 wins by: (1) ~12k less wheat-product round-trip spend, (2) ~1.4k cheaper
hires (better spread), (3) revenue profile: +38 milk (+8.1k) and more
carrot/melon/fertilizer units sold at better prices. v15's wheat churn nets
barely +2.7k gross while tying up shed/cash/workers.

Seed 90286817 (gap +38,143): v15's adaptive flood FIRED there - 1,476 wheat
sold (58k revenue) but bank = 40k vs v16's 78k. Milk avg realized 10.6
(v15) vs 37.3 (v16): the churn crashed the late milk market for itself.

Conclusion: v15's losses are (a) baseline economy gap even without flood
and (b) self-damage when the flood fires. v17 must NOT wheat-flood.

## Tape structure (actions.json)

- 13 full 719-step tapes. Plan picked at step 144 by first two shops;
  force-switch to plan 2 at step 648.
- Tapes diverge day 2-13 (NOT drop-in continuations from any state).
- Tapes 0,2..12 are IDENTICAL from step 648: a "liquidation tail" that
  sells stock-clearing 1000s of every product every step from late day 27.
- Tape 1 (yarn continuation, used only for YARN_STORE,FARMERS_MARKET pair)
  has a DIFFERENT tail: wool in 100-unit lots through day 29, strawberry/
  milk smaller sells. Only alternative endgame among the 13.
- E182 overlay (712-718) = bounded pickup planner worth only +6-10 coins;
  already shipped at max search budget (128 sims, 8 proposals).

## Market mechanics (engine kaggriculture.py)

- Per-unit lockstep market: both players' unit quotes computed from the
  same pre-commit inventory each round, so same-step double sells fetch
  the same quote; damage comes from inventory drift between steps.
- Town consumes at step % 4 (per open shop; single-product shops x2) and
  step % 24 (town center) AFTER the market step; prices refresh after.
- Prices are a deterministic function of market inventory -> an agent can
  pick sell steps from the inventory path.
- Rewards are 0 for every intermediate step; bank appears only at 719.

## v17 directions implied

Base = Shop0909 (tracked). Overlays to test empirically vs the v16 mirror:
  E2: keep tape 1's tail past 648 instead of the forced plan-2 switch
      (yarn-pair games only).
  E3: start E182's pickup planner earlier than 712 (day-29 harvests).
  E1: step-level sell placement around consumption ticks.

## Phase 2 overlay experiments (all measured vs the v16 mirror, 10 seeds x 2)

| experiment | idea | result |
|---|---|---|
| E3 | E182 planner START 712->700 | 0-20, mean -5 (worse) |
| E2 | keep tape-1 tail past 648 | 0-20, mean +0 (inert: no plan-1 games in battery) |
| E1a | shift routine sells off step%4==0 | collapse (~619 bank): orders pushed past the 10-slot cap are silently dropped; shed overflows. Also premise false: realized avg price has no fixed best %4 bucket (milk best at %4==0, melon at %4==2...) - timing is equilibrium-priced |
| Plan-force | force plan k in {0,1,3..12} at 144 | v16's map near-optimal: alternatives lose 2.4k-23k; only 2 seeds have +100/+592 pockets = 1-sample seed-luck, ungeneralizable (same pairs elsewhere punish the same plans by -9k) |
| Regime | re-run batteries with townCenterSellInterval=12 (server regime) | identical picture; v16 map regime-robust |

Tapes 3-12 share the exact 0..143 prefix with tape 0, so all 13 are valid
continuations from the day-6 state; tape 1 diverges at step 70 (farm
incompatible); tapes 0,2..12 identical from step 648 (liquidation tail);
tape 1's tail = the only endgame alternative.

Clean-clone battery (v17 = pristine rescue core + force-plan hook):
vs v16 0-20 +0 (deterministic ties), vs v15 20-0 +19,313, vs v43 20-0
+19,365, vs HF 20-0 +26,000.

Conclusion: the Shop0909 core is near-optimal against itself on both
regimes; mirrors tie by construction. Beating v16 in h2h requires
out-searching its tape routes (new continuation plans optimized vs a
mirror opponent) - an optimizer project, not an overlay.
