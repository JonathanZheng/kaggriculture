# Redundancy audit — kaggriculture-agent-training-techniques-ab3404

Claims files present for only 6 sources (wave 1's fetcher wave emitted claims for a subset:
RHEA-2003, MCTS-review-2103, AdamSlay-LuxAI, Lux-Design-S2, Lux-Design-S3, kaggriculture-episodes).
No cross-source claims clustering possible beyond those; wave-2 fetches emitted no claims JSON.

## Clusters and adjustments

1. **arXiv abstract / full-text pairs (RESOLVED):** 12 abstract-only notes deprecated in favor
   of full-text PDF notes (PPO, CMA-ES, ES, DAgger, BayesOpt, PBT, Sample-Factory, Dota2,
   HG-explore, MimicBot, Pommerman, MineRL, Deep-RL-matters, IMPALA, Elo, sparrow, dragonchess,
   scaling-laws, MAXQ). No double counting remains.
2. **Orbit Wars cluster:** `kaggle-quick-recap-of-orbit-wars` (Veritable blog) + `kaggle-orbitwarwrite-upmd-at-main-yijieyuankaggle-orbitwar-github` + `github-sahebkaggle-orbit-wars-a-self-play-rl-agent` + `kaggle-solutions` mega-note all cover Orbit Wars. Treat as 3 independent voices (blog, two repos) + 1 aggregate; discount the mega-note for this competition only.
3. **Kaggle-solutions mega-note (60.6k words):** aggregate of many competitions; treat as secondary aggregation, not independent evidence for any single competition claim.
4. **ConnectX cluster:** `connectx_gen2researchkaggle-analysismd-at-main` + `connect-four-bot-for-kaggle-connectx-article` are independent (analysis repo vs blog). OK.
5. **Santa cluster:** `rank-33395-...` (Santa25 rank 3) + `kaggle-winners-walkthroughs-santa-2024` (thin 122w) + `pdf-document-6` (SA 1st place) + `kaggle-santa-2025-why-reinforcement-learning-is-failing` (adversarial) — 4 independent notes.

## Adjusted coverage verdict

No atomic item drops below 2 independent sources after clustering. Wave 3 not needed.
