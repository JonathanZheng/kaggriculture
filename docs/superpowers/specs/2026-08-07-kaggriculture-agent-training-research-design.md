# Research Design: Techniques for Training a Kaggriculture Agent

Date: 2026-08-07
Status: approved, pending pipeline run

## Origin

User request: "i want you to research on the techniques i can use to train my agents."

Scoped through the brainstorming skill into the canonical research query below. Three
scoping decisions were made by the user:

1. **Coverage**: full spectrum of agent-construction techniques ranked by fit, not a
   pure machine learning survey and not a meta-study of past competitions. Prior
   competition results serve as the empirical backbone rather than a standalone topic.
2. **Training compute**: a single Apple Silicon Mac. No GPU cluster, no cloud budget.
   This is a hard gate that filters entire technique families.
3. **Deliverable**: a committed technique stack, a concrete build order, and an
   evaluation protocol for detecting real improvements under episode noise.

## Environment constraints that bound the answer

Established by reading `kaggriculture.py` and `kaggriculture.json` from the installed
`kaggle-environments` package, plus the competition README.

| Constraint | Value | Consequence |
| :--- | :--- | :--- |
| Per-turn action timeout | 1 second | Rules out deep per-move search and large networks |
| Episode length | 720 turns (24 per day, 30 days) | Long horizon, sparse terminal reward |
| Inference compute | 1.6 vCPU, 6.5 GiB RAM, CPU only | No GPU at submission time |
| Submission size | 100 MiB | Bounds model size and any cached tables |
| Action space | 1 farmer op, 1 op per hired hand (variable count), up to 10 ordered market orders | Compound and variable-length, not flat discrete |
| Observability | Opponent farm visible; their shed and seeds hidden | Partial observability, but mild |
| Player coupling | Indirect, through shared market prices only | Shared-resource economy race, not adversarial combat |
| Forward model | `kaggriculture.py` available locally, deterministic given a seed | Perfect simulator enables rollout planning and offline self-play |
| Submission rate | 5 per day, most recent 2 active | Leaderboard feedback is a scarce, noisy signal |

The combination of a perfect local forward model and a CPU-only 1 second inference
budget is the defining tension of this problem, and the research is expected to
resolve it.

## Canonical research query (gospel for every pipeline subagent)

> What techniques should I use to build and train a competitive agent for the
> Kaggriculture Kaggle simulation competition? Evaluate the full spectrum of
> approaches: handcrafted heuristic policies, parameter search over heuristic
> policies (CMA-ES, evolutionary strategies, Bayesian optimization), forward-model
> rollout planning and MCTS variants, imitation learning and behavior cloning, deep
> reinforcement learning (PPO and relatives), and hybrid learned-evaluation-plus-search
> designs. Rank them by fit to the following hard constraints: a 1 second per-turn
> action timeout, CPU-only inference on 1.6 vCPU with 6.5 GiB RAM, a 100 MiB
> submission limit, 720-turn episodes, a compound variable-length action space (one
> farmer op, one op per hired hand, up to 10 ordered market orders), partial
> observability of the opponent (their farm is visible, their shed and seeds are not),
> indirect two-player coupling through a shared dynamic market rather than direct
> conflict, and training compute limited to a single Apple Silicon Mac with no GPU
> cluster. Note that the exact simulator is available locally and is deterministic
> given a seed, so a perfect forward model exists. Commit to a recommended technique
> stack, give a concrete build order from baseline to strong agent, and specify an
> evaluation protocol for detecting real improvements given noisy two-player episodes
> and a 5-submission-per-day limit.

## Pipeline configuration

- **Modality**: compare. Proportionate depth per technique family, ending in a
  committed recommendation rather than a menu of options.
- **Tier**: full. All 16 steps, adversarial critics, cite-check, ship gate.
- **Scale gear**: full (roughly 55 to 80 sources).
- **Report path**: `research/notes/final_report_<vault_tag>.md`

## Required sections

1. What kind of decision problem Kaggriculture actually is
2. Technique families, one subsection each, evaluated on merit
3. Evidence from prior Kaggle simulation competitions
4. Constraint analysis: where the 1 second timeout and CPU-only inference bind
5. Committed recommendation: the stack
6. Build order, baseline to strong agent
7. Evaluation protocol and variance control
8. What evidence would change the recommendation

## Explicitly out of scope

- **Kaggriculture strategy itself** (what to plant, when to hire, how to time sales).
  That is a question the agent should answer through search or training, not a
  technique question. Including it would dilute the corpus.
- **LLM-as-agent approaches.** A 1 second turn budget on 1.6 vCPU with no network
  access at submission time rules them out at inference.

Either can be pulled back in on request, at the cost of a rerun.

## Success criteria

The run is complete only when `hyperresearch run finish <vault_tag>` reports
`"passed": true`. That gate checks report existence, required headings, length within
the profile target, citation density, tier artifacts, cite-check resolution, quote
integrity, and retracted citations. A blocked run with an honest manifest is preferred
over a shipped report that fails the gate.
