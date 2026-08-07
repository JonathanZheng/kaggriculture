---
title: 'Interim: blackbox-optimizer-and-fitness'
id: interim-blackbox-optimizer-and-fitness
tags:
- kaggriculture-agent-training-techniques-ab3404
- locus-blackbox-optimizer-and-fitness
created: '2026-08-06T17:39:13.283481Z'
updated: '2026-08-06T19:43:03.781367Z'
status: review
type: interim
tier: practitioner
content_type: article
deprecated: false
summary: 'Committed: CMA-ES (pycma, lambda 16-24, warm-started from handcrafted baseline,
  restarts) is the optimizer for the 10-50 parameter heuristic Kaggriculture policy;
  fitness must be PEGASUS-style frozen common-random-number scenario pool (k=8-16
  seeds x 2-4 fixed diverse opponents for search, k=32-64 fresh pool for validation,
  k>=64 fresh for champion selection, fitness = mean raw score, deterministic given
  pool); rolling-horizon proxies and PBT are not load-bearing; BayesOpt relegated
  to final-polish niche; OpenAI-ES irrelevant below ~16 cores. Budget math at ~1.3
  eps/s: 15k-30k candidate evals/day, a full search is a 1-2 day job dominated by
  engineering not episode throughput.'
---

# Interim: blackbox-optimizer-and-fitness

## Scope

Commit to one black-box optimizer + fitness protocol for tuning a ~10-50 parameter heuristic Kaggriculture policy whose fitness is a noisy 720-turn two-player episode outcome, given: a perfect deterministic local simulator (seed-deterministic), ~955 env steps/s measured throughput (~1.3 episodes/s, order of magnitude), a single Apple Silicon Mac, and a 5-submission/day evaluation limit. Evidence: 8 corpus notes read in full plus 2 fetched sources (PEGASUS, Evo-Sparrow full text).

## Evidence base

| Note | What it establishes |
|---|---|
| [[160400772-the-cma-evolution-strategy-a-tutorial]] | CMA-ES: population size free (λ=9 works); small λ converges faster, large λ avoids local optima; convergence rate per f-evaluation roughly independent of λ; **only the ranking of fitness values matters (invariance to order-preserving transforms)**; designed for non-convex, rugged, noisy, non-separable landscapes; **step-size control degrades on very noisy objective functions**; covariance adaptation = quasi-Newton-like conditioning. |
| [[170303864-evolution-strategies-as-a-scalable-alternative-to-reinforcement-learni]] | OpenAI-ES/NES: parallelizes to 1000+ workers via common random numbers (communication trick); antithetic sampling and **rank-based fitness shaping** are standard variance-reduction tools; ES gradient variance is independent of horizon T (vs. ~linear in T for policy gradients); **CMA-ES called out as "extremely successful in low to medium dimension"**; ES sample efficiency ~3-10x worse than A3C but ~3x cheaper per episode (no backprop); ES variance scales poorly with parameter dimension. |
| [[12062944-practical-bayesian-optimization-of-machine-learning-algorithms]] | BayesOpt (GP + EI, Matern 5/2 ARD): designed for **expensive** function evaluations (minutes-hours); GP inference cubic in N; parallel acquisition is a research contribution (MC fantasies), i.e. non-trivial. |
| [[171109846-population-based-training-of-neural-networks]] | PBT: asynchronous population + exploit/explore on **hyperparameters during training**; requires a `step()` that improves parameters between evaluations; wall-clock no worse than a single training run; aimed at non-stationary training (RL hyperparameter schedules). |
| [[250807522-evolutionary-optimization-of-deep-learning-agents-for-sparrow-mahjong]] (fetched full PDF) | **Closest published analog.** CMA-ES optimized a 34,000-param LSTM policy for a stochastic, partially observable game: λ=35, 50 generations, **200 games per candidate vs. two fixed rule-based opponents**, 350k games total; ≈ PPO at equal game budget (win 22.80% vs 22.62%, χ² p=0.0001; score diff n.s.) with **2.6x less wall-clock** (40 min vs 107 min) via parallel candidate evaluation; fitness rises fast in gens 1-20, stabilizes ~40; final validation on 1,000,000 games. No CRN used — 200 games/candidate was their noise control. |
| [[260315297-evolutionary-transfer-learning-for-dragonchess]] | CMA-ES adapted Stockfish heuristic evaluation weights to a structurally new game ("significantly improved" performance) — evidence CMA-ES tunes heuristic evaluation functions in game domains. |
| [[200305012-retrospective-analysis-of-the-2019-minerl-competition-on-sample-effici]] | Competition retrospective: sample efficiency is the binding constraint; winners combined IL/RL. Weak relevance here (abstract only). |
| [[using-common-random-numbers-for-simulation-based-planning-with-rollouts]] | CRN theory for comparing policies: full-dependence estimator XD (all candidates on same seeds) **wins in practice** (Ludo, FTVAF experiments) though a rare negative-covariance pathology exists; depth-dependent XDD provably ≤ independent variance; **CRN gains are largest when the number of simulations is small**; CRN = seed as function of (state, action, time, simulation index), policy index excluded from seed. |
| [[pegasus-a-policy-search-method-for-large-mdps-and-pomdps]] (fetched full PDF) | PEGASUS: any MDP/POMDP with a **deterministic simulative model** (exposed RNG interface — true of any seedable simulator) transforms into deterministic transitions; policy value over a fixed scenario set becomes a **deterministic function**; sample complexity polynomial in horizon (not exponential), O(d/ε²) in policy-class VC dimension; empirical success on continuous bicycle control. This is the theoretical justification for CRN-based fitness in policy search. |
| [[191009259-bayesian-optimization-allowing-for-common-random-numbers]] | Research-grade BayesOpt that jointly models per-seed outputs + average (Knowledge Gradient for CRN) — the strongest BayesOpt option IF evaluations become expensive. |
| [[pdf-document-6]] | Santa 2015 (static optimization) 1st place used simulated annealing + C++ multithreading, ~10 days. Context: metaheuristics win Kaggle optimization when well-engineered; but noiseless static objective, not a policy-vs-policy game. |

## Synthesis

### 1. Optimizer choice: CMA-ES (pycma, defaults + noise-aware λ), primary

Reasons, in descending weight:

1. **Dimension regime.** 10-50 parameters is exactly where CMA-ES lives ("extremely successful in low to medium dimension" — the OpenAI-ES paper's own words). OpenAI-ES/NES's headline advantage is linear scaling to 1000+ workers; a Mac has ~8-10 cores. Its variance scales poorly with dimension; it buys nothing here.
2. **Ranking-only selection.** CMA-ES depends only on the order of fitness values, making it naturally robust to residual fitness noise and to any monotone rescaling of the score. Evo-Sparrow (the closest published analog: stochastic, partially observable game, high-variance rewards) got PPO-parity at equal game budget and better wall-clock, with a plain CMA-ES.
3. **Batch parallelism matches the hardware.** Candidate evaluation dominates cost; CMA-ES evaluates λ candidates per generation — trivially parallelized over the Mac's cores (Evo-Sparrow: 2.6x wall-clock speedup from this alone). No actor/learner plumbing.
4. **BayesOpt loses the cost race.** Its value proposition is few, expensive evaluations. Here an evaluation (a 16-episode candidate batch) costs ~1-2 s of wall time; GP overhead (cubic in N, sequential acquisition) and 10-50 dims are both uncomfortable. Relegated to a niche: final-pool champion selection if eval costs blow up.
5. **PBT is the wrong family for static policy search.** PBT requires a `step()` that improves parameters between evals — it exists to tune hyperparameters of a *training run* under non-stationary fitness. A heuristic policy has no training step; PBT degenerates to an ES with no advantage. It belongs to the RL-family step, not here.
6. **Grid/random:** keep only as a 1-day sanity baseline and to calibrate the noise floor; at n=10-50 they are dominated.

Settings: λ = max(4+3·ln n, 16) (≈16-24 at n=10-50; Evo-Sparrow ran λ=35 at n=34k, but convergence rate per evaluation is ~λ-independent, so smaller is fine); initialize the mean at the handcrafted baseline parameterization (warm start, not random); σ₀ per-parameter from plausible ranges (e.g., 20-40% of each parameter's scale); 3-5 independent restarts or BIPOP-CMA-ES; pycma defaults for everything else. Optional: mirrored sampling (antithetic) — cheap and standard.

### 2. Fitness design: PEGASUS-style frozen CRN scenario pool — load-bearing

The deterministic-simulator property is the whole game. Structure:

- **Frozen seed pool S** (k seeds, drawn once, fixed for the entire search): seed = market/demand/opponent-RNG stream. With the simulator seed-deterministic, fitness(θ) = mean episode outcome over S × opponent-pool is a **deterministic function of θ**. PEGASUS proves this is not just a trick: sample complexity polynomial in horizon, O(d/ε²) in policy complexity, and it is exactly what makes a stochastic POMDP tractable for direct policy search. The CRN paper's experiments confirm full-dependence beats independent sampling for comparing policies, with the largest gains when simulations are few (our regime).
- **Opponent pool**: 2-4 fixed, diverse opponents (the shipped sample agent + a mid-tier handcrafted variant + optionally a ladder-derived agent from the public replay data). Frozen during search. Coupling is indirect (market-mediated), so the pool mainly fixes the *market regime distribution*; the sibling self-play locus owns opponent breadth.
- **k sizing**: start k=8 for the search loop; size it empirically by measuring the incumbent's fitness variance across two *independent* pools (noise floor vs. between-candidate spread). Expect k=8-32 to suffice — versus Evo-Sparrow's 200 games/candidate *without* CRN; CRN removes the comparison noise component but not the pool-sampling component, hence the modest multiple. Do not copy the 200-game figure: it was their substitute for CRN.
- **Anti-overfit to the pool (the one real hazard)**: a frozen pool makes the optimizer's problem deterministic, which is good for CMA-ES step-size control, but finite-pool overfitting becomes the failure mode. Mitigations, in order: (a) periodic validation sweeps — re-evaluate the incumbent on a fresh pool (k=32-64) every ~20-50 generations and whenever a new best is recorded; accept only sweeps that hold up; (b) final champion selection on a fresh large pool (k≥64 × full opponent pool) — this is the number that goes into the submission pipeline; (c) keep the search pool frozen (do NOT roll seeds during search) — the tutorial is explicit that step-size control degrades on noisy objectives, and determinism is what keeps the search crisp.
- **Rolling-horizon value proxies: NOT load-bearing.** Full episodes cost ~0.75 s; a 360-turn proxy saves ~2x at the price of misranking candidates whose edge is late-game market timing (plausible in an economy sim). At most, use truncated episodes for a gen-0-3 screen; never for selection. The load-bearing levers are CRN + pool design, not horizon truncation.
- **Fitness aggregation**: mean over the pool (median if outliers appear); score per game rules (raw final wealth/score, not win rate — win rate is a hard-thresholded, lower-information statistic).

### 3. Budget math (measured ~955 env steps/s ≈ 1.3 eps/s single-core; order of magnitude)

- 8 workers → ~10 eps/s → ~850k episodes/day at full utilization; ~400-500k/day with overhead. Treat all numbers as ±2x.
- n=30, λ=16, k=16: per generation = 256 episodes ≈ 200 s single-core ≈ **25 s wall** → ~3,400 generations/day. CMA-ES at n=30 converges in ~1e3-1e5 evaluations; Evo-Sparrow's whole budget was 50 generations (≈800 candidates at λ=35... 1,750 candidates total for 350k games ≈ 200 games each).
- One day of compute ≈ 15k-30k candidate evaluations at k=16: enough for 3-5 restarts + repeated validation sweeps. **A single 50-generation CMA-ES run at n=30 is ~30-60 min of wall time.** Episode count is NOT the bottleneck — CRN plumbing, opponent pool construction, and validation discipline are.
- Evo-Sparrow cross-check: 350k games, 34k-dim, on desktop hardware, completed ~40 min wall via parallelism. Our problem is 1000x smaller in dimension; budgets scale accordingly.

## Committed position

**CMA-ES (pycma, λ≈16-24, warm-started at the handcrafted baseline, 3-5 restarts) over a PEGASUS-style frozen common-random-number scenario pool: k=8-16 seeds × 2-4 fixed diverse opponents for search, k=32-64 on a fresh pool for validation, k≥64 on a fresh pool for champion selection. Fitness = mean raw episode score over the pool (deterministic given the pool). No horizon truncation; no PBT; no BayesOpt in the main loop; OpenAI-ES only if parallelism beyond ~16 cores ever appears; rolling-horizon value proxies are not load-bearing. Budget: ~15k-30k candidate evals/day of Mac compute — a full search is a 1-2 day job, dominated by engineering, not episode throughput. Residual risks handled empirically: size k from the measured noise floor; re-sweep the incumbent on fresh pools to defeat pool overfitting; treat the deterministic-fitness promise as contingent on the sim exposing a working seed interface.**

**Calibration**: Confidence HIGH on optimizer choice (CMA-ES over ES/NES/BayesOpt/PBT/random at n=10-50 with ~8 cores: convergent evidence from the Hansen tutorial, the OpenAI-ES paper's own regime classification, Evo-Sparrow's empirical PPO-parity at 2.6x less wall-clock, Dragonchess's heuristic-eval tuning). Confidence MEDIUM on fitness design specifics (k values, frozen-pool vs. rolling-pool tradeoff, validation frequency are judgment calls with the right shape proven — CRN paper: full dependence wins in practice, PEGASUS: polynomial sample complexity — but the exact numbers are empirical). Confidence HIGH that horizon proxies and PBT are out of scope here.

**What would change my mind**: (1) Kaggriculture's sim turns out not to expose seed control (no deterministic simulative model) → CRN collapses, k must rise toward Evo-Sparrow's ~200, and BayesOpt-with-CRN (Pearce et al.) or OpenAI-ES becomes competitive — re-run the optimizer comparison with k=200. (2) Measured noise floor at k=16 exceeds ~10% of between-candidate spread → raise k toward 64-100 (still cheaper than the 200-game no-CRN regime) before switching optimizer. (3) Locally measured throughput ≥10x higher than 955 steps/s (vectorization) → budget shifts toward larger λ and more restarts, but CMA-ES stays first. (4) A public postmortem of a comparable market-coupling Kaggle sim showing a top-5 agent tuned by a different optimizer (e.g., ES with λ>64 or PBT-style online tuning) → revisit.
