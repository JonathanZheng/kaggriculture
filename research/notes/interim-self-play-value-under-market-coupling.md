---
title: 'Interim: self-play-value-under-market-coupling'
id: interim-self-play-value-under-market-coupling
tags:
- kaggriculture-agent-training-techniques-ab3404
- locus-self-play-value-under-market-coupling
created: '2026-08-06T17:40:42.193985Z'
updated: '2026-08-06T19:49:39.315064Z'
status: review
type: interim
tier: practitioner
content_type: article
deprecated: false
summary: 'Kaggriculture market coupling measured in the local sim (town drain 0.5-5.5T
  per resource vs T = one-5x5-field production; premium crops crash to  at +1T excess;
  ~100 units of player strawberry supply moved price 2-10%). Coupling is structural
  not adversarial: strong for premium crops (crash threshold ~= one player''s production),
  weak for staples, fully mediated by public cumulative inventory. Verdict: self-play
  pays only inside a diverse league (self-play + frozen checkpoints + hand-built crop-mix
  opponents); pure self-play overfits to the symmetric regime and mis-values premium
  crops (Orbit Wars 1st place regrets skipping league; Saheb documents self-play drift/cycling;
  AlphaStar league precedent; spinning-tops non-transitivity). Opponent modeling of
  hidden shed/seeds is wasted - public inventory + visible farm are sufficient statistics.'
---

# Interim: self-play value under market coupling

Locus: `self-play-value-under-market-coupling` — Given that the opponent enters the agent's world only through shared market prices (no direct conflict, hidden shed/seeds), does self-play and opponent-pool design actually pay, or does it overfit to self-created market regimes?

## 1. The coupling strength — measured, not assumed

The README's price function is `price(inv) = base ± amp·f(|inv − I0|)` with `amp = target·base/f(T)`, i.e. moving inventory by `T` units past `I0` shifts price by `target·base`. The whole two-player interaction flows through the cumulative market inventory — and **that inventory is public observation** (`market.inventory`), with price a deterministic monotone function of it. The opponent's effect on you is exactly and only its contribution to the cumulative flow.

### Town demand alone (both players idle) — measured in the local sim, seed 42

| Resource | Base | T | Town drain (season) | Drain in T | Town-only final price |
|---|---|---|---|---|---|
| WHEAT | 25 | 400 | 680 | 1.70T | $51 |
| CARROT | 35 | 450 | 482 | 1.07T | $42 |
| TOMATO | 60 | 200 | 410 | 2.05T | $109 |
| STRAWBERRY | 120 | 100 | 554 | 5.54T | $318 |
| MELON | 250 | 300 | 140 | 0.47T | $293 |
| EGG | 50 | 332 | 266 | 0.80T | $66 |
| MILK | 160 | 122 | 428 | 3.51T | $340 |
| WOOL | 200 | 105 | 392 | 3.73T | $251 |

Town demand alone drags every price 2–3× above base. It is the single largest flow component. But it is **not** the whole story: it is a deterministic, monotone, seed-varying but *opponent-independent* schedule. Its role is to set the baseline regime; the opponent's role is to perturb it.

### Player production vs. town demand — comparable magnitudes

Per README, `T` = production capacity of one 5×5 field over 24 days at optimal watering, no fertilizer. A full 10×10 board is 4 quadrants → ~4T per season ceiling (wheat ~1600, strawberry ~400, melon ~1200); a realistic mid-season 1–2 quadrants still yields hundreds of units of the farmed crop. Player supply is therefore the same order of magnitude as town drain (0.5–2T per player for staples, up to several T for premium crops).

### Measured marginal price impact (local sim, weak-farmer agents, seed 42)

| Scenario | Strawberry price | Wheat price |
|---|---|---|
| Town only | $318 | $51 |
| One weak farmer (~35–100 units sold) | $311 (−7) | $45 (−6) |
| Two weak farmers | $287 (−31) | $43 (−8) |

~100 units of player strawberry supply moves a $318 price by 2–10%. The shape functions then do the rest: **premium crops (strawberry, melon, milk, wool) have above-target > 1 and crash to the $1 floor at +1T excess** (P(I0+T)=$1 for all four; strawberry's crash threshold is ~100 units, melon ~300). One competent player produces 150–400+ units of a premium crop per quadrant per season. So:

- **Staples (wheat, carrot, egg): coupling is WEAK.** Glut-absorbing above-curves (log/sqrt, target 0.2–0.7) mean even a doubling of player supply moves prices a few dollars. Town demand is the dominant price driver.
- **Premium crops (strawberry, melon, milk, wool): coupling is STRONG.** Whether the price holds near $200–$300 or collapses to $1 is decided by whether *combined* player supply stays under the crash threshold — one opponent's crop-mix and volume decisions can flip your revenue from excellent to destroyed. This is a two-player Cournot competition with a sharp capacity limit, not a near-single-player economy.

Two structural facts temper the strength: (1) the price channel is monotone and fully observable — there is no bluffing, no hidden price signal, no information asymmetry about the past; (2) the interaction is symmetric (both players are price-takers into the same cumulative inventory). The strategic content is concentrated in two decisions: **which premium crops to farm (portfolio/cournot)** and **when to sell (a race — whoever sells before the cumulative supply crosses the threshold captures the high price)**.

Incidental measurement: two plausible hand-written "plant/water/harvest/sell" script farmers lost money against PASS (banks 676–2883 vs 3000 start) — naive scripts are unprofitable at this game, and the gap between scripted and strong play is large.

## 2. What self-play does — and the overfitting mechanism

Self-play's genuine values in this game: (i) it generates unlimited training signal for any learned policy (the only realistic source on a single Mac — ladder replays are ~1.85M (obs, action) pairs and shrink after rating filtering), and (ii) it exposes the policy to opponent-dependent price dynamics that no single-player formulation contains.

The failure mode is quantitative, not anecdotal. In pure self-play, both players play the same policy; the training distribution concentrates on the **symmetric regime** — and the symmetric regime under-samples exactly the payoff surface that matters most. Concretely: if the policy plays a crop mix that includes strawberries, the mirror opponent also plays strawberries, combined supply crosses the crash threshold, price = $1, and the value estimate for "farm strawberries" is depressed. The policy converges to the symmetric equilibrium mix — which is *not* the best response to a heterogeneous ladder where many opponents play fixed mixes (wheat-only bots, melon-only bots, weak bots that never sell). The optimum against a wheat-only opponent is to farm strawberries and collect $300/unit; a self-play-trained policy that learned "strawberries are bad" will not do this. Because the payoff has sharp discontinuities at crash thresholds (T ≈ 100–300 units), the regime bias is first-order, not a tuning detail.

Additionally, pure self-play has documented drift/cycling failure modes in the same competition family (see §3).

## 3. Evidence from the corpus

**Orbit Wars 2026 (same Kaggle sim generation, same host):**
- 1st place (Isaiah): 200M-param transformer, 15B steps pure self-play PPO (no league), 2400 B200-hours. **Explicit post-mortem regret**: "I would have… added league-play against past checkpoints to help prevent strategic cycles and self-overfitting, as a few other competitors have done to great effect." Also: matchmaking ratio (2p vs 4p) shifted after the deadline — the opponent pool is non-stationary by construction.
- Rank 13 (yijieyuan): self-play PPO **with a league** (80% self-play, 20% frozen-checkpoint pool, PFSP-weighted sampling, admission gate 70% win-rate over ≥1024 games, pool ≤30 members). Final model chosen by round-robin win-rate across a ~36-checkpoint pool (630 pairs × up to 512 games).
- Saheb (open-source): **directly documents "self-play drift / cycling that no reward knob touched"**, fixed only by "a ratcheted teacher-KL anchor + opponent league"; later retrains "drifted back into the spray Nash within ~2M steps" under pure self-play; and their single-opponent eval metric (Ajay) "saturates ~77–80% and is blind to what beats us" — the 0/32 wall vs Ender only showed against a stronger pool. Pure self-play *did* eventually work at 100M steps with critic-visible features, which is 1–2 orders of magnitude beyond a Mac's budget.

**Board-game literature:** AlphaZero/MuZero use pure self-play and need no league — but they are perfect-information, zero-sum, transitive-to-first-order games, the regime where the Hex scaling paper explicitly found "none of these [replay buffers, tournaments, leagues] were necessary." Kaggriculture is not that regime: it is general-sum (total bank is not zero-sum), has a shared resource (the market), and its strategy space has a non-transitive dimension (crop-mix cycles: strawberry beats wheat-only, melon beats strawberry, wheat-only beats melon under crash dynamics). **AlphaStar is the closer precedent**: pure self-play was insufficient; the league with exploiters was load-bearing, and PFSP outperformed FSP on every measure. OpenAI Five used a pool of past policies for the same reason. The spinning-tops paper (Czarnecki et al., fetched) proves long strategy cycles exist at mid transitive strength in real-world games and motivates population-based training.

**Evaluation under opponent effects:** Rowland et al. (1909.09849) formalize that rankings depend on which opponents you play and how many games per pair; Elo assumes transitivity and fails on cycles. yijieyuan's pool round-robin is the practitioner form of this. The ladder itself is the gold standard but noisy and non-stationary (Orbit Wars: "the rank never really converges").

## 4. Implications

(a) **Value of self-play:** Real, but conditional. As a *training-signal generator* it is indispensable for any learned policy; as a *policy-optimization regime* pure self-play systematically mis-values premium crops (symmetric-regime bias) and risks drift/cycling. It pays only as one component of a diverse opponent pool.

(b) **Right opponent pool:** A league, in the AlphaStar/yijieyuan sense: current policy + frozen checkpoints (anti-cycling, anti-forgetting) + **hand-designed behavioral opponents spanning crop-mix diversity** (wheat-only, carrot-heavy, strawberry-flood, melon-only, balanced, passive) — the fixed-mix bots are essential because the ladder itself is populated by heterogeneous fixed-mix strategies, and the crash thresholds make mix diversity the load-bearing axis of the payoff surface. For evaluation, never a single opponent (saturation/blindness, per Saheb) and never self-play only: fixed diverse pool, round-robin win-rate, seed-paired games, both seats.

(c) **Opponent modeling of hidden shed/seeds:** Wasted effort as a modeling task. The market inventory is a public sufficient statistic for price; the visible farm (crop ages, animal structures, hand count, quadrants, money) is a sufficient statistic for near-term opponent supply (mature premium crops → imminent harvest → imminent sale). The hidden shed/seeds add only a short-horizon dump-timing lead indicator worth a few percent. The winning move is not a POMDP belief state over the shed — it is (i) a portfolio/cournot rule conditioned on the opponent's *visible* farm, and (ii) sell timing against the visible supply + crash thresholds. An agent with the perfect forward model can roll out the opponent's visible farm under a nominal policy and get essentially all the coupling value.

## Committed position

**Self-play pays only as a component of a diverse league (self-play + frozen checkpoints + hand-built crop-mix opponents); pure self-play overfits to the symmetric market regime and is actively harmful for premium-crop valuation; opponent modeling of the hidden shed/seeds is wasted effort.** The market coupling is real but *structural rather than adversarial*: it is strong for premium crops (crash threshold ≈ one player's production), weak for staples (town demand dominates), fully mediated by a public monotone price, and concentrated in crop-mix choice and sell timing. The opponent-pool design — for training the pool, and for evaluation a fixed diverse pool with seed-paired games — matters more than any opponent-state modeling.

**Confidence: medium-high.** High on the mechanism: the coupling arithmetic is direct (town drain 0.5–5.5T per resource measured in the local sim; crash thresholds ≈ 100–300 units; player production comparable; marginal price impact 2–10% per ~100 units measured). Medium on the empirical magnitude: the Kaggriculture ladder is live, and the corpus's competition-grade evidence (Orbit Wars) is from a direct-conflict game where the league lesson was learned the hard way; the economic-simulation channel is untested at this level of rigor.

**What would change my mind:**
1. Ladder evidence (episodes dataset / live play) that top Kaggriculture agents trained pure-self-play without a league and still dominate heterogeneous opponents — would weaken the symmetric-regime overfitting claim.
2. Analysis of the episodes dataset showing ladder crop mixes cluster tightly (all top bots farm ~the same mix) — would shrink the regime-bias concern; *diverse* mixes would confirm it.
3. A measured result that a strong policy's optimal mix is near-invariant to opponent mix (e.g., a tuned heuristic holds ≥55% vs every behavioral opponent with one fixed mix) — would demote opponent-pool design to a minor lever.
