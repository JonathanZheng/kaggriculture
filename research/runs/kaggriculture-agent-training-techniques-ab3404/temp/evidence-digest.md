# Evidence digest — kaggriculture-agent-training-techniques-ab3404

Source of truth: claims JSONs (6 sources, step-2 fetchers), consensus-claims.json, contradiction-graph.json (step 3), and the six interim notes (step 5, which contain ORIGINAL MEASUREMENTS on the local simulator — the highest-fidelity evidence in the corpus). Grouped by atomic item. [C] = consensus claim, [I] = interim-note measured claim.

## Sub-Q0: What kind of decision problem is Kaggriculture

- Kaggriculture replays dataset: every finished ladder replay with full observations and actions of both players, turn by turn, refreshed daily (empirical)
  > "The replays.parquet file stores each episode's full replay JSON exactly as the episode CDN serves it, with steps[t][seat] containing that seat's full observation (farms, market, town) and its action (farmer, hands, market orders) for all 720 turns"
  [kaggriculture-episodes]

- [I] Same-seed determinism verified: identical final money across identical seeds — the perfect forward model is real (measured)
  [interim-rl-feasibility-vs-heuristics-on-mac-3]

- [I] Mid-episode `deepcopy(env)` reproduces identical futures exactly (RNG preserved) (measured)
  [interim-search-under-one-second]

## Sub-Q1: Handcrafted heuristic policies — ceiling

- [C] A pure hand-crafted heuristic agent (Dijkstra pathfinding + GOAP decision trees, zero ML) placed 23rd of 637 teams (top 4%, peaked 6th) in Lux AI Season 2 (empirical)
  [github-adamslayluxai-competition-agent-top-25-solution-for-the-2023-luxai-kaggle]

- [C] Shipped commercial real-time games predominantly rely on scripted/heuristic controllers (Behaviour Trees, GOAP, Utility AI, FSM) rather than MCTS because in-game AI gets only a fraction of a consumer machine's compute (survey)
  > "Shipped commercial real-time games predominantly rely on scripted/heuristic controllers ... rather than MCTS, because in-game AI is allotted only a fraction of a consumer machine's compute versus unconstrained research settings"
  [210304931-monte-carlo-tree-search-a-review-of-recent-modifications-and-applica-2]

- [C] Halite IV 4th place (1,139 teams) was 100% rule-based with 100+ hand-tuned parameters; the author tried deep RL and abandoned it (empirical)
  [github-0zetahaliteiv-bot]

- [I] Live Kaggriculture field snapshot: 97 agent repos, ALL heuristic/rule-based, zero learned agents (measured scan)
  [github-hidenori24kaggle_kaggriculture, github-gnr8trai-stackkaggriculture]

- Kore 2022 4th-place solution (empirical) — rule-based with learned components dropped
  [github-qihuazhongkore-2022-this-is-the-4th-place-winning-solution-for-the-kore-2]

## Sub-Q2: Parameter search over heuristic policies

- RHEA/NTBEA parameter tuning cost: 43 hours to 6 days per game on a single CPU core (empirical)
  > "NTBEA-based parameter tuning of RHEA per game took between 43 hours and 6 days on a single E5645 CPU core with 3GB JVM heap"
  [200312331-rolling-horizon-evolutionary-algorithms-for-general-video-game-playi-2]

- [I] Committed fitness protocol: frozen common-random-number scenario pools (PEGASUS-style), k=8-16 seeds x 2-4 opponents during search, k>=64 for champion selection; deterministic fitness given the pool (synthesis)
  [interim-blackbox-optimizer-and-fitness]

- [I] Budget math: ~15k-30k candidate evaluations per compute-day at ~10 eps/s with 8 workers — a complete CMA-ES search is a 1-2 day job dominated by CRN plumbing (measured)
  [interim-blackbox-optimizer-and-fitness]

- CMA-ES noise degradation: default-population-size CMA-ES FAILS on noisy problems; under strong noise even small-eta CMA-ES stalls before the optimum; SNR-maintaining learning-rate adaptation recovers (GECCO'23, empirical)
  [cma-es-with-learning-rate-adaptation-can-cma-es-with]

- Multiplicative noise (the opponent-dump market noise class) mis-sizes CMA-ES covariance without adaptive re-evaluation (empirical)
  [cma-es-with-adaptive-reevaluation-for-multiplicative-noise]

- AS-CMA adaptive sampling beats static CMA-ES 24-65% and beats BO on complex/noisy >=10-dim landscapes; BO's edge is only <=20 dims clean (empirical)
  [improving-cma-es-convergence-speed]

- Evo-Sparrow: CMA-ES-trained LSTM matched PPO in a stochastic partially-observable game at ~equal game budget, 40 vs 107 min wall-clock (empirical)
  [250807522-evolutionary-optimization-of-deep-learning-agents-for-sparrow-mahjong]

## Sub-Q3: Forward-model rollout planning and MCTS variants

- [C] GVGAI real-time decision budget: 40ms per tick, operationalized as 1000 forward-model calls per tick (empirical)
  [200312331-rolling-horizon-evolutionary-algorithms-for-general-video-game-playi-2]

- RHEA can beat MCTS at equal real-time budgets, but ONLY with careful configuration; untuned RHEA can be outperformed by pure Random Search at the same budget (empirical)
  > "Under insufficient tuning, RHEA with poorly chosen parameters can be outperformed by pure Random Search at the same forward-model call budget"
  [200312331-rolling-horizon-evolutionary-algorithms-for-general-video-game-playi-2]

- [C] Vanilla MCTS degrades severely under large branching factors: ~10^50 in StarCraft vs ~35 chess, ~180 Go (survey)
  [210304931-monte-carlo-tree-search-a-review-of-recent-modifications-and-applica-2]

- Fix families for large branching factors: action reduction (scripts/options), UCT alternatives (progressive bias/widening), heavy informed playouts; O-MCTS searches over macro-options (survey)
  [210304931-monte-carlo-tree-search-a-review-of-recent-modifications-and-applica-2]

- [I] Measured Kaggriculture forward-model cost: raw step 0.54-0.63 ms (~1,600-1,850 steps/s); deepcopy root +0.18 ms; 24-step rest-of-day rollout 13.0 ms (~75/s) (measured)
  [interim-search-under-one-second]

- [I] 1-second turn buys ~1,200-1,600 forward steps -> ~50-66 depth-24 day-plan sims; effective per-turn branching measured ~10-100 (only 6 of a 57-action farmer vocabulary change state at a typical tile) (measured)
  [interim-search-under-one-second]

- Market-coupled farming sim evidence: joint-action rollout planning over the shared market BEATS reactive per-agent Q-learning (empirical)
  [comparative-analysis-of-multi-agent-reinforcement-learning-policies-for-crop]

- ConnectX same-envelope class: top public repos use minimax/negamax/alpha-beta; "no one appears to be using MCTS" among public repos; no pure-RL winner (empirical)
  [connectx_gen2researchkaggle-analysismd-at-main-darkmatter2222connectx_gen2-githu]

## Sub-Q4: Imitation learning / behavior cloning

- [C] The episodes dataset is directly usable for supervised learning: per-seat obs+action pairs in the exact engine format, with rating_after per seat enabling demonstrator filtering; author explicitly proposes training an imitation model (empirical)
  [kaggriculture-episodes]

- Dataset caveats: no train/test split; raw incomplete crawl; brand-new submissions can lag one update (empirical)
  > "The dataset has no train/test split and is a raw, incomplete log collection rather than a curated supervised-learning benchmark"
  [kaggriculture-episodes]

- BC ceiling mechanism: DAgger's T^2-epsilon compounding (theoretical, established)
  [10110686-a-reduction-of-imitation-learning-and-structured-prediction-to-no-regre]

- BC warm-start wins: DQfD exceeded its demonstrations in 14/42 games; Pommerman BC->PPO beat heuristics within 100k games; MimicBot won Bot Bowl III with 300k BC pairs (empirical)
  [210809478-mimicbot-combining-imitation-and-reinforcement-learning-to-win-in-bot, 191104947-accelerating-training-in-pommerman-with-imitation-and-reinforcement-le, 191104947-accelerating-training-in-pommerman-with-imitation]

- [I] BC collapse mechanism seconded: pretrained BC-constrained agents collapse during online fine-tuning (offline->online distribution shift); random-start overtook warm-started run in Orbit Wars (empirical)
  [adaptive-behavior-cloning-regularization-for, github-sahebkaggle-orbit-wars-a-self-play-rl-agent-]

- Lux S3 4th place was PURE imitation learning from scraped episode data — no RL training (empirical)
  [github-kassiikaggle_luxai-s3-]

## Sub-Q5: Deep reinforcement learning

- PPO: multiple epochs of minibatch updates per sample, simpler than TRPO, better sample complexity empirically (canonical)
  [170706347-proximal-policy-optimization-algorithms]

- IMPALA: importance-weighted actor-learner architecture for scale (canonical)
  [impala-scalable-distributed-deep-rl-with-importance-weighted]

- Sample Factory: 100k FPS training throughput via actor-learner engineering (canonical)
  [sample-factory-egocentric-3d-control-from-pixels-at-100000-fps-with]

- [I] Measured Kaggriculture throughput: 774-982 env steps/s single-process (random/starter/MLP-policy all in this band); 2.8-3.2M steps/hr single-process; ~9.0M steps/hr at 8-process multiprocessing; torch PPO update 2.2 ms vs ~1.1 ms/step sim (measured)
  [interim-rl-feasibility-vs-heuristics-on-mac-3]

- [I] Budget mapping: 10M env steps ≈ 1-3.5 h; 100M ≈ 11-34 h on the Mac (measured arithmetic)
  [interim-rl-feasibility-vs-heuristics-on-mac-3]

- [C] Deep RL results are seed/hyperparameter-sensitive and frequently fail to reproduce (Henderson et al.)
  [170906560-deep-reinforcement-learning-that-matters]

- Deep RL sample-hunger at the top: Orbit Wars 1st = 15B steps / 200M params; yijieyuan = 13B samples on a B200 — ~400+ days at Kaggriculture's measured throughput (empirical)
  [kaggle-orbitwarwrite-upmd-at-main-yijieyuankaggle-orbitwar-github, github-sahebkaggle-orbit-wars-a-self-play-rl-agent-]

## Sub-Q6: Hybrid learned-evaluation-plus-search

- [C] MuZero masters Atari/Go/Chess/Shogi by planning with a learned model; AlphaZero self-play + search reaches superhuman without human data (canonical)
  [191108265-mastering-atari-go-chess-and-shogi-by-planning-with-a-learned-model-2, 171201815-mastering-chess-and-shogi-by-self-play-with-a-general-reinforcement-2]

- [I] Rejection rationale for learned models: the perfect forward model exists locally; MuZero's compute footnotes (64 TPUs) are out of reach; analytic terminal value V + exact market DP cover the value role (committed position)
  [interim-search-under-one-second]

## Sub-Q9: CPU-only inference / 1-second budget

- [I] Agent-side overhead is noise at inference: obs-encode + MLP forward ~0.04 ms/call; torch forward 0.019 ms (measured)
  [interim-rl-feasibility-vs-heuristics-on-mac-3]

- [I] Fail-safe design: 0.7-0.8 s hard cap with scripted fallback inside the 1 s turn (committed)
  [interim-search-under-one-second]

- Apple Silicon training reality: MPS kernel-launch/page-fault overhead vs NVIDIA; PyTorch-MPS blog claims substantial speedups but benchmarks (torch-mps-bench) show mixed CPU-vs-MPS results (empirical)
  [profiling-apple-silicon-performance-for-ml-training, introducing-accelerated-pytorch-training-on-mac-pytorch, github-apoorvanandtorch-mps-bench]

- MLX-native RL (RLX) claims >1M env steps/s on Apple Silicon — but requires MLX-native environments (gray literature)
  [github-noahfarrrlx-]

## Sub-Q12: Compound action space

- [C] Invalid-action masking provably improves policy-gradient learning (validity mechanism); masking must exclude only categorically-invalid actions, never strategy (empirical)
  [200614171-a-closer-look-at-invalid-action-masking-in-policy-gradient-algorithm-2]

- Action-space shaping and large-discrete-action-space structured outputs change learning dynamics (empirical)
  [200400980-action-space-shaping-in-deep-reinforcement-learning-2, 151207679-deep-reinforcement-learning-in-large-discrete-action-spaces-2]

## Sub-Q13: Partial observability

- ISMCTS builds tree nodes over information sets to fix strategy fusion vs naive PIMC determinization (survey)
  [210304931-monte-carlo-tree-search-a-review-of-recent-modifications-and-applica-2]

- [I] The hidden shed/seeds add nothing beyond what the visible farm already reveals — coupling is mediated entirely by public cumulative inventory (committed, measured)
  [interim-self-play-value-under-market-coupling]

## Sub-Q14/15: Market coupling and self-play

- [I] Measured town demand drains: wheat 1.7T, strawberry 5.5T, melon 0.47T — town dominates for staples, is weak for premium crops (measured)
  [interim-self-play-value-under-market-coupling]

- [I] Premium crops crash to the $1 floor at +1T excess (~100-300 units = one competent player's production); ~100 units of player strawberry supply moved price 2-10% ($318->$287 with two weak farmers) (measured)
  [interim-self-play-value-under-market-coupling]

- [I] Self-play belongs in a diverse league (self-play + frozen checkpoints + hand-built crop-mix opponents); pure self-play overfits the symmetric regime; Orbit Wars 1st place explicitly regretted skipping league play; Saheb's repo documents self-play drift/cycling fixed only by an opponent league (committed, empirical)
  [interim-self-play-value-under-market-coupling, kaggle-orbitwarwrite-upmd-at-main-yijieyuankaggle-orbitwar-github, github-sahebkaggle-orbit-wars-a-self-play-rl-agent-]

- Strategy cycling / non-transitivity: Elo ratings and evaluation under incomplete information require care when opponents are non-stationary (empirical)
  [190909849-multiagent-evaluation-under-incomplete-information, 220104480-learning-to-identify-top-elo-ratings-a-dueling-bandits-approach]

## Sub-Q16: Training compute (Apple Silicon Mac)

- [C] Lux S2/S3 RL pipelines depended on JAX-batched environment parallelism (16,384 parallel instances) — the training infrastructure, not the algorithm, was the compute substrate (empirical)
  [github-lux-ai-challengelux-design-s2-repository-for-the-lux-ai-challenge-season, github-lux-ai-challengelux-design-s3-repository-for-the-lux-ai-challenge-season]

- JAX-rewrite speedup class: Craftax 250x; PureJaxRL "within minutes" (GPU/TPU footnote); JAX-LOB market sim ~7x (empirical)
  [craftax-a-lightning-fast-benchmark, discovered-policy-optimisation, jax-lob-a-gpu-accelerated-limit-order-book-simulator-to]

- Halite IV 8th: imitation learning needed 5-20 h on a strong consumer GPU for a 120GB dataset (empirical compute footnote)
  [github-digitalspecialistshalite4]

## Sub-Q20: Evaluation protocol

- [C] Skill-rating machinery: TrueSkill (Bayesian), Elo for asymmetric tournaments, dueling-bandits for top-k identification with limited games (canonical)
  [196-nips-2006-trueskill-a-bayesian-skill-rating-system, 210500839-elo-ratings-for-large-tournaments-of-software-agents-in-asymmetric-gam, 220104480-learning-to-identify-top-elo-ratings-a-dueling-bandits-approach]

- Elo blindness to intransitivity; multiagent evaluation under incomplete information (empirical)
  [190909849-multiagent-evaluation-under-incomplete-information]

- CRN for simulation-based planning with rollouts: positive result; Prop. 1 negative-correlation caveat (empirical)
  [using-common-random-numbers-for-simulation-based-planning-with-rollouts]

- Misaligned random streams cause spurious sign-flips in simulation comparisons; CRN alignment eliminates them; CRN partially breaks when scenarios diverge (Klein et al., empirical)
  [noise-free-comparison-of-stochastic-agent-based-simulations]

- [I] Committed gates: mirrored CRN seed pairs vs fixed executable opponent pool; seed-level sign test + paired Wilcoxon; S=100 screening (~2.5 min), S=400 promotion at 55%-win/2-sigma (~10 min), S=1,200-2,400 champion arbitration; TrueSkill per-seat with seat-handicap rho; max 1 ladder submission/day; >=30 ladder games confirmation vs locally predicted DeltaElo (committed, measured)
  [interim-evaluation-protocol-under-noise]

- [I] Throughput anchor: 982 env steps/s ≈ 1.36 episodes/s (measured)
  [interim-evaluation-protocol-under-noise]

## Sub-Q21: Prior Kaggle simulation competitions

- [C] Lux S2: GPU/TPU-optimized JAX environment was the headline feature; S1 drew 22,000+ submissions from 1,100+ teams (empirical)
  [github-lux-ai-challengelux-design-s2-repository-for-the-lux-ai-challenge-season]

- Halite IV: top 4 all non-ML; ML bots finished 5th and 8th; "No ML bot had finished in the top ten of the three forerunner Halite competitions" (empirical)
  [github-digitalspecialistshalite4, github-0zetahaliteiv-bot]

- Hungry Geese 1st used HandyRL off-policy policy-gradient + self-play; 5th used PPO + knowledge distillation (empirical; compute footnotes login-walled, escalated)
  [github-denahandyrl-handyrl-is-a-handy-and-simple-framework-based-on-python-and-p, github-takedartshungry-geese]

- Santa 2025: simulated annealing beat RL; the "hardest optimization competition" rank-3 used SA + compression (empirical)
  [kaggle-santa-2025-why-reinforcement-learning-is-failing-by-himanshu-dhiman-mediu, rank-33395-the-hardest-optimization-competition-ever-on-kaggle]

- Orbit Wars (4,730 teams): 1st = scaled RL (GPU footnote); top-50 = imitation learning; self-play PPO + BC warm-start repos (empirical)
  [1st-place-solution-scaling-reinforcement-learnin, kaggle-orbitwarwrite-upmd-at-main-yijieyuankaggle-orbitwar-github, github-sahebkaggle-orbit-wars-a-self-play-rl-agent-]

## Contested pairs (top fights from contradiction graph, both sides)

1. heuristics-vs-learned-under-constraints: AdamSlay Lux S2 top-4% heuristic + MCTS-review commercial practice + Santa SA + Halite IV top-4 rule-based VS Orbit Wars 1st RL + Dota2 + StarCraft. Resolution leaning: envelope-dependent (see comparisons Tension 1).
2. lux-transferability: Lux JAX/GPU pipelines don't transfer VS method-level transfer (Orbit Wars self-play PPO). Resolution: methods transfer, infrastructure doesn't (see source-tension 1).
3. deep-rl-sample-efficiency: "RL doesn't work yet" critique VS "RL works with enough env throughput". Resolution: throughput is the binding variable; measured 774-982 steps/s demotes RL to conditional (see source-tension 1).
4. search-under-time-budget: RHEA beats MCTS at equal budgets but config-fragile VS MCTS+abstraction (O-MCTS/MuZero). Resolution: day-granular rollout planning with exact market DP; per-turn MCTS statistically empty at measured branching (see source-tension 4).
5. il-warmstart-vs-pure: BC warm-start proven (Orbit Wars, MimicBot, DQfD) VS BC ceiling (DAgger) + collapse (2210.13846). Resolution: warm-start yes, terminal no; skip true offline RL (see source-tension 6).
6. self-play-value: every winner used self-play VS overfitting/league-necessity evidence. Resolution: league component, never promotion gate (see source-tension 2).
