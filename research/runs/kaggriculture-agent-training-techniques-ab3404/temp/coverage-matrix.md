## Coverage Matrix — query phrase to atomic item mapping

Source of truth: `research/runs/kaggriculture-agent-training-techniques-ab3404/query.md`.
Every significant noun phrase, proper noun, technical term, and category name in the
canonical query is walked below.

| Query phrase (verbatim) | Mapped atomic item(s) | Scope check | Gap? |
|---|---|---|---|
| "build and train a competitive agent" | Sub-Q18, Sub-Q19; Entity: Handcrafted heuristic policies (covers build without train) | OK. Both verbs covered. An earlier reading that treated this as training-only would have silently dropped the non-learned families | No |
| "Kaggriculture Kaggle simulation competition" | Entity: Kaggriculture (environment); Sub-Q1 | OK | No |
| "full spectrum of approaches" | All 6 technique-family entities | OK. Six families named in the query, six entities | No |
| "handcrafted heuristic policies" | Entity 1; Sub-Q2 | OK | No |
| "parameter search over heuristic policies" | Entity 2; Sub-Q3 | OK | No |
| "CMA-ES, evolutionary strategies, Bayesian optimization" | Entity 2 sub_entities | Widened after first pass. "evolutionary strategies" is a family, not a single method, so sub_entities now also carry OpenAI-ES and natural evolution strategies, genetic algorithms, population-based training, and random/grid search baselines | No |
| "forward-model rollout planning and MCTS variants" | Entity 3; Sub-Q4, Sub-Q9, Sub-Q17 | OK. "variants" covered by sub_entities including flat Monte Carlo, beam search, and rolling horizon evolutionary algorithms | No |
| "imitation learning and behavior cloning" | Entity 4; Sub-Q5 | OK. required_fields carry an explicit demonstration data source field, since the query does not say where demonstrations would come from | No |
| "deep reinforcement learning (PPO and relatives)" | Entity 5; Sub-Q6 | Widened after first pass. "relatives" initially read as IMPALA plus AlphaZero/MuZero only, which narrowed the phrase. Now covers recurrent PPO, A2C/A3C, IMPALA, DQN family and R2D2, SAC, AlphaZero and MuZero families, and offline RL from replays | No |
| "hybrid learned-evaluation-plus-search designs" | Entity 6; Sub-Q7 | OK | No |
| "Rank them by fit" | Sub-Q8; required_formats "ranked comparison"; heading 2 | OK | No |
| "hard constraints" | scope_conditions (10 environment and compute conditions); heading 4 | OK. Each constraint is a separate scope condition, not bundled | No |
| "1 second per-turn action timeout" | scope_conditions; Sub-Q9; heading 4 | OK. Sub-Q9 asks the quantitative form (how many rollouts it buys), not just the qualitative one | No |
| "CPU-only inference on 1.6 vCPU with 6.5 GiB RAM" | scope_conditions; Sub-Q10; heading 4 | OK | No |
| "100 MiB submission limit" | scope_conditions; Sub-Q11 | OK. Covers both model weights and precomputed tables, since a table-based policy is a live option here | No |
| "720-turn episodes" | scope_conditions; Sub-Q12 | OK. Mapped to credit assignment and reward sparsity, not just episode length as a number | No |
| "compound variable-length action space" | scope_conditions; Sub-Q13 | OK. Sub-Q13 names the candidate remedies (factorization, masking, autoregressive heads, hierarchy) so the draft cannot answer it with a restatement | No |
| "one farmer op, one op per hired hand, up to 10 ordered market orders" | scope_conditions (verbatim structure retained) | OK. The dependency that hand count is itself a purchased decision is preserved, since it is what makes the space variable-length | No |
| "partial observability of the opponent" | scope_conditions; Sub-Q14 | OK. Both halves retained: farm visible, shed and seeds hidden | No |
| "indirect two-player coupling through a shared dynamic market rather than direct conflict" | scope_conditions; Sub-Q15 | OK. Sub-Q15 turns it into the live question (does self-play still pay) rather than a description | No |
| "training compute limited to a single Apple Silicon Mac with no GPU cluster" | scope_conditions; Sub-Q16 | OK | No |
| "the exact simulator is available locally and is deterministic given a seed, so a perfect forward model exists" | scope_conditions; Sub-Q17 | OK. Sub-Q17 frames it as the comparative asymmetry against competitions with hidden engines, which is where its value actually shows up | No |
| "Commit to a recommended technique stack" | Sub-Q18; required_formats "committed recommendation, not a menu"; heading 5 | OK | No |
| "concrete build order from baseline to strong agent" | Sub-Q19; required_formats; heading 6 | OK | No |
| "evaluation protocol for detecting real improvements" | Sub-Q20; required_formats; heading 7 | OK | No |
| "noisy two-player episodes" | Sub-Q20 | OK. Variance is named as the thing the protocol must defeat | No |
| "5-submission-per-day limit" | scope_conditions; Sub-Q21 | OK. Paired with the "most recent 2 active" detail from the competition rules | No |

### Headings not traceable to a verbatim query phrase

| Heading | Justification | Gap? |
|---|---|---|
| "## 3. Evidence from Prior Kaggle Simulation Competitions" | Not a verbatim query phrase. It is a user-approved required section from the design spec, and it is the evidence base the ranking in Sub-Q8 depends on. Mapped to Sub-Q22 and to the "Prior Kaggle simulation competitions" entity | No |
| "## 8. What Evidence Would Change the Recommendation" | Not a verbatim query phrase. User-approved required section. Falsification condition for the committed recommendation demanded by "Commit to a recommended technique stack" | No |

### Exclusions confirmed against the query

| Exclusion | Basis | Risk |
|---|---|---|
| Kaggriculture game strategy (crop selection, hiring cadence, sale timing) | User decision recorded in the design spec. The query asks for techniques, not for play | Low. If the draft drifts into strategy advice, the instruction critic should flag it |
| LLM-as-agent approaches at inference | User decision. Ruled out by the 1 second CPU budget in scope_conditions | Low. LLM use during development, for example generating heuristics offline, is not excluded and remains in scope |

**Result: zero `Gap? = YES` rows.** Two scope narrowings were found on the first pass
("evolutionary strategies" and "PPO and relatives") and were fixed in the decomposition
before this matrix was finalized.
