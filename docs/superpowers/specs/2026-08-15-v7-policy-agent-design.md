# v7 Policy Agent Design (2026-08-15)

## Problem

Our agent is a 719 step recorded action tape (v22, transcribed 2026-08-06) wrapped
in reactive market layers. Both in play submissions score ~1425. The identical
file that scored 2702.0 now scores 1424.9, so nothing in our agent regressed: the
field changed.

Two things changed.

**The field converged on one copied solution.** Across 30 freshly pulled top team
replays, カワシギ (rank 1, 3274.9), Ueddy, Utkarsh #2, Thomas Tschinkel, boatlee and
others all run the byte identical hire schedule
`5/0/4/5/5/4/4/8/11/12/11/12/10/11/8/12/9/12/12/12/12/12/12/12/11/11/11/11/10/8`,
buy land on the same two days, and run 10 cows plus 4 sheep. Ranks 2 through 20
span only 150 rating points because they are mirror matches. Our Aug 6 tape
encodes a strictly weaker plan than the one everyone copied.

**The engine rebalanced (kaggle-environments 1.32.7, PR 1399).** Carrot, tomato and
egg moved from `linear`/`log` scarcity curves to a `hinge` curve:
`f(x) = u + 8 * max(0, u - 1)^2` where `u = x / T`. Below the knee it is linear;
above it the price runs away quadratically. The ladder is already running 1.32.7
(every replay pulled 2026-08-15 reports `module_version 1.32.7`), and no one has
adapted.

## Measured opportunity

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
| Carrot + tomato + egg | **$76** | 9 | $76 |

Melon and sheep do not repay their own cost. Carrot, tomato and egg are ignored
entirely.

Value the town leaves in those three markets, measured at final market inventory
on the same 27 live 1.32.7 games:

| | median | mean | min | max |
| --- | --- | --- | --- | --- |
| Full pool (carrot + tomato + egg) | $43,099 | $52,135 | $17,302 | $146,810 |
| First 100 units of each | $19,572 | $22,107 | | |

Observed end game prices in live games reached $494 tomato (base $60), $354 carrot
(base $35), $102 egg (base $50). The floor case is $17,302, so this is not a tail
bet.

These markets self replenish. The town drains carrot at up to 19 units per day,
tomato and egg at up to 13, and that drain is exactly computable from
`obs["town"]["unlocked_shops"]`. Production tuned at or just under the drain rate
sells every unit at peak scarcity and never crashes the price, which is the
opposite of what the field does with milk, melon and wool.

## Our own leaks

Measured on our live games with the same tool:

- We spend **$37,000 to $40,000 per game buying wheat** and sell 820 wheat back at
  $36 per unit. The field spends $7k to $9k. We are round tripping wheat at a loss.
- We sell 233 fertilizer per game against the field's 1,244 to 1,900.
- We hire 5 hands per day against the field's 12. Twelve hands cost $376 per day
  in total, which is noise against a six figure bank.

## Design

### Decision

Replace the tape with a state driven policy agent. A tape cannot react to shop
draws, and the entire hinge payoff is draw dependent (the carrot pool ranges from
$0 to $96k in the measured games depending on whether pet cafes unlock).

### Architecture

Single stdlib only `main.py`, assembled from five units with clean seams. Each is
testable against a synthetic observation without running a game.

| Unit | Responsibility | Depends on |
| --- | --- | --- |
| `World` | Parse the observation into typed views: tiles, plants, animals, units and positions, shed, seeds, market, unlocked shops, money | observation only |
| `Economy` | 1.32.7 price function including `hinge`; `drain_rate(item)` from `unlocked_shops`; `walk_revenue(item, qty)`; `marginal_price(item, lead_days)` | `World` |
| `Planner` | Score every candidate crop and animal by expected revenue per tile day at live prices; allocate tiles; decide purchases | `World`, `Economy` |
| `JobBoard` and `Scheduler` | Enumerate pending unit jobs with a value and a target tile; assign the farmer and hands greedily by value divided by travel time; step units toward targets | `World`, `Planner` |
| `Market` | Emit the order list (HIRE, BUY_SEED, BUY_ANIMAL, BUY_LAND, BUY_PRODUCT, SELL), capped at 10 orders per turn | `World`, `Economy`, `Planner` |

`main.py` is the assembly and the observation adapter. No recorded tape anywhere.

### Mechanics the design must respect

Confirmed against `kaggriculture.py` in 1.32.7:

- `FEED` consumes one wheat from the **acting unit's own inventory**, not the shed.
  Feeding hands must `PICKUP` wheat from the shed first. This is a real labour cost.
- Harvested goods land in the acting unit's inventory. They reach the shed only via
  `PLACE` while standing on a shed access tile, or at the end of day drop.
- `SELL` draws only from the shed, so sells trade the previous day's harvest unless
  a unit explicitly runs produce to the shed mid day.
- Shed capacity is 100 non seed items. End of day overflow is **discarded**.
- `BUILD_COOP` and `BUILD_PASTURE` are free and instant on an empty tile.
- `FERTILIZE` sets `fertilized_until_day = day + 2` and consumes one fertilizer from
  unit inventory. The bonus applies only on days the plant is also watered.
- Animal care: `pending_care_bonus` increments only on days the animal was both fed
  and cared for, and pays out on the next scheduled production if the animal is fed
  that day. Goose `interval` is 1 day, so a goose banks at most one day of bonus and
  yields about 2 eggs per day. Cow `interval` is 2 (about 1.5 milk per day), sheep
  `interval` is 3 (about 1.33 wool per day).
- Only `WHEAT` and `FERTILIZER` can be bought back with `BUY_PRODUCT`.
- Shops unlock every 3 days up to 8 instances, **drawn with replacement**, so the
  same shop can unlock repeatedly and demand for one item can triple.
- Town center consumes 1 of every product except fertilizer every 24 steps. There is
  no day 10 or day 20 scaling in the shipped code, contrary to the bundled README.

### Value driven allocation

The Planner does not hold a fixed layout. Every time a tile frees up or a purchase
decision arises, it scores each candidate against live market state.

For a crop `c`:

```
units_per_cycle(c)   from CROPS table, plus watering bonus, doubled if fertilized
cycle_days(c)        plant to final harvest
lead_days(c)         plant to first yield
expected_depth(c)    depth_now + drain_rate(c) * lead_days - our_pipeline(c)
score(c) = units_per_cycle / cycle_days * market_price(c, I0 - expected_depth)
           - seed_cost(c) / cycle_days
```

`our_pipeline(c)` is the quantity we already have growing or held, so the planner
prices its own future supply and stops piling into a market it is about to flood.

For an animal `a`:

```
score(a) = units_per_day(a) * market_price(product, I0 - expected_depth)
           - wheat_cost_per_day
           - animal_cost / days_remaining
```

Consequences that fall out of the scoring rather than being hardcoded: sheep and
melon score near zero and get no tiles; geese score well while egg demand is deep;
carrot outscores everything on a short cycle when pet cafes unlock. If a draw makes
carrot worthless (no pet cafe, no farmers market) the planner spends those tiles on
whatever does score, without any special case.

Baseline allocation the scoring is expected to produce in a median draw, stated
here as a sanity target rather than as a constant: about 10 cow pastures, 6 goose
coops, 20 rotating carrot, 12 tomato, 20 strawberry, 12 wheat grown for feed. Buy
all three land parcels for $7,000; the field skips the $4,000 parcel.

### Market policy

The governing rule for every item: **sell at the rate the town drains it, so the
price stays at its scarcity peak.** `drain_rate` is exact, not estimated, because
`unlocked_shops` is fully observable.

Sell quantity for item `i` on a given turn:

```
keep(i)      = drain_rate(i) * hold_horizon
sellable(i)  = max(0, depth_now(i) - keep(i))
qty(i)       = min(available(i), sellable(i))
bounded by     shed quantity, the 10 order per turn cap, and shed pressure
```

We sell the scarcity the town has already dug, but never more of it than the town
will restore over `hold_horizon`. This replaces any fixed schedule and is what
makes the agent responsive to price rather than to the clock. Two exceptions:
when the season is over the whole stock liquidates, and when nothing consumes an
item (fertilizer alone, since the town center consumes every other product) there
is no scarcity to preserve and the stock sells now.

**Corrected during implementation.** This section first specified "sell while
`market_price(i, inv_now + k) >= hold_value(i)`", which is degenerate: because
price is monotonically non-increasing in inventory and the town drain strictly
lowers future inventory, the future quote is always at least the current one, so
that rule sells nothing at all while any drain exists. Preserving a depth reserve
is what makes the policy trade continuously while holding the price near its peak.

`hold_horizon` is the single tunable of the sell policy, expressed in days of
future drain. It starts at 3 and is bounded by the days remaining in the season,
which is what collapses the policy into liquidation at the end of the game without
needing a separate endgame branch. It is the first parameter to sweep once ladder
feedback arrives.

Per item consequences:

- **Carrot, tomato, egg**: hold through the early game while the town digs, then
  sell at drain rate. Never sell into a shallow market.
- **Fertilizer**: no town demand at all, so it is a finite pool worth about $25,045
  before the price hits the $1 floor at +493 inventory, and it goes to whoever sells
  first. Sell hard and early while the price is high, stop when it approaches the
  floor, then **buy it back at the floor** to fertilize carrot and tomato. The field
  dumps 1,244 to 1,900 units into that market every game, so cheap fertilizer is
  reliably available.
- **Milk, strawberry**: drip at drain rate rather than dumping.
- **Wheat**: feed demand comes first. Sell only the surplus above the reserve needed
  to feed every animal for the remaining days. Buy wheat only when the price is
  below the cost of growing it, never on a schedule.
- **Endgame**: from about step 690, relax `hold_value` toward zero so held stock
  walks down the curve gradually instead of being dumped in one order.

Shed pressure is a hard override: when the shed approaches 100 items, sell the
lowest value surplus regardless of price, because end of day overflow is destroyed.

### Labour

Hire 12 hands per day once cash allows. Jobs are enumerated each turn with a value
and a target tile, then assigned greedily by value divided by travel distance. A
unit keeps its assignment until the job completes so units do not thrash between
targets.

Default job value order, subject to the same scoring pressure as everything else:
`CARE` and `FEED` on animals, `WATER` on fertilized plants, `HARVEST` at yield cap,
`WATER` on remaining plants, `COLLECT_FERTILIZER`, `PLANT`, `PICKUP` wheat for
feeders, `PLACE` produce at the shed, `DIG` weeds.

### Error handling

- Every action is validated against the tile state before emission, so an illegal
  action degrades to `PASS` rather than being silently dropped by the engine.
- Market orders are clamped to shed contents and to available money before emission.
- The order list is truncated to 10 with sells ranked by marginal revenue, so the
  most valuable orders survive the cap.
- Any unexpected observation shape falls through to a safe default action set. The
  agent must never raise, because a raised exception forfeits the episode.

### Testing

- Unit tests for `Economy`: our price function must match the engine's
  `market_price` exactly across all nine items and a range of inventories on both
  sides of the equilibrium, including the `hinge` knee.
- Unit tests for `drain_rate` against hand computed shop combinations.
- A full 720 step smoke game against the `pass` and `random` built in agents,
  asserting zero errors and zero illegal actions.
- Head to head against our shipped v6 and against v2, both seats, several seeds.
- Ship gate: beats v6 head to head and produces no errors.

## Ship path

1. Build the policy agent to the point where it plays a legal, non crashing 720 step
   game.
2. Verify it beats v6 head to head locally.
3. Submit. Both in play submissions sit at ~1425, so there is nothing to protect.
4. Pull our new ladder games, measure realized dollars per unit per item with
   `agent/revenue_attrib.py`, and tune the hold horizon and drain matching against
   real opponents rather than stale local tapes.

The reason for shipping before tuning is documented in HANDOFF: v6 was ranked first
in our local pool and scored worst on the ladder, because the local pool is made of
open loop tapes of a responsive field. Ladder games are the only trustworthy signal.

## Tooling added this session

| File | Purpose |
| --- | --- |
| `agent/pull_meta.py` | Pull the live leaderboard's top N teams' freshest replays; writes `replay/meta_manifest_<date>.json` |
| `agent/analyze_meta_v2.py` | Labour, land, basin, action mix, sell mix and end market depth per team game |
| `agent/revenue_attrib.py` | Exact per player per item revenue by money delta attribution |

## Open risks

- The goose call rests on the `interval 1` plus care bonus reading of the engine,
  not on observed games, because no one plays geese. The first local game will
  confirm or refute the roughly 2 eggs per day figure.
- Buying the third land parcel at $4,000 is a judgement the field disagrees with.
  It is cheap to revisit: the Planner buys land only when a scored tile allocation
  justifies it.
- If several strong teams adapt to 1.32.7 at the same time, the hinge pools get
  split. The drain matched sell rule degrades gracefully in that case because it
  reacts to observed depth, but the pool per player shrinks.
