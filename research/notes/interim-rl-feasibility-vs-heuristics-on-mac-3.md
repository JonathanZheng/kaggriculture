---
title: 'Interim: rl-feasibility-vs-heuristics-on-mac'
id: interim-rl-feasibility-vs-heuristics-on-mac-3
tags:
- kaggriculture-agent-training-techniques-ab3404
- locus-rl-feasibility-vs-heuristics-on-mac
created: '2026-08-06T17:41:08.033580Z'
updated: '2026-08-06T19:43:03.786758Z'
status: review
type: interim
tier: practitioner
content_type: article
deprecated: false
summary: 'Measured Kaggriculture env-step throughput on Apple M3 (16GB): ~774-892
  steps/s single-process (2.8-3.2M env steps/hr), ~2500 steps/s with 8-process multiprocessing
  (9M steps/hr); MLP policy inference ~0.04ms/call and torch PPO updates 1.5-2.2ms
  are negligible vs ~1.1ms sim steps; same-seed determinism verified. Budget math:
  10M steps ~1-3.5h, 100M ~11-34h — so deep RL IS mechanically feasible on this Mac,
  but verdict is Side A (heuristics+search as primary stack): RL''s Orbit-Wars winning
  argument (heuristic inference too slow) is inverted here because the perfect forward
  model costs ~1.1ms/step, the compound market-order action space is hard for policy
  heads, self-play overfits to self-created market regimes, and the live public field
  (4 repos, day ~5 of competition) is 100% heuristic with zero RL. RL retains conditional
  roles: BC warm-start on ladder replays, learned value to guide 1s search, late PPO
  bet only if heuristic+search plateaus. Confidence: high on throughput, medium on
  the superiority verdict; mind-changers: RL-dominated ladder top-50, equal-wall-clock
  CMA-ES-vs-PPO pilot, or evidence that fast town-demand noise dominates market dynamics.'
---

# Interim: RL feasibility vs heuristics on Mac (locus rl-feasibility-vs-heuristics-on-mac)

## Situation

The whole report forks on one quantity: can deep RL (PPO and relatives) train at useful speed on a single Apple Silicon Mac against the Kaggriculture envelope, and would it beat an optimized heuristic policy? The corpus splits sharply: "RL wins competitions" (Orbit Wars 1st: kaggle-orbitwarwrite-upmd-at-main-yijieyuankaggle-orbitwar-github; MineRL top solutions: 200305012-retrospective-analysis-of-the-2019-minerl-competition-on-sample-effici; Sample Factory's 100k+ FPS: sample-factory-egocentric-3d-control-from-pixels-at-100000-fps-with) vs "heuristics win under tight budgets" (Lux S2 top-4% rule-based: github-adamslayluxai-competition-agent-top-25-solution-for-the-2023-luxai-kaggle; Santa 2025 SA>RL: kaggle-santa-2025-why-reinforcement-learning-is-failing-by-himanshu-dhiman-mediu; deep RL critique: deep-reinforcement-learning-doesnt-work-yet; variance critique: 170906560-deep-reinforcement-learning-that-matters). Nearly all RL-success evidence assumes GPU fleets or JAX-vectorized environments (Lux S2/S3 both ship JAX GPU envs benchmarked at 16,384 parallel instances: github-lux-ai-challengelux-design-s2-repository-for-the-lux-ai-challenge-season, github-lux-ai-challengelux-design-s3-repository-for-the-lux-ai-challenge-season). This note resolves the deciding quantity with a direct measurement on the user's own Mac, and takes a side.

## Mandatory measurement (original research): env-step throughput on this Mac

Machine: Apple M3, 8 cores, 16 GiB RAM, macOS, Python 3.12. Simulator: installed `kaggle_environments` `make('kaggriculture', configuration={'episodeSteps': 720})`. All episodes ran the full 720 steps to DONE. Each "step" is a full two-player transition: both agents act (farmer op + per-hand ops + up to 10 ordered market orders) and the market resolves. Timing via `time.perf_counter()`, median of 5 episodes with distinct seeds (1000..1004).

| Pairing | Median ep wall (s) | Throughput (steps/s) | Episodes/hr | Env steps/hr |
|---|---|---|---|---|
| random vs random | 0.930 | 774 (best 832) | 3,871 | 2.79M |
| starter vs random | 0.871 | 826 (best 850) | 4,132 | 2.97M |
| starter vs starter | 0.807 | 892 (best 973) | 4,462 | 3.21M |
| numpy-MLP policy vs random | 0.882 | 816 | 4,080 | 2.94M |
| numpy-MLP policy vs itself | 0.856 | 841 | 4,206 | 3.03M |

MLP = 620-dim flattened obs -> ReLU 256 -> ReLU 256 -> 6-logit head (numpy), i.e. a realistic small PPO policy. Per-call microbenchmarks: obs-encode + MLP forward ~0.04 ms; torch CPU forward (620->256->256->6) 0.019 ms; torch CPU PPO update (batch 128x620, 3 hidden 256 layers, Adam + cross-entropy + backward) 1.5 ms, (1024x620) 2.2 ms. Determinism verified: same seed -> bit-identical final money ($3483.00 twice; different seed -> $3495.00).

Budget math (single process / 8-process multiprocessing, the latter measured at 2500 steps/s = 9.0M steps/hr, ~2.8x over single):

| Env steps | Single-proc wall | 8-proc wall |
|---|---|---|
| 100k | ~2 min | ~0.7 min |
| 1M | ~19 min | ~7 min |
| 10M | ~3.4 h | ~1.1 h |
| 100M | ~34 h | ~11 h |
| 1B | ~14 days | ~4.7 days |

Anchor budgets from the corpus: PPO paper used 1M steps (MuJoCo), 10M timesteps/40M frames (Atari), up to 100M (3D humanoid) (170706347-proximal-policy-optimation-algorithms — full text, Table 6 and Fig 4). Irpan: Rainbow DQN 18M frames to cross 100% human-normalized Atari, Nature DQN 200M frames never does, MuJoCo 1e5-1e7 steps (deep-reinforcement-learning-doesnt-work-yet). MineRL: competition hard budget was 8M samples with 144h wall clock on Azure NC6/NC12 GPU instances; all top solutions used RL+IL (200305012-retrospective-analysis-of-the-2019-minerl-competition-on-sample-effici, proceedings-of-machine-learning-research-1112-2020). Sample Factory: 100k-130k FPS on a single GPU node (sample-factory-egocentric-3d-control-from-pixels-at-100000-fps-with) — i.e. ~120-155x the measured Mac rate; IMPALA 24k FPS on 48 CPU cores. Orbit Wars: competition-era runs of 0.5M-1.5M steps and post-competition 100M-step pure-self-play runs on GCP GPU boxes (github-sahebkaggle-orbit-wars-a-self-play-rl-agent-).

## Evidence synthesis

Side A (heuristics win under this envelope): Lux AI S2 23rd/637 (top 4%) with a pure GOAP/Dijkstra rule-based agent and zero ML — caveats: 3 s/turn (not 1 s) and full information (github-adamslayluxai-competition-agent-top-25-solution-for-the-2023-luxai-kaggle). Santa 2025: simulated annealing crushes RL because packing gives sparse binary feedback and precision demands no gradient (kaggle-santa-2025-why-reinforcement-learning-is-failing-by-himanshu-dhiman-mediu). Irpan 2018: sample inefficiency, local optima, reward-hacking, seed fragility; "domain-specific algorithms work faster and better than reinforcement learning"; his rule for RL successes: near-unbounded cheap experience, simplified scope, clean win/loss reward, self-play structure (deep-reinforcement-learning-doesnt-work-yet). Henderson et al.: seed variance alone can fabricate significance at n=5; reward scaling flips results (170906560-deep-reinforcement-learning-that-matters). MCTS/planning with a ground-truth model beats RL in Irpan's own examples (UCT on Atari emulator > DQN). Crucially, the Orbit Wars 1st-place writeup says the reason he abandoned heuristics was inference speed: "a strong heuristic needs a lot of physics computation... usually seconds per turn" (kaggle-orbitwarwrite-upmd-at-main-yijieyuankaggle-orbitwar-github). That argument does NOT transfer here: the Kaggriculture simulator step costs ~1.1 ms, so heuristic + forward-model search is cheap, and RL's amortized-inference advantage is moot. The Saheb Orbit Wars repo documents the same wall RL hits even with GPU-scale budgets: self-play repeatedly collapses into a "spray Nash" and a heuristic (ajay) took the 4p slot (github-sahebkaggle-orbit-wars-a-self-play-rl-agent-).

Side B (RL feasible and can win): Orbit Wars 1st place was self-play PPO with a ~1.2M-param transformer on a single GPU (2p from random, 4p from IL init) (kaggle-orbitwarwrite-upmd-at-main-yijieyuankaggle-orbitwar-github). MineRL top solutions: RL+IL within 8M samples (200305012-retrospective-analysis-of-the-2019-minerl-competition-on-sample-effici). Sample Factory shows single-node RL at 100k+ FPS when the env is vectorizable (sample-factory-egocentric-3d-control-from-pixels-at-100000-fps-with) — the Kaggriculture sim is not, without a JAX rewrite like Lux S2/S3. Apple Silicon: PyTorch MPS is stable since 1.12 (introducing-accelerated-pytorch-training-on-mac-pytorch); an M4 Pro practitioner log trained PPO/A2C/DQN end-to-end on a MacBook — CPU for MLP policies (MPS overhead not worth it for small nets), ~2-3x MPS speedup only for CNNs (github-rishabhmannureinforcement-learning-experiments-training-rl-agents-from-cl); profiling work shows Apple Silicon trails NVIDIA mostly for large-model training via page faults/kernel-launch overheads (profiling-apple-silicon-performance-for-ml-training, github-apoorvanandtorch-mps-bench-benchmarking-ml-models-on-apples-metal-perform), which does not apply to tiny policies.

Field snapshot (fetched 2026-08-07, this competition, ~5 days old): public GitHub repos of Kaggriculture agents are 100% heuristic/rule-based — e.g. kenkenkengo0421 (Japanese, ladder scores 200->625 across v0.0-v0.8, Colab analysis, no learning), alpeshkumar9 (rule-based with adversarial opponent telemetry / crop-glut-avoidance market logic), loubaliber (getting-started docs), all zero RL keyword hits (github-kenkenkengo0421kaggriculture-github, github-alpeshkumar9kaggriculture-agent-to-play-in-this-farming-simulation-and-co, github-loubaliberkaggriculture-loubal-documentation-on-the-kaggriculture-competi). A daily "ladder meta" notebook exists but is login/crash-walled (kaggriculture-daily-replays-the-live-meta-report-kaggle) — audited absence; escalate to browser-fetcher. The public replay dataset (kaggriculture-episodes) is daily-refreshed with rating_after per agent, which the author explicitly suggests for training an imitation model on (observation, action) pairs.

## Reasoning

Throughput verdict: the "single-threaded Python sim can't feed RL" objection is FALSE at the sample counts this genre actually needs. At measured ~3.0M env steps/hr (single process) and ~9M/hr (8 processes), an Atari-PPO-scale 10M-step run takes ~1-3.5 h and an Orbit-Wars-scale 100M-step run takes ~11-34 h. PPO updates and policy inference are noise (1.5-2.2 ms/update; 0.02-0.04 ms/forward vs 1.1 ms sim step). Env stepping is ~30-500x the cost of learning. So RL is mechanically feasible on this exact hardware.

Feasibility is not superiority, and the superiority evidence fails under this envelope for three structural reasons. (1) The comparative-advantage argument inverts: RL won Orbit Wars because heuristic inference cost seconds per turn; here the forward model costs ~1.1 ms/step, so planning-based methods get a perfect model for free while RL pays sample complexity (a "perfect forward model exists" per the query; forward-model call cost ~1.1 ms is directly usable by the search-under-one-second locus). (2) The compound action space — one farmer op + one op per hired hand + up to 10 ordered market orders — is a hard structured-output problem for policy heads, while heuristics express it natively; Saheb's Orbit Wars shows action-space design dominates RL outcomes and that self-play drifts into degenerate equilibria ("spray Nash") even at 100M steps on GPUs. (3) Self-play trains against self-created market regimes; with town demand dominating prices and only indirect two-player coupling, the self-play distribution is the least representative training distribution available — Irpan's "built-in self-play structure" condition (which is what made RL work in his success cases) is the very thing that is weak here.

The evaluation bottleneck (5 submissions/day, noisy two-player episodes) further penalizes high-variance RL iteration (170906560-deep-reinforcement-learning-that-matters) relative to deterministic seed-paired heuristic tuning. The 100 MiB / 1.6 vCPU / 1 s inference constraints are non-binding for either family (0.02 ms MLP forward; a tuned heuristic is ~0.1 ms/step).

Where RL still earns a role: (a) behavior cloning on the ladder replay dataset (kaggriculture-episodes) as a cheap warm start — the dataset author endorses exactly this; (b) a learned value/evaluation function to guide 1 s-budget forward search (hybrid learned-eval+search) — this is sample-efficient, avoids the action-head problem, and is the standard fix for shallow search; (c) a late full-PPO bet only if the heuristic+search stack plateaus and the ladder rewards it.

## Committed position

Side: RL is FEASIBLE but NOT the primary stack — heuristics + parameter search + forward-model search is the recommended path; deep RL is a late, high-variance, conditionally-warranted bet, not the backbone. This is Side A with a corrected feasibility premise: the throughput math (measured: ~3.0M env steps/hr single-process, ~9.0M/hr 8-process on this M3; 10M steps ~1-3.5 h; 100M ~11-34 h; PPO update and MLP inference negligible) says RL CAN train on this Mac, but the comparative-advantage argument that made RL win Orbit Wars (heuristics too slow at inference) is inverted in Kaggriculture, where the perfect forward model costs ~1.1 ms/step; combined with the compound market-order action space and weak self-play coupling, the corpus and the current (100% heuristic) public field both favor heuristic+search under this envelope.

Confidence: HIGH on the throughput numbers (directly measured, deterministic, low variance) and on "RL is mechanically feasible"; MEDIUM on "optimized heuristics beat RL under this envelope" (the decisive counter-evidence would be this competition's own ladder, which is young and partially login-gated).

What would change my mind: (1) the ladder top-50 becoming RL-dominated (competition evidence outranks every analog); (2) a measured equal-wall-clock pilot — CMA-ES-tuned heuristic vs BC-warm-started PPO at 10-50M steps, seed-paired head-to-head — if RL wins >=55% reliably across 3 independent runs; (3) evidence that market dynamics are dominated by fast high-frequency components (town-demand noise) where reactive pattern-matching beats forward planning, which would flip the value of the learned component.
