---
title: 'Interim: search-under-one-second'
id: interim-search-under-one-second
tags:
- kaggriculture-agent-training-techniques-ab3404
- locus-search-under-one-second
created: '2026-08-06T17:43:12.687433Z'
updated: '2026-08-06T19:43:03.788311Z'
status: review
type: interim
tier: practitioner
content_type: article
deprecated: false
summary: 'Committed: day-granular rollout planning over macro day-plans (scripted
  day-executor + candidate generator evaluated by exact 24-step rest-of-day rollouts
  at ~13ms each in the stock env, scored by bank + inventory + terminal value V) with
  the market slice solved exactly as a per-resource DP against the known price function
  under opponent-sales scenarios; per-turn vanilla MCTS and raw-action RHEA rejected
  on measured budget math (1s buys only ~50-66 depth-24 sims vs effective per-turn
  branching ~10-100, measured 6 state-changing actions of a 57-action vocab); MuZero-style
  learned models rejected (perfect model exists, 64-TPU compute footnotes infeasible);
  beam-over-macros (needs a >=3-5x lean sim) and learned V are the upgrade paths.
  Primary measurements included: raw env step 0.54-0.63ms (~1,600-1,850 steps/s),
  deepcopy root +0.18ms, 24-step day 13.0ms (~75 rollouts/s), in-episode determinism
  of state copies verified.'
---

# Interim: search-under-one-second

## Scope

Commit to a planner family for Kaggriculture under a hard 1-second per-turn budget, given a perfect deterministic local forward model. Which wins: per-turn MCTS variants, rolling-horizon/evolutionary planners (RHEA), flat Monte Carlo rollouts, or hybrid search + learned value — and at what granularity (per turn vs. per day)?

This note adds primary measurements (the simulator is local): forward-model step cost, state-copy cost, day-rollout cost, effective per-turn branching factor, and in-episode determinism of state copies. These replace speculation: the binding quantity is forward-model-call cost under 1 s.

## Primary measurements (this Mac, Apple Silicon, stock kaggle_environments)

| Quantity | Measured | Method |
|---|---|---|
| Raw env step, no agent fn | 0.63 ms (1,587 steps/s) | 719× `env.step(raw actions)` |
| Raw step + `deepcopy(env.state)` per step (rollout roots) | 0.81 ms (1,238 steps/s) | same + deepcopy |
| Mid-game busy step (5 market orders, tile ops, both agents as fns) | 0.54 ms (1,853 steps/s) | day 10, 200 steps |
| One rest-of-day rollout (24 steps) | 13.0–13.2 ms | → ~75–76 rollouts/s |
| Full-season rollout (720 turns) | ~0.4–0.6 s | → ~1.7–2.5 rollouts/s |
| Full episode w/ agent functions | 947 steps/s | rich-vs-random (matches sibling locus ~955) |
| In-episode determinism | Exact | `deepcopy(env)` mid-episode, diverge actions, both branches identical over 24 steps (internal RNG copied) |

Working budget: a 1 s turn buys **~1,200–1,600 forward steps** (~1,000–1,400 with per-rollout root copies). The ladder runtime is 1.6 vCPU — derate ~2× to a safe design budget of **~600–800 steps, ~30–50 day-rollouts/s, with a 0.7–0.8 s planner cap** and a scripted fallback (a timeout is worse than a suboptimal action).

## Action-space structure and effective branching factor

Compound per-turn action: 1 farmer op + up to ~4–5 hired hands (one op each) + up to 10 ordered market orders. From a 57-action farmer vocabulary at a day-5 state (shed-adjacent empty tile), only **6 actions changed state** (4 moves + 2 builds). With plants/animals underfoot, tile ops (WATER/HARVEST/FERTILIZE/FEED/CARE/COLLECT/DIG/PLANT) add ~5–8. Per-unit meaningful branching: **~6–15**; per turn with hands: **~10^1–10^2**, plus a market slice of ~10^1–10^2 meaningful ordered-order combinations. This is NOT the 10^50 regime the MCTS survey flags for StarCraft — per-turn branching is small.

The binding constraint is instead **depth × cost**: 720 turns deep, and a 24-turn day at 13 ms means a depth-24 tree node costs 13 ms to reach a leaf. Per-turn tree search at 1,200–1,600 steps gets ~50–66 depth-24 simulations — statistically empty against even 10–100 branching. The classic MCTS cure (action abstraction, per Świechowski et al.'s survey) is mandatory, but the right abstraction is structural, not merely legal-action bundling.

Key structural facts driving granularity:

- **The day (24 turns) is the natural decision horizon.** Hands are hired per day via market orders and disappear at end of day; end-of-day inventory drops to the shed; watering/feeding is a per-day cadence; the morning market basket (hires, seed purchases, land purchases, build orders) is where strategy lives.
- **The market slice is exactly solvable, not searchable.** Prices are a known deterministic function `price(inv)` of inventory (per `MARKET_PARAMS` in the env source); town consumption follows a fixed within-episode schedule (shops unlock every 3 days — random across episodes but revealed and reproducible in-episode); opponent coupling enters ONLY through inventory shifts. Given a production forecast + opponent-sales scenarios, the revenue-maximizing sell schedule per resource is a tiny DP over days (compute per-resource marginal price impact: wheat above-I0 log/0.20 ≈ flat — sell greedily; melon above sq/3.60, strawberry linear/1.60, milk/wool ≥1.60 — flood carefully into demand windows). Decouple: search the farm plan, optimize the market.
- **Mid-episode the future is exactly reproducible.** `deepcopy(env)` preserves the internal RNG (weed spawns, shop unlocks, tie-breaks) — verified: two copies diverging and reconverging on identical actions stay identical. The "perfect forward model" is real and cheap; stochastic sampling within a rollout is pure waste.

## Budget math per planner family (per 1 s turn, derated design budget ~600–800 steps)

| Family | What 1 s buys | Verdict |
|---|---|---|
| Vanilla MCTS per turn, raw actions | ~50–66 depth-24 sims vs branching 10–100 | **Reject.** Depth ≤1–2 effective; deterministic model makes sampling redundant. |
| MCTS with action abstraction (O-MCTS/macro) per turn | same sims, wider coverage | Marginal; still re-plans at turn granularity, wasting budget on movement micro-actions. |
| RHEA per turn, raw action sequences | ~4 generations (P=20, L=20) per turn, shift-buffer amortized | **Reject as primary.** Wastes calls on movement; config-fragile (Gaina et al. 2020: random search beat tuned RHEA in several GVGAI games; NTBEA tuning took 43h–6d/game). |
| RHEA over macro day-plans | viable | Accept as an alternative within the recommended family. |
| Flat MC over scripted day-plan candidates (candidate generator + exact day rollout + terminal value) | ~30–50 candidate day-plans/s (13 ms each) | **Accept — core engine.** Fits 1 s with ~5× headroom. |
| Beam search over macro day-plans (state-changing actions only) | B×branch×24 expansions: B≈5–10 fits stock env; B≈30–60 with a lean sim | **Accept — upgrade path.** |
| Full-season rollout planning | ~1–2/s | Evaluation-only, not per-turn planning. |
| MuZero-style learned model + MCTS | — | **Reject.** A learned model is pointless when the exact simulator exists (MuZero's entire premise is unknown dynamics); compute footnote (64 TPUs × hours–days per game) is infeasible on one Mac anyway. Only the learned-value idea transfers. |
| Learned terminal value V(state) feeding the search | small MLP, trainable offline | **Accept as final-phase upgrade**, only if it beats the analytic V under the evaluation protocol. |

## What the corpus says (families ranked by evidence)

- **Search beats vanilla MCTS at equal forward-model budgets.** RHEA "shown to outperform MCTS in multiple games" (Gaina et al. 2020); GVGAI competition history: OLETS (open-loop expectimax tree search, not vanilla MCTS) won 2014, and YOLOBOT — a **hyper-heuristic portfolio** — dominated 2015–2018 (Perez-Liebana et al. 2018). No winner used vanilla MCTS.
- **Commercial/constrained practice is scripted.** The MCTS survey states shipped real-time games use behaviour trees/GOAP/utility AI because production budgets give "a fraction of the computational power of a single consumer machine" (Świechowski et al. 2021). Practitioner: AdamSlay's zero-ML rule-based GOAP agent placed 23rd/637 (top 4%) in Lux AI S2 (2023). Adversarial: Santa 2025 postmortem — RL "getting crushed" by classic metaheuristics + engineered fast kernels in a constrained Kaggle comp. A current Kaggriculture competitor repo (alpeshkumar9) already exploits the market coupling with opponent-telemetry heuristics (avoid opponent gluts, undercut before opponent matures) — heuristics, not RL.
- **Deterministic resource-scheduling search with abstractions works in real time.** Churchill & Buro's StarCraft build-order optimizer: depth-first branch & bound + income-rate abstractions + fast-forwarding, beating professional players' build orders in real time. Kaggriculture's farm-work scheduling is structurally the same problem (concurrent resource actions, makespan-ish objective), plus a solvable market overlay.
- **Learned-model search doesn't transfer.** MuZero/AlphaZero compute footnotes (64 TPUs, 24h+ per game) are evidence about the method, not about feasibility on one Mac.

## Committed position

**Recommended family: day-granular rollout planning over macro-actions with a scripted executor — "plan the remaining day each morning, optimize the market exactly, execute deterministically."** Concretely: (1) a scripted day-executor (chore engine) that compiles a day-plan into turn-level commands (BFS pathfinding on the 10×10 board; water/feed cadence; harvest at peak; end-of-day shed drops); (2) each morning (and after price/shop shocks), search over day-plan decisions — plant baskets per tile, hands hired, land/build buys, sell schedule — with a candidate generator producing ~15–50 diverse plans, evaluated by exact rest-of-day rollouts in the stock env (13 ms each; 30–75/s) scored by `bank + harvestable inventory × current price + V(terminal state)`, where V is an analytic season-tail estimate (expected remaining crop/animal income under forecast prices), later upgradeable to a small learned net; (3) the market slice solved as a per-resource DP against the exact price function with opponent-sales scenarios (their farm and money are visible; shed/seeds hidden; coupling is price-only), re-optimized each turn at microsecond cost; (4) opponent sales modeled as a fixed-policy emulation from the visible farm state plus replay-data priors, with worst/median/best scenarios for premium goods (above-target ≥ 1.6) where flooding matters; (5) fail-safe: hard 0.7–0.8 s planner cap with immediate fallback to the scripted executor's action. Rejected: per-turn vanilla MCTS (budget buys ≤ ~66 depth-24 sims vs branching 10–100 — empty search), per-turn raw-action RHEA (budget wastes on micro-actions, config-fragile), MuZero-style learned models (perfect model exists; compute infeasible), full-season planning per turn (~2 rollouts/s). Beam search (B≈5–10 stock, B≈30–60 with a lean sim) and RHEA-over-day-plans are the in-family alternatives to the flat candidate generator; pick by the evaluation protocol below, not by prior. If a lean simulator (our-farm-only + price arithmetic, stripping opponent/observation machinery) measures ≥3–5× faster than stock, adopt beam with 2-day lookahead — this is the highest-value engineering bet in the whole plan.

**Calibration: medium-high confidence.** High: not-per-turn-MCTS (budget math is arithmetic, not taste; corroborated by GVGAI history and the deterministic model making sampling pointless). Medium-high: day-granularity + market decoupling (structural facts about the game, but the exact split between scripted generator vs. beam vs. RHEA-in-family is a measurement question). Medium: the candidate-generator ceiling — it caps at the generator's imagination; the upgrade path (beam/lean sim) exists precisely because of that.

**What would change my mind:**
1. A lean sim measuring ≥5× faster than stock env, validated exact against the env on 1,000+ random episodes → full beam search (B≥30) with multi-day lookahead becomes the primary, not the upgrade.
2. Measured price impact of sales on the goods we actually produce < ~1–2% (true for wheat/carrot staples; false for melon/milk/wool/strawberry — so unlikely globally) → market optimization collapses to greedy sell-all, the game reduces to pure production scheduling, and the planner should shift to Churchill–Buro-style branch-and-bound over build orders.
3. A trained reactive policy (BC/PPO, tiny net, <10 ms/turn) beating rollout-evaluated candidates in ladder-style evaluation → the learned head replaces search at execution; search+model normally wins with a perfect model, but this is testable and cheap to check.
4. Ladder 1.6-vCPU runtime ≥3× slower than this Mac → candidate budget drops to ~10/s; the planner degrades to the CMA-ES-tuned scripted policy alone (sibling locus), with rollout evaluation used only at morning decision turns.

**Evaluation protocol note (bridging to the report):** compare planner variants under the sibling locus's committed fitness protocol — fixed seed-scenario pools (PEGASUS-style common random numbers: k=8–16 seeds × 2–4 fixed diverse opponents for development, k≥64 fresh seeds for champion selection), deterministic per pool, so a 1–2% mean-score difference is detectable; never trust single ladder episodes (noisy two-player, 5 submissions/day cap); reserve ladder submissions for confirmation of locally-validated champions.
