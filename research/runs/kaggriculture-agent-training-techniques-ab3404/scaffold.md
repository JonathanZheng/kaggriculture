# Scaffold: kaggriculture-agent-training-techniques-ab3404

PRIVATE PLANNING DOCUMENT. This file must not appear, in whole or in part, in the
final report.

## User Prompt (VERBATIM, gospel)

> i want you to research on the techniques i can use to train my agents. use the /brainstorm skill too

The above is the raw invocation. It was scoped through the brainstorming skill into the
canonical research query, which the user explicitly approved. The canonical query lives
at `research/runs/kaggriculture-agent-training-techniques-ab3404/query.md` and is what
every subagent receives verbatim.

## Run config

| Field | Value |
| :--- | :--- |
| vault_tag | kaggriculture-agent-training-techniques-ab3404 |
| query_file_path | research/runs/kaggriculture-agent-training-techniques-ab3404/query.md |
| modality | compare |
| pipeline_tier | full (confirmed by step 1) |
| scale gear | full (55 to 80 sources) |
| report path | research/notes/final_report_kaggriculture-agent-training-techniques-ab3404.md |
| design spec | docs/superpowers/specs/2026-08-07-kaggriculture-agent-training-research-design.md |

## Modality classification rationale

**compare.** The query names seven technique families and asks for them to be ranked
against a fixed constraint set, ending in a committed recommendation. That is
proportionate per-entity depth plus a decision, which is the compare signature rather
than collect (no enumerative coverage of entities with named fields) or synthesize (the
thesis is the recommendation, but it is reached by comparison rather than by argument
from evidence chains).

Secondary argumentative load is real and should not be relaxed: the recommendation must
be defended against the strongest case for the families it rejects, particularly deep
reinforcement learning, which carries the most prestige and the worst constraint fit.

## Tier rationale

**full.** The query is argumentative, spans seven technique families with a real
literature behind each, and the cost of a wrong answer is high because the user will
act on it. Light tier would skip the depth investigations and the adversarial critics,
which are exactly what protects against a plausible-sounding but constraint-blind
recommendation.

## Domain grounding (established from source, not assumed)

Read from the installed `kaggle-environments` package (`kaggriculture.py`, 1058 lines,
and `kaggriculture.json`) and the competition README and AGENTS.md.

- `actTimeout = 1` second per turn. Verified in `kaggriculture.json`.
- `episodeSteps = 720`, `turnsPerDay = 24`, 30 days.
- Submission environment: 1.6 vCPU, 6.5 GiB RAM, 8 GiB disk, 100 MiB submission, no GPU.
- Action dict shape: `{"farmer": [op, ...], "hands": [[op, ...], ...], "market": [[op, ...], ...]}`
  with market capped at `maxMarketOrdersPerTurn = 10`. Invalid actions are silent no-ops,
  which matters for debugging and for any random-search method.
- Hand count varies by day and is a purchased resource (`HIRE` costs `fib(n)`), so the
  action vector length is a function of the agent's own prior decisions.
- Opponent farm tiles, money, and positions are public; their shed and seed slots are not.
- Interaction is mediated entirely by shared market inventory and prices. There is no
  mechanism to act on the opponent's tiles.
- The simulator is local, pure Python, and deterministic given `seed`. A perfect forward
  model exists, which is the single most important asymmetry versus competitions with a
  hidden or expensive engine.
- Market prices persist across days and respond to both players' orders plus monotonically
  growing town consumption. Environment is nonstationary by design.
- Leaderboard feedback is rate limited: 5 submissions per day, most recent 2 active.

## Wrapper requirements

None. No `research/prompt.txt`, no `research/wrapper_contract.json`. Standard report
path and standard citation format apply.

## Required section headings (binding on step 1 decomposition)

1. What kind of decision problem Kaggriculture actually is
2. Technique families, one subsection each, evaluated on merit
3. Evidence from prior Kaggle simulation competitions
4. Constraint analysis: where the 1 second timeout and CPU-only inference bind
5. Committed recommendation: the stack
6. Build order, baseline to strong agent
7. Evaluation protocol and variance control
8. What evidence would change the recommendation

## Out of scope (user decision, do not expand)

- Kaggriculture game strategy itself (crop selection, hiring cadence, sale timing).
- LLM-as-agent approaches at inference time, ruled out by the 1 second CPU budget.

## Expected tensions to force into the draft

Seeded from domain reading, to be confirmed or overturned by steps 3 through 7. These
are hypotheses for the loci analysts, not conclusions.

1. **Perfect forward model versus 1 second inference.** Having the exact simulator argues
   for search, but the per-turn budget may allow only a handful of rollouts over a
   720-step horizon. Does search pay at this budget, or does it collapse to a
   one-ply greedy evaluation?
2. **Deep RL prestige versus single-Mac reality.** The literature that would be cited most
   is the literature the user can least afford to run. Where is the honest boundary?
3. **Self-play value under indirect coupling.** Self-play is standard for two-player games,
   but coupling here runs only through market prices. Is opponent modeling worth anything,
   or is this closer to a single-agent optimization problem with a noisy exogenous market?
4. **Action-space factorization.** The compound variable-length action space is the main
   obstacle to any learned policy. Factorization, autoregressive heads, and action masking
   each have costs. This may be the real bottleneck rather than algorithm choice.
5. **Evaluation noise versus submission scarcity.** With 5 submissions per day and high
   episode variance, local evaluation design may matter more than any training technique.

## Notes

Vault is fresh: 0 notes at run start, so there is no prior corpus to reuse. Every source
in this run is newly fetched.
