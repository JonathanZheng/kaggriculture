---
title: 'Interim: evaluation-protocol-under-noise'
id: interim-evaluation-protocol-under-noise
tags:
- kaggriculture-agent-training-techniques-ab3404
- locus-evaluation-protocol-under-noise
created: '2026-08-06T17:40:12.124974Z'
updated: '2026-08-06T19:43:03.782641Z'
status: review
type: interim
tier: practitioner
content_type: blog
deprecated: false
summary: 'Commits a local evaluation protocol for Kaggriculture: mirrored CRN seed
  pairs (both seats, pre-registered seed set, byte-identical replay assertions) with
  seed-level sign test + paired Wilcoxon on bank differences as decision stats; TrueSkill
  with per-seat ratings as accounting layer plus an explicit 3-cycle intransitivity
  audit before promotion; sample-size gates S=100/400/1200-2400 seeds (2.5/10/30-60
  min at the measured 1.36 ep/s on this Mac), matching Wise''s binomial table and
  the AlphaGo 55%-in-400 bar; ladder strategy of max 1 submission/day on gated candidates,
  >=30-game confirmation against locally predicted DeltaElo with ladder K fitted from
  the public episodes dataset, validation episodes as crash smoke tests, and pool-staleness
  (not agent regression) as first hypothesis on local-vs-ladder mismatch.'
---

# Interim: evaluation-protocol-under-noise

Locus: how to reliably detect a real improvement in Kaggriculture given noisy two-player episodes, a seed-deterministic simulator, and a 5-submission-per-day / 2-active ladder limit.

## 1. Why evaluation, not technique, is the binding constraint

The agent improvement loop is bounded by measurement, not by algorithm choice. Two facts make this concrete:

- **Seed determinism is the single biggest asset in the protocol.** The simulator is deterministic given a seed (scaffold domain notes; verified locally). Two agents evaluated on the same seed experience the same market trajectory, town consumption, and offers. This enables common-random-numbers (CRN) pairing that eliminates the dominant variance component — "which market trajectory the episode drew" — before any statistics run. The general result that CRN can *harm* if the two policies' returns are negatively correlated across shared samples (Yadav et al. 2026, Prop. 1, `using-common-random-numbers-for-simulation-based-planning-with-rollouts`) is a caveat to check empirically, not a reason to abandon pairing; in their Ludo application (a stochastic two-player board game, 5000-game eval) the dependent-seeding scheme dominated independent seeding for UCT win rate.
- **Noise levels are high enough to fabricate decisions.** Henderson et al. (`170906560-deep-reinforcement-learning-that-matters`) showed that splitting 5 identical-seed runs and averaging produced learning curves statistically distinguishable by a 2-sample t-test (t=-9.09, p=0.0016) — seed noise alone can invent a treatment effect at the sample sizes the literature treats as normal. A protocol that decides on <5 seeds per comparison is making noise-driven decisions.

Measured environment speed on this Mac (local benchmark, trivial agent, `kaggle_environments` 2026-08-07): **982 env steps/s ≈ 1.36 episodes/s** (720 steps/episode). This is the ceiling for trivial agents; heavier inference (MCTS rollouts, learned policies) lowers it. The power math below uses this number so every gate has a wall-clock price.

## 2. Evidence base

- `196-nips-2006-trueskill-a-bayesian-skill-rating-system` — corpus copy is a low-fidelity page (makerhacker boilerplate); citation stands, algorithm known: factor graph over Gaussian skills (μ, σ), dynamic draw margin from a draw probability, pairwise + team games. Used here for its uncertainty tracking (σ) and principled draw handling.
- `210500839-elo-ratings-for-large-tournaments-of-software-agents-in-asymmetric-gam` (abstract) + full-text `elo-ratings-for-large-tournaments-of` (Wise 2021, 75pp): binomial required-sample-size table (his Table 5); asymmetric-game treatment (two ratings per agent, one per side; ρ = seat handicap via ANOVA); constant-sum rating drift in small pools; the AlphaGo acceptance bar (≥55% wins in 400 games ≈ 1.4σ, ~92% confidence, ~35 Elo points); "differences of ~10 Elo are detectable but only ≥20 should be considered meaningful"; margin-of-victory score mapping z = Δ²/(Δ²+2δ²); tournament guidelines (freeze champions, train against a mix of recent opponents, keep move selection stochastic to avoid pathological styles).
- `190909849-multiagent-evaluation-under-incomplete-information` + fetched full text (`multiagent-evaluation-under-incomplete-information`, Rowland et al.): Elo has no predictive power in intransitive games; sample complexity for ranking under noisy outcomes scales O(ε⁻² log) per pair (his Thm C.1: N_{s,s′} > 0.5|S|²ε⁻²log(|S|²/δ) per pair for BatchElo accuracy ε); adaptive pairwise allocation (ResponseGraphUCB) that stops when pair outcomes are resolved; propagating outcome uncertainty into ranking uncertainty.
- `220104480-learning-to-identify-top-elo-ratings-a-dueling-bandits-approach` (abstract): adaptive match scheduling for identifying top Elo with Õ(√T) regret, O(1) per-step memory/time, tailored to gradient-based Elo updates.
- `170906560-deep-reinforcement-learning-that-matters`: seed variance fabricates effects at n≈5; bootstrap CIs; reward-rescaling sensitivity; codebase sensitivity.
- `using-common-random-numbers-for-simulation-based-planning-with-rollouts` (Yadav et al. 2026, RLJ): XI (independent) vs XD (full CRN) vs XDD (depth-dependent); Prop. 1 (CRN can increase variance when cross-covariance of returns is negative); Thm 2 (XDD ≤ XI when policies agree after depth d); Ludo: dependent seeding dominates win rate over 5000 games; practical message: CRN is a "simple seeding trick" that usually dominates, with a checkable failure mode.
- `kaggriculture-episodes` (public dataset, refreshed daily): ladder episodes expose per-seat `rating_N`/`rating_after` (skill rating post-game), `bank_N` (final coins), `type` (`EPISODE_TYPE_PUBLIC` = ladder game, `EPISODE_TYPE_VALIDATION` = the submission's self-play check), and full replays (observations + actions, 720 steps). No train/test split — a raw log collection.
- `github-lux-ai-challengelux-design-s2-repository-for-the-lux-ai-challenge-season`: community practice of local tournament scripts to mass-evaluate agents.
- `kaggle-quick-recap-of-orbit-wars-veritable-tech-blog`: mid-competition engine change is a real hazard; ladder ranking pressure ("dopamine rush of marginal leaderboard jumps") is a real failure mode.
- Audited absence: the Kaggriculture competition page itself is a cookie-wall junk fetch (`kaggriculture-kaggle` note is 109 words of error page). The ladder's rating formula and pairing policy are NOT directly documented in the corpus; everything below that touches the ladder is inferred from `kaggriculture-episodes` fields and is flagged as such.

## 3. The protocol

### 3a. Episode design: mirrored CRN pairs over a pre-registered seed set and a fixed opponent pool

**Unit of comparison.** For candidate A vs opponent X, play *mirrored pairs*: seed s with A on seat 0 / X on seat 1, and seed s with the agents swapped. Per-seed statistic:

D_s = ½[(bank_A(seat0) − bank_X(seat1)) + (bank_X(seat0) − bank_A(seat1))]

netting out any seat effect. This is CRN at the episode level (both policies evaluated on the same MDP sample — same seed), with the seat-swap as the ANOVA control for seat handicap. Seats are rule-symmetric, but seat order can matter (market order execution order is not documented), so the mirror is load-bearing, not cosmetic. Per Wise (`elo-ratings-for-large-tournaments-of`), maintain per-seat ratings and estimate the seat handicap ρ = ½(μ_seat0 − μ_seat1) pooled over the pool; a persistently nonzero |ρ| is a red flag (engine bug or order-dependence), not a reason to skip mirroring.

**Seed set.** Pre-register a fixed ordered list of seeds (e.g., 1,024). Every candidate faces exactly the same seeds against the same pool — candidate-vs-candidate comparisons are then paired on seeds, which is where most variance reduction comes from. Sanity assertion: same seed + same agents ⇒ byte-identical replay; assert once per pool revision (guards against mid-competition engine version bumps — a documented hazard in `kaggle-quick-recap-of-orbit-wars-veritable-tech-blog`).

**Opponent pool.** A fixed set of K=6–10 *executable* agents: (1) uniform-random baseline; (2) own current champion; (3) 2–3 own historical champions; (4) 2–4 strongest open-source ladder agents from `kaggriculture-episodes` (top by `rating_after` with public code), one of them refreshed at most weekly; (5) one deliberately naive heuristic (e.g., always plant the cheapest crop) to detect degenerate play. Fixed pool = comparability across candidates and a guard against the constant-sum Elo drift of small changing pools (Wise §2.6: ratings in a small pool cannot all rise). Only refresh when the mismatch trigger in 3d fires, or when a pool member is superseded by a strictly better open-source agent.

**Decision statistics.** Primary: seed-level sign test on D_s (binomial on S seeds) and the paired Wilcoxon signed-rank on D_s (uses margins; more powerful near ties). Secondary, for diagnostics only: bank-margin mapping z = Δ²/(Δ²+2δ²) (Wise §7.2) to see how decisive wins are. Never average fewer than ~40 seeds for any report.

### 3b. Sample sizes and power math

Unpaired binomial baseline (Wise Table 5, 1σ ≈ 84% / 1.5σ ≈ 93% / 2σ ≈ 98% confidence of detecting the direction):

| True win rate vs 50% | Elo equiv. | games @1σ | @1.5σ | @2σ |
|---|---|---|---|---|
| 51.4% | 10 | 2,415 | 5,433 | 9,658 |
| 53.6% | 25 | 387 | 870 | 1,546 |
| 55.0% | 34.9 | 199 | 448 | 796 |
| 57.2% | 50 | 97 | 218 | 388 |

The seed-level sign test is a binomial on S *seed-level* outcomes, so the same table applies with S in place of games — and S=400 seeds (800 episodes, ≈10 min at 1.36 ep/s) is exactly the 2σ bar for the 55% gate. This matches the AlphaGo bar (55%/400 games ≈ 92% confidence; Wise §6.3) and is deliberately a touch stricter because submissions are scarce here.

**Gates (all locally, in minutes):**

1. **Screening gate** — S=100 mirrored seeds (200 ep, ~2.5 min) vs the current champion only. One-sided p<0.10 on the sign test. Kills obviously worse candidates; survivors proceed.
2. **Promotion gate** — S=400 seeds (800 ep, ~10 min) vs the champion **and** the full pool round-robin (K=9 ⇒ 9×400×2 = 7,200 ep, ~88 min, run overnight). Promote only if: sign-test 95% CI lower bound > 0.50 (at p̂=0.55, 400 seeds ⇒ 2σ), paired Wilcoxon p<0.05 on D_s, and no intransitivity flag (3c).
3. **Champion arbitration** (two strong candidates both pass) — escalate to S=1,200–2,400 seeds (29–58 min) or TrueSkill σ-stopping: promote when P(μ_new > μ_champ) > 0.975 from posteriors over the shared schedule.

CRN bonus: within-seed outcomes share the market trajectory, so the seed-level variance is typically below the unpaired binomial — measure the actual seed-level win-rate variance on each pool revision and report the effective n multiplier; treat the table above as the conservative floor. If measured within-pair correlation comes out ≤ 0 (CRN Prop. 1 regime), fall back to unpaired sampling and double S.

All of this fits a single Mac day several times over; the binding constraint is the ladder, not local compute. Cost of a full evaluation day (screening ~10 candidates + 1 promotion round): well under 3 hours of wall clock.

### 3c. Rating machinery

- **Accounting layer: TrueSkill** (`196-nips-2006-...`) over the round-robin schedule, with per-seat ratings (Wise's two-rating asymmetric scheme: track (μ,σ) for seat 0 and seat 1 separately; ρ = seat handicap; use the mean as the agent strength). Rationale: (i) σ gives a principled, uncertainty-aware ranking of the pool; (ii) the dynamic draw margin handles near-ties (bank differences within a margin ⇒ draw) without arbitrary thresholds; (iii) σ-stopping for arbitration.
- **Decision layer: paired binomial/Wilcoxon**, not Elo deltas. Elo has no predictive power in intransitive games (Rowland et al.); Kaggriculture's shared market makes meta-cycles plausible (A beats B beats C beats A through market niches). The Elo of a small pool also drifts (Wise §2.6 constant-sum). So: Elo/TrueSkill deltas are used for ranking and scheduling, never alone for promotion.
- **Intransitivity audit** — at each pool revision, build the empirical win matrix over pool ∪ {champion, candidate} and check for 3-cycles. If the candidate beats the champion but loses to a pool member the champion beats, promotion becomes opponent-dependent: report the cycle, do not promote on the head-to-head alone. This is the cheap practical substitute for α-Rank (Rowland et al.) and is the mechanism that prevents ladder overfitting (a candidate tuned against one opponent's style).
- **Dueling-bandit scheduling** (`220104480-...`, Õ(√T) regret, constant memory) only pays off when N candidates is large and games are the bottleneck. At 1.36 ep/s, games are cheap; round-robin + gates is simpler and sufficient. Revisit if episode speed collapses (heavy inference agents) or candidate count grows past ~8 per week.

### 3d. Ladder submission strategy (5/day, 2 active) and mismatch detection

1. **Validation gate.** The ladder runs a self-play check per submission (`EPISODE_TYPE_VALIDATION` in `kaggriculture-episodes`). Treat it as a crash/timeout smoke test only — it is not strength evidence.
2. **Submission budget.** Never burn a submission on an un-gated candidate. Standard rhythm: keep the champion in one active slot; use the second slot to ladder-confirm a gated candidate. Day 1: submit; Day 2: mine `rating_after` (dataset refreshes daily) and decide. Max 1 submission/day on any candidate; the remaining quota is slack for emergencies (e.g., a discovered bug fix).
3. **Ladder confirmation.** Require ≥30 ladder games before judging. Compare realized ladder rating change to the locally predicted one: convert the candidate's local pool win rates p̂_i against ladder opponents i into an expected Elo change ΔElo_pred = Σ K̂·(p̂_i − E(r_i)), where E(r_i) comes from `rating_after` in the public dataset and K̂ is *fitted from public data* (regress per-game rating deltas on outcome and rating difference across the thousands of public ladder episodes — the ladder's effective K is measurable). If realized ΔElo is below the predicted 95% CI, stop and diagnose rather than iterate blindly.
4. **Mismatch triggers.** (a) Realized vs predicted ΔElo gap over ≥30 games; (b) local pool win rate >65% for a month with stalled ladder `rating_after` growth — the ladder metagame has moved (new participant metas) and the pool is stale; (c) an intransitivity flag from 3c. Response to all three: refresh the pool from the daily dataset's top `rating_after` agents (executable ones only), re-run the round-robin, and re-audit. Pool staleness, not agent regression, is the first hypothesis when local and ladder disagree — the episodes dataset exists precisely to catch this.
5. **Anti-overfitting rules.** Freeze pool members (never re-fit a pool agent from scratch — a drifting reference invalidates all comparisons); keep move selection of candidates stochastic when possible (Wise's tournament guideline); resist the "marginal leaderboard jump" dopamine loop (`kaggle-quick-recap-of-orbit-wars-...`): only promote through the gates, never on a single ladder blip.

## Committed position

**Protocol in one paragraph:** Evaluate locally on mirrored CRN seed pairs — every candidate plays every pool agent on both seats over a pre-registered seed set, with byte-identical-replay assertions — using the seed-level sign test plus paired Wilcoxon on bank differences as decision statistics, TrueSkill (per-seat, with seat-handicap ρ estimated by ANOVA) as the accounting layer, and an explicit 3-cycle intransitivity audit before any promotion. Sample sizes: S=100 seeds (~2.5 min) screening gate, S=400 seeds (~10 min) promotion gate at the 55%-win-rate / 2σ bar (matching Wise's table and the AlphaGo 55%-in-400 bar), S=1,200–2,400 seeds for champion arbitration; all affordable at the measured 1.36 ep/s. Submit to the ladder at most once per day per gated candidate, confirm with ≥30 ladder games against the locally predicted ΔElo (ladder K fitted from the public episodes dataset), treat validation episodes as crash smoke tests, and treat realized-vs-predicted ΔElo gap, pool win rate >65% with stalled rating, or intransitivity flags as pool-staleness triggers — refresh the pool from the daily dataset rather than retuning blind. **Confidence: HIGH** on the core design (CRN mirrored pairs + binomial gates + fixed executable pool: directly supported by the CRN Ludo result, Wise's sample-size table, the AlphaGo bar, and the seed-variance critique, all validated against the locally measured 1.36 ep/s); **MEDIUM** on the ladder-specific details (rating formula and pairing policy are an audited absence — the competition page is cookie-walled; inferred from `kaggriculture-episodes` fields and falsifiable by fitting K from public data). **What would change my mind:** (1) measured within-pair outcome correlation ≤ 0 on real agents → CRN Prop. 1 regime, fall back to unpaired with doubled S; (2) evidence the ladder rating responds to bank margin rather than win/loss → switch the decision statistic to the margin-weighted mapping; (3) episode speed dropping >10× under heavy inference → dueling-bandit scheduling and the screening hierarchy become binding; (4) ladder pairings shown to be Elo-stratified → reweight local predictions by the observed opponent rating distribution from the episodes dataset.
