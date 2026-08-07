# Synthesis outline — kaggriculture-agent-training-techniques-ab3404

## Executive summary
The committed stack for Kaggriculture under its exact envelope: a handcrafted heuristic day-executor, tuned by CMA-ES over frozen common-random-number pools, wrapped in day-granular rollout planning with an exact market DP and analytic terminal value — with behavior cloning as the early dev harness and warm-start backbone, and deep RL as a measured, conditionally-triggered insurance branch (equal-budget head-to-head gate). The evaluation protocol, not the algorithm choice, is the project's bottleneck.

## 1. What Kind of Decision Problem Kaggriculture Actually Is
Establish the problem class from measured facts: deterministic-given-seed perfect forward model (~1.1 ms/step, mid-episode deepcopy determinism verified), 720-turn terminal-reward economy, compound variable-length action space, day-granular horizon, and the measured coupling profile (town drains wheat 1.7T / strawberry 5.5T / melon 0.47T; premium crash at +1T excess ≈ one player's season; ~100 units moved price 2-10%). Anchored by kaggriculturepy, interim-search, interim-self-play, interim-rl-feasibility.

## 2. Technique Families Evaluated
Six H3 family evaluations scored against the envelope, each with a boundary condition: handcrafted heuristics (competitive floor; Halite IV / Lux S2 / field scan); parameter search (CMA-ES + PEGASUS frozen CRN pools as the strength engine; BayesOpt/ES/PBT losses); rollout planning (day-granular over MCTS/RHEA — measured arithmetic + 2412.02057 + Churchill-Buro); imitation (BC warm-start backbone, never terminal; Pommerman/MimicBot/DQfD vs DAgger + collapse); deep RL (feasible-but-disadvantaged; compute footnotes); hybrid (shrinks to learned-V-as-referee). All 7 source tensions engaged.

## 3. Evidence from Prior Kaggle Simulation Competitions
Envelope-sorted competition record with compute footnotes; transferability rule (placement+repo+budget > benchmark); heuristics+search wins the tight envelope, RL wins only at 2-3 orders more training compute, and even then needs league + quantization.

## 4. Constraint Analysis: Where the One Second Timeout and CPU-Only Inference Bind
Each hard constraint with measured numbers; the binding constraints are search depth, sample budget, and evaluation throughput — not learned inference. JAX/MLX rewrite named as the one throughput lever; 5/day ladder makes evaluation the bottleneck.

## 5. Committed Recommendation: The Stack
The 6-component ranked stack with evidence and the "what the stack is NOT" list; budget split 60/25/15 shared pipeline; the conditional learned branch with its measured trigger.

## 6. Build Order, Baseline to Strong Agent
Phases 0-6 each ending at a measured gate; three non-conflated opponent pools (training league / evaluation pool / ladder); BC pipeline early and parallel; the equal-budget head-to-head as the Phase-5 promotion decision.

## 7. Evaluation Protocol and Variance Control
Mirrored CRN pairs + D_s statistic + sign test/Wilcoxon; S=100/400/1200-2400 gates with wall-clock costs; TrueSkill accounting + intransitivity audit; self-play never a gate; CRN Prop-1 hygiene; ladder strategy (1/day, ≥30 games, ΔElo prediction, pool staleness first); power honesty.

## 8. What Evidence Would Change the Recommendation
The falsifiers list, ordered by likelihood: RL-dominated ladder top-50; the equal-budget head-to-head; lean sim ≥5-10x; price-impact collapse; seed-control loss; slow submission box; BC random-start overtake; crop-mix clustering; negative CRN correlation; a Mac-scale market-coupling competition postmortem.

## Conclusion
The envelope rewards the techniques that exploit a cheap exact simulator and a seed-deterministic evaluation channel; the committed stack is the constraints' answer, with the learned branch as priced insurance whose trigger is a measurement, not a belief.
