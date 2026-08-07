# Corpus critic results — kaggriculture-agent-training-techniques-ab3404

Step 8 gap-fill wave (3 fetchers, 8 gaps). Summary per gap:

## G1-ladder-ground-truth-rl-dominance (critical, overturning) — RESOLVED IN FAVOR OF DIRECTION
GitHub field scan: 97 kaggriculture agent repos (vs 4 at day-5 snapshot); ALL sampled are
heuristic/rule-based; ZERO learned agents found. New repos: hidenori24 (rule-based, CI),
gnr8trai (adaptive heuristic, seeded-deterministic eval gating, stdlib-only). Daily-meta
notebook login-walled → escalation queued. Top-50 ladder composition is a LOCAL analysis
task on the episodes dataset (documented in kaggriculture-episodes note), not a fetch —
flagged for the user.

## G2-same-envelope-learned-beats-heuristic (critical, overturning) — NO COUNTER-EVIDENCE FOUND
- Halite IV 4th/1139: 100% rule-based, 100+ hand-tuned params; tried deep RL, abandoned it.
- Halite IV 8th: imitation learning (semantic segmentation, 11GB games → 120GB dataset,
  5-20h consumer GPU) — beat their own manual heuristic (~14th). Top 4 all non-ML.
- Hungry Geese 1st (HandyRL PPO) + 5th (PPO+distillation): compute footnotes login-walled
  (escalated), but the in-vault HandyRL/hungry-geese notes document them.
- Lux S1 winner: audited absence (identity/approach not found on accessible web).
- NO CPU-only trained learned agent winning a Kaggle sim comp found anywhere.
Effect: committed direction (heuristic+search primary) STRENGTHENED. The "RL wins" column
of the fork always carries a GPU/TPU compute footnote; the in-envelope column is now
Halite IV (top-4 heuristic), Lux S2 (top-4% heuristic), Kore 2022 (4th, RL dropped),
Santa (SA), and the 97-repo Kaggriculture field snapshot (all heuristic).

## G3-jax-vectorized-sim-throughput (critical, overturning) — PARTIAL OVERTURN, CONDITIONAL
Craftax (250x), PureJaxRL (DPO), Jumanji, JAX-LOB (market sim vectorizes) document the
JAX-rewrite speedup class. RLX (MLX-native, Apple Silicon) claims >1M env steps/s —
BUT only for MLX-native envs. The measured 774-982 steps/s RL-feasibility arithmetic
is CONDITIONAL on not rewriting the sim: a JAX/MLX rewrite is the one lever that could
make deep RL training cheap. Draft must price rewrite-vs-not explicitly (the G3
mind-changer holds). Lux S3 4th place was PURE imitation learning from scraped episodes —
parallel to the BC-backbone commitment.

## G4-dayplan-vs-reactive (high, overturning) — CORRECTED PREMISE + SUPPORT
Audited absence: "RL-Farm NeurIPS 2024 competition" DOES NOT EXIST (exhaustive search of
S2/OpenAlex/arXiv/Crossref/GitHub/NeurIPS reports). The corpus critic's premise was
fiction; nearest real analogs: gym-DSSAT (daily-granularity RL matches expert under
stochastic weather; GPU footnote), FarmGym (platform). KEY SUPPORT: arXiv 2412.02057 —
in a market-coupled farming sim, joint-action rollout planning over the shared market
BEATS reactive per-agent Q-learning. Directly supports the day-plan commitment.

## G5-cma-es-noise-negative-results (high, overturning) — CONFIRMED RISK + MITIGATION
GECCO'23 (Nomura/Ono): default-pop CMA-ES FAILS on noisy problems; under strong noise
even small-eta CMA-ES stalls before optimum; learning-rate adaptation (SNR-maintaining)
recovers. Multiplicative-noise paper (opponent-dump market noise class) mis-sizes
covariance without adaptive re-evaluation. AS-CMA (EVCO'26) beats BO on complex/noisy
≥10-dim landscapes. Effect: optimizer commitment (CMA-ES) STRENGTHENED vs BayesOpt;
noise degradation is REAL → the committed CRN/frozen-pool fitness mitigation is now
EVIDENCE-MANDATORY, and an adaptive-sampling layer (AS-CMA style) is a cheap add.

## G6-connectx-same-envelope (high, strengthening) — SUPPORT
Envelope correction: ConnectX actTimeout = 2s/move (not 1s). Top public repos: minimax/
negamax/alpha-beta dominate; "no one appears to be using MCTS" among public repos;
no pure-RL winner. Strengthens the search-family commitment with same-envelope-class
Kaggle evidence.

## G7-crn-negative-correlation (high, verification) — PROTOCOL SUPPORTED, CAVEAT STANDS
Klein et al. (Gates Foundation): misaligned streams cause SPURIOUS SIGN-FLIPS; CRN
alignment eliminates them; CRN partially breaks when scenarios diverge. Glasserman & Yao
1992 escalated (bot-blocked). No published measurement of the negative-correlation regime
for policy-vs-policy returns beyond Ludo — the mandate to measure within-pair correlation
locally before gates go live STANDS.

## G8-bc-warmstart-negative (medium, overturning) — NOT OVERTURNED, MECHANISM ADDED
arXiv 2210.13846: pretrained BC-constrained agents COLLAPSE during online fine-tuning
(offline→online shift) — second documented instance of the MimicBot collapse mechanism
(first: yijieyuan random-start overtaking warm-started run). No post-2024 competition
writeup of BC abandonment at Mac-scale budget (audited absence). Commitment stays; the
one-time random-vs-warmstart pilot remains mandated.

## Updated confidence levels
- RL-feasibility superiority verdict: unchanged (medium), but now backed by the 97-repo
  field snapshot + Halite IV + audited-absence search. The conditional JAX-rewrite lever
  is the only named path to overturn (G3).
- Search (day-plan rollout): RAISED (medium-high → high): 2412.02057 direct support in a
  market-coupled farming sim; ConnectX same-envelope class support.
- Optimizer (CMA-ES): unchanged (high) with noise-degradation now evidence-mandatory for
  the CRN mitigation; adaptive-sampling layer recommended.
- Evaluation protocol: unchanged (high core); CRN caveat now has a named measurement gate.
- Imitation: unchanged (medium-high) with the collapse mechanism seconded.
- Self-play/league: unchanged (medium-high).
