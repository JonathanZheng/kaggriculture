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
