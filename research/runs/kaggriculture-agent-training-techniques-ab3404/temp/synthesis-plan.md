# Synthesis plan — kaggriculture-agent-training-techniques-ab3404

## Core thesis
Kaggriculture is a deterministic, market-coupled, terminal-reward scheduling game with a cheap perfect forward model — a problem class where a handcrafted heuristic backbone tuned by CMA-ES over frozen common-random-number pools, wrapped in day-granular rollout planning with an exact market DP, is the winning stack under the 1-second CPU-only envelope and single-Mac training budget. Deep RL is mechanically feasible (measured: 774-982 env steps/s, 10M steps ≈ 1-3.5 h) but structurally disadvantaged at this scale; it enters as a measured, conditionally-triggered insurance branch (BC-warm-started, league-trained, promoted only by an equal-budget head-to-head), never as the primary bet. The evaluation protocol is the project's true bottleneck.

## The strongest argumentative beats
1. **The measured budget arithmetic** (Draft A/B/C) — 1 s buys ~50-66 depth-24 day-rollouts vs branching 10-100, killing per-turn MCTS; 13-15B-step RL wins map to ~400+ days at the Mac's measured throughput. Compute footnotes decide the family rankings.
2. **The coupling concentration** (A/C) — town drains wheat 1.7T but strawberry 5.5T; premium crops crash at +1T excess ≈ one player's season; ~100 units moved price 2-10%. "Who controls the premium supply line" replaces combat as the strategic frame, and makes the exact market DP load-bearing.
3. **The perfect-forward-model inversion** (A/B/C) — RL won Orbit Wars partly because heuristics were too slow at inference (seconds/turn); here the sim costs ~1.1 ms/step, inverting the comparative advantage. MuZero-style learned models rejected on the same ground.
4. **The evidence-norm fork** (A) — every RL win carries a GPU/TPU footnote; every in-envelope win (Halite IV top-4 rule-based, Lux S2 top-4% heuristic, Santa SA, ConnectX minimax, the 97-repo all-heuristic Kaggriculture field) is heuristic. Documented placement with compute budget outranks benchmark claims.
5. **The evaluation protocol as bottleneck** (C) — mirrored CRN seed pairs, S=100 screening / S=400 promotion (55%, 2σ) / S=1,200-2,400 arbitration, TrueSkill accounting, self-play never a gate, max 1 ladder submission/day. With the shared 60/25/15 budget split across search/eval/validation.
6. **The measured trigger for the learned branch** (B adopted into C) — an equal-budget head-to-head (BC-warm-started PPO or CMA-ES-on-weights vs the tuned search champion, S=400, 3 seeds) replaces vague plateau-detection; late entry is the recurring RL failure mode, so the BC pipeline starts early (Phase 2) even though RL is not primary.

## Section structure
The 8 required H2s from prompt-decomposition.json, in order.

## Per-section commitments
### 1. What Kind of Decision Problem Kaggriculture Actually Is
- Establish: deterministic-given-seed, 720-turn, terminal-reward, general-sum, market-coupled scheduling game; compound variable-length action; partial observability that is strategically empty; day-granular decision horizon; perfect ~1.1 ms forward model (measured, mid-episode deepcopy determinism verified).
- Beat: the coupling profile measurement (drains + crash thresholds) and the POMDP-but-strategically-fully-observable claim.
- Tension to engage: none directly; set up Tension 3 (coupling) for later.

### 2. Technique Families Evaluated
- H3 per family (heuristics; param search; rollout/MCTS; imitation; deep RL; hybrid), each scored against the envelope BEFORE the full constraint section (constraint-aware first), each with a boundary condition.
- Beats: CMA-ES + CRN frozen pools as the strength engine (PEGASUS + noise literature: GECCO'23 failure, multiplicative-noise, AS-CMA); day-plan rollout over MCTS/RHEA (measured arithmetic + 2412.02057 + Churchill-Buro); BC as warm-start backbone never terminal (Pommerman/MimicBot/DQfD vs DAgger T²ε + collapse evidence); RL feasible-but-structurally-disadvantaged; hybrid shrinks to learned-V-as-referee conditional experiment.
- Tensions: engage all 7 source tensions explicitly (1 heuristic+search vs RL — commit A/C primary with B's trigger; 2 self-play; 3 Elo/TrueSkill; 4 CMA-ES/ES vs PPO — commit Conflict-2 resolution; 5 masking; 6 BC warm-start vs ceiling; 7 MPS).

### 3. Evidence from Prior Kaggle Simulation Competitions
- Envelope-sorted record: heuristics+search wins (Halite IV, Lux S2 top-4%, Kore 4th, Santa 2015/2025, ConnectX, field scan) vs RL wins with footnotes (HG 1st HandyRL, Orbit Wars 1st/13th). Transferability rule: placement+repo+compute footnote > benchmark claim; methods transfer, infrastructure doesn't.

### 4. Constraint Analysis
- Walk each hard constraint with measured numbers: 1 s (600-800 step design budget, 0.7-0.8 s cap), CPU-only (neural inference is noise; simulator is the cost), 100 MiB (non-binding; 4-bit quantization precedent), 720-turn (ES horizon tolerance; DQN sparse-reward failure), compound action (masking rule + autoregressive market head + day-plan abstraction), partial obs (sufficient statistics), Mac training (throughput + MPS marginal; JAX/MLX rewrite as the named lever), 5/day ladder (evaluation is the bottleneck).
- Beats: the binding constraints are search depth, sample budget, and evaluation throughput — NOT learned inference.

### 5. Committed Recommendation: The Stack
- Ranked stack with evidence per component (A/C primary + B's early-parallel learned track): 1) heuristic day-executor baseline; 2) CMA-ES over frozen CRN pools; 3) day-granular rollout planning + exact market DP + analytic V; 4) BC pipeline (early, parallel — dev harness, first submission, warm-start); 5) conditional learned branch with the equal-budget head-to-head trigger (CMA-ES-on-weights at small scale → PPO at network scale with league); 6) learned V only if analytic V falsified.
- What the stack is NOT (no MuZero, no per-turn MCTS, no self-play gates, no offline RL, no BayesOpt main loop).
- Budget split 60/25/15 shared pipeline.

### 6. Build Order
- Phases 0-6 with gates: harness (day 1), baseline (days 2-4), strength engine + BC pipeline (days 4-14), strategic engine (days 14-30), the head-to-head trigger (week 3-4), hybrid ceiling. Three opponent pools explicitly non-conflated (training league / evaluation pool / ladder). Max 1 submission/day.

### 7. Evaluation Protocol and Variance Control
- Mirrored CRN pairs, D_s statistic, seed-level sign test + paired Wilcoxon, S-gates with wall-clock costs at 1.36 ep/s, TrueSkill per-seat accounting + intransitivity audit, self-play never a gate, CRN hygiene (Prop-1 negative correlation check), ladder strategy (≥30 games, ΔElo prediction, pool staleness first hypothesis), power honesty (Elo-scale moves only).

### 8. What Evidence Would Change the Recommendation
- The falsifiers: RL-dominated ladder top-50; the equal-budget head-to-head itself; lean-sim ≥5-10x; price impact <1-2%; no seed control; 1.6-vCPU ≥3x slower; BC random-start overtake; crop-mix clustering; negative CRN correlation; a Mac-scale market-coupling competition postmortem.

## Where drafts disagreed
- **D1 primary vs two-track:** A/C primary; B's early start + measurable trigger adopted. See conflicts file Conflict 1.
- **D2 learned-branch optimizer:** CMA-ES-on-weights at small scale, PPO at network scale; engage B's competition-record caveat. Conflict 2.
- **D3 "RL can train here" framing:** single measured statement; rhetorical weight resolved by D1. Conflict 3.
- **D4 BC submission:** unanimous; strongest framing adopted. Conflict 4.
- **D5 citation ids:** synthesizer verifies every wikilink resolves to a substantive note. Conflict 5.

## Length target
- response_format: argumentative
- Pass 1 target: ~8000 words
- Pass 2 final target: 6500-7500 words (middle of 5000-10000)
