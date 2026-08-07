# Coverage report — kaggriculture-agent-training-techniques-ab3404

After Wave 1 (78 notes fetched, 60 substantive after deprecating 12 auto-dup + 6 junk Kaggle pages).
Coverage status per atomic item (Sub-Q0..21 + 8 entities). Wave 1 was interrupted mid-batch;
several scored URLs never fetched and ~15 load-bearing arXiv papers landed as abstract-only
pages. Wave 2 addresses both.

## Mapping (Sub-Q → status → sources)

| Item | Status | Notes serving it |
|---|---|---|
| Sub-Q0 problem class | adequate | kaggriculture-episodes, github-kagglekaggle-environments, kore_fleets.py, strategy-game-playing-2408, GVGAI-1802.10363 |
| Sub-Q1 heuristics ceiling | adequate | two-sigma-halite, halite-iii-bot, github-adamslayluxai, github-roboedenluxai-s2-baseline, kaggle-quick-recap-orbit-wars |
| Sub-Q2 parameter search | adequate | CMA-ES-1604, ES-1703, BayesOpt-1206, PBT-1711, sparrow-2508, dragonchess-2603 |
| Sub-Q3 rollout/MCTS | adequate | MCTS-review-2103, RHEA-2003, population-seeding-1704, AIBIRDS-1803, MuZero-1911, AlphaZero-1712, GVGAI |
| Sub-Q4 imitation learning | adequate | DAgger-1011, MimicBot-2108, Pommerman-1911, HG-explore-2109, kaggriculture-episodes (replay data) |
| Sub-Q5 deep RL | adequate | PPO-1707, IMPALA-1802, Sample-Factory-2006, Dota2-1912, action-masking-2006, action-shaping-2004, large-discrete-1512, MAXQ, HandyRL, StarCraft, 4x deep-RL critique |
| Sub-Q6 hybrid eval+search | adequate | MuZero, AlphaZero, StarCraft, scaling-laws-2104 |
| Sub-Q7 ranking (synthesis) | n/a | — |
| Sub-Q8 1s timeout | adequate | MCTS-review, RHEA, GVGAI, AIBIRDS, population-seeding |
| Sub-Q9 CPU inference | thin | Sample-Factory (CPU), HandyRL, MineRL-retrospective |
| Sub-Q10 100 MiB limit | thin | none direct (model compression never fetched) |
| Sub-Q11 720-turn credit | thin | deep-rl-doesnt-work-yet, Pommerman, MAXQ |
| Sub-Q12 action space | adequate | action-masking, action-shaping, large-discrete, MAXQ, StarCraft |
| Sub-Q13 partial obs | adequate | Pommerman, HG-explore, Elo-asymmetric-2105, multiagent-eval-1909 |
| Sub-Q14 shared-market coupling | thin | orbit-wars recap, kaggle-solutions, kore-4th |
| Sub-Q15 self-play | adequate | AlphaZero, MuZero, scaling-laws, MimicBot, HG-deep-learning |
| Sub-Q16 Apple Silicon Mac | **UNCOVERED** | none — Wave 2 search required |
| Sub-Q17 perfect forward model | thin | none direct (MuZero is the learned-model converse; domain grounding only) |
| Sub-Q18 stack rec (synthesis) | n/a | — |
| Sub-Q19 build order | adequate | two-sigma, orbit-wars, lux s2/s3 solutions, handyrl |
| Sub-Q20 evaluation protocol | adequate | TrueSkill, Elo-asymmetric, dueling-bandits-2201, multiagent-eval, deep-rl-that-matters |
| Sub-Q21 prior competitions | adequate | halite, lux s2/s3, kore, hungry-geese, orbit-wars, aibirds, gvai, minerl, pommerman, starcraft (ConnectX + Santa not fetched — would strengthen) |
| Entity: Kaggriculture env | adequate | kaggriculture-episodes, kaggle-environments, kore_fleets.py + scaffold domain grounding |

## Wave 1 failure list (scored but never fetched)

- Orbit Wars writeups: 1st-place (fetched), top-50-imitation, 13th-solo-gold, silver-medal, discussion-697725
- blog.ceshine.net orbit-wars post
- Lux S3 team-k 9th-place writeup; openreview FLG-S (escalation queued)
- academia.edu Elo paper; emergentmind (fetched as elo-rating-system)
- springer CMA-LS PDF; Freiburg LTO-CMA PDF
- arxiv 1709.10089, 1710.02298, 1909.07528, AAAI-v32-11757 (imitation/eval batch)
- ar5iv 2105.00839 (Elo full text — escalation queued; will fetch PDF instead)

## Wave 2 plan

1. **Full-text PDF upgrades (3 fetchers, 19 URLs):** PPO, CMA-ES, ES, DAgger, BayesOpt, PBT,
   Sample-Factory, Dota2, HG-explore, MimicBot, Pommerman, MineRL, Deep-RL-that-matters,
   IMPALA, Elo-asymmetric, sparrow-mahjong, dragonchess, scaling-laws, MAXQ (JAIR PDF).
2. **Kaggle writeup gap fill (1 fetcher, ~8 URLs):** orbit-wars top-50-IL, 13th-solo-gold,
   silver, discussion, ceshine blog, lux-s3-team-k; discovery for ConnectX + Santa.
3. **Discovery fetches (1 fetcher, 6 queries):** Apple Silicon MPS RL training (Sub-Q16),
   offline RL from replays (Sub-Q4), model compression small policy (Sub-Q10),
   reward shaping (Sub-Q11), common-random-numbers paired eval (Sub-Q20), beam
   search/portfolio greedy (Sub-Q3), perfect-simulator planning advantage (Sub-Q17).

## Post-Wave-2 status (updated)

Wave 2 landed: 19 full-text PDF upgrades (PPO, CMA-ES, ES, DAgger, BayesOpt, PBT,
Sample-Factory, Dota2, HG-explore, MimicBot, Pommerman, MineRL, Deep-RL-that-matters,
IMPALA, Elo-asymmetric, sparrow, dragonchess, scaling-laws, MAXQ/JAIR), 12 abstract-only
notes deprecated. New gap-fill notes: ConnectX (2), Santa 2024/2025 (2), Orbit Wars
self-play-PPO GitHub mirrors (2), Apple Silicon MPS (3), offline RL (2), tiny-NN CPU
inference (2), reward shaping (2), common random numbers (2), beam search/Churchill-Buro
(1), MBRL survey + objective mismatch (2), SA Santa (1). Vault now at 110 substantive notes.

Resolved: Sub-Q16 (Apple Silicon — 3 sources), Sub-Q10 (tiny NN inference — 2 sources),
Sub-Q11 (reward shaping — 2 sources), Sub-Q20 (CRN — 2 sources), Sub-Q3 (beam search —
1 source), Sub-Q17 (MBRL survey + objective mismatch + MuZero — 3 sources), Sub-Q21
(ConnectX + Santa now covered). Sub-Q4 offline RL: 2 sources.

Still thin: Sub-Q14 (shared-market coupling evidence) and Sub-Q9 (CPU-only RL training
logs). Both have partial coverage (orbit-wars writeups, sample factory, MacBook RL
training log). Acceptable.

## Remaining gaps after Wave 2 (to be re-checked)

- Browser-lane queue (8-10 items): 4 Kaggle Orbit Wars/Lux writeup pages, Medium 403,
  ar5iv false-positive, OpenReview FLG-S login wall. Lower priority — practice evidence
  for those comps already covered by GitHub mirrors + writeup notes.
