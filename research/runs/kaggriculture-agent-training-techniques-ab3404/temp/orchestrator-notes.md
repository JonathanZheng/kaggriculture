# Orchestrator notes — kaggriculture-agent-training-techniques-ab3404

Private thinking. Not for the report. Written during the step 2 fetcher wave.

## Emerging thesis (provisional, pre-corpus)

The query looks like a machine learning question and is probably not one. Four facts,
already established from primary source rather than from the literature, push hard in
one direction:

1. **`actTimeout = 1` second, CPU-only, 1.6 vCPU.** Confirmed in `kaggriculture.json`.
2. **The simulator is pure single-threaded Python.** Confirmed by reading
   `kaggriculture.py`. There is no JAX backend, no vectorized environment, no batched
   stepping. This is the fact that most cleanly separates Kaggriculture from Lux AI S3,
   which shipped a GPU-parallelized JAX environment specifically to make RL tractable.
3. **Training compute is one Mac.** User-stated, no GPU cluster.
4. **A perfect deterministic forward model is local.** Unusual and valuable.

Facts 2 and 3 compound rather than add. Deep RL needs environment steps in the millions.
If the environment steps at, say, low thousands per second single-threaded, and an episode
is 720 steps, then even with all performance cores saturated the throughput ceiling is
modest. The binding constraint on deep RL here is almost certainly not the gradient
computation, which a Mac handles fine for a small network, but ENVIRONMENT THROUGHPUT.
That reframes the whole feasibility question and is the number I most want from the
corpus. If a fetcher can pin the steps-per-second figure, the RL section writes itself.

**Provisional committed position:** the recommendation is a heuristic policy with a
tuned parameter vector, refined by black-box optimization (CMA-ES most likely), with a
shallow forward-model rollout used selectively where the branching factor is small
enough to afford it. Deep RL is not rejected because it is bad. It is rejected because
the ratio of what it costs to what it returns is unfavorable given one Mac and a pure
Python simulator, and because the same effort spent on heuristic quality and evaluation
discipline buys more leaderboard positions.

**What would overturn this:** a documented case of someone training a competitive agent
for a comparable Kaggle simulation competition on a single consumer machine with no GPU.
Batch 1 (Orbit Wars) and batch 4 (compute footprints) are the ones most likely to produce
it. I have deliberately instructed those fetchers to capture stated compute budgets
verbatim, precisely so this position can be falsified rather than merely asserted.

## Tensions I expect the corpus to surface

1. **Prestige versus affordability.** The literature volume is inversely correlated with
   affordability here. There are thousands of PPO papers and very few "we tuned 40
   heuristic parameters with CMA-ES and placed top 10" writeups, because the latter is
   not publishable. The corpus will therefore be structurally biased toward the answer
   the user cannot afford. The 14 adversarial searches exist to counteract exactly this,
   and the draft must name the bias explicitly rather than quietly inheriting it.

2. **The Halite random-numbers datum.** If the Two Sigma claim holds up under primary
   verification, it is close to decisive rhetorically: a team that built an ML bot found
   the ML contributed nothing measurable because the heuristics dominated. I have told
   batch 3 to verify it against the primary source rather than accept the search snippet,
   because a claim this convenient is exactly the kind that turns out to be a paraphrase
   of something weaker.

3. **Search under a 1 second budget.** Having a perfect model argues for search. But how
   many full 720-step rollouts fit in 1 second of pure Python? Possibly very few. The
   honest answer may be that useful search here is not tree search over the full game but
   short-horizon evaluation of a handful of candidate action sequences, which is closer
   to RHEA than to MCTS. RHEA is also a better structural fit because the day is a natural
   planning horizon of 24 turns and RHEA plans sequences rather than single moves. I
   suspect RHEA is the underrated answer in this whole analysis and I have weighted
   batch 6 accordingly.

4. **Imitation learning was resurrected mid-planning.** Before the searches I had it as
   the weakest family because the demonstration source was unclear. Then the Kaggriculture
   competition turned out to publish full public replays of every ladder game, with a
   public episodes dataset already assembled. That changes the picture: behavior cloning
   from strong opponents' replays is cheap, supervised, CPU-trainable, and needs no
   environment interaction at all, which sidesteps the throughput problem entirely. It may
   be the single best value-per-effort option and it also composes with the heuristic
   approach rather than competing with it. Batch 9 is checking whether the replay data is
   genuinely usable for supervised learning.

5. **Weak coupling undercuts self-play.** Standard two-player wisdom says self-play. But
   players never touch each other's tiles. The only channel is market prices. If that
   channel is weak, this is closer to a single-agent optimization problem against a
   stochastic exogenous market, and elaborate opponent modeling is wasted effort. If the
   channel is strong, market timing against an opponent's sell schedule becomes the game.
   This is genuinely open and is a strong candidate for a dialectical locus in step 4.

6. **Evaluation may dominate everything.** With 5 submissions per day and high episode
   variance, the bottleneck on improvement is measurement, not technique. Because the
   simulator is seed-deterministic, paired comparisons on common random numbers are
   available and should sharply cut the games needed to detect a given effect. I expect
   this to be the most actionable section of the report and it is under-weighted in the
   heading structure, so step 10 curation should compensate.

## Structural note for later steps

The required headings put the technique evaluation before the constraint analysis. That
ordering risks the draft evaluating techniques in the abstract and then bolting on
constraints. The synthesizer should be instructed to let section 1 establish the
constraint envelope so that section 2's per-family evaluation is already constraint-aware.
Otherwise section 2 reads like a textbook survey and section 4 reads like a retraction.

## Watch items

- Two URLs appear in two batches (the Orbit Wars recap blog, the Kaggriculture episodes
  dataset). Deduplication happens at the vault level. Verify at the coverage check that
  this did not produce duplicate notes.
- OpenAlex relevance was poor when sorted by citation count; the academic leg of the
  corpus therefore leans on directly-specified arXiv IDs rather than on discovery. If any
  of those IDs are wrong the fetch will fail visibly. Check the failure list at the
  coverage step and re-derive any that miss.
- Semantic Scholar returned 429 on every request. If a later step needs citation counts,
  use `hyperresearch sources score` rather than the S2 API directly.
