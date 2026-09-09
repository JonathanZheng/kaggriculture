# v14 Loss Analysis + Meta Review (2026-09-06)

Goal: understand why the v14 loses ladder games, review the game + our gameplan,
survey the current top notebooks, and produce the gap-fill plan for v15-v2.

## 1. Current ladder context

- Top-20 leaderboard: **2,780-3,060** (keiz 3060.1, Jesse Bullard 2976.4, Andrey
  Tikhomirov 2931.7, ...). Scores have inflated ~2× since mid-August.
- Our ladder: v9 2460.6 (2026-08-15) is still our all-time best; v12 1784.7;
  v13 1721.2; v14 1502.0 / resubmit 1535.4 (2026-09-05).
- Top public notebooks sampled: salemali7 "2900+" (HarvestForge-X), boatlee
  "84/84 V14 Clone Preemption" + "V16-RC5 Premium Market Lead", kaitofukami
  "v48 Fast Routes" (40/40 frozen-panel), pilkwang "Structured Economic Policy
  v5" (closed-loop fork of kaitofukami v58), yhay81 "Three-Day Shop Router".

## 2. Replay analysis — 3 recent v14 losses, per-unit market accounting

Exact per-unit lockstep simulation of the shared market (env pricing) for:
105827242 (Himanshu Kumar -30,140), 105778026 (Alex Paul -15,615),
105736104 (Wolf of Wheat Street -10,304). Same signatures in all three.

| game | our market P&L | our wheat churn (buy/sell) | opp market P&L | opp wheat (buy/sell) |
|---|---|---|---|---|
| 105827242 | +56.8k | 1,918 / 2,106 | +101.4k | 172 / 315 |
| 105778026 | +56.7k | 1,963 / 2,004 | +151.5k | 90 / 342 |
| 105736104 | +61.3k | 2,041 / 2,082 | +123.0k | 124 / 327 |

Also: our hires cost 6.3-8.3k vs their 5.1-6.0k; our milk sold at avg **4.1**
(335u) vs their **28.8** (239u); our first milk sell day 12 @99 vs their day 8
@154. WOOL is fine for both (~160-200 all game). Our production volumes are
actually equal or better than the winners (strawberries 428 vs 249, milk 335
vs 239, fertilizer 397 vs 357) — we are NOT behind on production.

## 3. Why we lose (ranked)

1. **The wheat MM churn is the #1 gap (~-35 to -45k/game).** 2,000 buys + 2,000
   sells of wheat at avg ~45, in ~40-unit blocks. The env executes every order
   per-unit at the *current* inventory price, so big blocks pay heavy
   intra-turn slippage: buys ratchet the price up under themselves, sells
   ratchet it down. The round-trip nets ~zero but pays ~35-45k of slippage
   vs the winners' small flips (buy 90-172 cheap, sell 315-342 at peaks).
   It also keeps us cash-starved (bank 14-8k mid-game vs their 14-24k),
   delaying reinvestment.
2. **Premium sells land late into gluts (~-8k+).** The tape sells milk on
   fixed steps; by day 12-14 both farms' milk dumps have floored the price at
   1. The winners sell production at the first high-price window (day 6-9)
   and ride town-demand steps. Same pattern visible on strawberries.
3. **We sell 397 fertilizer collected free from the town, and fertilize ~2
   tiles.** The winners fertilize 10-15 times (2× yield on watered days) AND
   still sell 357 surplus fertilizer. We throw away the yield doubling and
   keep the cash equivalent.
4. **Small leaks:** over-hiring (+2-3k), dead endgame shed stock (24 carrots,
   2 strawberries, 2 milk), only 2 land expansions (same as winners — fine).

Note the earlier "wheat MM" narrative is confirmed but the magnitude is worse
than estimated: the flood's cost is intra-turn slippage + cash starvation, not
just the buy-side spread. The F5P gate-40 removes the bad buys but keeps the
sell-side churn and does nothing for the timing/production gaps — hence v15
still loses to the v14.

## 4. How the game actually works (recheck of mechanics)

- 30 days × 24 steps. Bank at step 720 wins. Money only grows via SELLs.
- **Crops:** WHEAT (10, 2d), CARROT (20, 2d), TOMATO (50, ongoing 8d+1d),
  STRAWBERRY (100, ongoing 10d+2d, max 4 events), MELON (80, 10d, max 6).
  Watered daily or the tile becomes WEED after 2 unwatered days.
  Fertilized+watered day produces **2 yield** instead of 1. Ongoing crops can
  stack up to 8/plant with fertilizer.
- **Animals:** GOOSE 300 (eggs 4d+1d), COW 400 (milk 8d+2d), SHEEP 500 (wool
  6d+3d). Unfed 2 days → escapes. Fed+cared production day gives +1 bonus.
- **Market:** shared inventory per product, price = base + amp·shape(inv-I0),
  floor 1. Orders execute per-unit lockstep across BOTH players at quoted
  current-inventory prices (post-buy inventory for buys) → big orders pay
  slippage; a same-turn buy/sell round-trip nets exactly zero.
- **Town demand:** every 4 steps each unlocked shop consumes 1 (2 if sole
  product); every 24 steps the center consumes 1 of each non-FERT product.
  Prices recover through demand; selling into demand steps gets the best price.
- **Fertilizer spawns free** at the town every 2 days (COLLECT_FERTILIZER);
  it's both the yield-doubler and a sellable product (base 100).
- **Hands:** hire cost = fib(1,1,2,3,5,8,...) per day per farm.
- **Land:** NE 1k, SW 2k, SE 4k. Shed capacity 100 (blocks big buys when full).

## 5. What the current top meta does (notebook survey)

- **HarvestForge-X (2900+)**: 4 sheep early → 8 cows, 3 land expansions,
  wheat/strawberry/melon rotation, ~50 fertilizer bought+applied, ~300
  fertilizer surplus sold, small-lot wheat flips (buy 1-7 at low, sell 10-50
  at peaks), premium sells timed to the first high-price window, weed-repair
  + worker-count adaptive recovery around the tape.
- **boatlee V16-RC5 "premium market lead"**: when the next step has no town
  demand for an item and the shed holds stock, move part of the next sell
  one step EARLIER — captures the higher price before the opponent's sells.
  **boatlee 84/84**: near-clone preemption (shift/repay controller when the
  opponent resembles your own agent) + replay clustering.
- **pilkwang v5** (fork of kaitofukami v58, 238/238 known streams): explicit
  verdict that fixed schedules have "reached their shelf life" — the field is
  closed-loop agents branching on public state (market inventory, shops, farm
  tiles) and tuned to beat every known fixed stream.
- **kaitofukami v48**: frozen-action panels still 40/40 vs the first-20
  opponents but only 39/46 vs the current top-10 holdout (worst -26,535) —
  the fixed-backbone approach is decaying against the live field.

## 6. Gap-fill plan — v15-v2 ("smart market layer" on the v43 backbone)

The production tape is NOT the problem (volumes are equal or better than the
winners). The gaps are all in the market layer. v15-v2 keeps the v43/v15-F5P
production backbone and replaces the market layer:

1. **Kill the wheat churn.** No round-trip MM. Buy wheat only for feed deficit
   when price ≤ 38-40, small lots (≤ 10/step, ideally at demand steps so we
   don't move the price). Sell wheat only at scarcity peaks (≥ 48-52) in
   lots ≤ 10.
2. **Timed premium sells.** Track each product's price vs its base: sell
   milk/wool/melons/strawberries as soon as production lands while price is
   still ≥ ~85-90% of base, in small lots; prefer town-demand steps (step%4==0
   for the item's shops, step%24==0 for all). Front-run: if the next tape
   step has a scheduled sell of item X and the current step has no demand for
   X, move up to the planned quantity one step earlier when price > threshold.
3. **Fertilizer dual use.** Buy ~40-60 fertilizer early (~95-100/unit) and
   apply to watered premium crops (2× yield) while still selling the collected
   surplus like the winners.
4. **Discipline leaks.** Cap hires at the winner level (~5-6k), liquidate the
   shed by day 28, buy land on the same schedule as the tape.
5. **Evaluate against v43/v13/v14 + the 4 clones**, then ladder-submit. The
   local v14 matchup should flip: the v14's own churn costs it 35-45k of
   slippage per game once we stop churning, and our timed sells out-earn its
   fixed late sells.
