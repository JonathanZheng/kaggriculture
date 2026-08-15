# HANDOFF — Kaggriculture Agent Build (2026-08-15)

**Date:** 2026-08-15 (seventh session: replicated the #1 player's measured 1.32.7
strategy in v7 — verified against fresh replays — and diagnosed the v7-vs-v6 gap)
**Status:** v7 on branch `v7-policy-agent`. Strategy replication verified item by item
against kawashigi ep 93263506 (fresh 1.32.7): 6 cows / 8 sheep bought in parallel,
12 melons day 0 dumped day 10-11, late carrots, 40-tile strawberry wave, constant
wheat drip-buys + surplus sells, fertilizer collect + dump, wool hold. Mean ~60k vs
pass (was ~58k); v7 vs v6 0-20 (scheduler throughput ~42% of the field's: WATER 222-500
vs 892, HARVEST 115-218 vs 387, plants die of thirst in the planting frenzy). v6 kept
shipped on main. Next: scheduler efficiency (persistent job ownership) or the hybrid
tape+market route. Resume at §7.

---

## 1. Why the score collapsed, settled

Our score did not fall because our agent regressed. The identical file that scored
2702.0 as "v2" scores 1424.9 today as "v2 (retry)". Two things changed underneath us.

**The field converged on one copied solution.** Across 30 freshly pulled top team
replays, カワシギ (rank 1, 3274.9), Ueddy, Utkarsh #2, Thomas Tschinkel and boatlee
all run the byte identical hire schedule
`5/0/4/5/5/4/4/8/11/12/11/12/10/11/8/12/9/12/12/12/12/12/12/12/11/11/11/11/10/8`,
buy land on the same two days, and run 10 cows plus 4 sheep. Ranks 2 through 20 span
only 150 rating points because they are mirror matches. Our Aug 6 v22 tape encodes a
strictly weaker plan than the one everyone copied.

**The engine rebalanced.** kaggle-environments 1.32.7 (PR 1399, "Make underused
resources situational") moved carrot, tomato and egg from `linear` and `log`
scarcity curves onto a `hinge` curve. The ladder is already running it: every replay
pulled on 2026-08-15 reports `module_version 1.32.7`.

## 2. The opportunity, measured on live 1.32.7 games

`hinge` is `f(x) = u + 8 * max(0, u - 1)^2` where `u = x / T`. Below the knee it is
linear, above it the price runs away quadratically.

Value the town leaves in carrot, tomato and egg, measured at final market inventory
across 27 live 1.32.7 top team games:

| | median | mean | min | max |
| --- | --- | --- | --- | --- |
| Full pool | $43,099 | $52,135 | $17,302 | $146,810 |
| First 100 units of each | $19,572 | $22,107 | | |

The whole field earns **$76 per game** from those three items combined. Observed end
game prices in live games hit $494 tomato (base $60), $354 carrot (base $35), $102
egg (base $50). Even the worst case is $17,302, so this is not a tail bet.

These markets self replenish: the town drains carrot at up to 19 units per day,
tomato and egg at up to 13, and that rate is exactly computable from
`obs["town"]["unlocked_shops"]`. Production tuned at or just under the drain rate
sells every unit at peak scarcity and never crashes the price. That is the opposite
of what the field does with milk, melon and wool.

## 3. What actually earns money now

Exact per item revenue over 54 player games (money delta attribution,
`agent/revenue_attrib.py`), mean bank $96,592:

| Item | Gross per game | Units | Net after inputs |
| --- | --- | --- | --- |
| Fertilizer | ~$35k | 1,244 | ~$35k (labour only) |
| Wheat | ~$40k | 915 | ~$13k (they buy back 657 units) |
| Strawberry | ~$17k | 274 | ~$13k |
| Milk | ~$12k | 298 | ~$8k |
| Melon | ~$1.7k | 119 | ~$0 |
| Wool | ~$2.8k | 157 | ~$0.8k |
| Carrot, tomato, egg | $76 | 9 | $76 |

Melon and sheep do not repay their own cost. Fertilizer has no town demand at all,
so it is a finite pool worth about $25,045 before the price hits the $1 floor at
+493 inventory, and it goes to whoever sells first.

## 4. Our own leaks, measured

- We spend **$37,000 to $40,000 per game buying wheat** and sell 820 wheat back at
  $36 per unit. The field spends $7k to $9k. We round trip wheat at a loss.
- We sell 233 fertilizer per game against the field's 1,244 to 1,900.
- We hire 5 hands per day against the field's 12. Twelve hands cost $376 per day in
  total, which is noise against a six figure bank.

## 5. The v7 decision

Replace the tape with a state driven policy agent. A tape cannot react to shop
draws, and the entire hinge payoff is draw dependent: the carrot pool ranges from $0
to $96k across the measured games depending on whether pet cafes unlock.

Design: `docs/superpowers/specs/2026-08-15-v7-policy-agent-design.md`
Plan: `docs/superpowers/plans/2026-08-15-v7-policy-agent.md`

Six focused modules under `agent/v7/`, concatenated into a single stdlib only
`agent/main.py` by `agent/build_v7_main.py`:

| Module | Responsibility |
| --- | --- |
| `constants.py` | Engine tables transcribed for 1.32.7 |
| `economy.py` | Price function including `hinge`, drain rates, revenue walks, sell rule |
| `world.py` | Parse one observation into typed views |
| `planner.py` | Score crops and animals in dollars per tile per day at live prices |
| `jobs.py` | Enumerate unit jobs, assign units by value over travel distance |
| `market.py` | Build the order list |
| `policy.py` | Assembly and the `agent(obs)` entry point |

Two governing rules. The planner holds no fixed layout: it scores every candidate
crop and animal against the market it will actually sell into, counting our own
pipeline so it never piles into a market it is about to flood. The market policy
sells only the units whose current quote beats what the same unit fetches after the
town has drained for `hold_horizon` days, which collapses into endgame liquidation
on its own as the season runs out.

## 6. Build progress (branch `v7-policy-agent`)

| Commit | Content |
| --- | --- |
| `e7cb0fe` | Pre-flight plan fix: 12 HIRE orders would have consumed the whole 10 order cap |
| `fdaffb7` | Task 1: engine constants for 1.32.7 with an oracle test |
| `61bcb82` | Task 2: price function with `hinge`, verified against the engine |
| `d4e06a0` | Plan fix: commit message convention |

Task 1 review clean: constants verified byte correct against the live engine,
including the config default scalars the oracle test cannot reach. Task 2 review
clean: the reviewer scanned 45,009 price points against the engine rather than
trusting the shipped test, zero mismatches. Task 3 (drain rates and the sell rule)
is in flight.

Four defects were caught in plan self review before any code was written, all of
which would have cost real games: `FEED` and `PLACE` act on the acting unit's own
inventory so jobs need a carrier constraint; `PLACE` requires an item argument; a
bought animal lands in the shed and needs an explicit pickup and place flow or it
never reaches a pasture; and the hiring burst would have crowded out every buy and
sell on the first turn of each day.

## 7. Resume here

The build runs under superpowers subagent driven development. The ledger at
`.superpowers/sdd/2026-08-15-v7-policy-agent/progress.md` is the recovery map: tasks
with a `complete` line are done, and the commits it names exist in git. Trust it and
`git log` over memory.

Remaining tasks, all fully specified in the plan with code and tests:
4. `world.py`, the observation parser
5. `planner.py`, value driven allocation
6. `jobs.py`, job board and scheduler
7. `market.py`, order construction
8. `policy.py`, assembly plus a full season game test
9. `build_v7_main.py` single file build, plus `h2h_v7.py` against v6 (the ship gate)
10. Submit and measure

Ship gate: v7 beats v6 head to head with zero errors. Then submit. Both in play
submissions sit near 1425, so there is nothing to protect. Tune only after real
ladder games land, because the local pool is open loop tapes of a responsive field,
which is exactly why v6 finished first locally and worst on the ladder.

## 8. Environment facts (hard won)

- **Engine:** 1.32.7. Upgrade with `pip3 install -U "kaggle-environments>=1.32.7"`.
- `townCenterSellInterval` is 24 in the shipped config, and the town center consumes
  1 of each product per tick with **no** day 10 or day 20 scaling, contrary to the
  bundled README.
- Shops unlock every 3 days up to 8 instances, **drawn with replacement**, so demand
  for one item can triple.
- `FEED` consumes wheat from the acting unit's own inventory, not the shed. Harvested
  goods reach the shed only via `PLACE` next to the shed or the end of day drop.
  `SELL` draws only from the shed, so sells trade the previous day's harvest.
- Shed capacity is 100 non seed items and end of day overflow is **discarded**.
- Selling at the $1 floor still pays $1 but does not raise market inventory.
- Goose `interval` is 1 day, cow 2, sheep 3. With the care bonus that is about 2
  eggs, 1.5 milk and 1.33 wool per animal per day.
- **Scoring:** only the 2 most recent submissions are in play; older scores freeze.
- **Our team name:** "Jonathan Zheng Jiahao".
- **Replay cache:** `replay/` (gitignored, 12 GB). Manifests:
  `meta_manifest_2026-08-15.json` (current top 15), `new_top_manifest.json` (Aug 13).
- **Multiprocessing quirk:** mp.Pool scripts must run as files, and agents must be
  built inside workers because module objects do not pickle.
- **kaggle-environments requires plain functions or lambdas as agents.** Passing a
  callable instance directly raises. Wrap it: `lambda obs: a(obs)`.

## 9. Useful commands

```bash
# meta analysis
python3 agent/pull_meta.py --teams 15 --games 2   # live leaderboard -> replay/
python3 agent/analyze_meta_v2.py                  # labour, basin, sell mix, end depths
python3 agent/revenue_attrib.py --manifest        # exact per item revenue
python3 agent/revenue_attrib.py <episode_id>      # one game

# v7 build
python3 -m pytest tests/ -v                       # module tests
python3 agent/build_v7_main.py                    # modules -> agent/main.py
python3 agent/h2h_v7.py                           # ship gate vs v6 and v2

# submit
kaggle competitions submit kaggriculture -f agent/main.py -m "..."
kaggle competitions submissions kaggriculture
```
