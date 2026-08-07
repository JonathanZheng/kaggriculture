## Run directives

Auto-selected for this run in step 1; binding wherever they adjust a default in your prompt. Absent instructions here leave your prompt's defaults untouched.

- register: analyze
- inference depth: deep

### Register posture

Default evaluative posture (this run confirms your prompt's defaults).
Write authoritative analysis: commit to the positions the evidence
supports, engage the strongest counterarguments explicitly, and rank
when the query asks which option wins. No adjustment to your prompt.

### Domain notes

Sourcing runs on two legs that must be weighted differently. Leg one is academic: arXiv cs.LG / cs.AI / cs.NE, Semantic Scholar and OpenAlex citation chains for the canonical method papers (PPO, MuZero, CMA-ES, MCTS surveys, behavior cloning and DAgger, rolling horizon evolutionary algorithms). Leg two is practitioner gray literature, and for the decisive question of what actually wins it outranks leg one: Kaggle competition writeups and forum threads, public winning-agent repositories on GitHub, and postmortems from Halite, Lux AI, Kore Fleets, and Hungry Geese. Evidence norm: a documented competition placement with a public repository and a stated compute budget beats a paper's benchmark claim, because published RL results are almost never optimized for a 1 second CPU-only action budget. Whenever citing a paper as evidence that a method is feasible here, check and report its compute footnote (env steps, wall clock, hardware); papers that assume GPU fleets and hundreds of millions of environment steps are evidence about the method, not evidence about feasibility on a single Mac. Recency: core method papers are stable and 2015 onward remains canonical, but competition evidence should skew recent (Lux AI S2 and S3, Kore 2022 onward) since tooling and baselines moved. Also seek adversarial sources explicitly: critiques of deep RL sample efficiency, reports of heuristics beating learned policies in constrained competitions, and negative results on MCTS under tight time budgets.

### Inference depth

DEEP inference. Explicit inference chains are licensed WITH
provenance stated: when no source states X but sourced claims A and B
jointly imply it, say so in exactly that shape, citing A and B. Never
present an inference as a sourced fact; the citation checker verifies
number-bearing sentences pair-by-pair and an inference dressed as a
quote or finding will be flagged. Audited absences (what the record
should contain but does not) are reportable findings.
