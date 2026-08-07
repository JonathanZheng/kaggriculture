## Conflict 1: Primary stack — single-track heuristic-first vs two-track with early RL
- Draft A says: heuristic + CMA-ES + day-plan search is THE stack; deep RL demoted to a measured, late-stage, conditionally-triggered option (Phase 5, weeks 4+).
- Draft B says: BC-warm-started league PPO should be a CO-PRIMARY track from day one, promoted on an equal-budget mirrored-CRN head-to-head.
- Draft C says: heuristic-first stack with the learned branch as "insurance with a measured trigger" — exercised only if the Phase-3 plateau probe fires.
- Source check: the measured throughput (774-982 steps/s), the compute footnotes (15B steps/2,400 B200-hours Orbit Wars 1st; 13B samples/100h B200 13th), the 97-repo all-heuristic field snapshot, Halite IV top-4 rule-based, and Evo-Sparrow (CMA-ES matched PPO at 2.6x less wall-clock) all support A/C's primary direction. B's strongest points are (a) warm-start success cases sit inside the Mac's day-scale budget (Pommerman 150k games, DQfD 1M steps, MimicBot 300k pairs, MineRL 8M samples), and (b) late entry is the recurring failure mode of RL pipelines ("only turned to the B200 because I was running out of time" — yijieyuan).
- **Verdict:** A/C primary stack with B's timing insight adopted: the BC pipeline and the learned-branch skeleton are built EARLY (Phase 2, parallel), and the trigger is B's equal-budget head-to-head (S=400, 55%/2sigma, 3 independent seeds) rather than a vague plateau probe — a measurable gate costing ~one compute-day. This is C's "insurance with a measured trigger" with B's concretely measurable trigger and early start. B's "co-primary" claim is rejected: the evidence does not support betting the primary slot on RL at this scale, but the report must say so while conceding B's opportunity-cost point (learned track wall-clock is hours-to-a-day, same order as a CMA-ES search).

## Conflict 2: Learned-branch optimizer — CMA-ES-on-weights vs PPO
- Draft A says: if a learned policy is trained at all, ES-style/CMA-ES-on-weights (Evo-Sparrow pattern) is lower-risk than PPO; PPO only enters if BC+league infra is built anyway.
- Draft B says: PPO is the right engine for the learned branch — no top-of-leaderboard CMA-ES-on-weights win exists in this competition family; every Orbit Wars pipeline used PPO; ES is 3-10x data-inefficient and covariance-limited at network scale.
- Draft C says: PPO is the conditional fallback; CMA-ES-on-network-weights "beat PPO on Sparrow at 2.6x less wall-clock" is cited in the boundary condition.
- Source check: Evo-Sparrow is real (CMA-ES LSTM matched PPO at equal game budget, 40 vs 107 min) but is a research benchmark, not a competition placement; the competition record is genuinely PPO/off-policy-policy-gradient (HG 1st HandyRL, Orbit Wars 1st/13th PPO). Both sides' evidence is accurate; they weight different evidence classes.
- **Verdict:** follow A's conditional structure with B's competition-record weighting: if the learned branch is exercised at SMALL scale (<=~34k params) CMA-ES-on-weights is the lower-risk default (Evo-Sparrow + ES horizon tolerance); if the branch is exercised at NETWORK scale with BC+league infrastructure, PPO is the proven competition engine. The draft commits: small-policy evolutionary optimization first, PPO as the scale-up path — and engages B's "no CMA-ES-on-weights competition win" caveat honestly.

## Conflict 3: "RL can train here" framing — feasibility emphasis
- Draft A: "RL can train here. That is where the good news ends." — feasibility true, superiority fails.
- Draft B: the throughput math "falsifies the 'RL is infeasible on a Mac' objection" — used to argue FOR RL primary.
- Source check: both cite the same measurements (10M steps ≈ 1-3.5h, 100M ≈ 11-34h). No factual disagreement — same numbers, opposite rhetorical weight.
- **Verdict:** no factual conflict; the synthesizer states the measurement once (feasible) and resolves the rhetorical dispute via Conflict 1's verdict (feasible but not primary).

## Conflict 4: BC-only submission value
- All three drafts agree BC-only is an early submission and permanent fallback. Draft B additionally argues BC is "the fastest validator of every representation decision" (yijieyuan's stated use) — C says the same. No conflict. Adopt the strongest framing.

## Conflict 5: Citation-ID risk (flagged for cite-check)
- Draft C cites `250807522-evolutionary-optimization-of-deep-learning-agents-for-sparrow-mahjong` (the deprecated abstract id; full text is the `-2` variant) and similar truncation risks in A/B (`github-kenkenkengo0421kaggriculture-github` vs `github-kenkenkengo0421kaggriculture`). The synthesizer must verify every wikilink resolves to a substantive (non-deprecated) note; the step-14.5 cite-check will re-verify.
