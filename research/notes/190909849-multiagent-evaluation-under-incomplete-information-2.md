---
title: '[1909.09849] Multiagent Evaluation under Incomplete Information'
id: 190909849-multiagent-evaluation-under-incomplete-information-2
tags:
- kaggriculture-agent-training-techniques-ab3404
- evaluation
- multiagent-evaluation
created: '2026-08-06T16:50:40.911933Z'
updated: '2026-08-06T19:43:03.927298Z'
source: https://ar5iv.labs.arxiv.org/html/1909.09849
source_domain: ar5iv.labs.arxiv.org
fetched_at: '2026-08-06T16:50:40.910416Z'
fetch_provider: builtin
status: evergreen
type: note
tier: institutional
content_type: paper
deprecated: false
summary: '[1909.09849] Multiagent Evaluation under Incomplete Information'
utility_score: 16.0
---

[1909.09849] Multiagent Evaluation under Incomplete Information
\DeclareBoldMathCommand
\balpha
α
𝛼
\alpha
Multiagent Evaluation under Incomplete Information
Mark Rowland
1,∗
markrowland@google.com
&Shayegan Omidshafiei
2,∗
somidshafiei@google.com
&Karl Tuyls
2
karltuyls@google.com
Julien Pérolat
1
perolat@google.com
&Michal Valko
2
valkom@deepmind.com
&Georgios Piliouras
3
georgios@sutd.edu.sg
&Rémi Munos
2
munos@google.com
1
DeepMind London
2
DeepMind Paris
3
Singapore University of Technology and Design
∗
Equal contributors
Abstract
This paper investigates the evaluation of learned multiagent strategies in the incomplete information setting, which plays a critical role in ranking and training of agents.
Traditionally, researchers have relied on Elo ratings for this purpose, with recent works also using methods based on Nash equilibria.
Unfortunately, Elo is unable to handle intransitive agent interactions, and other techniques are restricted to zero-sum, two-player settings or are limited by the fact that the Nash equilibrium is intractable to compute.
Recently, a ranking method called
α
𝛼
\alpha
-Rank, relying on a new graph-based game-theoretic solution concept, was shown to tractably apply to general games.
However, evaluations based on Elo or
α
𝛼
\alpha
-Rank typically assume noise-free game outcomes, despite the data often being collected from noisy simulations, making this assumption unrealistic in practice.
This paper investigates multiagent evaluation in the incomplete information regime, involving general-sum many-player games with noisy outcomes.
We derive sample complexity guarantees required to confidently rank agents in this setting.
We propose adaptive algorithms for accurate ranking, provide correctness and sample complexity guarantees, then introduce a means of connecting uncertainties in noisy match outcomes to uncertainties in rankings. We evaluate the performance of these approaches in several domains, including Bernoulli games, a soccer meta-game, and Kuhn poker.
1
Introduction
This paper investigates evaluation of learned multiagent strategies given noisy game outcomes.
The Elo rating system is the predominant approach used to evaluate and rank agents that learn through, e.g., reinforcement learning
[
12
,
42
,
43
,
35
]
. Unfortunately,
the main caveat with Elo is that it cannot handle intransitive relations between interacting agents, and as such its predictive power is too restrictive to be useful in non-transitive situations (a simple example being the game of
Rock-Paper-Scissors
).
Two recent empirical game-theoretic approaches are
Nash Averaging
[
3
]
and
α
𝛼
\alpha
-Rank
[
36
]
.
Empirical Game Theory Analysis (EGTA) can be used to evaluate learning agents that interact in large-scale multiagent systems, as it remains largely an open question as to how such agents can be evaluated in a principled manner
[
48
,
49
,
36
]
.
EGTA has been used to investigate this evaluation problem by deploying empirical or meta-games
[
51
,
52
,
53
,
54
,
37
,
38
,
47
]
.
Meta-games abstract away the atomic decisions made in the game and instead focus on interactions of high-level agent strategies, enabling the analysis of large-scale games using game-theoretic techniques. Such games are typically constructed from large amounts of data or simulations.
An
evaluation
of the meta-game then gives a means of comparing the strengths of the various agents interacting in the original game (which might, e.g., form an important part of a training pipeline
[
26
,
25
,
42
]
) or of selecting a final agent after training has taken place (see
Fig.
1(a)
).
Both Nash Averaging and
α
𝛼
\alpha
-Rank assume noise-free (i.e., complete) information, and while
α
𝛼
\alpha
-Rank applies to general games, Nash Averaging is restricted to 2-player zero-sum settings.
Unfortunately, we can seldom expect to observe a noise-free specification of a meta-game in practice, as in large multiagent systems it is unrealistic to expect that the various agents under study will be pitted against all other agents a sufficient number of times to obtain reliable statistics about the meta-payoffs in the empirical game.
While there have been prior inquiries into approximation of equilibria (e.g., Nash) using noisy observations
[
15
,
28
]
, few have considered evaluation or
ranking
of agents in meta-games with incomplete information
[
53
,
40
]
.
Consider, for instance, a meta-game based on various versions of AlphaGo and prior state-of-the-art agents (e.g., Zen)
[
48
,
41
]
;
the game outcomes are noisy, and due to computational budget not all agents might play against each other.
These issues are compounded when the simulations required to construct the empirical meta-game are inherently expensive.
Motivated by the above issues, this paper contributes to multiagent evaluation under incomplete information.
As we are interested in general games that go beyond dyadic interactions, we focus on
α
𝛼
\alpha
-Rank.
Our contributions are as follows:
first, we provide sample complexity guarantees describing the number of interactions needed to confidently rank the agents in question; second, we introduce adaptive sampling algorithms for selecting agent interactions for the purposes of accurate evaluation; third, we develop means of propagating uncertainty in payoffs to uncertainty in agent rankings. These contributions enable the principled evaluation of agents in the incomplete information regime.
(a)
(b)
Figure 1.1
:
1(a)
Illustration of converting plausible payoff matrices consistent with an empirical estimate
𝐌
^
^
𝐌
\hat{\mathbf{M}}
to empirical rankings
𝝅
^
^
𝝅
\hat{\bm{\pi}}
. The set of plausible payoff matrices and plausible rankings are shown, respectively, in grey and blue.
1(b)
Ranking uncertainty vs. payoff uncertainty for a soccer meta-game involving 10 agents. Each cluster of bars shows confidence intervals over ranking weights given an observed payoff matrix with a particular uncertainty level; payoff uncertainty here corresponds to the mean confidence interval size of payoff matrix entries.
This example illustrates the need for careful consideration of payoff uncertainties when computing agent rankings.
2
Preliminaries
We review here preliminaries in game theory and evaluation.
See Appendix
A
for related work.
Games and meta-games.
Consider a
K
𝐾
K
-player game, where each player
k
∈
[
K
]
𝑘
delimited-[]
𝐾
k\in[K]
has a finite set
S
k
superscript
𝑆
𝑘
S^{k}
of pure strategies.
Denote by
S
=
∏
k
S
k
𝑆
subscript
product
𝑘
superscript
𝑆
𝑘
S=\prod_{k}S^{k}
the space of pure strategy profiles.
For each tuple
s
=
(
s
1
,
…
,
s
K
)
∈
S
𝑠
superscript
𝑠
1
…
superscript
𝑠
𝐾
𝑆
s=(s^{1},\ldots,s^{K})\in S
of pure strategies, the game specifies a joint probability distribution
ν
​
(
s
)
𝜈
𝑠
\nu(s)
of payoffs to each player.
The vector of expected payoffs is denoted
𝐌
​
(
s
)
=
(
𝐌
1
​
(
s
)
,
…
,
𝐌
K
​
(
s
)
)
∈
ℝ
K
𝐌
𝑠
superscript
𝐌
1
𝑠
…
superscript
𝐌
𝐾
𝑠
superscript
ℝ
𝐾
\mathbf{M}(s)=(\mathbf{M}^{1}(s),\ldots,\mathbf{M}^{K}(s))\in\mathbb{R}^{K}
.
In empirical game theory, we are often interested in analyzing interactions at a higher meta-level, wherein a strategy profile
s
𝑠
s
corresponds to a tuple of machine learning agents and the matrix
𝐌
𝐌
\mathbf{M}
captures their expected payoffs when played against one another in some domain.
Given this, the notions of ‘agents’ and ‘strategies’ are considered synonymous in this paper.
Evaluation.
Given payoff matrix
𝐌
∈
(
ℝ
K
)
S
𝐌
superscript
superscript
ℝ
𝐾
𝑆
\mathbf{M}\in(\mathbb{R}^{K})^{S}
, a key task is to evaluate the strategies in the game.
This is sometimes done in terms of a game-theoretic solution concept (e.g., Nash equilibria), but may also consist of rankings or numerical scores for strategies.
We focus particularly on the evolutionary dynamics based
α
𝛼
\alpha
-Rank method
[
36
]
, which applies to general many-player games, but also provide supplementary results for the Elo ranking system
[
12
]
.
There also exist Nash-based evaluation methods, such as Nash Averaging in two-player, zero-sum settings
[
3
,
48
]
, but these are not more generally applicable as the Nash equilibrium is intractable to compute and select
[
11
,
20
]
.
The exact payoff table
𝐌
𝐌
\mathbf{M}
is rarely known; instead, an empirical payoff table
𝐌
^
^
𝐌
\hat{\mathbf{M}}
is typically constructed from observed agent interactions (i.e., samples from the distributions
ν
​
(
s
)
𝜈
𝑠
\nu(s)
).
Based on collected data, practitioners may associate a set of
plausible
payoff tables with this point estimate, either using a frequentist confidence set, or a Bayesian high posterior density region.
Figure
1(a)
illustrates the application of a ranking algorithm to a set of plausible payoff matrices, where rankings can then be used for evaluating, training, or prescribing strategies to play.
Figure
1(b)
visualizes an example demonstrating the sensitivity of computed rankings to estimated payoff uncertainties (with ranking uncertainty computed as discussed in
Section
5
).
This example highlights the importance of propagating payoff uncertainties through to uncertainty in rankings, which can play a critical role, e.g., when allocating training resources to agents based on their respective rankings during learning.
\balpha
-Rank.
The Elo ranking system (reviewed in Appendix
C
) is designed to estimate win-loss probabilities in two-player, symmetric, constant-sum games
[
12
]
.
Yet despite its widespread use for ranking
[
31
,
2
,
42
,
19
]
, Elo has no predictive power in intransitive games (e.g., Rock-Paper-Scissors)
[
3
]
.
By contrast,
α
𝛼
\alpha
-Rank is a ranking algorithm inspired by evolutionary game theory models, and applies to
K
𝐾
K
-player, general-sum games
[
36
]
.
At a high level,
α
𝛼
\alpha
-Rank defines an irreducible Markov chain over strategy set
S
𝑆
S
, called the
response graph
of the game
[
32
]
.
The ordered masses of this Markov chain’s unique invariant distribution
𝝅
𝝅
\bm{\pi}
yield the strategy profile rankings.
The Markov transition matrix,
𝐂
𝐂
\mathbf{C}
, is defined in a manner that establishes a link to a solution concept called Markov-Conley chains (MCCs).
MCCs are critical for the rankings computed, as they capture agent interactions even under intransitivities and are tractably computed in general games, unlike Nash equilibria
[
11
]
.
In more detail, the underlying transition matrix over
S
𝑆
S
is defined by
α
𝛼
\alpha
-Rank as follows.
Let
s
=
(
s
1
,
…
,
s
K
)
∈
S
𝑠
superscript
𝑠
1
…
superscript
𝑠
𝐾
𝑆
s=(s^{1},\ldots,s^{K})\in S
be a pure strategy profile, and let
σ
=
(
σ
k
,
s
−
k
)
𝜎
superscript
𝜎
𝑘
superscript
𝑠
𝑘
\sigma=(\sigma^{k},s^{-k})
be the pure strategy profile which is equal to
s
𝑠
s
, except for player
k
𝑘
k
, which uses strategy
σ
k
∈
S
k
superscript
𝜎
𝑘
superscript
𝑆
𝑘
\sigma^{k}\in S^{k}
instead of
s
k
superscript
𝑠
𝑘
s^{k}
.
Denote by
η
𝜂
\eta
the reciprocal of the total number of valid profile transitions from a given strategy profile (i.e., where only a single player deviates in her strategy), so that
η
=
(
∑
l
=
1
K
(
|
S
l
|
−
1
)
)
−
1
𝜂
superscript
superscript
subscript
𝑙
1
𝐾
superscript
𝑆
𝑙
1
1
\eta=(\sum_{l=1}^{K}(|S^{l}|-1))^{-1}
.
Let
𝐂
s
,
σ
subscript
𝐂
𝑠
𝜎
\mathbf{C}_{s,\sigma}
denote the transition probability from
s
𝑠
s
to
σ
𝜎
\sigma
, and
𝐂
s
,
s
subscript
𝐂
𝑠
𝑠
\mathbf{C}_{s,s}
the self-transition probability of
s
𝑠
s
, with each defined as:
𝐂
s
,
σ
=
{
η
​
1
−
exp
⁡
(
−
α
​
(
𝐌
k
​
(
σ
)
−
𝐌
k
​
(
s
)
)
)
1
−
exp
⁡
(
−
α
​
m
​
(
𝐌
k
​
(
σ
)
−
𝐌
k
​
(
s
)
)
)
if
​
𝐌
k
​
(
σ
)
≠
𝐌
k
​
(
s
)
η
m
otherwise
,
​
and
​
𝐂
s
,
s
=
1
−
∑
k
∈
[
K
]
σ
|
σ
k
∈
S
k
∖
{
s
k
}
𝐂
s
,
σ
,
subscript
𝐂
𝑠
𝜎
cases
𝜂
1
𝛼
superscript
𝐌
𝑘
𝜎
superscript
𝐌
𝑘
𝑠
1
𝛼
𝑚
superscript
𝐌
𝑘
𝜎
superscript
𝐌
𝑘
𝑠
if
superscript
𝐌
𝑘
𝜎
superscript
𝐌
𝑘
𝑠
𝜂
𝑚
otherwise
and
subscript
𝐂
𝑠
𝑠
1
subscript
𝑘
delimited-[]
𝐾
conditional
𝜎
superscript
𝜎
𝑘
superscript
𝑆
𝑘
superscript
𝑠
𝑘
subscript
𝐂
𝑠
𝜎
\displaystyle\mkern-28.0mu\mathbf{C}_{s,\sigma}=\begin{cases}\eta\frac{1-\exp\left(-\alpha\left(\mathbf{M}^{k}(\sigma)-\mathbf{M}^{k}(s)\right)\right)}{1-\exp\left(-\alpha m\left(\mathbf{M}^{k}(\sigma)-\mathbf{M}^{k}(s)\right)\right)}&\text{if }\mathbf{M}^{k}(\sigma)\not=\mathbf{M}^{k}(s)\\
\frac{\eta}{m}&\text{otherwise}\,,\end{cases}\mkern 12.0mu\text{ and }\mkern 12.0mu\mathbf{C}_{s,s}=1-\mkern-32.0mu\sum_{\begin{subarray}{c}k\in[K]\\
\sigma|\sigma^{k}\in S^{k}\setminus\{s^{k}\}\end{subarray}}\mkern-30.0mu\mathbf{C}_{s,\sigma}\,,
(1)
where if two strategy profiles
s
𝑠
s
and
s
′
superscript
𝑠
′
s^{\prime}
differ in more than one player’s strategy, then
𝐂
s
,
s
′
=
0
subscript
𝐂
𝑠
superscript
𝑠
′
0
\mathbf{C}_{s,s^{\prime}}=0
.
Here
α
≥
0
𝛼
0
\alpha\geq 0
and
m
∈
ℕ
𝑚
ℕ
m\in\mathbb{N}
are parameters to be specified; the form of this transition probability is informed by particular models in evolutionary dynamics and is explained in detail by
Omidshafiei et al. [
36
]
, with large values of
α
𝛼
\alpha
corresponding to higher
selection pressure
in the evolutionary model considered.
A key remark is that the correspondence of
α
𝛼
\alpha
-Rank to the MCC solution concept occurs in the limit of infinite
α
𝛼
\alpha
.
In practice, to ensure the irreducibility of
𝐂
𝐂
\mathbf{C}
and the existence of a unique invariant distribution
𝝅
𝝅
\bm{\pi}
,
α
𝛼
\alpha
is either set to a large but finite value, or a perturbed version of
𝐂
𝐂
\mathbf{C}
under the infinite-
α
𝛼
\alpha
limit is used.
We theoretically and numerically analyze both the finite- and infinite-
α
𝛼
\alpha
regimes in this paper, and provide more details on
α
𝛼
\alpha
-Rank, response graphs, and MCCs in Appendix
B
.
3
Sample complexity guarantees
This section provides sample complexity bounds, stating the number of strategy profile observations needed to obtain accurate
α
𝛼
\alpha
-Rank rankings with high probability.
We give two sample complexity results, the first for rankings in the finite-
α
𝛼
\alpha
regime, and the second an instance-dependent guarantee on the reconstruction of the transition matrix in the infinite-
α
𝛼
\alpha
regime.
All proofs are in Appendix
D
.
Theorem 3.1
(Finite-
α
𝛼
\alpha
)
.
Suppose payoffs are bounded in the interval
[
−
M
max
,
M
max
]
subscript
𝑀
max
subscript
𝑀
max
[-M_{\mathrm{max}},M_{\mathrm{max}}]
, and define
L
​
(
α
,
M
max
)
=
2
​
α
​
exp
⁡
(
2
​
α
​
M
max
)
𝐿
𝛼
subscript
𝑀
2
𝛼
2
𝛼
subscript
𝑀
max
L(\alpha,M_{\max})=2\alpha\exp(2\alpha M_{\mathrm{max}})
and
g
​
(
α
,
η
,
m
,
M
max
)
=
η
​
exp
⁡
(
2
​
α
​
M
max
)
−
1
exp
⁡
(
2
​
α
​
m
​
M
max
)
−
1
𝑔
𝛼
𝜂
𝑚
subscript
𝑀
max
𝜂
2
𝛼
subscript
𝑀
max
1
2
𝛼
𝑚
subscript
𝑀
max
1
g(\alpha,\eta,m,M_{\mathrm{max}})=\eta\frac{\exp(2\alpha M_{\mathrm{max}})-1}{\exp(2\alpha mM_{\mathrm{max}})-1}
.
Let
ε
∈
(
0
,
18
×
2
−
|
S
|
​
∑
n
=
1
|
S
|
−
1
(
|
S
|
n
)
​
n
|
S
|
)
𝜀
0
18
superscript
2
𝑆
superscript
subscript
𝑛
1
𝑆
1
binomial
𝑆
𝑛
superscript
𝑛
𝑆
\varepsilon\in(0,18\times 2^{-|S|}\sum_{n=1}^{|S|-1}\binom{|S|}{n}n^{|S|})
,
δ
∈
(
0
,
1
)
𝛿
0
1
\delta\in(0,1)
.
Let
𝐌
^
^
𝐌
\hat{\mathbf{M}}
be an empirical payoff table constructed by taking
N
s
subscript
𝑁
𝑠
N_{s}
i.i.d. interactions of each strategy profile
s
∈
S
𝑠
𝑆
s\in S
.
Then the invariant distribution
𝛑
^
^
𝛑
\hat{\bm{\pi}}
derived from the empirical payoff matrix
𝐌
^
^
𝐌
\hat{\mathbf{M}}
satisfies
max
s
∈
∏
k
S
k
⁡
|
π
​
(
s
)
−
π
^
​
(
s
)
|
≤
ε
subscript
𝑠
subscript
product
𝑘
superscript
𝑆
𝑘
𝜋
𝑠
^
𝜋
𝑠
𝜀
\max_{s\in\prod_{k}S^{k}}|\pi(s)-\hat{\pi}(s)|\leq\varepsilon
with probability at least
1
−
δ
1
𝛿
1-\delta
, if
N
s
>
648
​
M
max
2
​
log
⁡
(
2
​
|
S
|
​
K
/
δ
)
​
L
​
(
α
,
M
max
)
2
​
(
∑
n
=
1
|
S
|
−
1
(
|
S
|
n
)
​
n
|
S
|
)
2
ε
2
​
g
​
(
α
,
η
,
m
,
M
max
)
2
∀
s
∈
S
.
formulae-sequence
subscript
𝑁
𝑠
648
superscript
subscript
𝑀
max
2
2
𝑆
𝐾
𝛿
𝐿
superscript
𝛼
subscript
𝑀
max
2
superscript
superscript
subscript
𝑛
1
𝑆
1
binomial
𝑆
𝑛
superscript
𝑛
𝑆
2
superscript
𝜀
2
𝑔
superscript
𝛼
𝜂
𝑚
subscript
𝑀
max
2
for-all
𝑠
𝑆
\displaystyle N_{s}>\frac{648M_{\mathrm{max}}^{2}\log(2|S|K/\delta)L(\alpha,M_{\mathrm{max}})^{2}\left(\sum_{n=1}^{|S|-1}\binom{|S|}{n}n^{|S|}\right)^{2}}{\varepsilon^{2}g(\alpha,\eta,m,M_{\mathrm{max}})^{2}}\qquad\forall s\in S\,.
The dependence on
δ
𝛿
\delta
and
ε
𝜀
\varepsilon
are as expected from typical Chernoff-style bounds, though Markov chain perturbation theory introduces a dependence on the
α
𝛼
\alpha
-Rank parameters as well, most notably
α
𝛼
\alpha
.
Theorem 3.2
(Infinite-
α
𝛼
\alpha
)
.
Suppose all payoffs are bounded in
[
−
M
max
,
M
max
]
subscript
𝑀
max
subscript
𝑀
max
[-M_{\mathrm{max}},M_{\mathrm{max}}]
, and that
∀
k
∈
[
K
]
for-all
𝑘
delimited-[]
𝐾
\forall k\in[K]
and
∀
s
−
k
∈
S
−
k
for-all
superscript
𝑠
𝑘
superscript
𝑆
𝑘
\forall s^{-k}\in S^{-k}
, we have
|
𝐌
k
​
(
σ
,
s
−
k
)
−
𝐌
k
​
(
τ
,
s
−
k
)
|
≥
Δ
superscript
𝐌
𝑘
𝜎
superscript
𝑠
𝑘
superscript
𝐌
𝑘
𝜏
superscript
𝑠
𝑘
Δ
|\mathbf{M}^{k}(\sigma,s^{-k})-\mathbf{M}^{k}(\tau,s^{-k})|\geq\Delta
for all distinct
σ
,
τ
∈
S
k
𝜎
𝜏
superscript
𝑆
𝑘
\sigma,\tau\in S^{k}
, for some
Δ
>
0
Δ
0
\Delta>0
. Let
δ
>
0
𝛿
0
\delta>0
. Suppose we construct an empirical payoff table
(
𝐌
^
k
​
(
s
)
|
k
∈
[
K
]
,
s
∈
S
)
formulae-sequence
conditional
superscript
^
𝐌
𝑘
𝑠
𝑘
delimited-[]
𝐾
𝑠
𝑆
(\hat{\mathbf{M}}^{k}(s)\ |\ k\in[K],s\in S)
through
N
s
subscript
𝑁
𝑠
N_{s}
i.i.d games for each strategy profile
s
∈
S
𝑠
𝑆
s\in S
.
Then the transition matrix
𝐂
^
^
𝐂
\hat{\mathbf{C}}
computed from payoff table
𝐌
^
^
𝐌
\hat{\mathbf{M}}
is exact (and hence all MCCs are exactly recovered) with probability at least
1
−
δ
1
𝛿
1-\delta
, if
N
s
>
8
​
Δ
−
2
​
M
max
2
​
log
⁡
(
2
​
|
S
|
​
K
/
δ
)
∀
s
∈
S
.
formulae-sequence
subscript
𝑁
𝑠
8
superscript
Δ
2
superscript
subscript
𝑀
max
2
2
𝑆
𝐾
𝛿
for-all
𝑠
𝑆
\displaystyle N_{s}>8\Delta^{-2}M_{\mathrm{max}}^{2}\log(2|S|K/\delta)\qquad\forall s\in S\,.
A consequence of the theorem is that exact infinite-
α
𝛼
\alpha
rankings are recovered with probability at least
1
−
δ
1
𝛿
1-\delta
.
We also provide theoretical guarantees for Elo ratings in Appendix
C
for completeness.
4
Adaptive sampling-based ranking
Whilst instructive, the bounds above have limited utility as the payoff gaps that appear in them are rarely known in practice.
We next introduce algorithms that compute accurate rankings with high confidence without knowledge of payoff gaps, focusing on
α
𝛼
\alpha
-Rank due to its generality.
Problem statement.
Fix an error tolerance
δ
>
0
𝛿
0
\delta>0
.
We seek an algorithm which specifies (i) a sampling scheme
𝒮
𝒮
\mathcal{S}
that selects the next strategy profile
s
∈
S
𝑠
𝑆
s\in S
for which a noisy game outcome is observed, and (ii) a criterion
𝒞
​
(
δ
)
𝒞
𝛿
\mathcal{C}(\delta)
that stops the procedure and outputs the estimated payoff table used for the infinite-
α
𝛼
\alpha
α
𝛼
\alpha
-Rank rankings, which is exactly correct with probability at least
1
−
δ
1
𝛿
1-\delta
.
The assumption of infinite-
α
𝛼
\alpha
simplifies this task; it is sufficient for the algorithm to determine, for each
k
∈
[
K
]
𝑘
delimited-[]
𝐾
k\in[K]
and pair of strategy profiles
(
σ
,
s
−
k
)
𝜎
superscript
𝑠
𝑘
(\sigma,s^{-k})
,
(
τ
,
s
−
k
)
𝜏
superscript
𝑠
𝑘
(\tau,s^{-k})
, whether
𝐌
k
​
(
σ
,
s
−
k
)
>
𝐌
k
​
(
τ
,
s
−
k
)
superscript
𝐌
𝑘
𝜎
superscript
𝑠
𝑘
superscript
𝐌
𝑘
𝜏
superscript
𝑠
𝑘
\mathbf{M}^{k}(\sigma,s^{-k})>\mathbf{M}^{k}(\tau,s^{-k})
or
𝐌
k
​
(
σ
,
s
−
k
)
<
𝐌
k
​
(
τ
,
s
−
k
)
superscript
𝐌
𝑘
𝜎
superscript
𝑠
𝑘
superscript
𝐌
𝑘
𝜏
superscript
𝑠
𝑘
\mathbf{M}^{k}(\sigma,s^{-k})<\mathbf{M}^{k}(\tau,s^{-k})
holds. If all such pairwise comparisons are correctly made with probability at least
1
−
δ
1
𝛿
1-\delta
, the correct rankings can be computed.
Note that we consider only instances for which the third possibility,
𝐌
k
​
(
σ
,
s
−
k
)
=
𝐌
k
​
(
τ
,
s
−
k
)
superscript
𝐌
𝑘
𝜎
superscript
𝑠
𝑘
superscript
𝐌
𝑘
𝜏
superscript
𝑠
𝑘
\mathbf{M}^{k}(\sigma,s^{-k})=\mathbf{M}^{k}(\tau,s^{-k})
, does not hold;
in such cases, it is well-known that it is impossible to design an adaptive strategy that always stops in finite time
[
13
]
.
This problem can be described as a related collection of
pure exploration
bandit problems
[
4
]
;
each such problem is specified by a player index
k
∈
[
K
]
𝑘
delimited-[]
𝐾
k\in[K]
and set of two strategy profiles
{
s
,
(
σ
k
,
s
−
k
)
}
𝑠
superscript
𝜎
𝑘
superscript
𝑠
𝑘
\{s,(\sigma^{k},s^{-k})\}
(where
s
∈
S
𝑠
𝑆
s\in S
,
σ
k
∈
S
k
superscript
𝜎
𝑘
superscript
𝑆
𝑘
\sigma^{k}\in S^{k}
) that differ only in player
k
𝑘
k
; the aim is to determine whether player
k
𝑘
k
receives a greater payoff under strategy profile
s
𝑠
s
or
(
σ
k
,
s
−
k
)
superscript
𝜎
𝑘
superscript
𝑠
𝑘
(\sigma^{k},s^{-k})
.
Each individual best-arm identification problem can be solved to the required confidence level by maintaining empirical means and a confidence bound for the payoffs concerned.
Upon termination, an evaluation technique such as
α
𝛼
\alpha
-Rank can then be run on the resulting response graph to compute the strategy profile (or agent) rankings.
4.1
Algorithm: ResponseGraphUCB
We introduce a high-level adaptive sampling algorithm, called ResponseGraphUCB, for computing accurate rankings in
Algorithm
1
.
Several variants of ResponseGraphUCB are possible, depending on the choice of sampling scheme
𝒮
𝒮
\mathcal{S}
and stopping criterion
𝒞
​
(
δ
)
𝒞
𝛿
\mathcal{C(\delta})
, which we detail next.
Algorithm 1
ResponseGraphUCB
(
δ
,
𝒮
,
𝒞
​
(
δ
)
)
𝛿
𝒮
𝒞
𝛿
(\delta,\mathcal{S},\mathcal{C}(\delta))
1:
Construct list
L
𝐿
L
of pairs of strategy profiles to compare
2:
Initialize tables
𝐌
^
,
𝐍
^
𝐌
𝐍
\hat{\mathbf{M}},\mathbf{N}
to store empirical means and interaction counts
3:
while
L
𝐿
L
is not empty
do
4:
Select a strategy profile
s
𝑠
s
appearing in an edge in
L
𝐿
L
using sampling scheme
𝒮
𝒮
\mathcal{S}
5:
Simulate one interaction for
s
𝑠
s
and update
𝐌
^
,
𝐍
^
𝐌
𝐍
\hat{\mathbf{M}},\mathbf{N}
accordingly
6:
Check whether any edges are resolved according to
𝒞
​
(
δ
)
𝒞
𝛿
\mathcal{C}(\delta)
, remove them from
L
𝐿
L
if so
7:
return
empirical table
𝐌
^
^
𝐌
\hat{\mathbf{M}}
Sampling scheme
𝒮
𝒮
\mathcal{S}
.
Algorithm
1
keeps track of a list of pairwise strategy profile comparisons that
α
𝛼
\alpha
-Rank requires, removing pairs of profiles for which we have high confidence that the empirical table is correct (according to
𝒞
​
(
δ
)
𝒞
𝛿
\mathcal{C}(\delta)
), and selecting a next strategy profile for simulation.
There are several ways in which strategy profile sampling can be conducted in Algorithm
1
.
Uniform (U):
A strategy profile is drawn uniformly from all those involved in an unresolved pair.
Uniform-exhaustive (UE):
A pair of strategy profiles is selected uniformly from the set of unresolved pairs, and both strategy profiles are queried until the pair is resolved.
Valence-weighted (VW):
As each query of a profile informs multiple payoffs and has impacts on even greater numbers of pairwise comparisons, there may be value in first querying profiles that may resolve a large number of comparisons. Here we set the probability of sampling
s
𝑠
s
proportional to the squared valence of node
s
𝑠
s
in the graph of unresolved comparisons.
Count-weighted (CW):
The marginal impact on the width of a confidence interval for a strategy profile with relatively few queries is greater than for one with many queries, motivating preferential sampling of strategy profiles with low query count.
Here, we preferentially sample the strategy profile with lowest count among all strategy profiles with unresolved comparisons.
Stopping condition
𝒞
​
(
δ
)
𝒞
𝛿
\mathcal{C}(\delta)
.
The stopping criteria we consider are based on confidence-bound methods, with the intuition that the algorithm stops only when it has high confidence in all pairwise comparisons made.
To this end, the algorithm maintains a confidence interval for each of the estimates, and judges a pairwise comparison to be resolved when the two confidence intervals concerned become disjoint.
There are a variety of confidence bounds that can be maintained, depending on the specifics of the game; we consider
Hoeffding (UCB)
and
Clopper-Pearson (CP-UCB)
bounds, along with relaxed variants of each (respectively,
R-UCB
and
R-CP-UCB
);
full descriptions are given in Appendix
F
.
II
0
1
I
0
0.50
,
0.50
0.85
,
0.15
0.15
,
0.85
0.50
,
0.50
missing-subexpression
missing-subexpression
II
missing-subexpression
missing-subexpression
0
1
missing-subexpression
missing-subexpression
missing-subexpression
missing-subexpression
I
0
0.50
0.50
0.85
0.15
1
0.15
0.85
0.50
0.50
\displaystyle\begin{array}[]{cc|cc}&&\lx@intercol\hfil\text{II}\hfil\lx@intercol\\
&&\text{0}&\text{1}\\
\hline\cr\hbox{\multirowsetup I}&\text{0}&0.50,0.50&0.85,0.15\\
&\text{1}&0.15,0.85&0.50,0.50\end{array}\,
(a)
Players I and II payoffs.
(a)
Reconstructed response graph.
(b)
Strategy-wise sample counts.
Figure 4.1
:
ResponseGraphUCB(
δ
:
:
𝛿
absent
\delta:
0.1,
𝒮
𝒮
\mathcal{S}
: UE,
𝒞
𝒞
\mathcal{C}
: UCB) run on a two-player game.
1(a)
The payoff tables for both players.
1(a)
Reconstructed response graph, together with final empirical payoffs and confidence intervals (in blue) and true payoffs (in red).
1(b)
Strategy-wise sample proportions.
We build intuition by evaluating ResponseGraphUCB(
δ
:
0.1
:
𝛿
0.1
\delta:0.1
,
𝒮
:
:
𝒮
absent
\mathcal{S}:
UE,
𝒞
:
:
𝒞
absent
\mathcal{C}:
UCB), i.e., with a 90% confidence level, on a two-player game with payoffs shown in
Table
1(a)
;
noisy payoffs are simulated as detailed in
Section
6
.
The output is given in
Fig.
1(a)
;
the center of this figure shows the estimated response graph, which matches the ground truth in this example.
Around the response graph, mean payoff estimates and confidence bounds are shown for each player-strategy profile combination in blue;
in each of the surrounding four plots, ResponseGraphUCB aims to establish which of the true payoffs (shown as red dots) is greater for the deviating player, with directed edges pointing towards estimated higher-payoff deviations.
Figure
1(a)
reveals that strategy profile
(
0
,
0
)
0
0
(0,0)
is the sole sink of the response graph, thus would be ranked first by
α
𝛼
\alpha
-Rank.
Each profile has been sampled a different number of times, with running averages of sampling proportions shown in
Fig.
1(b)
.
Exploiting knowledge of game symmetry (e.g., as in
Table
1(a)
) can reduce sample complexity; see Appendix
H.3
.
We now show the correctness of ResponseGraphUCB and bound the number samples required for it to terminate.
Our analysis depends on the choice of confidence bounds used in stopping condition
𝒞
​
(
δ
)
𝒞
𝛿
\mathcal{C}(\delta)
; we describe the correctness proof in a manner agnostic to these details, and give a sample complexity result for the case of Hoeffding confidence bounds.
See Appendix
E
for proofs.
Theorem 4.1
.
The ResponseGraphUCB algorithm is correct with high probability: Given
δ
∈
(
0
,
1
)
𝛿
0
1
\delta\in(0,1)
, for any particular sampling scheme there is a choice of confidence levels such that ResponseGraphUCB outputs the correct response graph with probability at least
1
−
δ
1
𝛿
1-\delta
.
Theorem 4.2
.
The ResponseGraphUCB algorithm, using confidence parameter
δ
𝛿
\delta
and Hoeffding confidence bounds, run on an evaluation instance with
Δ
=
min
(
s
k
,
s
−
k
)
,
(
σ
k
,
s
−
k
)
⁡
|
𝐌
k
​
(
s
k
,
s
−
k
)
−
𝐌
k
​
(
σ
k
,
s
−
k
)
|
Δ
subscript
superscript
𝑠
𝑘
superscript
𝑠
𝑘
superscript
𝜎
𝑘
superscript
𝑠
𝑘
superscript
𝐌
𝑘
superscript
𝑠
𝑘
superscript
𝑠
𝑘
superscript
𝐌
𝑘
superscript
𝜎
𝑘
superscript
𝑠
𝑘
\Delta=\min_{(s^{k},s^{-k}),(\sigma^{k},s^{-k})}|\mathbf{M}^{k}(s^{k},s^{-k})-\mathbf{M}^{k}(\sigma^{k},s^{-k})|
requires at most
𝒪
​
(
Δ
−
2
​
log
⁡
(
1
/
(
δ
​
Δ
)
)
)
𝒪
superscript
Δ
2
1
𝛿
Δ
\mathcal{O}(\Delta^{-2}\log(1/(\delta\Delta)))
samples with probability at least
1
−
2
​
δ
1
2
𝛿
1-2\delta
.
5
Ranking uncertainty propagation
This section considers the remaining key issue of efficiently computing uncertainty in the ranking weights, given remaining uncertainty in estimated payoffs.
We assume known element-wise upper- and lower-confidence bounds
𝐔
𝐔
\mathbf{U}
and
𝐋
𝐋
\mathbf{L}
on the unknown true payoff table
𝐌
𝐌
\mathbf{M}
, e.g., as provided by ResponseGraphUCB.
The task we seek to solve is, given a particular strategy profile
s
∈
S
𝑠
𝑆
s\in S
and these payoff bounds, to output the confidence interval for
π
​
(
s
)
𝜋
𝑠
\pi(s)
, the ranking weight for
s
𝑠
s
under the true payoff table
𝐌
𝐌
\mathbf{M}
;
i.e., we seek
[
inf
𝐋
≤
𝐌
^
≤
𝐔
π
𝐌
^
​
(
s
)
,
sup
𝐋
≤
𝐌
^
≤
𝐔
π
𝐌
^
​
(
s
)
]
subscript
infimum
𝐋
^
𝐌
𝐔
subscript
𝜋
^
𝐌
𝑠
subscript
supremum
𝐋
^
𝐌
𝐔
subscript
𝜋
^
𝐌
𝑠
[\inf_{\mathbf{L}\leq\hat{\mathbf{M}}\leq\mathbf{U}}\pi_{\hat{\mathbf{M}}}(s),\sup_{\mathbf{L}\leq\hat{\mathbf{M}}\leq\mathbf{U}}\pi_{\hat{\mathbf{M}}}(s)]
, where
π
𝐌
^
subscript
𝜋
^
𝐌
\pi_{\hat{\mathbf{M}}}
denotes the output of infinite-
α
𝛼
\alpha
α
𝛼
\alpha
-Rank under payoffs
𝐌
^
^
𝐌
\hat{\mathbf{M}}
.
This section proposes an efficient means of solving this task.
At the very highest level, this essentially involves finding plausible response graphs (that is, response graphs that are compatible with a payoff matrix
𝐌
^
^
𝐌
\hat{\mathbf{M}}
within the confidence bounds
𝐋
𝐋
\mathbf{L}
and
𝐔
𝐔
\mathbf{U}
) that minimize or maximize the probability
π
​
(
s
)
𝜋
𝑠
\pi(s)
given to particular strategy profiles
s
∈
S
𝑠
𝑆
s\in S
under infinite-
α
𝛼
\alpha
α
𝛼
\alpha
-Rank. Considering the maximization case, intuitively this may involve directing as many edges adjacent to
s
𝑠
s
towards
s
𝑠
s
as possible, so as to maximize the amount of time the corresponding Markov chain spends at
s
𝑠
s
. It is less clear intuitively what the optimal way to set the directions of edges not adjacent to
s
𝑠
s
should be, and how to enforce consistency with the constraints
𝐋
≤
𝐌
^
≤
𝐔
𝐋
^
𝐌
𝐔
\mathbf{L}\leq\hat{\mathbf{M}}\leq\mathbf{U}
. In fact, similar problems have been studied before in the PageRank literature for search engine optimization
[
24
,
7
,
10
,
9
,
16
]
, and have been shown to be reducible to constrained dynamic programming problems.
More formally, the main idea is to convert the problem of obtaining bounds on
𝝅
𝝅
\bm{\pi}
to a constrained stochastic shortest path (CSSP) policy optimization problem which optimizes
mean return time
for the strategy profile
s
𝑠
s
in the corresponding .
In full generality, such constrained policy optimization problems are known to be NP-hard
[
10
]
.
Here, we show that it is sufficient to optimize an
unconstrained
version of the
α
𝛼
\alpha
-Rank CSSP, hence yielding a tractable problem that can be solved with standard SSP optimization routines. Details of the algorithm are provided in Appendix
G
; here, we provide a high-level overview of its structure, and state the main theoretical result underlying the correctness of the approach.
The first step is to convert the element-wise confidence bounds
𝐋
≤
𝐌
^
≤
𝐔
𝐋
^
𝐌
𝐔
\mathbf{L}\leq\hat{\mathbf{M}}\leq\mathbf{U}
into a valid set of constraints on the form of the underlying response graph. Next, a reduction is used to encode the problem as policy optimization in a constrained shortest path problem (CSSP), as in the PageRank literature
[
10
]
; we denote the corresponding problem instance by
CSSP
​
(
S
,
𝐋
,
𝐔
,
s
)
CSSP
𝑆
𝐋
𝐔
𝑠
\texttt{CSSP}(S,\mathbf{L},\mathbf{U},s)
. Whilst solution of CSSPs is in general hard, we note here that it is possible to remove the constraints on the problem, yielding a stochastic shortest path problem that can be solved by standard means.
Theorem 5.1
.
The unconstrained SSP problem given by removing the action consistency constraints of
CSSP
​
(
S
,
𝐋
,
𝐔
,
s
)
CSSP
𝑆
𝐋
𝐔
𝑠
\texttt{CSSP}(S,\mathbf{L},\mathbf{U},s)
has the same optimal value as
CSSP
​
(
S
,
𝐋
,
𝐔
,
s
)
CSSP
𝑆
𝐋
𝐔
𝑠
\texttt{CSSP}(S,\mathbf{L},\mathbf{U},s)
.
See Appendix
G
for the proof.
Thus, the general approach for finding worst-case upper and lower bounds on infinite-
α
𝛼
\alpha
α
𝛼
\alpha
-Rank ranking weights
π
​
(
s
)
𝜋
𝑠
\pi(s)
for a given strategy profile
s
∈
S
𝑠
𝑆
s\in S
is to formulate the unconstrained SSP described above, find the optimal policy (using, e.g., linear programming, policy or value iteration), and then use the inverse relationship between mean return times and stationary distribution probabilities in recurrent Markov chains to obtain the bound on the ranking weight
π
​
(
s
)
𝜋
𝑠
\pi(s)
as required; full details are given in Appendix
G
.
This approach, when applied to the soccer domain described in the sequel, yields
Fig.
1(b)
.
6
Experiments
We consider three domains of increasing complexity, with experimental procedures detailed in Appendix
H.1
.
First, we consider randomly-generated two-player zero-sum
Bernoulli games
, with the constraint that payoffs
𝐌
k
​
(
s
,
σ
)
∈
[
0
,
1
]
superscript
𝐌
𝑘
𝑠
𝜎
0
1
\mathbf{M}^{k}(s,\sigma)\in[0,1]
cannot be too close to
0.5
0.5
0.5
for all pairs of distinct strategies
s
,
σ
∈
S
𝑠
𝜎
𝑆
s,\sigma\in S
where
σ
=
(
σ
k
,
s
−
k
)
𝜎
superscript
𝜎
𝑘
superscript
𝑠
𝑘
\sigma=(\sigma^{k},s^{-k})
(i.e., a single-player deviation from
s
𝑠
s
).
This constraint implies that we avoid games that require an exceedingly large number of interactions for the sampler to compute a reasonable estimate of the payoff table.
Second, we analyze a
Soccer meta-game
with the payoffs in
Liu et al. [
33
, Figure 2]
, wherein agents learn to play soccer in the MuJoCo simulation environment
[
46
]
and are evaluated against one another.
This corresponds to a two-player symmetric zero-sum game with 10 agents, but with empirical (rather than randomly-generated) payoffs.
Finally, we consider a
Kuhn poker meta-game
with asymmetric payoffs and 3 players with access to 3 agents each, similar to the domain analyzed in
[
36
]
;
here, only
α
𝛼
\alpha
-Rank (and not Elo) applies for evaluation due to more than two players being involved.
In all domains, noisy outcomes are simulated by drawing the winning player i.i.d. from a Bernoulli(
𝐌
k
​
(
s
)
superscript
𝐌
𝑘
𝑠
\mathbf{M}^{k}(s)
) distribution over payoff tables
𝐌
𝐌
\mathbf{M}
.
(a)
Bernoulli games.
(b)
Soccer meta-game.
(c)
Poker meta-game.
Figure 6.1
:
Samples needed per strategy profile (
N
s
subscript
𝑁
𝑠
N_{s}
) for finite-
α
𝛼
\alpha
α
𝛼
\alpha
-Rank, without adaptive sampling.
We first consider the empirical sample complexity of
α
𝛼
\alpha
-Rank in the finite-
α
𝛼
\alpha
regime.
Figure
6.1
visualizes the number of samples needed per strategy profile to obtain rankings given a desired invariant distribution error
ϵ
italic-ϵ
\epsilon
, where
max
s
∈
∏
k
S
k
⁡
|
π
​
(
s
)
−
π
^
​
(
s
)
|
≤
ε
subscript
𝑠
subscript
product
𝑘
superscript
𝑆
𝑘
𝜋
𝑠
^
𝜋
𝑠
𝜀
\max_{s\in\prod_{k}S^{k}}|\pi(s)-\hat{\pi}(s)|\leq\varepsilon
.
As noted in
Theorem
3.1
, the sample complexity increases with respect to
α
𝛼
\alpha
, with the larger soccer and poker domains requiring on the order of
1
​
e
​
3
1
e
3
1\mathrm{e}3
samples per strategy profile to compute reasonably accurate rankings.
These results are also intuitive given the evolutionary model underlying
α
𝛼
\alpha
-Rank, where lower
α
𝛼
\alpha
induces lower selection pressure, such that strategies perform almost equally well and are, thus, easier to rank.
As noted in
Section
4
, sample complexity and ranking error under adaptive sampling are of particular interest.
To evaluate this, we consider variants of ResponseGraphUCB in
Fig.
2(a)
, with particular focus on the UE sampler (
𝒮
𝒮
\mathcal{S}
: UE) for visual clarity;
complete results for all combinations of
𝒮
𝒮
\mathcal{S}
and
𝒞
​
(
δ
)
𝒞
𝛿
\mathcal{C}(\delta)
are presented in Appendix
Section
H.2
.
Consider first the results for the Bernoulli games, shown in
Fig.
2(b)
;
the top row plots the number of interactions required by ResponseGraphUCB to accurately compute the response graph given a desired error tolerance
δ
𝛿
\delta
, while the bottom row plots the number of response graph edge errors (i.e., the number of directed edges in the estimated response graph that point in the opposite direction of the ground truth graph).
Notably, the CP-UCB confidence bound is guaranteed to be tighter than the Hoeffding bounds used in standard UCB, thus the former requires fewer interactions to arrive at a reasonable response graph estimate with the same confidence as the latter;
this is particularly evident for the relaxed variants R-CP-UCB, which require roughly an order of magnitude fewer samples compared to the other sampling schemes, despite achieving a reasonably low response graph error rate.
Consider next the ResponseGraphUCB results given noisy outcomes for the soccer and poker meta-games, respectively in
Figs.
2(c)
and
2(d)
.
Due to the much larger strategy spaces of these games, we cap the number of samples available at
1
​
e
​
5
1
e
5
1\mathrm{e}5
.
While the results for poker are qualitatively similar to the Bernoulli games, the soccer results are notably different;
in
Fig.
2(c)
(top), the non-relaxed samplers use the entire budget of
1
​
e
​
5
1
e
5
1\mathrm{e}5
interactions, which occurs due to the large strategy space cardinality.
Specifically, the player-wise strategy size of 10 in the soccer dataset yields a total of 900 two-arm bandit problems to be solved by ResponseGraphUCB.
We note also an interesting trend in
Fig.
2(c)
(bottom) for the three ResponseGraphUCB variants (
𝒮
𝒮
\mathcal{S}
: UE,
𝒞
​
(
δ
)
𝒞
𝛿
\mathcal{C(\delta)}
: UCB), (
𝒮
𝒮
\mathcal{S}
: UE,
𝒞
​
(
δ
)
𝒞
𝛿
\mathcal{C(\delta)}
: R-UCB), and (
𝒮
𝒮
\mathcal{S}
: UE,
𝒞
​
(
δ
)
𝒞
𝛿
\mathcal{C(\delta)}
: CP-UCB).
In the low error tolerance (
δ
𝛿
\delta
) regime, the uniform-exhaustive strategy used by these three variants implies that ResponseGraphUCB spends the majority of its sampling budget observing interactions of an extremely small set of strategy profiles, and thus cannot resolve the remaining response graph edges accurately, resulting in high error.
As error tolerance
δ
𝛿
\delta
increases, while the probability of correct resolution of
individual
edges decreases by definition, the earlier stopping time implies that the ResponseGraphUCB allocates its budget over a larger set of strategies to observe, which subsequently lowers the
total
number of response graph errors.
(a)
*
(c)
Soccer meta-game.
(d)
Poker meta-game.
Figure 6.2
:
ResponseGraphUCB performance metrics versus error tolerance
δ
𝛿
\delta
for all games. First and second rows, respectively, show the # of interactions required and response graph edge errors.
[]
(b)
Bernoulli games.
(a)
Soccer meta-game.
(b)
Poker meta-game.
Figure 6.3
:
Payoff table Frobenius error and ranking errors for various ResponseGraphUCB confidence levels
δ
𝛿
\delta
. Number of samples is normalized to
[
0
,
1
]
0
1
[0,1]
on the
x
𝑥
x
-axis.
(a)
Soccer meta-game.
(b)
Poker meta-game.
Figure 6.4
:
The ground truth distribution of payoff gaps for all response graph edges in the soccer and poker meta-games.
We conjecture that the higher ranking variance may be explained by these gaps tending to be more heavily distributed near 0 for poker, making it difficult for ResponseGraphUCB to sufficiently capture the response graph topology given a high error tolerance
δ
𝛿
\delta
.
Figure
3(a)
visualizes the ranking errors for Elo and infinite-
α
𝛼
\alpha
α
𝛼
\alpha
-Rank given various ResponseGraphUCB error tolerances
δ
𝛿
\delta
in the soccer domain.
Ranking errors are computed using the Kendall partial metric (see Appendix
H.4
).
Intuitively, as the estimated payoff table error decreases due to added samples, so does the ranking error for both algorithms.
Figure
3(b)
similarly considers the
α
𝛼
\alpha
-Rank ranking error in the poker domain.
Ranking errors again decrease gracefully as the number of samples increases.
Interestingly, while errors are positively correlated with respect to the error tolerances
δ
𝛿
\delta
for the poker meta-game, this tolerance parameter seems to have no perceivable effect on the soccer meta-game.
Moreover, the poker domain results appear to be much higher variance than the soccer counterparts.
To explore this further, we consider the distribution of payoff gaps, which play a key role in determining the response graph reconstruction errors.
Let
Δ
​
(
s
,
σ
)
=
|
𝐌
k
​
(
s
)
−
𝐌
k
​
(
σ
)
|
Δ
𝑠
𝜎
superscript
𝐌
𝑘
𝑠
superscript
𝐌
𝑘
𝜎
\Delta(s,\sigma)=|\mathbf{M}^{k}(s)-\mathbf{M}^{k}(\sigma)|
, the payoff difference corresponding to the edge of the response graph where player
k
𝑘
k
deviates, causing a transition between strategy profiles
s
,
σ
∈
S
𝑠
𝜎
𝑆
s,\sigma\in S
.
Figure
6.4
plots the ground truth distribution of these gaps for all response graph edges in soccer and poker.
We conjecture that the higher ranking variance may be explained by these gaps tending to be more heavily distributed near 0 for poker, making it difficult for ResponseGraphUCB to distinguish the ‘winning’ profile and thereby sufficiently capture the response graph topology.
Overall, these results indicate a need for careful consideration of payoff uncertainties when ranking agents, and quantify the effectiveness of the algorithms proposed for multiagent evaluation under incomplete information.
We conclude by remarking that the pairing of bandit algorithms and
α
𝛼
\alpha
-Rank seems a natural means of computing rankings in settings where, e.g., one has a limited budget for adaptively sampling match outcomes.
Our use of bandit algorithms also leads to analysis which is flexible enough to be able to deal with
K
𝐾
K
-player general-sum games.
However, approaches such as collaborative filtering may also fare well in their own right.
We conduct a preliminary analysis of this in Appendix
H.5
, specifically for the case of two-player win-loss games, leaving extensive investigation for follow-up work.
7
Conclusions
This paper conducted a rigorous investigation of multiagent evaluation under incomplete information.
We focused particularly on
α
𝛼
\alpha
-Rank due to its applicability to general-sum, many-player games.
We provided static sample complexity bounds quantifying the number of interactions needed to confidently rank agents, then introduced several sampling algorithms that adaptively allocate samples to the agent match-ups most informative for ranking.
We then analyzed the propagation of game outcome uncertainty to the final rankings computed, providing sample complexity guarantees as well as an efficient algorithm for bounding rankings given payoff table uncertainty.
Evaluations were conducted on domains ranging from randomly-generated two-player games to many-player meta-games constructed from real datasets.
The key insight gained by this analysis is that noise in match outcomes plays a prevalent role in determination of agent rankings.
Given the recent emergence of training pipelines that rely on the evaluation of hundreds of agents pitted against each other in noisy games (e.g., Population-Based Training
[
25
,
26
]
), we strongly believe that consideration of these uncertainty sources will play an increasingly important role in multiagent learning.
Acknowledgements
We thank Daniel Hennes and Thore Graepel for extensive feedback on an earlier version of this paper, and the anonymous reviewers for their comments and suggestions to improve the paper.
Georgios Piliouras acknowledges MOE AcRF Tier 2 Grant 2016-T2-1-170, grant PIE-SGP-AI-2018-01 and NRF 2018 Fellowship NRF-NRFF2018-07.
References
Aghassi and Bertsimas [2006]
Michele Aghassi and Dimitris Bertsimas.
Robust game theory.
Mathematical Programming
, 107(1):231–273,
Jun 2006.
Arneson et al. [2010]
Broderick Arneson, Ryan B Hayward, and Philip Henderson.
Monte Carlo tree search in Hex.
IEEE Transactions on Computational Intelligence and AI in
Games
, 2(4):251–258, 2010.
Balduzzi et al. [2018]
David Balduzzi, Karl Tuyls, Julien Perolat, and Thore Graepel.
Re-evaluating evaluation.
In
Advances in Neural Information Processing Systems
(NeurIPS)
, 2018.
Bubeck et al. [2011]
Sébastien Bubeck, Rémi Munos, and Gilles Stoltz.
Pure exploration in finitely-armed and continuous-armed bandits.
Theoretical Computer Science
, 412(19):1832–1852, 2011.
Chao et al. [2018]
Xiangrui Chao, Gang Kou, Tie Li, and Yi Peng.
Jie Ke versus AlphaGo: A ranking approach using decision making
method for large-scale data with incomplete information.
European Journal of Operational Research
, 265(1):239–247, 2018.
Clopper and Pearson [1934]
Charles Clopper and Egon Pearson.
The use of confidence or fiducial limits illustrated in the case of
the binomial.
Biometrika
, 26(4):404–413, 1934.
Como and Fagnani [2015]
Giacomo Como and Fabio Fagnani.
Robustness of large-scale stochastic matrices to localized
perturbations.
IEEE Transactions on Network Science and Engineering
,
2(2):53–64, 2015.
Coulom [2008]
Rémi Coulom.
Whole-history rating: A Bayesian rating system for players of
time-varying strength.
In
Computers and Games, 6th International Conference, CG
2008, Beijing, China, September 29 - October 1, 2008. Proceedings
, pages
113–124, 2008.
Csáji et al. [2010]
Balázs Csanád Csáji, Raphaël M Jungers, and Vincent D Blondel.
PageRank optimization in polynomial time by stochastic shortest
path reformulation.
In
International Conference on Algorithmic Learning Theory
.
Springer, 2010.
Csáji et al. [2014]
Balázs Csanád Csáji, Raphaël M Jungers, and Vincent D Blondel.
PageRank optimization by edge selection.
Discrete Applied Mathematics
, 169:73–87, 2014.
Daskalakis et al. [2006]
Constantinos Daskalakis, Paul W. Goldberg, and Christos H. Papadimitriou.
The complexity of computing a Nash equilibrium.
In
Proceedings of the 38th Annual ACM Symposium on Theory of
Computing, Seattle, WA, USA, May 21-23, 2006
, pages 71–78, 2006.
Elo [1978]
Arpad E Elo.
The Rating of Chessplayers, Past and Present
.
Arco Pub., 1978.
Even-Dar et al. [2006]
Eyal Even-Dar, Shie Mannor, and Yishay Mansour.
Action elimination and stopping conditions for the multi-armed bandit
and reinforcement learning problems.
Journal of Machine Learning Research
, 7(Jun):1079–1105, 2006.
Fagin et al. [2006]
Ronald Fagin, Ravi Kumar, Mohammad Mahdian, D Sivakumar, and Erik Vee.
Comparing partial rankings.
SIAM Journal on Discrete Mathematics
, 20(3):628–648, 2006.
Fearnley et al. [2015]
John Fearnley, Martin Gairing, Paul W Goldberg, and Rahul Savani.
Learning equilibria of games via payoff queries.
Journal of Machine Learning Research
, 16(1):1305–1344, 2015.
Fercoq et al. [2013]
Olivier Fercoq, Marianne Akian, Mustapha Bouhtou, and Stéphane Gaubert.
Ergodic control and polyhedral approaches to PageRank optimization.
IEEE Transactions on Automatic Control
, 58(1):134–148, 2013.
Gabillon et al. [2012]
Victor Gabillon, Mohammad Ghavamzadeh, and Alessandro Lazaric.
Best arm identification: A unified approach to fixed budget and fixed
confidence.
In
Advances in Neural Information Processing Systems
(NeurIPS)
. 2012.
Garivier and Cappé [2011]
Aurélien Garivier and Olivier Cappé.
The KL-UCB algorithm for bounded stochastic bandits and beyond.
In
Proceedings of the Conference on Learning Theory (COLT)
,
2011.
Gruslys et al. [2018]
Audrunas Gruslys, Will Dabney, Mohammad Gheshlaghi Azar, Bilal Piot, Marc
Bellemare, and Rémi Munos.
The reactor: A sample-efficient actor-critic architecture.
Proceedings of the International Conference on Learning
Representations (ICLR)
, 2018.
Harsanyi and Selten [1988]
John Harsanyi and Reinhard Selten.
A General Theory of Equilibrium Selection in Games
, volume 1.
The MIT Press, 1 edition, 1988.
Heinrich et al. [2015]
Johannes Heinrich, Marc Lanctot, and David Silver.
Fictitious self-play in extensive-form games.
In
International Conference on Machine Learning
, 2015.
Hennes et al. [2013]
Daniel Hennes, Daniel Claes, and Karl Tuyls.
Evolutionary advantage of reciprocity in collision avoidance.
In
AAMAS Workshop on Autonomous Robots and Multirobot Systems
,
2013.
Herbrich et al. [2007]
Ralf Herbrich, Tom Minka, and Thore Graepel.
TrueSkill: A Bayesian skill rating system.
In
Advances in Neural Information Processing Systems (NIPS)
,
2007.
Hollanders et al. [2014]
Romain Hollanders, Giacomo Como, Jean-Charles Delvenne, and Raphaël M
Jungers.
Tight bounds on sparse perturbations of Markov chains.
In
International Symposium on Mathematical Theory of Networks
and Systems
, 2014.
Jaderberg et al. [2017]
Max Jaderberg, Valentin Dalibard, Simon Osindero, Wojciech M Czarnecki, Jeff
Donahue, Ali Razavi, Oriol Vinyals, Tim Green, Iain Dunning, Karen Simonyan,
et al.
Population based training of neural networks.
arXiv preprint arXiv:1711.09846
, 2017.
Jaderberg et al. [2019]
Max Jaderberg, Wojciech M. Czarnecki, Iain Dunning, Luke Marris, Guy Lever,
Antonio Garcia Castañeda, Charles Beattie, Neil C. Rabinowitz, Ari S.
Morcos, Avraham Ruderman, Nicolas Sonnerat, Tim Green, Louise Deason, Joel Z.
Leibo, David Silver, Demis Hassabis, Koray Kavukcuoglu, and Thore Graepel.
Human-level performance in 3d multiplayer games with population-based
reinforcement learning.
Science
, 364(6443):859–865, 2019.
Jain et al. [2013]
Prateek Jain, Praneeth Netrapalli, and Sujay Sanghavi.
Low-rank matrix completion using alternating minimization.
In
Proceedings of the ACM Symposium on Theory of Computing
(STOC)
, 2013.
Jordan et al. [2008]
Patrick R Jordan, Yevgeniy Vorobeychik, and Michael P Wellman.
Searching for approximate equilibria in empirical games.
In
Proceedings of the International Conference on Autonomous
Agents and Multiagent Systems (AAMAS)
, 2008.
Kalyanakrishnan et al. [2012]
Shivaram Kalyanakrishnan, Ambuj Tewari, Peter Auer, and Peter Stone.
PAC subset selection in stochastic multi-armed bandits.
In
Proceedings of the International Conference on Machine
Learning (ICML)
, 2012.
Karnin et al. [2013]
Zohar Karnin, Tomer Koren, and Oren Somekh.
Almost optimal exploration in multi-armed bandits.
In
Proceedings of the International Conference on Machine
Learning (ICML)
, 2013.
Lai [2015]
Matthew Lai.
Giraffe: Using deep reinforcement learning to play chess.
arXiv preprint arXiv:1509.01549
, 2015.
Lanctot et al. [2017]
Marc Lanctot, Vinicius Zambaldi, Audrunas Gruslys, Angeliki Lazaridou, Karl
Tuyls, Julien Pérolat, David Silver, and Thore Graepel.
A unified game-theoretic approach to multiagent reinforcement
learning.
In
Advances in Neural Information Processing Systems (NIPS)
,
2017.
Liu et al. [2019]
Siqi Liu, Guy Lever, Nicholas Heess, Josh Merel, Saran Tunyasuvunakool, and
Thore Graepel.
Emergent coordination through competition.
In
Proceedings of the International Conference on Learning
Representations (ICLR)
, 2019.
McMahan et al. [2003]
H. Brendan McMahan, Geoffrey J. Gordon, and Avrim Blum.
Planning in the presence of cost functions controlled by an
adversary.
In
Proceedings of the International Conference on Machine
Learning (ICML)
, 2003.
Mnih et al. [2015]
Volodymyr Mnih, Koray Kavukcuoglu, David Silver, Andrei A. Rusu, Joel Veness,
Marc G. Bellemare, Alex Graves, Martin Riedmiller, Andreas K. Fidjeland,
Georg Ostrovski, Stig Petersen, Charles Beattie, Amir Sadik, Ioannis
Antonoglou, Helen King, Dharshan Kumaran, Daan Wierstra, Shane Legg, and
Demis Hassabis.
Human-level control through deep reinforcement learning.
Nature
, 518(7540):529–533, 02 2015.
Omidshafiei et al. [2019]
Shayegan Omidshafiei, Christos Papadimitriou, Georgios Piliouras, Karl Tuyls,
Mark Rowland, Jean-Baptiste Lespiau, Wojciech M Czarnecki, Marc Lanctot,
Julien Perolat, and Rémi Munos.
α
𝛼
\alpha
-Rank: Multi-agent evaluation by evolution.
Scientific Reports
, 9, 2019.
Phelps et al. [2004]
Steve Phelps, Simon Parsons, and Peter McBurney.
An evolutionary game-theoretic comparison of two double-auction
market designs.
In
Agent-Mediated Electronic Commerce VI, Theories for and
Engineering of Distributed Mechanisms and Systems, AAMAS 2004 Workshop
,
2004.
Phelps et al. [2007]
Steve Phelps, Kai Cai, Peter McBurney, Jinzhong Niu, Simon Parsons, and
Elizabeth Sklar.
Auctions, evolution, and multi-agent learning.
In
Adaptive Agents and Multi-Agent Systems III. Adaptation
and Multi-Agent Learning, 5th, 6th, and 7th European Symposium, ALAMAS
2005-2007 on Adaptive and Learning Agents and Multi-Agent Systems
, 2007.
Ponsen et al. [2009]
Marc J. V. Ponsen, Karl Tuyls, Michael Kaisers, and Jan Ramon.
An evolutionary game-theoretic analysis of poker strategies.
Entertainment Computing
, 1(1):39–45,
2009.
Prakash and Wellman [2015]
Achintya Prakash and Michael P. Wellman.
Empirical game-theoretic analysis for moving target defense.
In
Proceedings of the Second ACM Workshop on Moving Target
Defense
, 2015.
Silver et al. [2016]
David Silver, Aja Huang, Chris J. Maddison, Arthur Guez, Laurent Sifre, George
van den Driessche, Julian Schrittwieser, Ioannis Antonoglou, Vedavyas
Panneershelvam, Marc Lanctot, Sander Dieleman, Dominik Grewe, John Nham, Nal
Kalchbrenner, Ilya Sutskever, Timothy P. Lillicrap, Madeleine Leach, Koray
Kavukcuoglu, Thore Graepel, and Demis Hassabis.
Mastering the game of Go with deep neural networks and tree search.
Nature
, 529(7587):484–489, 2016.
Silver et al. [2017]
David Silver, Julian Schrittwieser, Karen Simonyan, Ioannis Antonoglou, Aja
Huang, Arthur Guez, Thomas Hubert, Lucas Baker, Matthew Lai, Adrian Bolton,
et al.
Mastering the game of go without human knowledge.
Nature
, 550(7676):354, 2017.
Silver et al. [2018]
David Silver, Thomas Hubert, Julian Schrittwieser, Ioannis Antonoglou, Matthew
Lai, Arthur Guez, Marc Lanctot, Laurent Sifre, Dharshan Kumaran, Thore
Graepel, Timothy Lillicrap, Karen Simonyan, and Demis Hassabis.
A general reinforcement learning algorithm that masters chess, shogi,
and go through self-play.
Science
, 362(6419):1140–1144, 2018.
Sokota et al. [2019]
Samuel Sokota, Caleb Ho, and Bryce Wiedenbeck.
Learning deviation payoffs in simulation based games.
In
AAAI Conference on Artificial Intelligence
, 2019.
Solan and Vieille [2003]
Eilon Solan and Nicolas Vieille.
Perturbed Markov chains.
Journal of Applied Probability
, 40(1):107–122, 2003.
Todorov et al. [2012]
Emanuel Todorov, Tom Erez, and Yuval Tassa.
MuJoCo: A physics engine for model-based control.
In
Proceedings of the International Conference on Intelligent
Robots and Systems (IROS)
, 2012.
Tuyls and Parsons [2007]
Karl Tuyls and Simon Parsons.
What evolutionary game theory tells us about multiagent learning.
Artif. Intell.
, 171(7):406–416, 2007.
Tuyls et al. [2018a]
Karl Tuyls, Julien Perolat, Marc Lanctot, Joel Z Leibo, and Thore Graepel.
A generalised method for empirical game theoretic analysis.
In
Proceedings of the International Conference on Autonomous
Agents and Multiagent Systems (AAMAS)
, 2018a.
Tuyls et al. [2018b]
Karl Tuyls, Julien Perolat, Marc Lanctot, Rahul Savani, Joel Leibo, Toby Ord,
Thore Graepel, and Shane Legg.
Symmetric decomposition of asymmetric games.
Scientific Reports
, 8(1):1015,
2018b.
Vorobeychik [2010]
Yevgeniy Vorobeychik.
Probabilistic analysis of simulation-based games.
ACM Transactions on Modeling and Computer Simulation
,
20(3), 2010.
Walsh et al. [2002]
William E. Walsh, Rajarshi Das, Gerald Tesauro, and Jeffrey O. Kephart.
Analyzing complex strategic interactions in multi-agent games.
In
AAAI Workshop on Game Theoretic and Decision Theoretic
Agents
, 2002.
Walsh et al. [2003]
William E. Walsh, David C. Parkes, and Rjarshi Das.
Choosing samples to compute heuristic-strategy Nash equilibrium.
In
Proceedings of the Fifth Workshop on Agent-Mediated
Electronic Commerce
, 2003.
Wellman [2006]
Michael P. Wellman.
Methods for empirical game-theoretic analysis.
In
Proceedings of The National Conference on Artificial
Intelligence and the Innovative Applications of Artificial Intelligence
Conference
, 2006.
Wellman et al. [2013]
Michael P. Wellman, Tae Hyung Kim, and Quang Duong.
Analyzing incentives for protocol compliance in complex domains: A
case study of introduction-based routing.
In
Proceedings of the 12th Workshop on the Economics of
Information Security
, 2013.
Wiedenbeck and Wellman [2012]
Bryce Wiedenbeck and Michael P. Wellman.
Scaling simulation-based game analysis through deviation-preserving
reduction.
In
Proceedings of the International Conference on Autonomous
Agents and Multiagent Systems (AAMAS)
, 2012.
Zhou et al. [2017]
Yichi Zhou, Jialian Li, and Jun Zhu.
Identify the Nash equilibrium in static games with random payoffs.
In
Proceedings of the International Conference on Machine
Learning (ICML)
, 2017.
Appendices:
Multiagent Evaluation under Incomplete Information
We provide here supplementary material that may be of interest to the reader.
Note that section and figures in the main text that are referenced here are clearly indicated via numerical counters (e.g.,
Fig.
1.1
), whereas those in the appendix itself are indicated by alphabetical counters (e.g.,
Fig.
H.2
).
Appendix A
Related Work
Originally, Empirical Game Theory was introduced to reduce and study the complexity of large economic problems in electronic commerce, e.g., continuous double auctions
[
51
,
52
,
53
]
, and later it has been also applied in various other domains and settings
[
37
,
38
,
39
,
22
,
48
]
.
Empirical game theoretic analysis and the effects of uncertainty in payoff tables (in the form of noisy payoff estimates and/or missing table elements) on the computation of Nash equilibria have been studied for some time
[
28
,
55
,
50
,
44
,
1
,
15
,
56
]
, with contributions including sample complexity bounds for accurate equilibrium estimation
[
50
]
, adaptive sampling algorithms
[
56
]
, payoff query complexity results of computing approximate Nash equilibria in various types of games
[
15
]
, and the formulation of particular varieties of equilibria robust to noisy payoffs
[
1
]
. These earlier methods are mainly based on the Nash equilibrium concept and use, amongst others, information-theoretic ideas (value of information) and regression techniques to generalize payoffs of strategy profiles. By contrast, in this paper we focus on both Elo ratings and an approach inspired by response graphs, evolutionary dynamics and Markov-Conley Chains, capturing the underlying dynamics of the multiagent interactions and providing a rating of players on their long-term behavior
[
36
]
.
The Elo rating system was originally introduced to rate chess players and named after Arpad Elo
[
12
]
. It defines a measure to express the relative strength of a player, and as such has also been widely adopted in machine learning to evaluate the strength of agents or strategies
[
41
,
42
,
48
]
. Unfortunately, when applying Elo rating in machine learning, and multiagent learning particular, Elo is problematic: it is restricted to 2-player interactions, it is unable to capture intransitive behaviors and an Elo score can potentially be artificially inflated
[
3
]
. A Bayesian skill rating system called TrueSkill, which handles player skill uncertainties and generalized Elo rating, was introduced in
Herbrich et al. [
23
]
. For an introduction and discussion of extensions to Elo rating see, e.g.,
Coulom [
8
]
. Other researchers have also introduced a method based on a fuzzy pair-wise comparison matrix that uses a cosine similarity measure for ratings, but this approach is also limited to two-player interactions
[
5
]
.
Another recent work that inherently uses response graphs as its underlying dynamical model is the PSRO algorithm (Policy-Space Response Oracles)
[
32
]
. The Deep Cognitive Hierarchies model relates PSRO to cognitive hierarchies, and is equivalent to a response graph. The algorithm is essentially a generalization of the Double Oracle algorithm
[
34
]
and Fictitious Self-Play
[
21
]
, iteratively computing approximate best responses to the meta-strategies of other agents.
Appendix B
α
𝛼
\alpha
-Rank: Additional Background
This section provides additional background on the
α
𝛼
\alpha
-Rank ranking algorithm.
Given match outcomes for a
K
𝐾
K
-player game,
α
𝛼
\alpha
-Rank computes rankings as follows:
1.
Construct meta-payoff tables
𝐌
k
superscript
𝐌
𝑘
\mathbf{M}^{k}
for each player
k
∈
{
1
,
…
,
K
}
𝑘
1
…
𝐾
k\in\{1,\ldots,K\}
(e.g., by using the win/loss ratios for the different strategy/agent match-ups as payoffs)
2.
Compute the transition matrix
𝐂
𝐂
\mathbf{C}
, as detailed in
Section
2
3.
Compute the stationary distribution,
𝝅
𝝅
\bm{\pi}
, of
𝐂
𝐂
\mathbf{C}
4.
Compute the agent rankings by ordering the masses of
𝝅
𝝅
\bm{\pi}
In the transition structure outlined in
Section
2
Eq.
1
, the factor
(
∑
l
=
1
K
(
|
S
l
|
−
1
)
)
−
1
superscript
superscript
subscript
𝑙
1
𝐾
superscript
𝑆
𝑙
1
1
(\sum_{l=1}^{K}(|S^{l}|-1))^{-1}
normalizes across the different strategy profiles that
s
𝑠
s
may transition to, whilst the second factor represents the relative fitness of the two profiles
s
𝑠
s
and
σ
𝜎
\sigma
In practice,
m
∈
ℕ
𝑚
ℕ
m\in\mathbb{N}
is typically fixed and one considers the invariant distribution
π
α
subscript
𝜋
𝛼
\pi_{\alpha}
as a function of the parameter
α
𝛼
\alpha
.
Figure
B.1
illustrates the fixation probabilities in the
α
𝛼
\alpha
-Rank model, for various values of
m
𝑚
m
and
α
𝛼
\alpha
.
Finite-
α
𝛼
\alpha
limit.
In general, the invariant distribution tends to converge as
α
→
∞
→
𝛼
\alpha\rightarrow\infty
, and we take
α
𝛼
\alpha
to be sufficiently large such that
π
α
subscript
𝜋
𝛼
\pi_{\alpha}
has effectively converged and corresponds to the MCC solution concept.
Infinite-
α
𝛼
\alpha
limit.
An alternative approach is to set
α
𝛼
\alpha
infinitely large, then introduce a small perturbation along every edge of the response graph, such that transitions can occur from dominated strategies to dominant ones. This perturbation enforces irreducibility of the Markov transition matrix
𝐂
𝐂
\mathbf{C}
, yielding a unique stationary distribution and corresponding ranking.
(a)
α
𝛼
\alpha
-Rank population size
m
=
2
𝑚
2
m=2
.
(b)
α
𝛼
\alpha
-Rank population size
m
=
50
𝑚
50
m=50
.
Figure B.1
:
Illustrations of fixation probabilities in the
α
𝛼
\alpha
-Rank model.
II
L
C
R
I
U
2
,
1
1
,
2
0
,
0
1
,
2
2
,
1
1
,
0
0
,
0
0
,
1
2
,
2
missing-subexpression
missing-subexpression
II
missing-subexpression
missing-subexpression
missing-subexpression
L
C
R
missing-subexpression
missing-subexpression
missing-subexpression
missing-subexpression
missing-subexpression
I
U
2
1
1
2
0
0
M
1
2
2
1
1
0
D
0
0
0
1
2
2
\displaystyle\begin{array}[]{cc|ccc}&&\lx@intercol\hfil\text{II}\hfil\lx@intercol\\
&&\text{L}&\text{C}&\text{R}\\
\hline\cr\hbox{\multirowsetup I}&\text{U}&2,1&1,2&0,0\\
&\text{M}&1,2&2,1&1,0\\
&\text{D}&0,0&0,1&2,2\\
\end{array}\,
(a)
(a)
(b)
Figure B.2
:
The response graph associated to payoffs shown in
2(a)
is visualized in
2(a)
.
2(b)
MCCs associated with the response graph highlighted in blue.
The
response graph
of a game is a directed graph where nodes correspond to pure strategy profiles, and directed edges if the deviating player’s new strategy is a better-response. The response graph for the game specified in
Table
2(a)
is illustrated in
Fig.
2(a)
.
Markov-Conley Chains (MCCs)
are defined as the sink strongly connected components of the response graph. The MCCs associated with the payoffs specified in
Table
2(a)
are illustrated in
Fig.
2(b)
.
The stationary distribution computed by
α
𝛼
\alpha
-Rank corresponds to a ranking of strategy profiles in the MCCs of the game response graph, indicating the average amount of time individuals in the underlying evolutionary model spend playing each strategy profile.
Appendix C
Elo Rating System: Overview and Theoretical Results
This section provides an overview of the Elo rating system, along with theoretical guarantees on the number of samples needed to construct accurate payoff matrices using Elo.
C.1
Elo Evaluation
Consider games involving two players with shared strategy set
S
1
superscript
𝑆
1
S^{1}
.
Elo computes a vector
𝐫
∈
ℝ
S
1
𝐫
superscript
ℝ
superscript
𝑆
1
\mathbf{r}\in\mathbb{R}^{S^{1}}
quantifying the strategy ratings.
Let
ϕ
​
(
x
)
=
(
1
+
exp
⁡
(
−
x
)
)
−
1
italic-ϕ
𝑥
superscript
1
𝑥
1
\phi(x)=(1+\exp(-x))^{-1}
, then the probability of
s
1
∈
S
1
superscript
𝑠
1
superscript
𝑆
1
s^{1}\in S^{1}
beating
s
2
∈
S
1
superscript
𝑠
2
superscript
𝑆
1
s^{2}\in S^{1}
predicted by Elo is
𝐪
s
1
,
s
2
​
(
𝐫
)
=
ϕ
​
(
𝐫
s
1
−
𝐫
s
2
)
subscript
𝐪
superscript
𝑠
1
superscript
𝑠
2
𝐫
italic-ϕ
subscript
𝐫
superscript
𝑠
1
subscript
𝐫
superscript
𝑠
2
\mathbf{q}_{s^{1},s^{2}}(\mathbf{r})=\phi(\mathbf{r}_{s^{1}}-\mathbf{r}_{s^{2}})
.
Consider a batch of
N
𝑁
N
two-player game outcomes
(
s
n
1
,
s
n
2
,
u
n
)
n
=
1
N
superscript
subscript
subscript
superscript
𝑠
1
𝑛
subscript
superscript
𝑠
2
𝑛
subscript
𝑢
𝑛
𝑛
1
𝑁
(s^{1}_{n},s^{2}_{n},u_{n})_{n=1}^{N}
, where
{
s
n
1
,
s
n
2
}
∈
S
1
subscript
superscript
𝑠
1
𝑛
subscript
superscript
𝑠
2
𝑛
superscript
𝑆
1
\{s^{1}_{n},s^{2}_{n}\}\in S^{1}
are the player strategies and
u
n
subscript
𝑢
𝑛
u_{n}
is the observed (noisy) payoff to player
1
1
1
in game
n
𝑛
n
.
Let
𝐮
∈
ℝ
N
𝐮
superscript
ℝ
𝑁
\mathbf{u}\in\mathbb{R}^{N}
denote the vector of all observed payoffs, and denote by
BatchElo
the algorithm applied to the batch of outcomes.
BatchElo fits ability parameters
𝐫
𝐫
\mathbf{r}
by minimizing the following objective with respect to
𝐫
𝐫
\mathbf{r}
:
L
Elo
​
(
𝐫
;
𝐮
)
=
∑
n
=
1
N
−
u
n
​
log
⁡
(
ϕ
​
(
𝐫
𝐬
n
1
−
𝐫
𝐬
n
2
)
)
−
(
1
−
u
n
)
​
log
⁡
(
1
−
ϕ
​
(
𝐫
𝐬
n
1
−
𝐫
𝐬
n
2
)
)
.
subscript
𝐿
Elo
𝐫
𝐮
superscript
subscript
𝑛
1
𝑁
subscript
𝑢
𝑛
italic-ϕ
subscript
𝐫
superscript
subscript
𝐬
𝑛
1
subscript
𝐫
superscript
subscript
𝐬
𝑛
2
1
subscript
𝑢
𝑛
1
italic-ϕ
subscript
𝐫
superscript
subscript
𝐬
𝑛
1
subscript
𝐫
superscript
subscript
𝐬
𝑛
2
\displaystyle L_{\mathrm{Elo}}(\mathbf{r};\mathbf{u})=\sum_{n=1}^{N}-u_{n}\log\left(\phi(\mathbf{r}_{\mathbf{s}_{n}^{1}}-\mathbf{r}_{\mathbf{s}_{n}^{2}})\right)-(1-u_{n})\log\left(1-\phi(\mathbf{r}_{\mathbf{s}_{n}^{1}}-\mathbf{r}_{\mathbf{s}_{n}^{2}})\right)\,.
(2)
Ordering the elements of
𝐫
𝐫
\mathbf{r}
gives the strategy rankings.
Yet despite its widespread use for ranking
[
31
,
2
,
42
,
19
]
, Elo has no predictive power in intransitive games (e.g., Rock-Paper-Scissors)
[
3
]
.
C.2
Theoretical Results
In analogy with the sample complexity results for
α
𝛼
\alpha
-Rank presented in
Section
3
, we give the following result on the sample complexity of Elo ranking, building on the work of
Balduzzi et al. [
3
]
.
Theorem C.1
.
Consider a symmetric, two-player win-loss game with finite strategy set
S
1
superscript
𝑆
1
S^{1}
and payoff matrix
𝐌
𝐌
\mathbf{M}
. Let
𝐪
𝐪
\mathbf{q}
be the fitted payoffs obtained from the BatchElo model on the payoff matrix
𝐌
𝐌
\mathbf{M}
, and let
𝐪
^
^
𝐪
\hat{\mathbf{q}}
be the fitted payoffs obtained from the BatchElo model on an empirical payoff table
𝐌
^
^
𝐌
\hat{\mathbf{M}}
, based on
N
s
,
s
′
subscript
𝑁
𝑠
superscript
𝑠
′
N_{s,s^{\prime}}
interactions between each pair of strategies
s
,
s
′
𝑠
superscript
𝑠
′
s,s^{\prime}
. If we take, for each pair of strategy profiles
s
,
s
′
∈
S
1
𝑠
superscript
𝑠
′
superscript
𝑆
1
s,s^{\prime}\in S^{1}
, a number of interactions
N
s
,
s
′
subscript
𝑁
𝑠
superscript
𝑠
′
N_{s,s^{\prime}}
satisfying
N
s
,
s
′
>
0.5
​
|
S
1
|
2
​
ε
−
2
​
log
⁡
(
|
S
1
|
2
/
δ
)
.
subscript
𝑁
𝑠
superscript
𝑠
′
0.5
superscript
superscript
𝑆
1
2
superscript
𝜀
2
superscript
superscript
𝑆
1
2
𝛿
\displaystyle N_{s,s^{\prime}}>0.5|S^{1}|^{2}\varepsilon^{-2}\log(|S^{1}|^{2}/\delta)\,.
(3)
Then it follows that with probability at least
1
−
δ
1
𝛿
1-\delta
,
|
∑
s
′
(
𝐪
s
,
s
′
−
𝐪
^
s
,
s
′
)
|
<
ε
∀
s
∈
S
1
.
formulae-sequence
subscript
superscript
𝑠
′
subscript
𝐪
𝑠
superscript
𝑠
′
subscript
^
𝐪
𝑠
superscript
𝑠
′
𝜀
for-all
𝑠
superscript
𝑆
1
\displaystyle\left|\sum_{s^{\prime}}\left(\mathbf{q}_{s,s^{\prime}}-\hat{\mathbf{q}}_{s,s^{\prime}}\right)\right|<\varepsilon\qquad\forall s\in S^{1}.
(4)
Proof.
As in
Balduzzi et al. [
3
, Proposition 1]
, we have that the row and column sums of
𝐪
^
,
𝐪
^
𝐪
𝐪
\hat{\mathbf{q}},\mathbf{q}
match those of
𝐩
^
,
𝐩
^
𝐩
𝐩
\hat{\mathbf{p}},\mathbf{p}
, respectively.
Thus, as a first result we obtain
∑
s
′
(
𝐪
s
,
s
′
−
𝐪
^
s
,
s
′
)
subscript
superscript
𝑠
′
subscript
𝐪
𝑠
superscript
𝑠
′
subscript
^
𝐪
𝑠
superscript
𝑠
′
\displaystyle\sum_{s^{\prime}}(\mathbf{q}_{s,s^{\prime}}-\hat{\mathbf{q}}_{s,s^{\prime}})
=
∑
s
′
(
𝐪
s
,
s
′
−
𝐩
s
,
s
′
)
+
∑
s
′
(
𝐩
s
,
s
′
−
𝐩
^
s
,
s
′
)
+
∑
s
′
(
𝐩
^
s
,
s
′
−
𝐪
^
s
,
s
′
)
absent
subscript
superscript
𝑠
′
subscript
𝐪
𝑠
superscript
𝑠
′
subscript
𝐩
𝑠
superscript
𝑠
′
subscript
superscript
𝑠
′
subscript
𝐩
𝑠
superscript
𝑠
′
subscript
^
𝐩
𝑠
superscript
𝑠
′
subscript
superscript
𝑠
′
subscript
^
𝐩
𝑠
superscript
𝑠
′
subscript
^
𝐪
𝑠
superscript
𝑠
′
\displaystyle=\sum_{s^{\prime}}(\mathbf{q}_{s,s^{\prime}}-\mathbf{p}_{s,s^{\prime}})+\sum_{s^{\prime}}(\mathbf{p}_{s,s^{\prime}}-\hat{\mathbf{p}}_{s,s^{\prime}})+\sum_{s^{\prime}}(\hat{\mathbf{p}}_{s,s^{\prime}}-\hat{\mathbf{q}}_{s,s^{\prime}})
=
∑
s
′
(
𝐩
s
,
s
′
−
𝐩
^
s
,
s
′
)
∀
s
,
absent
subscript
superscript
𝑠
′
subscript
𝐩
𝑠
superscript
𝑠
′
subscript
^
𝐩
𝑠
superscript
𝑠
′
for-all
𝑠
\displaystyle=\sum_{s^{\prime}}(\mathbf{p}_{s,s^{\prime}}-\hat{\mathbf{p}}_{s,s^{\prime}})\quad\forall s\,,\qquad
By analogous calculation, we obtain the following result for column sums:
∑
s
′
(
𝐪
s
,
s
′
−
𝐪
^
s
,
s
′
)
=
∑
s
′
(
𝐩
s
,
s
′
−
𝐩
^
s
,
s
′
)
∀
s
.
subscript
superscript
𝑠
′
subscript
𝐪
𝑠
superscript
𝑠
′
subscript
^
𝐪
𝑠
superscript
𝑠
′
subscript
superscript
𝑠
′
subscript
𝐩
𝑠
superscript
𝑠
′
subscript
^
𝐩
𝑠
superscript
𝑠
′
for-all
𝑠
\displaystyle\sum_{s^{\prime}}(\mathbf{q}_{s,s^{\prime}}-\hat{\mathbf{q}}_{s,s^{\prime}})=\sum_{s^{\prime}}(\mathbf{p}_{s,s^{\prime}}-\hat{\mathbf{p}}_{s,s^{\prime}})\quad\forall s\,.
We may now apply Hoeffding’s inequality to each
𝐩
^
s
,
s
′
subscript
^
𝐩
𝑠
superscript
𝑠
′
\hat{\mathbf{p}}_{s,s^{\prime}}
with at least
N
s
,
s
′
subscript
𝑁
𝑠
superscript
𝑠
′
N_{s,s^{\prime}}
samples as in the statement of the theorem, and applying a union bound yields the required inequality.
∎
Appendix D
Proofs of results from
Section
3
D.1
Proof of
Theorem
3.1
See
3.1
We begin by stating and proving several preliminary results.
Theorem D.1
(Finite-
α
𝛼
\alpha
confidence bounds)
.
Suppose all payoffs are bounded in the interval
[
−
M
max
,
M
max
]
subscript
𝑀
max
subscript
𝑀
max
[-M_{\mathrm{max}},M_{\mathrm{max}}]
.
Let
0
<
ε
<
g
​
(
α
,
η
,
m
,
M
max
)
2
|
S
|
​
L
​
(
α
,
M
max
)
0
𝜀
𝑔
𝛼
𝜂
𝑚
subscript
𝑀
max
superscript
2
𝑆
𝐿
𝛼
subscript
𝑀
max
0<\varepsilon<\frac{g(\alpha,\eta,m,M_{\mathrm{max}})}{2^{|S|}L(\alpha,M_{\mathrm{max}})}
, and let
𝐌
^
^
𝐌
\hat{\mathbf{M}}
be an empirical payoff table, such that
sup
k
∈
[
K
]
s
∈
∏
l
S
l
|
𝐌
k
​
(
s
k
,
s
−
k
)
−
𝐌
^
k
​
(
s
k
,
s
−
k
)
|
≤
ε
.
subscript
supremum
𝑘
delimited-[]
𝐾
𝑠
subscript
product
𝑙
superscript
𝑆
𝑙
superscript
𝐌
𝑘
superscript
𝑠
𝑘
superscript
𝑠
𝑘
superscript
^
𝐌
𝑘
superscript
𝑠
𝑘
superscript
𝑠
𝑘
𝜀
\displaystyle\sup_{\begin{subarray}{c}k\in[K]\\
s\in\prod_{l}S^{l}\end{subarray}}|\mathbf{M}^{k}(s^{k},s^{-k})-\hat{\mathbf{M}}^{k}(s^{k},s^{-k})|\leq\varepsilon\,.
(5)
Then, denoting the invariant distribution of the Markov chain associated with
𝐌
^
^
𝐌
\hat{\mathbf{M}}
by
𝛑
^
^
𝛑
\hat{\bm{\pi}}
, we have
max
s
∈
∏
k
S
k
⁡
|
𝝅
​
(
s
)
−
𝝅
^
​
(
s
)
|
≤
18
​
ε
​
L
​
(
α
,
M
max
)
g
​
(
α
,
η
,
m
,
M
max
)
​
∑
n
=
1
|
S
|
−
1
(
|
S
|
n
)
​
n
|
S
|
.
subscript
𝑠
subscript
product
𝑘
superscript
𝑆
𝑘
𝝅
𝑠
^
𝝅
𝑠
18
𝜀
𝐿
𝛼
subscript
𝑀
max
𝑔
𝛼
𝜂
𝑚
subscript
𝑀
max
superscript
subscript
𝑛
1
𝑆
1
binomial
𝑆
𝑛
superscript
𝑛
𝑆
\displaystyle\max_{s\in\prod_{k}S^{k}}|\bm{\pi}(s)-\hat{\bm{\pi}}(s)|\leq 18\varepsilon\frac{L(\alpha,M_{\mathrm{max}})}{g(\alpha,\eta,m,M_{\mathrm{max}})}\sum_{n=1}^{|S|-1}\binom{|S|}{n}n^{|S|}\,.
(6)
We base our proof of
Theorem
D.1
on the following corollary of
[
45
, Theorem 1]
.
Theorem D.2
.
Let
q
𝑞
q
be an irreducible transition kernel on a finite state space
S
𝑆
S
, with invariant distribution
π
𝜋
\pi
.
Let
β
∈
(
0
,
1
/
2
|
S
|
)
𝛽
0
1
superscript
2
𝑆
\beta\in(0,1/2^{|S|})
, and let
q
^
^
𝑞
\hat{q}
be another transition kernel on
S
𝑆
S
. Suppose that
|
q
(
t
|
s
)
−
q
^
(
t
|
s
)
|
≤
β
q
(
t
|
s
)
|q(t|s)-\hat{q}(t|s)|\leq\beta q(t|s)
for all states
s
,
t
∈
S
𝑠
𝑡
𝑆
s,t\in S
. If
q
𝑞
q
is irreducible, then
q
^
^
𝑞
\hat{q}
is irreducible, and the invariant distributions
π
,
π
^
𝜋
^
𝜋
\pi,\hat{\pi}
of
q
,
q
^
𝑞
^
𝑞
q,\hat{q}
satisfy
|
π
​
(
s
)
−
π
^
​
(
s
)
|
≤
18
​
π
​
(
s
)
​
β
​
∑
n
=
1
|
S
|
−
1
(
|
S
|
n
)
​
n
|
S
|
,
𝜋
𝑠
^
𝜋
𝑠
18
𝜋
𝑠
𝛽
superscript
subscript
𝑛
1
𝑆
1
binomial
𝑆
𝑛
superscript
𝑛
𝑆
\displaystyle|\pi(s)-\hat{\pi}(s)|\leq 18\pi(s)\beta\sum_{n=1}^{|S|-1}\binom{|S|}{n}n^{|S|}\,,
for all
s
∈
S
𝑠
𝑆
s\in S
.
We next derive several technical bounds on properties of the
α
𝛼
\alpha
-Rank transition matrix
𝐂
𝐂
\mathbf{C}
, defined in
1
.
Lemma D.3
.
Suppose all payoffs are bounded in the interval
[
−
M
max
,
M
max
]
subscript
𝑀
max
subscript
𝑀
max
[-M_{\mathrm{max}},M_{\mathrm{max}}]
.
Then all non-zero elements of the transition matrix
𝐂
𝐂
\mathbf{C}
are lower-bounded by
g
​
(
α
,
η
,
m
,
M
max
)
𝑔
𝛼
𝜂
𝑚
subscript
𝑀
max
g(\alpha,\eta,m,M_{\mathrm{max}})
.
Proof.
Consider first an off-diagonal, non-zero element of the matrix. The transition probability is given by
η
​
(
1
−
exp
⁡
(
−
α
​
x
)
1
−
exp
⁡
(
−
α
​
m
​
x
)
)
,
𝜂
1
𝛼
𝑥
1
𝛼
𝑚
𝑥
\displaystyle\eta\left(\frac{1-\exp(-\alpha x)}{1-\exp(-\alpha mx)}\right)\,,
for some
x
∈
[
−
2
​
M
max
,
2
​
M
max
]
𝑥
2
subscript
𝑀
max
2
subscript
𝑀
max
x\in[-2M_{\mathrm{max}},2M_{\mathrm{max}}]
, by assumption of boundedness of payoffs. This quantity is minimal for
x
=
−
2
​
M
max
𝑥
2
subscript
𝑀
max
x=-2M_{\mathrm{max}}
, and we hence obtain the required lower-bound. We note also that these transition probabilities are upper-bounded by taking
x
=
2
​
M
max
𝑥
2
subscript
𝑀
max
x=2M_{\mathrm{max}}
, yielding an upper bound of
η
​
1
−
exp
⁡
(
−
2
​
α
​
M
max
)
1
−
exp
⁡
(
−
2
​
α
​
m
​
M
max
)
𝜂
1
2
𝛼
subscript
𝑀
max
1
2
𝛼
𝑚
subscript
𝑀
max
\eta\frac{1-\exp(-2\alpha M_{\mathrm{max}})}{1-\exp(-2\alpha mM_{\mathrm{max}})}
.
The transition probability of a diagonal element
𝐂
i
​
i
subscript
𝐂
𝑖
𝑖
\mathbf{C}_{ii}
takes the form
1
−
∑
j
≠
i
𝐂
i
​
j
1
subscript
𝑗
𝑖
subscript
𝐂
𝑖
𝑗
1-\sum_{j\not=i}\mathbf{C}_{ij}
. There are
η
−
1
superscript
𝜂
1
\eta^{-1}
non-zero terms in the sum, each of which is upper-bounded by
η
​
1
−
exp
⁡
(
−
2
​
α
​
M
max
)
1
−
exp
⁡
(
−
2
​
α
​
m
​
M
max
)
𝜂
1
2
𝛼
subscript
𝑀
max
1
2
𝛼
𝑚
subscript
𝑀
max
\eta\frac{1-\exp(-2\alpha M_{\mathrm{max}})}{1-\exp(-2\alpha mM_{\mathrm{max}})}
. Hence, we obtain the following lower bound on the diagonal entries:
1
−
η
−
1
​
η
​
1
−
exp
⁡
(
−
2
​
α
​
M
max
)
1
−
exp
⁡
(
−
2
​
α
​
m
​
M
max
)
=
1
superscript
𝜂
1
𝜂
1
2
𝛼
subscript
𝑀
max
1
2
𝛼
𝑚
subscript
𝑀
max
absent
\displaystyle 1-\eta^{-1}\eta\frac{1-\exp(-2\alpha M_{\mathrm{max}})}{1-\exp(-2\alpha mM_{\mathrm{max}})}=
1
−
1
−
exp
⁡
(
−
2
​
α
​
M
max
)
1
−
exp
⁡
(
−
2
​
α
​
m
​
M
max
)
1
1
2
𝛼
subscript
𝑀
max
1
2
𝛼
𝑚
subscript
𝑀
max
\displaystyle 1-\frac{1-\exp(-2\alpha M_{\mathrm{max}})}{1-\exp(-2\alpha mM_{\mathrm{max}})}
=
\displaystyle=
1
−
exp
⁡
(
−
2
​
α
​
m
​
M
max
)
−
1
+
exp
⁡
(
−
2
​
α
​
M
max
)
1
−
exp
⁡
(
−
2
​
α
​
m
​
M
max
)
1
2
𝛼
𝑚
subscript
𝑀
max
1
2
𝛼
subscript
𝑀
max
1
2
𝛼
𝑚
subscript
𝑀
max
\displaystyle\frac{1-\exp(-2\alpha mM_{\mathrm{max}})-1+\exp(-2\alpha M_{\mathrm{max}})}{1-\exp(-2\alpha mM_{\mathrm{max}})}
=
\displaystyle=
exp
⁡
(
2
​
α
​
(
m
−
1
)
​
M
max
)
−
1
exp
⁡
(
2
​
α
​
m
​
M
max
)
−
1
2
𝛼
𝑚
1
subscript
𝑀
max
1
2
𝛼
𝑚
subscript
𝑀
max
1
\displaystyle\frac{\exp(2\alpha(m-1)M_{\mathrm{max}})-1}{\exp(2\alpha mM_{\mathrm{max}})-1}
≥
\displaystyle\geq
η
​
exp
⁡
(
2
​
α
​
M
max
)
−
1
exp
⁡
(
2
​
α
​
m
​
M
max
)
−
1
,
𝜂
2
𝛼
subscript
𝑀
max
1
2
𝛼
𝑚
subscript
𝑀
max
1
\displaystyle\eta\frac{\exp(2\alpha M_{\mathrm{max}})-1}{\exp(2\alpha mM_{\mathrm{max}})-1}\,,
as required.
∎
Lemma D.4
.
Suppose all payoffs are bounded in the interval
[
−
M
max
,
M
max
]
subscript
𝑀
max
subscript
𝑀
max
[-M_{\mathrm{max}},M_{\mathrm{max}}]
.
All transition probabilities are Lipschitz continuous as a function of the collection of payoffs
(
𝐌
^
k
​
(
s
k
,
s
−
k
)
|
k
∈
[
K
]
,
s
∈
∏
l
S
l
)
formulae-sequence
conditional
superscript
^
𝐌
𝑘
superscript
𝑠
𝑘
superscript
𝑠
𝑘
𝑘
delimited-[]
𝐾
𝑠
subscript
product
𝑙
superscript
𝑆
𝑙
(\hat{\mathbf{M}}^{k}(s^{k},s^{-k})|k\in[K],s\in\prod_{l}S^{l})
under the infinity norm, with Lipschitz constant upper-bounded by
L
​
(
α
,
M
max
)
𝐿
𝛼
subscript
𝑀
max
L(\alpha,M_{\mathrm{max}})
.
Proof.
We begin by considering off-diagonal, non-zero elements. The transition probability takes the form
η
​
(
1
−
exp
⁡
(
−
α
​
x
)
1
−
exp
⁡
(
−
α
​
m
​
x
)
)
𝜂
1
𝛼
𝑥
1
𝛼
𝑚
𝑥
\eta\left(\frac{1-\exp(-\alpha x)}{1-\exp(-\alpha mx)}\right)
, for some
x
∈
[
−
2
​
M
max
,
2
​
M
max
]
𝑥
2
subscript
𝑀
max
2
subscript
𝑀
max
x\in[-2M_{\mathrm{max}},2M_{\mathrm{max}}]
, representing the payoff difference for the pair of strategy profiles concerned. First, the Lipschitz constant of
x
↦
exp
⁡
(
−
α
​
x
)
maps-to
𝑥
𝛼
𝑥
x\mapsto\exp(-\alpha x)
on the domain
x
∈
[
−
2
​
M
max
,
2
​
M
max
]
𝑥
2
subscript
𝑀
max
2
subscript
𝑀
max
x\in[-2M_{\mathrm{max}},2M_{\mathrm{max}}]
is
α
​
exp
⁡
(
2
​
α
​
M
max
)
𝛼
2
𝛼
subscript
𝑀
max
\alpha\exp(2\alpha M_{\mathrm{max}})
. Composing this function with the function
x
↦
η
​
1
−
x
1
−
x
m
maps-to
𝑥
𝜂
1
𝑥
1
superscript
𝑥
𝑚
x\mapsto\eta\frac{1-x}{1-x^{m}}
yields the transition probability, and this latter function has Lipschitz constant
η
𝜂
\eta
on
(
0
,
∞
)
0
(0,\infty)
. Therefore, the function
x
↦
η
​
(
1
−
exp
⁡
(
−
α
​
x
)
1
−
exp
⁡
(
−
α
​
m
​
x
)
)
maps-to
𝑥
𝜂
1
𝛼
𝑥
1
𝛼
𝑚
𝑥
x\mapsto\eta\left(\frac{1-\exp(-\alpha x)}{1-\exp(-\alpha mx)}\right)
is Lipschitz continuous on
[
−
2
​
M
max
,
2
​
M
max
]
2
subscript
𝑀
max
2
subscript
𝑀
max
[-2M_{\mathrm{max}},2M_{\mathrm{max}}]
, with Lipschitz constant upper-bounded by
η
​
α
​
exp
⁡
(
2
​
α
​
M
max
)
𝜂
𝛼
2
𝛼
subscript
𝑀
max
\eta\alpha\exp(2\alpha M_{\mathrm{max}})
.
Hence, the Lipschitz constant of the off-diagonal transition probabilities as a function of the payoffs under the infinity norm is upper-bounded by
2
​
η
​
exp
⁡
(
2
​
α
​
M
max
)
2
𝜂
2
𝛼
subscript
𝑀
max
2\eta\exp(2\alpha M_{\mathrm{max}})
.
Turning our attention to the diagonal elements, we may immediately read off their Lipschitz constant as being upper-bounded by
η
−
1
×
2
​
η
​
α
​
exp
⁡
(
2
​
α
​
M
max
)
=
2
​
α
​
exp
⁡
(
2
​
α
​
M
max
)
superscript
𝜂
1
2
𝜂
𝛼
2
𝛼
subscript
𝑀
max
2
𝛼
2
𝛼
subscript
𝑀
max
\eta^{-1}\times 2\eta\alpha\exp(2\alpha M_{\mathrm{max}})=2\alpha\exp(2\alpha M_{\mathrm{max}})
, and hence the statement of the lemma follows.
∎
We can now give the full proof of
Theorem
D.1
.
Proof of
Theorem
D.1
.
By Lemma
D.4
, we have that all elements of the transition matrix
C
𝐶
C
are Lipschitz with constant
L
​
(
α
,
M
max
)
𝐿
𝛼
subscript
𝑀
L(\alpha,M_{\max})
with respect to the payoffs
(
𝐌
k
​
(
s
k
,
s
−
k
)
|
k
∈
[
K
]
,
s
∈
∏
l
S
l
)
formulae-sequence
conditional
superscript
𝐌
𝑘
superscript
𝑠
𝑘
superscript
𝑠
𝑘
𝑘
delimited-[]
𝐾
𝑠
subscript
product
𝑙
superscript
𝑆
𝑙
(\mathbf{M}^{k}(s^{k},s^{-k})|k\in[K],s\in\prod_{l}S^{l})
under the infinity norm. Thus, denoting the transition matrix constructed from the empirical payoff table
𝐌
^
^
𝐌
\hat{\mathbf{M}}
by
𝐂
^
^
𝐂
\hat{\mathbf{C}}
, we have the following bound for all
i
,
j
𝑖
𝑗
i,j
:
|
𝐂
i
​
j
−
𝐂
^
i
​
j
|
≤
ε
​
L
​
(
α
,
M
max
)
.
subscript
𝐂
𝑖
𝑗
subscript
^
𝐂
𝑖
𝑗
𝜀
𝐿
𝛼
subscript
𝑀
max
\displaystyle|\mathbf{C}_{ij}-\hat{\mathbf{C}}_{ij}|\leq\varepsilon L(\alpha,M_{\mathrm{max}})\,.
Next, we have that all non-zero elements of
𝐂
i
​
j
subscript
𝐂
𝑖
𝑗
\mathbf{C}_{ij}
are lower-bounded by
g
​
(
α
,
η
,
m
,
M
max
)
𝑔
𝛼
𝜂
𝑚
subscript
𝑀
max
g(\alpha,\eta,m,M_{\mathrm{max}})
by Lemma
D.3
, and hence we have
|
𝐂
i
​
j
−
𝐂
^
i
​
j
|
≤
ε
​
L
​
(
α
,
M
max
)
≤
ε
​
L
​
(
α
,
M
max
)
g
​
(
α
,
η
,
m
,
M
max
)
​
𝐂
i
​
j
.
subscript
𝐂
𝑖
𝑗
subscript
^
𝐂
𝑖
𝑗
𝜀
𝐿
𝛼
subscript
𝑀
max
𝜀
𝐿
𝛼
subscript
𝑀
max
𝑔
𝛼
𝜂
𝑚
subscript
𝑀
max
subscript
𝐂
𝑖
𝑗
\displaystyle|\mathbf{C}_{ij}-\hat{\mathbf{C}}_{ij}|\leq\varepsilon L(\alpha,M_{\mathrm{max}})\leq\varepsilon\frac{L(\alpha,M_{\mathrm{max}})}{g(\alpha,\eta,m,M_{\mathrm{max}})}\mathbf{C}_{ij}\,.
By assumption, the coefficient of
𝐂
i
​
j
subscript
𝐂
𝑖
𝑗
\mathbf{C}_{ij}
on the right-hand side is less than
1
/
2
|
S
|
1
superscript
2
𝑆
1/2^{|S|}
. We may now appeal to Theorem
D.2
, to obtain
|
π
​
(
s
)
−
π
^
​
(
s
)
|
≤
18
​
π
​
(
s
)
​
ε
​
L
​
(
α
,
M
max
)
g
​
(
α
,
η
,
m
,
M
max
)
​
∑
n
=
1
|
S
|
−
1
(
|
S
|
n
)
​
n
|
S
|
,
𝜋
𝑠
^
𝜋
𝑠
18
𝜋
𝑠
𝜀
𝐿
𝛼
subscript
𝑀
max
𝑔
𝛼
𝜂
𝑚
subscript
𝑀
max
superscript
subscript
𝑛
1
𝑆
1
binomial
𝑆
𝑛
superscript
𝑛
𝑆
\displaystyle|\pi(s)-\hat{\pi}(s)|\leq 18\pi(s)\varepsilon\frac{L(\alpha,M_{\mathrm{max}})}{g(\alpha,\eta,m,M_{\mathrm{max}})}\sum_{n=1}^{|S|-1}\binom{|S|}{n}n^{|S|}\,,
for all
s
∈
∏
k
S
k
𝑠
subscript
product
𝑘
superscript
𝑆
𝑘
s\in\prod_{k}S^{k}
. Using the trivial bound
π
​
(
s
)
≤
1
𝜋
𝑠
1
\pi(s)\leq 1
for each
s
∈
∏
k
S
k
𝑠
subscript
product
𝑘
superscript
𝑆
𝑘
s\in\prod_{k}S^{k}
yields the result.
∎
With
Theorem
D.1
established, we can now prove
Theorem
3.1
.
Proof of
Theorem
3.1
.
By Theorem
D.1
, we have that
max
s
∈
S
⁡
|
π
​
(
s
)
−
π
^
​
(
s
)
|
<
ε
subscript
𝑠
𝑆
𝜋
𝑠
^
𝜋
𝑠
𝜀
\max_{s\in S}|\pi(s)-\hat{\pi}(s)|<\varepsilon
is guaranteed if
max
k
∈
[
K
]
s
∈
S
⁡
|
𝐌
k
​
(
s
k
,
s
−
k
)
−
𝐌
^
k
​
(
s
k
,
s
−
k
)
|
<
ε
​
g
​
(
α
,
η
,
m
,
M
max
)
18
​
L
​
(
α
,
M
max
)
​
∑
n
=
1
|
S
|
−
1
(
|
S
|
n
)
​
n
|
S
|
<
g
​
(
α
,
η
,
m
,
M
max
)
2
|
S
|
​
L
​
(
α
,
M
max
)
.
subscript
𝑘
delimited-[]
𝐾
𝑠
𝑆
superscript
𝐌
𝑘
superscript
𝑠
𝑘
superscript
𝑠
𝑘
superscript
^
𝐌
𝑘
superscript
𝑠
𝑘
superscript
𝑠
𝑘
𝜀
𝑔
𝛼
𝜂
𝑚
subscript
𝑀
max
18
𝐿
𝛼
subscript
𝑀
max
superscript
subscript
𝑛
1
𝑆
1
binomial
𝑆
𝑛
superscript
𝑛
𝑆
𝑔
𝛼
𝜂
𝑚
subscript
𝑀
max
superscript
2
𝑆
𝐿
𝛼
subscript
𝑀
max
\displaystyle\max_{\begin{subarray}{c}k\in[K]\\
s\in S\end{subarray}}|\mathbf{M}^{k}(s^{k},s^{-k})-\hat{\mathbf{M}}^{k}(s^{k},s^{-k})|<\frac{\varepsilon g(\alpha,\eta,m,M_{\mathrm{max}})}{18L(\alpha,M_{\mathrm{max}})\sum_{n=1}^{|S|-1}\binom{|S|}{n}n^{|S|}}<\frac{g(\alpha,\eta,m,M_{\mathrm{max}})}{2^{|S|}L(\alpha,M_{\mathrm{max}})}\,.
We separate this into two conditions. Firstly, from the second inequality above, we require
ε
<
18
​
∑
n
=
1
|
S
|
−
1
(
|
S
|
n
)
​
n
|
S
|
2
|
S
|
,
𝜀
18
superscript
subscript
𝑛
1
𝑆
1
binomial
𝑆
𝑛
superscript
𝑛
𝑆
superscript
2
𝑆
\displaystyle\varepsilon<\frac{18\sum_{n=1}^{|S|-1}\binom{|S|}{n}n^{|S|}}{2^{|S|}}\,,
which is satisfied by assumption.
Secondly, we have the condition
max
k
∈
[
K
]
s
∈
S
⁡
|
𝐌
k
​
(
s
k
,
s
−
k
)
−
𝐌
^
k
​
(
s
k
,
s
−
k
)
|
<
ε
​
g
​
(
α
,
η
,
m
,
M
max
)
18
​
L
​
(
α
,
M
max
)
​
∑
n
=
1
|
S
|
−
1
(
|
S
|
n
)
​
n
|
S
|
.
subscript
𝑘
delimited-[]
𝐾
𝑠
𝑆
superscript
𝐌
𝑘
superscript
𝑠
𝑘
superscript
𝑠
𝑘
superscript
^
𝐌
𝑘
superscript
𝑠
𝑘
superscript
𝑠
𝑘
𝜀
𝑔
𝛼
𝜂
𝑚
subscript
𝑀
max
18
𝐿
𝛼
subscript
𝑀
max
superscript
subscript
𝑛
1
𝑆
1
binomial
𝑆
𝑛
superscript
𝑛
𝑆
\displaystyle\max_{\begin{subarray}{c}k\in[K]\\
s\in S\end{subarray}}|\mathbf{M}^{k}(s^{k},s^{-k})-\hat{\mathbf{M}}^{k}(s^{k},s^{-k})|<\frac{\varepsilon g(\alpha,\eta,m,M_{\mathrm{max}})}{18L(\alpha,M_{\mathrm{max}})\sum_{n=1}^{|S|-1}\binom{|S|}{n}n^{|S|}}\,.
Now, write
N
s
subscript
𝑁
𝑠
N_{s}
for the number of trials with the strategy profile
s
∈
S
𝑠
𝑆
s\in S
. We will next use the following form of Hoeffding’s inequality:
Let
X
1
,
…
,
X
N
subscript
𝑋
1
…
subscript
𝑋
𝑁
X_{1},\ldots,X_{N}
be i.i.d. random variables supported on
[
a
,
b
]
𝑎
𝑏
[a,b]
. Let
ε
>
0
𝜀
0
\varepsilon>0
and
δ
>
0
𝛿
0
\delta>0
. Then for
N
>
(
b
−
a
)
2
​
log
⁡
(
2
/
δ
)
/
(
2
​
ε
2
)
𝑁
superscript
𝑏
𝑎
2
2
𝛿
2
superscript
𝜀
2
N>(b-a)^{2}\log(2/\delta)/(2\varepsilon^{2})
, we have
ℙ
​
(
|
1
N
​
∑
n
=
1
N
X
n
−
𝔼
​
[
X
1
]
|
>
ε
)
<
δ
ℙ
1
𝑁
superscript
subscript
𝑛
1
𝑁
subscript
𝑋
𝑛
𝔼
delimited-[]
subscript
𝑋
1
𝜀
𝛿
\mathbb{P}\left(\left|\frac{1}{N}\sum_{n=1}^{N}X_{n}-\mathbb{E}\left[X_{1}\right]\right|>\varepsilon\right)<\delta
.
Applying this form of Hoeffding’s inequality to the random variable
M
^
k
​
(
s
k
,
s
−
k
)
superscript
^
𝑀
𝑘
superscript
𝑠
𝑘
superscript
𝑠
𝑘
\hat{M}^{k}(s^{k},s^{-k})
, if we take
N
s
>
4
​
M
max
2
​
log
⁡
(
2
​
K
​
|
S
|
/
δ
)
2
​
(
ε
​
g
​
(
α
,
η
,
m
,
M
max
)
L
​
(
α
,
M
max
)
​
18
​
∑
n
=
1
|
S
|
−
1
(
|
S
|
n
)
​
n
|
S
|
)
2
=
648
​
M
max
2
​
log
⁡
(
2
​
K
​
|
S
|
/
δ
)
​
L
​
(
α
,
M
max
)
2
​
(
∑
n
=
1
|
S
|
−
1
(
|
S
|
n
)
​
n
|
S
|
)
2
ε
2
​
g
​
(
α
,
η
,
m
,
M
max
)
2
,
subscript
𝑁
𝑠
4
subscript
superscript
𝑀
2
max
2
𝐾
𝑆
𝛿
2
superscript
𝜀
𝑔
𝛼
𝜂
𝑚
subscript
𝑀
max
𝐿
𝛼
subscript
𝑀
max
18
superscript
subscript
𝑛
1
𝑆
1
binomial
𝑆
𝑛
superscript
𝑛
𝑆
2
648
superscript
subscript
𝑀
max
2
2
𝐾
𝑆
𝛿
𝐿
superscript
𝛼
subscript
𝑀
max
2
superscript
superscript
subscript
𝑛
1
𝑆
1
binomial
𝑆
𝑛
superscript
𝑛
𝑆
2
superscript
𝜀
2
𝑔
superscript
𝛼
𝜂
𝑚
subscript
𝑀
max
2
\displaystyle N_{s}>\frac{4M^{2}_{\mathrm{max}}\log(2K|S|/\delta)}{2\left(\frac{\varepsilon g(\alpha,\eta,m,M_{\mathrm{max}})}{L(\alpha,M_{\mathrm{max}})18\sum_{n=1}^{|S|-1}\binom{|S|}{n}n^{|S|}}\right)^{2}}=\frac{648M_{\mathrm{max}}^{2}\log(2K|S|/\delta)L(\alpha,M_{\mathrm{max}})^{2}\left(\sum_{n=1}^{|S|-1}\binom{|S|}{n}n^{|S|}\right)^{2}}{\varepsilon^{2}g(\alpha,\eta,m,M_{\mathrm{max}})^{2}}\,,
then
|
𝐌
k
​
(
s
k
,
s
−
k
)
−
𝐌
^
k
​
(
s
k
,
s
−
k
)
|
<
ε
​
g
​
(
α
,
η
,
m
,
M
max
)
18
​
L
​
(
α
,
M
max
)
​
∑
n
=
1
|
S
|
−
1
(
|
S
|
n
)
​
n
|
S
|
superscript
𝐌
𝑘
superscript
𝑠
𝑘
superscript
𝑠
𝑘
superscript
^
𝐌
𝑘
superscript
𝑠
𝑘
superscript
𝑠
𝑘
𝜀
𝑔
𝛼
𝜂
𝑚
subscript
𝑀
max
18
𝐿
𝛼
subscript
𝑀
max
superscript
subscript
𝑛
1
𝑆
1
binomial
𝑆
𝑛
superscript
𝑛
𝑆
\displaystyle|\mathbf{M}^{k}(s^{k},s^{-k})-\hat{\mathbf{M}}^{k}(s^{k},s^{-k})|<\frac{\varepsilon g(\alpha,\eta,m,M_{\mathrm{max}})}{18L(\alpha,M_{\mathrm{max}})\sum_{n=1}^{|S|-1}\binom{|S|}{n}n^{|S|}}
holds with probability at least
1
−
δ
/
(
|
S
|
​
K
)
1
𝛿
𝑆
𝐾
1-\delta/(|S|K)
. Applying a union bound over all
k
∈
[
K
]
𝑘
delimited-[]
𝐾
k\in[K]
and
s
∈
S
𝑠
𝑆
s\in S
then gives
max
k
∈
[
K
]
s
∈
S
⁡
|
𝐌
k
​
(
s
k
,
s
−
k
)
−
𝐌
^
k
​
(
s
k
,
s
−
k
)
|
<
ε
​
g
​
(
α
,
η
,
m
,
M
max
)
18
​
L
​
(
α
,
M
max
)
​
∑
n
=
1
|
S
|
−
1
(
|
S
|
n
)
​
n
|
S
|
subscript
𝑘
delimited-[]
𝐾
𝑠
𝑆
superscript
𝐌
𝑘
superscript
𝑠
𝑘
superscript
𝑠
𝑘
superscript
^
𝐌
𝑘
superscript
𝑠
𝑘
superscript
𝑠
𝑘
𝜀
𝑔
𝛼
𝜂
𝑚
subscript
𝑀
max
18
𝐿
𝛼
subscript
𝑀
max
superscript
subscript
𝑛
1
𝑆
1
binomial
𝑆
𝑛
superscript
𝑛
𝑆
\displaystyle\max_{\begin{subarray}{c}k\in[K]\\
s\in S\end{subarray}}|\mathbf{M}^{k}(s^{k},s^{-k})-\hat{\mathbf{M}}^{k}(s^{k},s^{-k})|<\frac{\varepsilon g(\alpha,\eta,m,M_{\mathrm{max}})}{18L(\alpha,M_{\mathrm{max}})\sum_{n=1}^{|S|-1}\binom{|S|}{n}n^{|S|}}
with probability at least
1
−
δ
1
𝛿
1-\delta
, as required.
∎
D.2
Proof of
Theorem
3.2
See
3.2
We begin by stating and proving a preliminary result.
Theorem D.5
(Infinite-
α
𝛼
\alpha
confidence bounds)
.
Suppose all payoffs are bounded in
[
−
M
max
,
M
max
]
subscript
𝑀
max
subscript
𝑀
max
[-M_{\mathrm{max}},M_{\mathrm{max}}]
. Suppose that for all
k
∈
[
K
]
𝑘
delimited-[]
𝐾
k\in[K]
and for all
s
−
k
∈
S
−
k
superscript
𝑠
𝑘
superscript
𝑆
𝑘
s^{-k}\in S^{-k}
, we have
|
𝐌
k
​
(
σ
,
s
−
k
)
−
𝐌
k
​
(
τ
,
s
−
k
)
|
≥
Δ
superscript
𝐌
𝑘
𝜎
superscript
𝑠
𝑘
superscript
𝐌
𝑘
𝜏
superscript
𝑠
𝑘
Δ
|\mathbf{M}^{k}(\sigma,s^{-k})-\mathbf{M}^{k}(\tau,s^{-k})|\geq\Delta
for all distinct
σ
,
τ
∈
S
k
𝜎
𝜏
superscript
𝑆
𝑘
\sigma,\tau\in S^{k}
, for some
Δ
>
0
Δ
0
\Delta>0
. Then if
|
𝐌
^
k
​
(
s
)
−
𝐌
k
​
(
s
)
|
<
Δ
/
2
superscript
^
𝐌
𝑘
𝑠
superscript
𝐌
𝑘
𝑠
Δ
2
|\hat{\mathbf{M}}^{k}(s)-\mathbf{M}^{k}(s)|<\Delta/2
for all
s
∈
∏
l
S
l
𝑠
subscript
product
𝑙
superscript
𝑆
𝑙
s\in\prod_{l}S^{l}
and all
k
∈
[
K
]
𝑘
delimited-[]
𝐾
k\in[K]
, then we have that
𝐂
^
=
𝐂
^
𝐂
𝐂
\hat{\mathbf{C}}=\mathbf{C}
.
Proof.
From the inequality
|
𝐌
^
k
​
(
s
)
−
𝐌
k
​
(
s
)
|
<
Δ
/
2
superscript
^
𝐌
𝑘
𝑠
superscript
𝐌
𝑘
𝑠
Δ
2
|\hat{\mathbf{M}}^{k}(s)-\mathbf{M}^{k}(s)|<\Delta/2
for all
s
∈
S
𝑠
𝑆
s\in S
, we have by the triangle inequality that
|
(
𝐌
^
k
​
(
σ
,
s
−
k
)
−
𝐌
^
​
(
τ
,
s
−
k
)
)
−
(
𝐌
k
​
(
σ
,
s
−
k
)
−
𝐌
k
​
(
τ
,
s
−
k
)
)
|
<
Δ
superscript
^
𝐌
𝑘
𝜎
superscript
𝑠
𝑘
^
𝐌
𝜏
superscript
𝑠
𝑘
superscript
𝐌
𝑘
𝜎
superscript
𝑠
𝑘
superscript
𝐌
𝑘
𝜏
superscript
𝑠
𝑘
Δ
|(\hat{\mathbf{M}}^{k}(\sigma,s^{-k})-\hat{\mathbf{M}}(\tau,s^{-k}))-(\mathbf{M}^{k}(\sigma,s^{-k})-\mathbf{M}^{k}(\tau,s^{-k}))|<\Delta
for all
k
∈
[
K
]
𝑘
delimited-[]
𝐾
k\in[K]
,
s
−
k
∈
S
−
k
superscript
𝑠
𝑘
superscript
𝑆
𝑘
s^{-k}\in S^{-k}
, and all distinct
σ
,
τ
∈
S
k
𝜎
𝜏
superscript
𝑆
𝑘
\sigma,\tau\in S^{k}
. Thus, by the assumption of the theorem,
𝐌
^
k
​
(
σ
,
s
−
k
)
−
𝐌
^
​
(
τ
,
s
−
k
)
superscript
^
𝐌
𝑘
𝜎
superscript
𝑠
𝑘
^
𝐌
𝜏
superscript
𝑠
𝑘
\hat{\mathbf{M}}^{k}(\sigma,s^{-k})-\hat{\mathbf{M}}(\tau,s^{-k})
has the same sign as
𝐌
k
​
(
σ
,
s
−
k
)
−
𝐌
k
​
(
τ
,
s
−
k
)
superscript
𝐌
𝑘
𝜎
superscript
𝑠
𝑘
superscript
𝐌
𝑘
𝜏
superscript
𝑠
𝑘
\mathbf{M}^{k}(\sigma,s^{-k})-\mathbf{M}^{k}(\tau,s^{-k})
for all
k
∈
[
K
]
𝑘
delimited-[]
𝐾
k\in[K]
,
s
−
k
∈
S
−
k
superscript
𝑠
𝑘
superscript
𝑆
𝑘
s^{-k}\in S^{-k}
, and all distinct
σ
,
τ
∈
S
k
𝜎
𝜏
superscript
𝑆
𝑘
\sigma,\tau\in S^{k}
.
It therefore follows from the expression for fixation probabilities (assuming the Fermi revision protocol), in the limit as
α
→
∞
→
𝛼
\alpha\rightarrow\infty
, the estimated transition probabilites
𝐂
^
^
𝐂
\hat{\mathbf{C}}
exactly match the true transition probabilities
𝐂
𝐂
\mathbf{C}
, and hence the invariant distribution computed from the empirical payoff table matches that computed from the true payoff table.
∎
With this result in hand, we may now prove
Theorem
3.2
.
Proof of
Theorem
3.2
.
We use the following form of Hoeffding’s inequality. Let
X
1
,
…
,
X
N
subscript
𝑋
1
…
subscript
𝑋
𝑁
X_{1},\ldots,X_{N}
be i.i.d. random variables supported on
[
a
,
b
]
𝑎
𝑏
[a,b]
, and let
ε
>
0
𝜀
0
\varepsilon>0
,
δ
>
0
𝛿
0
\delta>0
. Then if
N
>
(
b
−
a
)
2
​
log
⁡
(
2
/
δ
)
/
(
2
​
ε
2
)
𝑁
superscript
𝑏
𝑎
2
2
𝛿
2
superscript
𝜀
2
N>(b-a)^{2}\log(2/\delta)/(2\varepsilon^{2})
, we have
ℙ
​
(
|
1
N
​
∑
n
=
1
N
X
i
−
𝔼
​
[
X
1
]
|
>
ε
)
<
δ
ℙ
1
𝑁
superscript
subscript
𝑛
1
𝑁
subscript
𝑋
𝑖
𝔼
delimited-[]
subscript
𝑋
1
𝜀
𝛿
\mathbb{P}(|\frac{1}{N}\sum_{n=1}^{N}X_{i}-\mathbb{E}[X_{1}]|>\varepsilon)<\delta
. Applying this form of Hoeffding’s inequality to an empirical payoff
𝐌
^
k
​
(
s
)
superscript
^
𝐌
𝑘
𝑠
\hat{\mathbf{M}}^{k}(s)
, and writing
|
S
|
=
Π
k
​
|
S
k
|
𝑆
subscript
Π
𝑘
superscript
𝑆
𝑘
|S|=\Pi_{k}|S^{k}|
, we obtain the result that for
N
s
>
(
2
​
M
max
)
2
​
log
⁡
(
2
​
|
S
|
​
K
/
δ
)
2
​
(
Δ
/
2
)
2
=
8
​
M
max
2
​
log
⁡
(
2
​
|
S
|
​
K
/
δ
)
Δ
2
,
subscript
𝑁
𝑠
superscript
2
subscript
𝑀
max
2
2
𝑆
𝐾
𝛿
2
superscript
Δ
2
2
8
superscript
subscript
𝑀
max
2
2
𝑆
𝐾
𝛿
superscript
Δ
2
\displaystyle N_{s}>\frac{(2M_{\mathrm{max}})^{2}\log(2|S|K/\delta)}{2(\Delta/2)^{2}}=\frac{8M_{\mathrm{max}}^{2}\log(2|S|K/\delta)}{\Delta^{2}}\,,
we have
|
𝐌
^
k
​
(
s
)
−
𝐌
k
​
(
s
)
|
<
Δ
/
2
,
superscript
^
𝐌
𝑘
𝑠
superscript
𝐌
𝑘
𝑠
Δ
2
\displaystyle|\hat{\mathbf{M}}^{k}(s)-\mathbf{M}^{k}(s)|<\Delta/2\,,
with probability at least
1
−
δ
/
(
|
S
|
​
K
)
1
𝛿
𝑆
𝐾
1-\delta/(|S|K)
. Applying a union bound over all
k
∈
[
K
]
𝑘
delimited-[]
𝐾
k\in[K]
and all
s
∈
∏
l
S
l
𝑠
subscript
product
𝑙
superscript
𝑆
𝑙
s\in\prod_{l}S^{l}
, we obtain that if
N
s
>
8
​
M
max
2
​
log
⁡
(
2
​
|
S
|
​
K
/
δ
)
Δ
2
∀
s
∈
∏
k
S
k
,
formulae-sequence
subscript
𝑁
𝑠
8
superscript
subscript
𝑀
max
2
2
𝑆
𝐾
𝛿
superscript
Δ
2
for-all
𝑠
subscript
product
𝑘
superscript
𝑆
𝑘
\displaystyle N_{s}>\frac{8M_{\mathrm{max}}^{2}\log(2|S|K/\delta)}{\Delta^{2}}\qquad\forall s\in\prod_{k}S^{k}\,,
then by Theorem
D.5
, we have that the transition matrix
𝐂
^
^
𝐂
\hat{\mathbf{C}}
computed from the empirical payoff table
𝐌
^
^
𝐌
\hat{\mathbf{M}}
matches the transition matrix
𝐂
𝐂
\mathbf{C}
corresponding to the true payoff table
𝐌
𝐌
\mathbf{M}
with probability at least
1
−
δ
1
𝛿
1-\delta
.
∎
Appendix E
Proofs of results from
Section
4
See
4.1
Proof.
We begin by introducing some notation. For a general strategy profile
s
∈
S
𝑠
𝑆
s\in S
, denote the empirical estimator of
𝐌
k
​
(
s
)
superscript
𝐌
𝑘
𝑠
\mathbf{M}^{k}(s)
after
u
𝑢
u
interactions by
𝐌
^
u
k
​
(
s
)
subscript
superscript
^
𝐌
𝑘
𝑢
𝑠
\hat{\mathbf{M}}^{k}_{u}(s)
and let
n
t
​
(
s
)
subscript
𝑛
𝑡
𝑠
n_{t}(s)
be the number of interactions of
s
𝑠
s
by time
t
𝑡
t
, and finally let
L
​
(
𝐌
^
u
k
​
(
s
)
,
δ
,
u
,
t
)
𝐿
subscript
superscript
^
𝐌
𝑘
𝑢
𝑠
𝛿
𝑢
𝑡
L(\hat{\mathbf{M}}^{k}_{u}(s),\delta,u,t)
(respectively
U
​
(
𝐌
^
u
k
​
(
s
)
,
δ
,
u
,
t
)
𝑈
subscript
superscript
^
𝐌
𝑘
𝑢
𝑠
𝛿
𝑢
𝑡
U(\hat{\mathbf{M}}^{k}_{u}(s),\delta,u,t)
) denote the lower (respectively upper) confidence bound for
𝐌
k
​
(
s
)
superscript
𝐌
𝑘
𝑠
\mathbf{M}^{k}(s)
at some time index
t
𝑡
t
after
u
𝑢
u
interactions of
s
𝑠
s
, empirical estimator
𝐌
^
u
k
​
(
s
)
subscript
superscript
^
𝐌
𝑘
𝑢
𝑠
\hat{\mathbf{M}}^{k}_{u}(s)
, and confidence parameter
δ
𝛿
\delta
. We remark that in typical pure exploration problems,
t
𝑡
t
counts the total number of interactions; in our scenario, since we have a
collection
of best-arm identification problems, we take a separate time index
t
𝑡
t
for each problem, counting the number of interactions for strategy profiles concerned with each specific problem. Thus, for the best-arm identification problem concerning two strategy profiles
s
𝑠
s
,
s
′
superscript
𝑠
′
s^{\prime}
, with interaction counts
n
s
subscript
𝑛
𝑠
n_{s}
,
n
s
′
subscript
𝑛
superscript
𝑠
′
n_{s^{\prime}}
, we take
t
=
n
s
+
n
s
′
𝑡
subscript
𝑛
𝑠
subscript
𝑛
superscript
𝑠
′
t=n_{s}+n_{s^{\prime}}
.
We first apply a union bound over each best-arm identification problem:
ℙ
​
(
Incorrect output
)
≤
∑
(
σ
,
s
−
k
)
,
(
τ
,
s
−
k
)
ℙ
​
(
Incorrect comparison for strategy profiles
​
(
σ
,
s
−
k
)
​
and
​
(
τ
,
s
−
k
)
)
.
ℙ
Incorrect output
subscript
𝜎
superscript
𝑠
𝑘
𝜏
superscript
𝑠
𝑘
ℙ
Incorrect comparison for strategy profiles
𝜎
superscript
𝑠
𝑘
and
𝜏
superscript
𝑠
𝑘
\displaystyle\mathbb{P}(\text{Incorrect output})\leq\!\!\!\!\!\sum_{(\sigma,s^{-k}),(\tau,s^{-k})}\!\!\!\!\!\mathbb{P}(\text{Incorrect comparison for strategy profiles }(\sigma,s^{-k})\text{ and }(\tau,s^{-k}))\,.
A standard analysis can now be applied to each best-arm identification problem, following the approach of e.g.,
Kalyanakrishnan et al. [
29
], Gabillon et al. [
17
], Karnin et al. [
30
]
.
To reduce notational clutter, we let
s
≜
(
σ
,
s
−
k
)
≜
𝑠
𝜎
superscript
𝑠
𝑘
s\triangleq(\sigma,s^{-k})
and
s
′
≜
(
τ
,
s
−
k
)
≜
superscript
𝑠
′
𝜏
superscript
𝑠
𝑘
s^{\prime}\triangleq(\tau,s^{-k})
. Further, without loss of generality taking
𝐌
k
​
(
s
)
>
𝐌
k
​
(
s
′
)
superscript
𝐌
𝑘
𝑠
superscript
𝐌
𝑘
superscript
𝑠
′
\mathbf{M}^{k}(s)>\mathbf{M}^{k}(s^{\prime})
, we have
ℙ
ℙ
\displaystyle\mathbb{P}
(
Incorrect ordering of
​
s
,
s
′
)
Incorrect ordering of
𝑠
superscript
𝑠
′
\displaystyle(\text{Incorrect ordering of }s,s^{\prime})
≤
ℙ
​
(
∃
t
,
u
≤
t
​
s.t.
​
𝐌
k
​
(
s
)
​
<
L
​
(
𝐌
^
u
k
​
(
s
)
,
δ
,
u
,
t
)
​
or
​
𝐌
k
​
(
s
′
)
>
​
U
​
(
𝐌
^
u
k
​
(
s
′
)
,
δ
,
u
,
t
)
)
absent
ℙ
𝑡
𝑢
𝑡
s.t.
superscript
𝐌
𝑘
𝑠
expectation
𝐿
subscript
superscript
^
𝐌
𝑘
𝑢
𝑠
𝛿
𝑢
𝑡
or
superscript
𝐌
𝑘
superscript
𝑠
′
𝑈
subscript
superscript
^
𝐌
𝑘
𝑢
superscript
𝑠
′
𝛿
𝑢
𝑡
\displaystyle\leq\mathbb{P}(\exists t,\,u\leq t\text{ s.t. }\mathbf{M}^{k}(s)<L(\hat{\mathbf{M}}^{k}_{u}(s),\delta,u,t)\text{ or }\mathbf{M}^{k}(s^{\prime})>U(\hat{\mathbf{M}}^{k}_{u}(s^{\prime}),\delta,u,t))
≤
∑
t
=
1
∞
∑
u
=
1
t
[
ℙ
​
(
𝐌
k
​
(
s
)
<
L
​
(
𝐌
^
u
k
​
(
s
)
,
δ
,
u
,
t
)
)
+
ℙ
​
(
𝐌
k
​
(
s
′
)
>
U
​
(
𝐌
^
u
k
​
(
s
′
)
,
δ
,
u
,
t
)
)
]
.
absent
superscript
subscript
𝑡
1
superscript
subscript
𝑢
1
𝑡
delimited-[]
ℙ
superscript
𝐌
𝑘
𝑠
𝐿
subscript
superscript
^
𝐌
𝑘
𝑢
𝑠
𝛿
𝑢
𝑡
ℙ
superscript
𝐌
𝑘
superscript
𝑠
′
𝑈
subscript
superscript
^
𝐌
𝑘
𝑢
superscript
𝑠
′
𝛿
𝑢
𝑡
\displaystyle\leq\sum_{t=1}^{\infty}\sum_{u=1}^{t}\bigg{[}\mathbb{P}(\mathbf{M}^{k}(s)<L(\hat{\mathbf{M}}^{k}_{u}(s),\delta,u,t))+\mathbb{P}(\mathbf{M}^{k}(s^{\prime})>U(\hat{\mathbf{M}}^{k}_{u}(s^{\prime}),\delta,u,t))\bigg{]}\,.
Note that the above holds for
any
sampling strategy
𝒮
𝒮
\mathcal{S}
.
We may now apply an individual concentration inequality to each of the terms appearing in the sum above, to obtain
ℙ
​
(
Incorrect ordering of
​
s
,
s
′
)
≤
2
​
∑
t
=
1
∞
∑
u
=
1
t
f
​
(
u
,
δ
,
(
|
S
k
|
)
k
,
t
)
,
ℙ
Incorrect ordering of
𝑠
superscript
𝑠
′
2
superscript
subscript
𝑡
1
superscript
subscript
𝑢
1
𝑡
𝑓
𝑢
𝛿
subscript
superscript
𝑆
𝑘
𝑘
𝑡
\displaystyle\mathbb{P}(\text{Incorrect ordering of }s,s^{\prime})\leq 2\sum_{t=1}^{\infty}\sum_{u=1}^{t}f(u,\delta,(|S^{k}|)_{k},t)\,,
where
f
​
(
u
,
δ
,
(
|
S
k
|
)
k
,
t
)
𝑓
𝑢
𝛿
subscript
superscript
𝑆
𝑘
𝑘
𝑡
f(u,\delta,(|S^{k}|)_{k},t)
is an upper bound on the probability of a true mean lying outside a confidence interval based on
u
𝑢
u
interactions at time
t
𝑡
t
.
Thus, overall we have
ℙ
​
(
Incorrect output
)
≤
|
S
|
​
∑
k
=
1
K
(
|
S
k
|
−
1
)
2
​
∑
t
=
1
∞
∑
u
=
1
t
2
​
f
​
(
u
,
δ
,
(
|
S
k
|
)
k
,
t
)
.
ℙ
Incorrect output
𝑆
superscript
subscript
𝑘
1
𝐾
superscript
𝑆
𝑘
1
2
superscript
subscript
𝑡
1
superscript
subscript
𝑢
1
𝑡
2
𝑓
𝑢
𝛿
subscript
superscript
𝑆
𝑘
𝑘
𝑡
\displaystyle\mathbb{P}(\text{Incorrect output})\leq\frac{|S|\sum_{k=1}^{K}(|S^{k}|-1)}{2}\sum_{t=1}^{\infty}\sum_{u=1}^{t}2f(u,\delta,(|S^{k}|)_{k},t)\,.
If
f
𝑓
f
is chosen such that
|
S
|
​
∑
k
=
1
K
(
|
S
k
|
−
1
)
2
​
∑
t
=
1
∞
∑
u
=
1
t
2
​
f
​
(
u
,
δ
,
(
|
S
k
|
)
k
,
t
)
≤
δ
𝑆
superscript
subscript
𝑘
1
𝐾
superscript
𝑆
𝑘
1
2
superscript
subscript
𝑡
1
superscript
subscript
𝑢
1
𝑡
2
𝑓
𝑢
𝛿
subscript
superscript
𝑆
𝑘
𝑘
𝑡
𝛿
\frac{|S|\sum_{k=1}^{K}(|S^{k}|-1)}{2}\sum_{t=1}^{\infty}\sum_{u=1}^{t}2f(u,\delta,(|S^{k}|)_{k},t)\leq\delta
, then the proof of correctness is complete. It is thus sufficient to choose
f
​
(
u
,
δ
,
(
|
S
k
|
)
k
,
t
)
=
6
​
δ
π
2
​
|
S
|
​
∑
k
=
1
K
(
|
S
k
|
−
1
)
​
t
3
.
𝑓
𝑢
𝛿
subscript
superscript
𝑆
𝑘
𝑘
𝑡
6
𝛿
superscript
𝜋
2
𝑆
superscript
subscript
𝑘
1
𝐾
superscript
𝑆
𝑘
1
superscript
𝑡
3
\displaystyle f(u,\delta,(|S^{k}|)_{k},t)=\frac{6\delta}{\pi^{2}|S|\sum_{k=1}^{K}(|S^{k}|-1)t^{3}}\,.
Note that this analysis has followed without prescribing the particular
form
of confidence interval used, as long as its coverage matches the required bounds above.
∎
See
4.2
Proof.
We adapt the approach of
Even-Dar et al. [
13
]
, and use the notation introduced in the proof of
Theorem
4.1
First, let
U
¯
​
(
δ
,
u
,
t
)
=
sup
x
[
U
​
(
x
,
δ
,
u
,
t
)
−
x
]
¯
𝑈
𝛿
𝑢
𝑡
subscript
supremum
𝑥
delimited-[]
𝑈
𝑥
𝛿
𝑢
𝑡
𝑥
\bar{U}(\delta,u,t)=\sup_{x}\left[U(x,\delta,u,t)-x\right]
, and
L
¯
​
(
δ
,
u
,
t
)
=
sup
x
[
x
−
L
​
(
x
,
δ
,
u
,
t
)
]
¯
𝐿
𝛿
𝑢
𝑡
subscript
supremum
𝑥
delimited-[]
𝑥
𝐿
𝑥
𝛿
𝑢
𝑡
\bar{L}(\delta,u,t)=\sup_{x}\left[x-L(x,\delta,u,t)\right]
. Note that if we have counts
n
s
=
u
subscript
𝑛
𝑠
𝑢
n_{s}=u
and
n
s
′
=
v
subscript
𝑛
superscript
𝑠
′
𝑣
n_{s^{\prime}}=v
such that
𝐌
k
​
(
s
)
−
𝐌
k
​
(
s
′
)
>
2
​
U
¯
​
(
δ
,
u
,
t
)
+
2
​
L
¯
​
(
δ
,
v
,
t
)
,
superscript
𝐌
𝑘
𝑠
superscript
𝐌
𝑘
superscript
𝑠
′
2
¯
𝑈
𝛿
𝑢
𝑡
2
¯
𝐿
𝛿
𝑣
𝑡
\displaystyle\mathbf{M}^{k}(s)-\mathbf{M}^{k}(s^{\prime})>2\bar{U}(\delta,u,t)+2\bar{L}(\delta,v,t)\,,
(7)
then we have
L
​
(
𝐌
^
u
k
​
(
s
)
,
δ
,
u
,
t
)
−
U
​
(
𝐌
^
v
k
​
(
s
′
)
,
δ
,
v
,
t
)
𝐿
subscript
superscript
^
𝐌
𝑘
𝑢
𝑠
𝛿
𝑢
𝑡
𝑈
subscript
superscript
^
𝐌
𝑘
𝑣
superscript
𝑠
′
𝛿
𝑣
𝑡
\displaystyle L(\hat{\mathbf{M}}^{k}_{u}(s),\delta,u,t)-U(\hat{\mathbf{M}}^{k}_{v}(s^{\prime}),\delta,v,t)
>
𝐌
^
u
k
​
(
s
)
−
L
¯
​
(
δ
,
u
,
t
)
−
(
𝐌
^
v
k
​
(
s
′
)
+
U
¯
​
(
δ
,
v
,
t
)
)
absent
subscript
superscript
^
𝐌
𝑘
𝑢
𝑠
¯
𝐿
𝛿
𝑢
𝑡
subscript
superscript
^
𝐌
𝑘
𝑣
superscript
𝑠
′
¯
𝑈
𝛿
𝑣
𝑡
\displaystyle>\hat{\mathbf{M}}^{k}_{u}(s)-\bar{L}(\delta,u,t)-(\hat{\mathbf{M}}^{k}_{v}(s^{\prime})+\bar{U}(\delta,v,t))
>
(
a
)
​
𝐌
k
​
(
s
)
−
2
​
L
¯
​
(
δ
,
u
,
t
)
−
𝐌
k
​
(
s
′
)
−
2
​
U
¯
​
(
δ
,
v
,
t
)
𝑎
superscript
𝐌
𝑘
𝑠
2
¯
𝐿
𝛿
𝑢
𝑡
superscript
𝐌
𝑘
superscript
𝑠
′
2
¯
𝑈
𝛿
𝑣
𝑡
\displaystyle\overset{(a)}{>}\mathbf{M}^{k}(s)-2\bar{L}(\delta,u,t)-\mathbf{M}^{k}(s^{\prime})-2\bar{U}(\delta,v,t)
>
0
,
absent
0
\displaystyle>0\,,
where (a) holds with probability at least
1
−
2
​
f
​
(
u
,
δ
,
(
|
S
k
|
)
k
,
t
)
1
2
𝑓
𝑢
𝛿
subscript
superscript
𝑆
𝑘
𝑘
𝑡
1-2f(u,\delta,(|S^{k}|)_{k},t)
. Hence, with probability at least
1
−
2
​
f
​
(
u
,
δ
,
(
|
S
k
|
)
k
,
t
)
1
2
𝑓
𝑢
𝛿
subscript
superscript
𝑆
𝑘
𝑘
𝑡
1-2f(u,\delta,(|S^{k}|)_{k},t)
the algorithm must have terminated by this point. Thus, if
u
𝑢
u
,
v
𝑣
v
and
t
𝑡
t
are such that
7
holds, then we have that the algorithm will have terminated with high probability. Writing
Δ
=
𝐌
k
​
(
s
)
−
𝐌
k
​
(
s
′
)
Δ
superscript
𝐌
𝑘
𝑠
superscript
𝐌
𝑘
superscript
𝑠
′
\Delta=\mathbf{M}^{k}(s)-\mathbf{M}^{k}(s^{\prime})
, with all observed outcomes bounded in
[
−
M
max
,
M
max
]
subscript
𝑀
max
subscript
𝑀
max
[-M_{\text{max}},M_{\text{max}}]
, we have
U
¯
​
(
δ
,
u
,
t
)
=
L
¯
​
(
δ
,
u
,
t
)
=
4
​
M
max
2
​
log
⁡
(
2
/
f
​
(
u
,
δ
,
(
|
S
k
|
)
k
,
t
)
)
u
.
¯
𝑈
𝛿
𝑢
𝑡
¯
𝐿
𝛿
𝑢
𝑡
4
superscript
subscript
𝑀
max
2
2
𝑓
𝑢
𝛿
subscript
superscript
𝑆
𝑘
𝑘
𝑡
𝑢
\displaystyle\bar{U}(\delta,u,t)=\bar{L}(\delta,u,t)=\sqrt{\frac{4M_{\text{max}}^{2}\log(2/f(u,\delta,(|S^{k}|)_{k},t))}{u}}\,.
We thus require
Δ
>
2
​
4
​
M
max
2
​
log
⁡
(
2
/
f
​
(
u
,
δ
,
(
|
S
k
|
)
k
,
t
)
)
u
+
2
​
4
​
M
max
2
​
log
⁡
(
2
/
f
​
(
v
,
δ
,
(
|
S
k
|
)
k
,
t
)
)
v
.
Δ
2
4
superscript
subscript
𝑀
max
2
2
𝑓
𝑢
𝛿
subscript
superscript
𝑆
𝑘
𝑘
𝑡
𝑢
2
4
superscript
subscript
𝑀
max
2
2
𝑓
𝑣
𝛿
subscript
superscript
𝑆
𝑘
𝑘
𝑡
𝑣
\displaystyle\Delta>2\sqrt{\frac{4M_{\text{max}}^{2}\log(2/f(u,\delta,(|S^{k}|)_{k},t))}{u}}+2\sqrt{\frac{4M_{\text{max}}^{2}\log(2/f(v,\delta,(|S^{k}|)_{k},t))}{v}}\,.
Taking
u
=
v
𝑢
𝑣
u=v
, and using
f
​
(
u
,
δ
,
(
|
S
k
|
)
k
,
t
)
=
6
​
δ
π
2
​
|
S
|
​
∑
k
=
1
K
(
|
S
k
|
−
1
)
​
t
3
𝑓
𝑢
𝛿
subscript
superscript
𝑆
𝑘
𝑘
𝑡
6
𝛿
superscript
𝜋
2
𝑆
superscript
subscript
𝑘
1
𝐾
superscript
𝑆
𝑘
1
superscript
𝑡
3
f(u,\delta,(|S^{k}|)_{k},t)=\frac{6\delta}{\pi^{2}|S|\sum_{k=1}^{K}(|S^{k}|-1)t^{3}}
as above, we obtain the condition
Δ
>
4
​
4
​
M
max
2
u
​
log
⁡
(
8
​
u
3
​
π
2
​
|
S
|
​
∑
k
=
1
K
(
|
S
k
|
−
1
)
3
​
δ
)
.
Δ
4
4
superscript
subscript
𝑀
max
2
𝑢
8
superscript
𝑢
3
superscript
𝜋
2
𝑆
superscript
subscript
𝑘
1
𝐾
superscript
𝑆
𝑘
1
3
𝛿
\displaystyle\Delta>4\sqrt{\frac{4M_{\text{max}}^{2}}{u}\log\left(\frac{8u^{3}\pi^{2}|S|\sum_{k=1}^{K}(|S^{k}|-1)}{3\delta}\right)}\,.
A sufficient condition for this to hold is
u
=
𝒪
​
(
Δ
−
2
​
log
⁡
(
2
δ
​
Δ
)
)
𝑢
𝒪
superscript
Δ
2
2
𝛿
Δ
u=\mathcal{O}(\Delta^{-2}\log(\frac{2}{\delta\Delta}))
. Thus, if all strategy profiles
s
𝑠
s
have been sampled at least
𝒪
​
(
Δ
−
2
​
log
⁡
(
2
δ
​
Δ
)
)
𝒪
superscript
Δ
2
2
𝛿
Δ
\mathcal{O}(\Delta^{-2}\log(\frac{2}{\delta\Delta}))
times, the algorithm will have terminated with probability at least
1
−
2
​
δ
1
2
𝛿
1-2\delta
. Up to a
log
⁡
(
1
/
Δ
)
1
Δ
\log(1/\Delta)
factor, this matches the instance-aware bounds obtained in the previous section.
∎
Appendix F
Additional material on ResponseGraphUCB
In this section, we give precise details of the form of the confidence intervals considered in the ResponseGraphUCB algorithm, described in the main paper.
Hoeffding bounds (UCB).
In cases where the noise distribution on strategy payoffs is known to be bounded on an interval
[
a
,
b
]
𝑎
𝑏
[a,b]
, we can use confidence bounds based on the standard Hoeffding inequality. For a confidence level
δ
𝛿
\delta
and count index
n
𝑛
n
, and mean estimate
x
¯
¯
𝑥
\overline{x}
, this interval takes the form
(
x
¯
−
(
b
−
a
)
2
​
log
⁡
(
2
/
δ
)
/
2
​
n
,
x
¯
+
(
b
−
a
)
2
​
log
⁡
(
2
/
δ
)
/
2
​
n
)
¯
𝑥
superscript
𝑏
𝑎
2
2
𝛿
2
𝑛
¯
𝑥
superscript
𝑏
𝑎
2
2
𝛿
2
𝑛
(\overline{x}-\sqrt{(b-a)^{2}\log(2/\delta)/2n},\overline{x}+\sqrt{(b-a)^{2}\log(2/\delta)/2n})
. Optionally, an additional exploration bonus based on a time index
t
𝑡
t
, measuring the total number of samples for all strategy profiles concerned in the comparison, can be added, yielding an interval of the form
(
x
¯
−
(
b
−
a
)
2
​
log
⁡
(
2
/
δ
)
​
f
​
(
t
)
/
n
,
x
¯
+
(
b
−
a
)
2
​
log
⁡
(
2
/
δ
)
​
f
​
(
t
)
/
n
)
¯
𝑥
superscript
𝑏
𝑎
2
2
𝛿
𝑓
𝑡
𝑛
¯
𝑥
superscript
𝑏
𝑎
2
2
𝛿
𝑓
𝑡
𝑛
(\overline{x}-\sqrt{(b-a)^{2}\log(2/\delta)f(t)/n},\overline{x}+\sqrt{(b-a)^{2}\log(2/\delta)f(t)/n})
, for some function
f
:
ℕ
→
(
0
,
∞
)
:
𝑓
→
ℕ
0
f:\mathbb{N}\rightarrow(0,\infty)
.
Clopper-Pearson bounds (CP-UCB).
In cases where the noise distribution is known to be Bernoulli, it is possible to tighten the Hoeffding confidence interval described above, which is valid for any distribution supported on a fixed finite interval. The result is the asymmetric Clopper-Pearson confidence interval: for an empirical estimate
x
¯
¯
𝑥
\overline{x}
formed from
n
𝑛
n
samples, at a confidence level
δ
𝛿
\delta
, the Clopper-Pearson interval
[
18
,
6
]
takes the form
(
B
(
δ
/
2
;
n
x
¯
,
n
−
n
x
¯
+
1
)
,
B
(
1
−
δ
/
2
;
n
x
¯
+
1
,
n
−
n
x
¯
)
(B(\delta/2;n\overline{x},n-n\overline{x}+1),B(1-\delta/2;n\overline{x}+1,n-n\overline{x})
, where
B
​
(
p
;
v
,
w
)
𝐵
𝑝
𝑣
𝑤
B(p;v,w)
is the
p
𝑝
p
th
quantile of a Beta(
v
,
w
𝑣
𝑤
v,w
) distribution.
Relaxed variants.
As an alternative to waiting for confidence intervals to become fully disjoint before declaring an edge comparison to be resolved, we may instead stipulate that confidence intervals need only
ε
𝜀
\varepsilon
-disjoint (that is, the length of their intersection is
<
ε
absent
𝜀
<\varepsilon
). This has the effect of reducing the number of samples required by the algorithm, and may be practically advantageous in instances where the noise distributions do not attain the worst case under the confidence bound (for example, low-variance noise under the Hoeffding bounds); clearly however, such an adjustment breaks any theoretical guarantees of high-probability correct comparisons.
Appendix G
Additional material on uncertainty propagation
In this section, we provide details for the high-level approach outlined in Section
5
, in particular giving more details regarding the reduction to response graph selection (in particular, selecting directions of particular edges within the response graph), and then using the PageRank-style reduction to obtain a CSSP policy optimization problem.
Reduction to edge direction selection.
The infinite-
α
𝛼
\alpha
α
𝛼
\alpha
-Rank output is a function of the payoff table
𝐌
𝐌
\mathbf{M}
only through the infinite-
α
𝛼
\alpha
limit of the corresponding transition matrix
𝐂
𝐂
\mathbf{C}
defined in (
1
);
this limit is determined by binary payoff comparisons for pairs of strategy profiles differing in a single strategy. We can therefore summarize the set of possible transition matrices
𝐂
𝐂
\mathbf{C}
which are compatible with the payoff bounds
𝐋
𝐋
\mathbf{L}
and
𝐔
𝐔
\mathbf{U}
by compiling a list
E
𝐸
E
of response graph edges for which payoff comparisons (i.e., response graph edge directions) are uncertain under
𝐋
𝐋
\mathbf{L}
and
𝐔
𝐔
\mathbf{U}
. Note that it may be possible to obtain even tighter confidence intervals on
π
​
(
s
)
𝜋
𝑠
\pi(s)
by keeping track of which combinations of directed edges in
E
𝐸
E
are compatible with an underlying payoff table
𝐌
𝐌
\mathbf{M}
itself, but by not doing so we only broaden the space of possible response graphs, and hence still obtain valid confidence bounds.
The confidence interval for
π
​
(
s
)
𝜋
𝑠
\pi(s)
could thus be obtained by computing the output of infinite-
α
𝛼
\alpha
α
𝛼
\alpha
-Rank for each transition matrix
𝐂
𝐂
\mathbf{C}
that arises from all choices of edge directions for the uncertain edges in
E
𝐸
E
.
However, this set is generally exponentially large in the number of strategy profiles, and thus intractable to compute. The next step is to reduce this problem to one which is solvable using standard dynamic programming techniques to avoid this intractability.
Reduction to CSSP policy optimization.
We now use a reduction similar to that used in the PageRank literature for optimizing stationary distribution mass
[
10
]
, encoding the problem above as an SSP optimization problem.
For a transition matrix
𝐂
𝐂
\mathbf{C}
, let
(
X
t
)
t
=
0
∞
superscript
subscript
subscript
𝑋
𝑡
𝑡
0
(X_{t})_{t=0}^{\infty}
denote the corresponding Markov chain over the space of strategy profiles
S
𝑆
S
, and define the
mean return times
𝝀
∈
[
0
,
∞
]
S
𝝀
superscript
0
𝑆
\bm{\lambda}\in[0,\infty]^{S}
by
λ
​
(
u
)
=
𝔼
​
[
inf
{
t
>
0
|
X
t
=
u
}
|
X
0
=
u
]
𝜆
𝑢
𝔼
delimited-[]
conditional
infimum
conditional-set
𝑡
0
subscript
𝑋
𝑡
𝑢
subscript
𝑋
0
𝑢
\lambda(u)=\mathbb{E}\left[\inf\{t>0|X_{t}=u\}|X_{0}=u\right]
, for each
u
∈
S
𝑢
𝑆
u\in S
.
By basic Markov chain theory, when
𝐂
𝐂
\mathbf{C}
is such that
s
𝑠
s
is recurrent,
the mass attributed to
s
𝑠
s
under the stationary distribution supported on the MCC containing
s
𝑠
s
is equal to
1
/
λ
​
(
s
)
1
𝜆
𝑠
1/\lambda(s)
;
thus, maximizing (respectively, minimizing)
π
​
(
s
)
𝜋
𝑠
\pi(s)
over a set of transition matrices is equivalent to minimizing (respectively, maximizing)
λ
​
(
s
)
𝜆
𝑠
\lambda(s)
.
Define the mean hitting time of
s
𝑠
s
starting at
u
𝑢
u
for all
u
∈
S
𝑢
𝑆
u\in S
by
𝝋
∈
[
0
,
∞
]
S
𝝋
superscript
0
𝑆
\bm{\varphi}\in[0,\infty]^{S}
, where
φ
​
(
u
)
=
𝔼
​
[
inf
{
t
>
0
|
X
t
=
s
}
|
X
0
=
u
]
𝜑
𝑢
𝔼
delimited-[]
conditional
infimum
conditional-set
𝑡
0
subscript
𝑋
𝑡
𝑠
subscript
𝑋
0
𝑢
\varphi(u)=\mathbb{E}\left[\inf\{t>0|X_{t}=s\}|X_{0}=u\right]
, whereby
φ
​
(
s
)
=
λ
​
(
s
)
𝜑
𝑠
𝜆
𝑠
\varphi(s)=\lambda(s)
;
then
𝝋
=
𝐂
~
​
𝝋
+
𝟏
𝝋
~
𝐂
𝝋
1
\bm{\varphi}=\widetilde{\mathbf{C}}\bm{\varphi}+\mathbf{1}
, where
𝐂
~
~
𝐂
\widetilde{\mathbf{C}}
is the substochastic matrix given by setting the column of
𝐂
𝐂
\mathbf{C}
corresponding to state
s
𝑠
s
to the zero vector, and
𝟏
∈
ℝ
S
1
superscript
ℝ
𝑆
\mathbf{1}\in\mathbb{R}^{S}
is the vector of ones.
Note that
𝝋
𝝋
\bm{\varphi}
has the interpretation of a value function in an SSP problem, wherein the absorbing state is
s
𝑠
s
and all transitions before absorption incur a cost of
1
1
1
.
The original problem of maximizing (respectively, minimizing)
π
​
(
s
)
𝜋
𝑠
\pi(s)
is now expressed as minimizing (respectively, maximizing) this value at state
s
𝑠
s
over the set of compatible transition matrices
𝐂
~
~
𝐂
\widetilde{\mathbf{C}}
.
We turn this into a standard control problem by specifying the
action set
at each state
u
∈
S
𝑢
𝑆
u\in S
as
𝒫
​
(
{
e
∈
E
|
u
∈
e
}
)
𝒫
conditional-set
𝑒
𝐸
𝑢
𝑒
\mathcal{P}(\{e\in E|u\in e\})
, the powerset of the set of uncertain edges in
E
𝐸
E
incident to
u
𝑢
u
; the interpretation of selecting a subset
U
𝑈
U
of these edges is that precisely the edges in
U
𝑈
U
will be selected to flow
out
of
u
𝑢
u
;
this then fully specifies the row of
𝐂
~
~
𝐂
\widetilde{\mathbf{C}}
corresponding to
u
𝑢
u
.
Crucially, the action choices cannot be made independently at each state;
if at state
u
𝑢
u
, the uncertain edge between
u
𝑢
u
and
u
′
superscript
𝑢
′
u^{\prime}
is chosen to flow in a particular direction, then at state
u
′
superscript
𝑢
′
u^{\prime}
a
consistent
action must be chosen, so that the actions at both states agree on the direction of the edge, thus leading to a
constrained
SSP optimization problem. We refer to this problem as
CSSP
​
(
S
,
𝐋
,
𝐔
,
s
)
CSSP
𝑆
𝐋
𝐔
𝑠
\texttt{CSSP}(S,\mathbf{L},\mathbf{U},s)
.
While general solution of CSSPs is intractable, we recall the statement of Theorem
5.1
that it is sufficient to consider the
unconstrained
version of
CSSP
​
(
S
,
𝐋
,
𝐔
,
s
)
CSSP
𝑆
𝐋
𝐔
𝑠
\texttt{CSSP}(S,\mathbf{L},\mathbf{U},s)
to recover the same optimal policy.
See
5.1
We conclude by restating the final statements of Section
5
.
In summary, the general approach for finding worst-case upper and lower bounds on infinite-
α
𝛼
\alpha
α
𝛼
\alpha
-Rank ranking weights
π
​
(
s
)
𝜋
𝑠
\pi(s)
for a given strategy profile
s
∈
S
𝑠
𝑆
s\in S
is to formulate the unconstrained SSP described above, find the optimal policy (using, e.g., linear programming, policy or value iteration), and then use the inverse relationship between mean return times and stationary distribution probabilities in recurrent Markov chains to obtain the bound on the ranking weight
π
​
(
s
)
𝜋
𝑠
\pi(s)
as required. In the single-population case, the SSP problem can be run with the infinite-
α
𝛼
\alpha
α
𝛼
\alpha
-Rank transition matrices; in the multi-population case, a sweep over perturbation levels in the infinite-
α
𝛼
\alpha
α
𝛼
\alpha
-Rank model can be performed, as with standard
α
𝛼
\alpha
-Rank, to deal with the possibility of several sink strongly-connected components in the response graph.
G.1
MCC detection
Here, we outline a straightforward algorithm for determining whether
inf
𝐋
≤
𝐌
^
≤
𝐔
π
𝐌
^
​
(
s
)
=
0
subscript
infimum
𝐋
^
𝐌
𝐔
subscript
𝜋
^
𝐌
𝑠
0
\inf_{\mathbf{L}\leq\hat{\mathbf{M}}\leq\mathbf{U}}\pi_{\hat{\mathbf{M}}}(s)=0
, without recourse to the full CSSP reduction described in Section
5
. First, we use
𝐋
𝐋
\mathbf{L}
and
𝐔
𝐔
\mathbf{U}
to split the edges of the response graph into two disjoint sets
E
U
subscript
𝐸
𝑈
E_{U}
, edges for which the direction is uncertain under
𝐋
𝐋
\mathbf{L}
and
𝐔
𝐔
\mathbf{U}
, and
E
C
subscript
𝐸
𝐶
E_{C}
, the edges with certain direction. We then construct the set
F
A
⊆
S
subscript
𝐹
𝐴
𝑆
F_{A}\subseteq S
of
forced ancestors
of
s
𝑠
s
; that is, the set of strategy profiles that can reach
s
𝑠
s
using a path of edges contained in
E
C
subscript
𝐸
𝐶
E_{C}
, including
s
𝑠
s
itself. We also define the set
F
D
⊆
S
subscript
𝐹
𝐷
𝑆
F_{D}\subseteq S
of
forced descendents
of
s
𝑠
s
; that is, the set of strategy profiles that can be reached from
s
𝑠
s
using a path of edges in
E
C
subscript
𝐸
𝐶
E_{C}
, including
s
𝑠
s
itself. If
F
D
⊈
F
A
not-subset-of-or-equals
subscript
𝐹
𝐷
subscript
𝐹
𝐴
F_{D}\not\subseteq F_{A}
, then
s
𝑠
s
can clearly be made to lie outside an MCC by setting all edges in
E
U
subscript
𝐸
𝑈
E_{U}
incident to
F
D
∖
F
A
subscript
𝐹
𝐷
subscript
𝐹
𝐴
F_{D}\setminus F_{A}
to be directed
into
F
D
subscript
𝐹
𝐷
F_{D}
. Then there are no edges directed out of
F
D
∖
F
A
subscript
𝐹
𝐷
subscript
𝐹
𝐴
F_{D}\setminus F_{A}
, so this set contains at least one MCC. There also exists a path from
s
𝑠
s
to
F
D
∖
F
A
subscript
𝐹
𝐷
subscript
𝐹
𝐴
F_{D}\setminus F_{A}
, and hence
s
𝑠
s
cannot lie in an MCC, so
inf
𝐋
≤
𝐌
^
≤
𝐔
π
𝐌
^
​
(
s
)
=
0
subscript
infimum
𝐋
^
𝐌
𝐔
subscript
𝜋
^
𝐌
𝑠
0
\inf_{\mathbf{L}\leq\hat{\mathbf{M}}\leq\mathbf{U}}\pi_{\hat{\mathbf{M}}}(s)=0
. If, on the other hand,
F
D
⊆
F
A
subscript
𝐹
𝐷
subscript
𝐹
𝐴
F_{D}\subseteq F_{A}
, we may set all uncertain edges between
F
A
subscript
𝐹
𝐴
F_{A}
and its complement to be directed away from
F
A
subscript
𝐹
𝐴
F_{A}
. We then iteratively compute two sets:
F
A
,
out
subscript
𝐹
𝐴
out
F_{A,\text{out}}
, the set of profiles in
F
A
subscript
𝐹
𝐴
F_{A}
for which there exists a path out of
F
A
subscript
𝐹
𝐴
F_{A}
, and its complement
F
A
∖
F
A
,
out
subscript
𝐹
𝐴
subscript
𝐹
𝐴
out
F_{A}\setminus F_{A,\text{out}}
. Any uncertain edges between these two sets are then set to be directed towards
F
A
,
out
subscript
𝐹
𝐴
out
F_{A,\text{out}}
, and the sets are then recomputed. This procedure terminates when either
F
A
,
out
=
F
A
subscript
𝐹
𝐴
out
subscript
𝐹
𝐴
F_{A,\text{out}}=F_{A}
, or there are no uncertain edges left between
F
A
subscript
𝐹
𝐴
F_{A}
and
F
A
,
out
subscript
𝐹
𝐴
out
F_{A,\text{out}}
. If at this point there is no path from
s
𝑠
s
out of
F
A
subscript
𝐹
𝐴
F_{A}
, we conclude that
s
𝑠
s
must lie in an MCC, and so
inf
𝐋
≤
𝐌
^
≤
𝐔
π
𝐌
^
​
(
s
)
>
0
subscript
infimum
𝐋
^
𝐌
𝐔
subscript
𝜋
^
𝐌
𝑠
0
\inf_{\mathbf{L}\leq\hat{\mathbf{M}}\leq\mathbf{U}}\pi_{\hat{\mathbf{M}}}(s)>0
, whilst if such a path does exist, then
s
𝑠
s
does not lie in an MCC, so
inf
𝐋
≤
𝐌
^
≤
𝐔
π
𝐌
^
​
(
s
)
=
0
subscript
infimum
𝐋
^
𝐌
𝐔
subscript
𝜋
^
𝐌
𝑠
0
\inf_{\mathbf{L}\leq\hat{\mathbf{M}}\leq\mathbf{U}}\pi_{\hat{\mathbf{M}}}(s)=0
.
G.2
Proof of
Theorem
5.1
See
5.1
Proof.
Let
𝐂
~
~
𝐂
\widetilde{\mathbf{C}}
be the substochastic matrix associated with the optimal
unconstrained
policy, and suppose there are two action choices that are inconsistent; that is, there exist strategy profiles
u
𝑢
u
and
v
𝑣
v
differing only in index
k
𝑘
k
, such that either (i) at state
u
𝑢
u
, the edge direction is chosen to be
u
→
v
→
𝑢
𝑣
u\to v
, and at state
v
𝑣
v
, the edge direction is chosen to be
v
→
u
→
𝑣
𝑢
v\to u
; or (ii) at state
u
𝑢
u
, the edge direction is chosen to be
v
→
u
→
𝑣
𝑢
v\to u
, and at state
v
𝑣
v
, the edge direction is chosen to be
u
→
v
→
𝑢
𝑣
u\to v
. We show that in either case, there is a policy without this inconsistency that achieves at least as good a value of the objective as the inconsistent policy.
We consider first case (i). Let
𝝋
𝝋
\bm{\varphi}
be the associated expected costs under the inconsistent optimal policy, and suppose without loss of generality that
𝝋
​
(
v
)
≥
𝝋
​
(
u
)
𝝋
𝑣
𝝋
𝑢
\bm{\varphi}(v)\geq\bm{\varphi}(u)
. Let
𝐃
~
~
𝐃
\widetilde{\mathbf{D}}
be the substochastic matrix obtained by adjusting the action at state
u
𝑢
u
so that the edge direction between
u
𝑢
u
and
v
𝑣
v
is
v
→
u
→
𝑣
𝑢
v\to u
, consistent with the action choice at
v
𝑣
v
. Denote the expected costs under this new transition matrix
𝐃
~
~
𝐃
\widetilde{\mathbf{D}}
by
𝝁
𝝁
\bm{\mu}
. We can compare
𝝋
𝝋
\bm{\varphi}
and
𝝁
𝝁
\bm{\mu}
via the following calculation. By definition, we have
𝝋
=
𝐂
~
​
𝝋
+
𝟏
𝝋
~
𝐂
𝝋
1
\bm{\varphi}=\widetilde{\mathbf{C}}\bm{\varphi}+\mathbf{1}
and
𝝁
=
𝐃
~
​
𝝁
+
𝟏
𝝁
~
𝐃
𝝁
1
\bm{\mu}=\widetilde{\mathbf{D}}\bm{\mu}+\mathbf{1}
. Thus, we compute
𝝋
−
𝝁
𝝋
𝝁
\displaystyle\bm{\varphi}-\bm{\mu}
=
(
𝐂
~
​
𝝋
+
𝟏
)
−
(
𝐃
~
​
𝝁
+
𝟏
)
absent
~
𝐂
𝝋
1
~
𝐃
𝝁
1
\displaystyle=(\widetilde{\mathbf{C}}\bm{\varphi}+\mathbf{1})-(\widetilde{\mathbf{D}}\bm{\mu}+\mathbf{1})
=
𝐂
~
​
𝝋
−
𝐃
~
​
𝝁
absent
~
𝐂
𝝋
~
𝐃
𝝁
\displaystyle=\widetilde{\mathbf{C}}\bm{\varphi}-\widetilde{\mathbf{D}}\bm{\mu}
=
𝐂
~
​
𝝋
−
𝐃
~
​
𝝋
+
𝐃
~
​
𝝋
−
𝐃
~
​
𝝁
absent
~
𝐂
𝝋
~
𝐃
𝝋
~
𝐃
𝝋
~
𝐃
𝝁
\displaystyle=\widetilde{\mathbf{C}}\bm{\varphi}-\widetilde{\mathbf{D}}\bm{\varphi}+\widetilde{\mathbf{D}}\bm{\varphi}-\widetilde{\mathbf{D}}\bm{\mu}
=
(
𝐂
~
−
𝐃
~
)
​
𝝋
+
𝐂
~
​
(
𝝋
−
𝝁
)
absent
~
𝐂
~
𝐃
𝝋
~
𝐂
𝝋
𝝁
\displaystyle=(\widetilde{\mathbf{C}}-\widetilde{\mathbf{D}})\bm{\varphi}+\widetilde{\mathbf{C}}(\bm{\varphi}-\bm{\mu})
⟹
𝝋
−
𝝁
absent
𝝋
𝝁
\displaystyle\implies\bm{\varphi}-\bm{\mu}
=
(
𝐈
−
𝐃
~
)
−
1
​
(
𝐂
~
−
𝐃
~
)
​
𝝋
.
absent
superscript
𝐈
~
𝐃
1
~
𝐂
~
𝐃
𝝋
\displaystyle=(\mathbf{I}-\widetilde{\mathbf{D}})^{-1}(\widetilde{\mathbf{C}}-\widetilde{\mathbf{D}})\bm{\varphi}\,.
In this final line, we assume that
𝐈
−
𝐃
~
𝐈
~
𝐃
\mathbf{I}-\widetilde{\mathbf{D}}
is invertible. If it is not, then it follows that
𝐃
~
~
𝐃
\widetilde{\mathbf{D}}
is a strictly stochastic matrix, thus corresponding to a policy in which no edges flow into
s
𝑠
s
.
From this we immediately deduce that the minimal value of
𝝋
​
(
s
)
𝝋
𝑠
\bm{\varphi}(s)
is
∞
\infty
; hence, we may assume
𝐈
−
𝐃
~
𝐈
~
𝐃
\mathbf{I}-\widetilde{\mathbf{D}}
is invertible in what follows.
Assume for now that
s
∉
{
u
,
v
}
𝑠
𝑢
𝑣
s\not\in\{u,v\}
. Now note that
𝐂
~
~
𝐂
\widetilde{\mathbf{C}}
and
𝐃
~
~
𝐃
\widetilde{\mathbf{D}}
differ only in two elements:
(
u
,
u
)
𝑢
𝑢
(u,u)
, and
(
u
,
v
)
𝑢
𝑣
(u,v)
, and thus the vector
(
𝐂
~
−
𝐃
~
)
​
𝝋
~
𝐂
~
𝐃
𝝋
(\widetilde{\mathbf{C}}-\widetilde{\mathbf{D}})\bm{\varphi}
has a particularly simple form; all coordinates are
0
0
, except coordinate
u
𝑢
u
, which is equal to
η
​
(
𝝋
​
(
v
)
−
𝝋
​
(
u
)
)
≥
0
𝜂
𝝋
𝑣
𝝋
𝑢
0
\eta(\bm{\varphi}(v)-\bm{\varphi}(u))\geq 0
. Finally, observe that all entries of
(
𝐈
−
𝐃
~
)
−
1
=
∑
k
=
0
∞
𝐃
~
k
superscript
𝐈
~
𝐃
1
superscript
subscript
𝑘
0
superscript
~
𝐃
𝑘
(\mathbf{I}-\widetilde{\mathbf{D}})^{-1}=\sum_{k=0}^{\infty}\widetilde{\mathbf{D}}^{k}
are non-negative, and hence we obtain the element-wise inequality
𝝋
−
𝝁
≥
0
𝝋
𝝁
0
\bm{\varphi}-\bm{\mu}\geq 0
, proving that the policy associated with
𝐃
~
~
𝐃
\widetilde{\mathbf{D}}
is at least as good as
𝐂
~
~
𝐂
\widetilde{\mathbf{C}}
, as required. The argument is entirely analogous in case (ii), and when one of the strategies concerned is
s
𝑠
s
itself. Thus, the proof is complete.
∎
Appendix H
Additional empirical details and results
H.1
Experimental procedures and reproducibility
We detail the experimental procedures here.
The results shown in
Fig.
1(b)
are generated by computing the upper and lower payoff bounds given a mean payoff matrix and confidence interval size for each entry, then running the procedure outlined in
Section
5
.
As
Fig.
4.1
shows an intuition-building example of the ResponseGraphUCB outputs, it was computed by first constructing the payoff table specified in the figure, then running ResponseGraphUCB with the parameters specified in the caption.
The algorithm was then run until termination, with the strategy-wise sample counts in
Fig.
4.1
computed using running averages.
The finite-
α
𝛼
\alpha
α
𝛼
\alpha
-Rank results in
Fig.
6.1
for every combination of
α
𝛼
\alpha
and
ϵ
italic-ϵ
\epsilon
are computed using 20, 5, and 5 independent trials, respectively, for the Bernoulli, soccer, and poker meta-games.
The same number of trials applies for every combination of
δ
𝛿
\delta
and ResponseGraphUCB in
Fig.
3(a)
.
The ranking results shown in
Fig.
3(a)
are computed for 10 independent trials for each game and each
δ
𝛿
\delta
.
The parameters swept in our plots are the error tolerance,
δ
𝛿
\delta
, and desired error
ϵ
italic-ϵ
\epsilon
. The range of values used for sweeps is indicated in the respective plots in
Section
6
, with end points chosen such that sweeps capture both the high-accuracy/high-sample complexity and low-accuracy/low-sample complexity regimes.
The sample mean is used as the central tendency estimator in plots, with variation indicated as the 95% confidence interval that is the default setting used in the
Seaborn
visualization library that generates our plots. No data was excluded and no other preprocessing was conducted to generate these plots.
No special computing infrastructure is necessary for running ResponseGraphUCB, nor for reproducing our plots; we used local workstations for our experiments.
H.2
Full comparison plots
As noted in
Section
4
, sample complexity and ranking error under adaptive sampling are of particular interest.
To evaluate this, we consider all variants of ResponseGraphUCB in
Fig.
1(a)
.
(a)
Bernoulli games.
(b)
Soccer meta-game.
(c)
Poker meta-game.
(d)
*
Figure H.1
:
ResponseGraphUCB performance metrics versus error tolerance
δ
𝛿
\delta
for all games. First and second rows, respectively, show the # of interactions required and response graph edge errors.
[0.21]
H.3
Exploiting knowledge of symmetry in games
(a)
Reconstructed response graph.
(b)
Strategy-wise sample counts.
Figure H.2
:
ResponseGraphUCB (
δ
=
0.1
𝛿
0.1
\delta=0.1
,
𝒮
=
𝒮
absent
\mathcal{S}=
UE,
𝒞
=
𝒞
absent
\mathcal{C}=
UCB) evaluated on the game with payoff tables shown in
Table
1(a)
, with knowledge of game symmetry exploited to reduce the total number of samples needed from 244 to 20 and sampling conducted for only a single strategy profile,
(
0
,
1
)
0
1
(0,1)
.
Symmetric games.
Let
Sym
K
subscript
Sym
𝐾
\text{Sym}_{K}
denote the symmetric group of degree
K
𝐾
K
over all players.
A game is said to be symmetric if for any permutation
ρ
∈
Sym
K
𝜌
subscript
Sym
𝐾
\rho\in\text{Sym}_{K}
, strategy profile
(
s
1
,
…
,
s
K
)
∈
S
superscript
𝑠
1
…
superscript
𝑠
𝐾
𝑆
(s^{1},\ldots,s^{K})\in S
and index
k
∈
[
K
]
𝑘
delimited-[]
𝐾
k\in[K]
, we have
𝐌
k
​
(
s
1
,
…
,
s
K
)
=
𝐌
ρ
​
(
k
)
​
(
s
ρ
​
(
1
)
,
…
,
s
ρ
​
(
K
)
)
superscript
𝐌
𝑘
superscript
𝑠
1
…
superscript
𝑠
𝐾
superscript
𝐌
𝜌
𝑘
superscript
𝑠
𝜌
1
…
superscript
𝑠
𝜌
𝐾
\mathbf{M}^{k}(s^{1},\ldots,s^{K})=\mathbf{M}^{\rho(k)}(s^{\rho(1)},\ldots,s^{\rho(K)})
.
Exploiting symmetry in ResponseGraphUCB.
Knowledge of the symmetric constant-sum nature of a game (e.g.,
Table
1(a)
) can significantly reduce sample complexity in ResponseGraphUCB:
this knowledge implies that payoffs for all symmetric strategy profiles are known a priori (e.g., payoffs for
(
0
,
0
)
0
0
(0,0)
and
(
1
,
1
)
1
1
(1,1)
are 0.5 in this example);
moreover, each observed outcome for a strategy profile
(
s
1
,
…
,
s
K
)
superscript
𝑠
1
…
superscript
𝑠
𝐾
(s^{1},\ldots,s^{K})
yields a ‘free’ observation of
𝐌
ρ
​
(
k
)
​
(
s
ρ
​
(
1
)
,
…
,
s
ρ
​
(
K
)
)
superscript
𝐌
𝜌
𝑘
superscript
𝑠
𝜌
1
…
superscript
𝑠
𝜌
𝐾
\mathbf{M}^{\rho(k)}(s^{\rho(1)},\ldots,s^{\rho(K)})
for all permutations
ρ
∈
Sym
K
𝜌
subscript
Sym
𝐾
\rho\in\text{Sym}_{K}
, strategy profiles
(
s
1
,
…
,
s
K
)
∈
S
superscript
𝑠
1
…
superscript
𝑠
𝐾
𝑆
(s^{1},\ldots,s^{K})\in S
, and players
k
∈
[
K
]
𝑘
delimited-[]
𝐾
k\in[K]
.
For the example in
Table
1(a)
, the symmetry-exploiting variant of the algorithm is able to reconstruct the true underlying response graph using only 20 samples of a single strategy profile
(
0
,
1
)
0
1
(0,1)
.
In
Fig.
H.2
, we evaluate ResponseGraphUCB on the game shown in
Table
1(a)
, this time exploiting the knowledge of game symmetry as discussed in
Section
4.1
.
Note that
Figs.
2(a)
and
2(b)
should be compared, respectively, with
Figs.
1(a)
and
1(b)
in the main paper.
Confidence bounds corresponding to the symmetry-exploiting sampler (
Fig.
2(a)
) are guaranteed to be tighter than the non-exploiting sampler (
Fig.
1(a)
), and so typically we can expect the former to require fewer interactions to arrive at a ranking conclusion with the same confidence as the latter (under the condition that the payoffs really are symmetric, as is the case in win/loss two-player games).
This is observed in this particular example, where
Fig.
1(a)
took 244 interactions to solve, while
Fig.
2(a)
took only 20 samples of a single strategy profile
(
0
,
1
)
0
1
(0,1)
to correctly reconstruct the response graph.
H.4
Kendall’s distance for partial rankings
We use Kendall’s distance for partial rankings
[
14
]
when comparing two rankings,
r
𝑟
r
and
r
^
^
𝑟
\hat{r}
(e.g., as done in
Fig.
3(a)
)
Consider a pair of partial strategy rankings
r
𝑟
r
and
r
^
^
𝑟
\hat{r}
(i.e., wherein tied rankings are allowed).
Define a fixed parameter
p
𝑝
p
.
The Kendall distance with penalty parameter
p
𝑝
p
is defined,
K
​
(
r
,
r
^
;
p
)
=
∑
{
i
,
j
}
∈
[
|
S
|
]
K
¯
i
,
j
​
(
r
,
r
^
;
p
)
,
𝐾
𝑟
^
𝑟
𝑝
subscript
𝑖
𝑗
delimited-[]
𝑆
subscript
¯
𝐾
𝑖
𝑗
𝑟
^
𝑟
𝑝
\displaystyle K(r,\hat{r};p)=\sum_{\{i,j\}\in[|S|]}\bar{K}_{i,j}(r,\hat{r};p),
where
K
¯
i
,
j
​
(
r
,
r
^
;
p
)
subscript
¯
𝐾
𝑖
𝑗
𝑟
^
𝑟
𝑝
\bar{K}_{i,j}(r,\hat{r};p)
is:
•
0
0
when
i
,
j
𝑖
𝑗
i,j
are in distinct buckets in both
r
,
r
^
𝑟
^
𝑟
r,\hat{r}
, but in the same order (e.g.,
r
i
>
r
j
subscript
𝑟
𝑖
subscript
𝑟
𝑗
r_{i}>r_{j}
and
r
^
i
>
r
^
j
subscript
^
𝑟
𝑖
subscript
^
𝑟
𝑗
\hat{r}_{i}>\hat{r}_{j}
)
•
1
1
1
when
i
,
j
𝑖
𝑗
i,j
are in distinct buckets in both
r
,
r
^
𝑟
^
𝑟
r,\hat{r}
, but in the reverse order (e.g.,
r
i
>
r
j
subscript
𝑟
𝑖
subscript
𝑟
𝑗
r_{i}>r_{j}
and
r
^
i
<
r
^
j
subscript
^
𝑟
𝑖
subscript
^
𝑟
𝑗
\hat{r}_{i}<\hat{r}_{j}
)
•
0
0
when
i
,
j
𝑖
𝑗
i,j
are in the same bucket in both
r
𝑟
r
and
r
^
^
𝑟
\hat{r}
•
p
𝑝
p
when
i
,
j
𝑖
𝑗
i,j
are in the same bucket in one of
r
𝑟
r
or
r
^
^
𝑟
\hat{r}
, but different buckets in the other.
It can be shown that Kendall’s distance is a metric when
p
∈
[
0.5
,
1
]
𝑝
0.5
1
p\in[0.5,1]
.
We use
p
=
0.5
𝑝
0.5
p=0.5
in our experiments.
H.5
Preliminary experiments on collaborative filtering-based approaches
The pairing of bandit algorithms and
α
𝛼
\alpha
-Rank seems a natural means of computing rankings in settings where, e.g., one has a limited budget for adaptively sampling match outcomes.
Our use of bandit algorithms also leads to analysis which is flexible enough to be able to deal with
K
𝐾
K
-player general-sum games.
However, approaches such as collaborative filtering may also fare well in their own right.
We conduct a preliminary analysis of this in here, specifically for the case of two-player win-loss games.
For such games, the meta-payoff table is given by a matrix
𝐌
𝐌
\mathbf{M}
with all entries lying in
(
0
,
1
)
0
1
(0,1)
(encoding loss as payoff
0
0
and win as payoff
1
1
1
). Taking a matrix completion approach, we might attempt to reconstruct a low-rank approximation of the payoff table from an incomplete list of (possible noisy) payoffs, and then run
α
𝛼
\alpha
-Rank on the reconstructed payoffs. Possible candidates for the low-rank structure include: (i) the payoff matrix itself; (ii) the
logit matrix
𝐋
i
​
j
=
log
⁡
(
𝐌
i
​
j
/
(
1
−
𝐌
i
​
j
)
)
subscript
𝐋
𝑖
𝑗
subscript
𝐌
𝑖
𝑗
1
subscript
𝐌
𝑖
𝑗
\mathbf{L}_{ij}=\log(\mathbf{M}_{ij}/(1-\mathbf{M}_{ij}))
; and (iii) the
odds matrix
𝐎
i
​
j
=
exp
⁡
(
𝐋
i
​
j
)
subscript
𝐎
𝑖
𝑗
subscript
𝐋
𝑖
𝑗
\mathbf{O}_{ij}=\exp(\mathbf{L}_{ij})
. In particular,
Balduzzi et al. [
3
]
make an argument for the (approximate) low-rank structure of the logit matrix in many applications of interest.
Figure H.3
:
Ranking errors (Kendall’s distance w.r.t. ground truth) from completion of, respectively, the sparse payoffs, logits, and odds matrices for Soccer dataset. 20 trials per combo of assumed matrix ranks and observation rates/density.
We conduct preliminary experiments on this in
Fig.
H.3
, implementing matrix completion calculations via Alternating Minimization
[
27
]
.
We compare here the resulting
α
𝛼
\alpha
-Rank errors for the three reconstruction approaches for the Soccer meta-game.
We sweep across the observation rates of payoff matrix entries and the matrix rank assumed in the reconstruction.
Interestingly, conducting low-rank approximation on the logits (as opposed to the odds) matrix generally yields the lowest ranking error.
Overall, the bandit-based approach may be more suitable when one can afford to play all strategy profiles at least once, whereas matrix completion is perhaps more so when this is not feasible.
These results, we believe, warrant additional study of the performance of related alternative approaches in future work.
◄
Feeling
lucky?
Conversion
report
Report
an issue
View original
on arXiv
►