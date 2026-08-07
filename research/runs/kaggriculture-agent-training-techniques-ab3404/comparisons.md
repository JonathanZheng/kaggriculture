# Cross-locus comparisons — kaggriculture-agent-training-techniques-ab3404

Six depth investigators committed positions (see interim notes). All six independently
performed ORIGINAL measurement on the local simulator — env throughput (774–982 steps/s),
deepcopy determinism (perfect forward model verified mid-episode), town demand drains
per resource, price impact of ~100 units of supply. These measurements are the load-bearing
empirical anchors of the whole draft.

Committed positions in brief:
- **RL feasibility** (interim-rl-feasibility-vs-heuristics-on-mac-3): RL mechanically feasible on the Mac (10M steps ≈ 1–3.5 h; 100M ≈ 11–34 h) but NOT the primary stack. Conditional roles: BC warm-start, learned value for search, late PPO only if heuristic+search plateaus. High confidence on throughput; medium on the superiority verdict.
- **Search** (interim-search-under-one-second): day-granular rollout planning over macro day-plans, not per-turn MCTS. Scripted day-executor + 15–50 candidate day-plans + exact rest-of-day rollouts scored with ANALYTIC terminal value V + exact per-resource market DP. MuZero-style learned models rejected (perfect model exists; 64-TPU footnotes infeasible). Medium-high.
- **Self-play** (interim-self-play-value-under-market-coupling): self-play pays only as a component of a diverse league; pure self-play overfits the symmetric regime; opponent modeling of hidden shed/seeds is wasted. Medium-high.
- **Imitation** (interim-imitation-warmstart-value): BC on curated ladder replays is the warm-start/backbone, never the terminal agent; demonstrator selection protocol (rating_after ≥ ~75th percentile, winner-weighted, time-based holdout). Medium-high.
- **Optimizer** (interim-blackbox-optimizer-and-fitness): CMA-ES (λ≈16–24, warm-started, 3–5 restarts) + frozen CRN scenario pools (k=8–16 seeds × 2–4 opponents during search; k≥64 for champion selection). High on optimizer, medium on fitness knobs.
- **Evaluation** (interim-evaluation-protocol-under-noise): mirrored CRN seed pairs vs a fixed executable opponent pool; seed-level sign test + paired Wilcoxon; TrueSkill with per-seat ratings; S=100 screening, S=400 promotion (55%/2σ), S=1,200–2,400 champion arbitration; max 1 ladder submission/day on gated candidates. High on core design, medium on ladder specifics.

## Tension 1: Where does a LEARNED component actually enter the stack?

- **Locus A** ([[interim-rl-feasibility-vs-heuristics-on-mac-3]]) commits: RL is feasible but conditional — one condition being "learned value to guide 1s search."
- **Locus B** ([[interim-search-under-one-second]]) commits: the search uses an ANALYTIC terminal value V; MuZero-style learned models are rejected outright.
- **The cross-locus dynamic:** direct conflict on the hybrid learned-evaluation-plus-search family (required section 2's sixth family). Locus B's analytic-V design makes a learned evaluator unnecessary unless measurement shows the analytic V is wrong; Locus A kept learned value as a named conditional upgrade. The "hybrid" family therefore shrinks to "search with hand-derived V" in the committed stack, with learned V as a measured, later-stage experiment — not a core component.
- **How the draft should engage this:** Section 2 (hybrid family) and Section 5 (committed stack) must explicitly say why the hybrid family is demoted to a conditional experiment here (perfect model + analytic value proxy exist), while conceding its dominance in settings without a forward model (MuZero). Calibration: Locus A is medium on the superiority verdict; Locus B medium-high — when they conflict on whether RL enters at all, B's evidence (measured forward-model cost, measured branching) is stronger, so the draft weights B.

## Tension 2: The opponent problem — league vs ladder vs evaluation pool

- **Locus A** ([[interim-self-play-value-under-market-coupling]]) commits: if any learned component trains, the training distribution needs a diverse league (self-play + frozen checkpoints + hand-built crop-mix opponents); pure self-play overfits.
- **Locus B** ([[interim-evaluation-protocol-under-noise]]) commits: local evaluation runs against a FIXED executable opponent pool (random baseline, own champions, top open-source ladder agents from the episodes dataset), mirrored seeds.
- **Locus C** ([[interim-imitation-warmstart-value]]) commits: demonstrators are selected from the ladder by rating_after; the ladder is the ground truth for confirmation (≥30 ladder games, ΔElo prediction).
- **The cross-locus dynamic:** convergence from three independent directions — opponent-pool design is load-bearing everywhere; the ladder is the ground truth; local pools must proxy it. The three pools serve DIFFERENT functions (training distribution / evaluation benchmark / demonstration source) and the draft must not conflate them. The episodes dataset (kaggriculture-episodes) is the common raw material for all three (league seeds, pool members, demonstrators).
- **How the draft should engage this:** Section 6 (build order) must give the three pools explicitly and state that pool staleness, not agent regression, is the first hypothesis when local and ladder disagree (Locus B's falsification condition). Calibration: all three medium-high — this is the most convergent part of the corpus.

## Tension 3: The coupling is NOT uniformly weak — premium crops concentrate opponent impact

- **Locus A** ([[interim-self-play-value-under-market-coupling]]) commits: coupling is "structural, not adversarial" — town demand dominates staples (wheat 1.7T drained), so self-play value is low except as league training data.
- **Locus B** ([[interim-rl-feasibility-vs-heuristics-on-mac-3]]) and Locus C ([[interim-search-under-one-second]]) both assume the market channel is mostly exogenous (B: "fast town-demand noise dominates market dynamics"; C solves the market slice with opponent-sales scenarios).
- **The cross-locus dynamic:** Locus A's own measurement cuts against the "town dominates" intuition for PREMIUM crops: strawberry town drain is 5.5T but player overproduction of ~100–300 units (one competent player's season) crashes premium prices to the $1 floor; ~100 units of strawberry measurably moved price 2–10%. So the opponent channel is weak for staples but concentrated and real exactly where the money is (premium crops, sell timing). This RAISES the value of Locus C's exact market DP (which already handles opponent-sales scenarios) and complicates Locus A's "opponent modeling is wasted" — the opponent's premium-crop behavior is priced in through the public inventory the moment it sells.
- **How the draft should engage this:** Section 1 (what kind of decision problem) and Section 4 (constraint analysis) must state the measured coupling profile: weak-exogenous for staples, price-responsive-concentrated for premium crops. The recommended stack's market-timing component is the load-bearing response, and the self-play/league question is reframed as "who controls the premium crop supply line" rather than combat. Calibration: Locus A medium-high with named mind-changers (ladder crop-mix clustering analysis) — flag as an open question the user can settle with the episodes dataset.

## Tension 4: Search budget vs evaluation budget vs tuning budget — one compute-day, three claimants

- **Locus A** ([[interim-blackbox-optimizer-and-fitness]]) commits: CMA-ES search needs ~15k–30k candidate evaluations per compute-day at ~10 eps/s (8 workers) — "a 1–2 day job."
- **Locus B** ([[interim-evaluation-protocol-under-noise]]) commits: promotion gates cost S=400 episodes ≈ 10 min each, champion arbitration S=1,200–2,400; screening S=100.
- **Locus C** ([[interim-search-under-one-second]]) commits: in-turn rollout budgets ~50–66 day-plan sims per 1s turn (computation-free at inference — the simulator runs on the user's machine, not the submission box).
- **The cross-locus dynamic:** the three loci measure the same throughput anchor (774–982 steps/s) and converge on "episodes are cheap (≈0.75–1.3 s), so compute-day is dominated by plumbing, not throughput" — but they allocate the SAME compute-day three ways. Every champion arbitration (S=2,400) ≈ 30–50 min of the tuning day; naive combined budgets double-count. The draft must state an explicit budget split (e.g., 60% CMA-ES search / 25% evaluation gates / 15% validation) and reuse: champion evaluations and CRN pools should be SHARED between the optimizer's fitness evaluations and the evaluation protocol's gates (same seeds, same opponent pool) so tuning and evaluation are one pipeline, not three.
- **How the draft should engage this:** Section 7 (evaluation protocol) must give the shared-pipeline design and the explicit budget split; Section 6 must sequence them (tune first with cheap k, gate promotions with S=400, arbitrate champions with S=1,200–2,400). Calibration: Locus A high on optimizer but medium on fitness knobs (k sizing); the shared-pool design is the resolution both loci point to.

## Tension 5: BC warm-start is "core" only if a learned component exists

- **Locus A** ([[interim-imitation-warmstart-value]]) commits: BC warm-start on ladder replays is a CORE component (backbone), never terminal.
- **Locus B** ([[interim-rl-feasibility-vs-heuristics-on-mac-3]]) commits: the primary stack is heuristics + search with NO policy network; RL enters conditionally.
- **The cross-locus dynamic:** A's "core" claim is contingent on B's conditional branch being exercised. If the committed stack is heuristic + CMA-ES + day-plan search, there is nothing to warm-start. The reconciliation: BC is core to the LEARNED branch of the build order (which the draft must still build, because the heuristic+search plateau is expected), and its immediate, non-RL use is (a) a BC-only submission baseline (beat ladder median quickly) and (b) an imitation priors source for the day-plan candidate generator. Both loci agree "never terminal agent."
- **How the draft should engage this:** Section 6 (build order) must place BC AFTER the heuristic baseline (phase 2: BC-only submission from filtered replays) and BEFORE any RL (phase 4: BC-warm-start into league PPO), with the phase-3 measurement gate (does CMA-ES-tuned search plateau?) deciding whether the learned branch is exercised at all. Calibration: A medium-high with named mind-changers; B medium — the draft should present the learned branch as an insurance policy with a measured trigger, not a promise.

## Open questions to flag (both loci name the same mind-changer)

1. **Coupling concentration:** the episodes dataset's ladder crop-mix distribution (do premium-crop strategies cluster?) would settle Tension 3's open end. Measurable by the user in an afternoon with the dataset.
2. **Kaggriculture ladder speed on the submission box** (1.6 vCPU): every local measurement is on the M3; the draft must discount ladder confirmation expectations if submission-box episodes run slower.
3. **The ladder's hidden Elo machinery**: Locus 6 rates confidence medium on ladder specifics because the formula is unobservable (cookie-walled). Draft must present ladder deltas as noisy signals needing ≥30 games.

## Step 8 corpus-critic updates (append)

- **Tension 1 (learned component):** adversarial search for a CPU-only learned win found NO counter-example (Halite IV top-4 heuristic; 97-repo Kaggriculture field scan all heuristic; Lux S1 winner audited absence). The JAX/MLX sim-rewrite is the only named overturn lever (Craftax 250x, RLX >1M steps/s on MLX-native envs) — draft must price rewrite-vs-not in the RL-feasibility section.
- **Tension 2 (opponent pools):** strengthened. ConnectX same-envelope-class evidence (minimax/AB dominant, no pure-RL winner); Lux S3 4th = pure imitation from scraped episodes (supports BC backbone). Ladder composition analysis is a user-side local task on the episodes dataset.
- **Tension 4 (budget split):** CMA-ES noise degradation now evidence-mandatory for the CRN frozen-pool design (GECCO'23; multiplicative-noise paper); AS-CMA-style adaptive sampling is a cheap add. BayesOpt rejected on noisy ≥10-dim evidence (EVCO'26).
- **Tension 3 (coupling):** arXiv 2412.02057 directly supports day-plan rollout planning beating reactive RL in a market-coupled farming sim — the search commitment is the strongest-supported component.
- **Open questions:** add "measure within-pair CRN correlation r(D_s) locally before evaluation gates go live" (G7); "pilot: JAX/MLX sim rewrite viability and speedup" (G3).
