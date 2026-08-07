---
title: '[1512.07679] Deep Reinforcement Learning in Large Discrete Action Spaces'
id: 151207679-deep-reinforcement-learning-in-large-discrete-action-spaces-2
tags:
- kaggriculture-agent-training-techniques-ab3404
created: '2026-08-06T16:49:51.702412Z'
updated: '2026-08-06T19:43:03.922027Z'
source: https://ar5iv.labs.arxiv.org/html/1512.07679
source_domain: ar5iv.labs.arxiv.org
fetched_at: '2026-08-06T16:49:51.701593Z'
fetch_provider: builtin
status: evergreen
type: note
tier: institutional
content_type: paper
deprecated: false
summary: '[1512.07679] Deep Reinforcement Learning in Large Discrete Action Spaces'
utility_score: 18.0
---

[1512.07679] Deep Reinforcement Learning in Large Discrete Action Spaces
Deep Reinforcement Learning in Large Discrete Action Spaces
Gabriel Dulac-Arnold*, Richard Evans*, Hado van Hasselt, Peter Sunehag, Timothy Lillicrap, Jonathan Hunt, Timothy Mann, Theophane Weber, Thomas Degris, Ben Coppin
Google DeepMind
Abstract
Being able to reason in an environment with a large number of
discrete actions is essential to bringing reinforcement learning to a larger
class of problems. Recommender systems, industrial plants and language models
are only some of the many real-world tasks involving large numbers of discrete
actions for which current methods are difficult or even often impossible to apply.
An ability to generalize over the set of actions as well as sub-linear
complexity relative to the size of the set are both necessary to handle such
tasks. Current approaches are not able to provide both of these, which motivates
the work in this paper. Our proposed approach leverages prior information about the
actions to embed them in a continuous space upon which it can generalize.
Additionally, approximate nearest-neighbor methods allow for logarithmic-time
lookup complexity relative to the number of actions, which is necessary for
time-wise tractable training. This combined approach allows reinforcement
learning methods to be applied to large-scale learning problems previously
intractable with current methods. We demonstrate our algorithm’s abilities on a
series of tasks having up to one million actions.
1
Introduction
Advanced AI systems will likely need to reason with a large number of possible
actions at every step. Recommender systems used in large systems such as
YouTube and Amazon must reason about hundreds of millions of items every second,
and control systems for large industrial processes may have millions of possible
actions that can be applied at every time step. All of these systems are
fundamentally reinforcement learning
(Sutton & Barto,
1998
)
problems, but current
algorithms are difficult or impossible to apply.
In this paper, we present a new policy architecture which operates efficiently
with a large number of actions. We achieve this by leveraging prior
information about the actions to embed them in a continuous space upon which the
actor can generalize. This embedding also allows the policy’s complexity to be
decoupled from the cardinality of our action set. Our policy produces a
continuous action within this space, and then uses an approximate nearest-neighbor search to find the set of closest discrete actions in logarithmic time.
We can either apply the closest action in this set directly to the environment, or fine-tune
this selection by selecting the highest valued action in this set relative to a
cost function. This approach allows for generalization over the action set in logarithmic time, which
is necessary for making both learning and acting tractable in time.
We begin by describing our problem space and then detail our policy architecture,
demonstrating how we can train it using policy gradient methods in an actor-critic framework. We demonstrate the effectiveness of our policy on various
tasks with up to one million actions, but with the intent that our approach
could scale well beyond millions of actions.
2
Definitions
We consider a Markov Decision Process (MDP) where
𝒜
𝒜
\operatorname{\mathcal{A}}
is the set of discrete
actions,
𝒮
𝒮
\operatorname{\mathcal{S}}
is the set of discrete states,
𝒫
:
𝒮
×
𝒜
×
𝒮
→
ℝ
:
𝒫
→
𝒮
𝒜
𝒮
ℝ
\mathcal{P}:\operatorname{\mathcal{S}}\times\operatorname{\mathcal{A}}\times\operatorname{\mathcal{S}}\rightarrow\operatorname{\mathbb{R}}
is the transition probability distribution,
R
:
𝒮
×
𝒜
→
ℝ
:
𝑅
→
𝒮
𝒜
ℝ
R:\operatorname{\mathcal{S}}\times\operatorname{\mathcal{A}}\rightarrow\operatorname{\mathbb{R}}
is the reward function, and
γ
∈
[
0
,
1
]
𝛾
0
1
\gamma\in[0,1]
is a discount factor for future rewards. Each action
𝐚
∈
𝒜
𝐚
𝒜
\operatorname{\mathbf{a}}\in\operatorname{\mathcal{A}}
corresponds to an
n
𝑛
n
-dimensional vector, such that
𝐚
∈
ℝ
n
𝐚
superscript
ℝ
𝑛
\operatorname{\mathbf{a}}\in\operatorname{\mathbb{R}}^{n}
. This vector provides information related to the action. In the same
manner, each state
𝐬
∈
𝒮
𝐬
𝒮
\operatorname{\mathbf{s}}\in\operatorname{\mathcal{S}}
is a vector
𝐬
∈
ℝ
m
𝐬
superscript
ℝ
𝑚
\operatorname{\mathbf{s}}\in\operatorname{\mathbb{R}}^{m}
.
The return of an episode in the MDP is the discounted sum of rewards received by
the agent during that episode:
R
t
=
∑
i
=
t
T
γ
i
−
t
​
r
​
(
𝐬
i
,
𝐚
i
)
subscript
𝑅
𝑡
superscript
subscript
𝑖
𝑡
𝑇
superscript
𝛾
𝑖
𝑡
𝑟
subscript
𝐬
𝑖
subscript
𝐚
𝑖
R_{t}=\sum_{i=t}^{T}\gamma^{i-t}r(\operatorname{\mathbf{s}}_{i},\operatorname{\mathbf{a}}_{i})
. The goal of RL is to learn a policy
π
:
𝒮
→
𝒜
:
𝜋
→
𝒮
𝒜
\pi:\operatorname{\mathcal{S}}\rightarrow\operatorname{\mathcal{A}}
which maximizes the expected return over all episodes,
𝔼
⁡
[
R
1
]
𝔼
subscript
𝑅
1
\operatorname{\mathbb{E}}[R_{1}]
. The state-action value function
Q
π
​
(
𝐬
,
𝐚
)
=
𝔼
⁡
[
R
1
|
𝐬
1
=
𝐬
,
𝐚
1
=
𝐚
,
π
]
superscript
𝑄
𝜋
𝐬
𝐚
𝔼
conditional
subscript
𝑅
1
subscript
𝐬
1
𝐬
subscript
𝐚
1
𝐚
𝜋
Q^{\pi}(\operatorname{\mathbf{s}},\operatorname{\mathbf{a}})=\operatorname{\mathbb{E}}[R_{1}|\operatorname{\mathbf{s}}_{1}=\operatorname{\mathbf{s}},\operatorname{\mathbf{a}}_{1}=\operatorname{\mathbf{a}},\pi]
is the expected return starting from a given state
𝐬
𝐬
\operatorname{\mathbf{s}}
and taking an action
𝐚
𝐚
\operatorname{\mathbf{a}}
, following
π
𝜋
\pi
thereafter.
Q
π
superscript
𝑄
𝜋
Q^{\pi}
can be expressed in a recursive manner using the Bellman equation:
Q
π
​
(
𝐬
,
𝐚
)
=
r
​
(
𝐬
,
𝐚
)
+
γ
​
∑
𝐬
′
P
​
(
𝐬
′
|
𝐬
,
𝐚
)
​
Q
π
​
(
𝐬
′
,
π
​
(
𝐬
′
)
)
.
superscript
𝑄
𝜋
𝐬
𝐚
𝑟
𝐬
𝐚
𝛾
subscript
superscript
𝐬
′
𝑃
conditional
superscript
𝐬
′
𝐬
𝐚
superscript
𝑄
𝜋
superscript
𝐬
′
𝜋
superscript
𝐬
′
Q^{\pi}(\operatorname{\mathbf{s}},\operatorname{\mathbf{a}})=r(\operatorname{\mathbf{s}},\operatorname{\mathbf{a}})+\gamma\sum_{\operatorname{\mathbf{s}}^{\prime}}P(\operatorname{\mathbf{s}}^{\prime}|\operatorname{\mathbf{s}},\operatorname{\mathbf{a}})Q^{\pi}(\operatorname{\mathbf{s}}^{\prime},\pi(\operatorname{\mathbf{s}}^{\prime})).
In this paper, both
Q
𝑄
Q
and
π
𝜋
\pi
are approximated by parametrized functions.
3
Problem Description
There are two primary families of policies often used in RL systems: value-based,
and actor-based policies.
For value-based policies, the policy’s decisions are directly conditioned on the
value function. One of the more common examples is a policy that is
greedy relative to the value function:
π
Q
​
(
𝐬
)
=
arg
​
max
𝐚
∈
𝒜
⁡
Q
​
(
𝐬
,
𝐚
)
.
subscript
𝜋
𝑄
𝐬
subscript
arg
max
𝐚
𝒜
𝑄
𝐬
𝐚
\pi_{Q}(\operatorname{\mathbf{s}})=\operatorname*{arg\,max}_{\operatorname{\mathbf{a}}\in\operatorname{\mathcal{A}}}Q(\operatorname{\mathbf{s}},\operatorname{\mathbf{a}}).
(1)
In the common case that the value function is a parameterized function which
takes both state and action as input,
|
𝒜
|
𝒜
|\operatorname{\mathcal{A}}|
evaluations are necessary to
choose an action. This quickly becomes intractable, especially if the
parameterized function is costly to evaluate, as is the case with deep neural
networks. This approach does, however, have the desirable property of being
capable of generalizing over actions when using a smooth function approximator. If
𝐚
i
subscript
𝐚
𝑖
\operatorname{\mathbf{a}}_{i}
and
𝐚
j
subscript
𝐚
𝑗
\operatorname{\mathbf{a}}_{j}
are similar, learning about
𝐚
i
subscript
𝐚
𝑖
\operatorname{\mathbf{a}}_{i}
will also
inform us about
𝐚
j
subscript
𝐚
𝑗
\operatorname{\mathbf{a}}_{j}
. Not only does this make learning more efficient,
it also allows value-based policies to use the action features to reason about
previously unseen actions. Unfortunately, execution complexity grows linearly
with
|
𝒜
|
𝒜
|\operatorname{\mathcal{A}}|
which renders this approach intractable when the number of
actions grows significantly.
In a standard actor-critic approach, the policy is explicitly defined by a
parameterized actor function:
π
θ
:
𝒮
→
𝒜
:
subscript
𝜋
𝜃
→
𝒮
𝒜
\pi_{\theta}:\operatorname{\mathcal{S}}\rightarrow\operatorname{\mathcal{A}}
. In
practice
π
θ
subscript
𝜋
𝜃
\pi_{\theta}
is often a classifier-like function approximator, which
scale linearly in relation to the number of actions. However, actor-based
architectures avoid the computational cost of evaluating a likely costly
Q-function on every action in the
arg
​
max
arg
max
\operatorname*{arg\,max}
in Equation (
1
).
Nevertheless, actor-based approaches do not generalize over the action space as
naturally as value-based approaches, and cannot extend to previously unseen
actions.
Sub-linear complexity relative to the action space and an ability to generalize
over actions are both necessary to handle the tasks we interest ourselves with.
Current approaches are not able to provide both of these, which motivates the
approach described in this paper.
4
Proposed Approach
Figure 1:
Wolpertinger Architecture
We propose a new policy architecture which we call the
Wolpertinger architecture. This architecture avoids the heavy cost of evaluating
all actions while retaining generalization over actions. This policy builds upon the actor-critic
(Sutton & Barto,
1998
)
framework. We define both an efficient action-generating actor, and
utilize the critic to refine our actor’s choices for the full policy. We use multi-layer neural
networks as function approximators for both our actor and critic functions. We
train this policy using Deep Deterministic Policy Gradient
(Lillicrap et al.,
2015
)
.
The Wolpertinger policy’s algorithm is described fully in Algorithm
1
and
illustrated in Figure
1
. We will detail these in the following sections.
Algorithm 1
Wolpertinger Policy
State
𝐬
𝐬
\operatorname{\mathbf{s}}
previously received from environment.
𝐚
^
=
f
θ
π
​
(
𝐬
)
^
𝐚
subscript
𝑓
superscript
𝜃
𝜋
𝐬
\hat{\operatorname{\mathbf{a}}}=f_{\theta^{\pi}}(\operatorname{\mathbf{s}})
{Receive proto-action from actor.}
𝒜
k
=
g
k
​
(
𝐚
^
)
subscript
𝒜
𝑘
subscript
𝑔
𝑘
^
𝐚
\operatorname{\mathcal{A}}_{k}=g_{k}(\hat{\operatorname{\mathbf{a}}})
{Retrieve
k
𝑘
k
approximately closest actions.}
𝐚
=
arg
​
max
𝐚
j
∈
𝒜
k
⁡
Q
θ
Q
​
(
𝐬
,
𝐚
j
)
𝐚
subscript
arg
max
subscript
𝐚
𝑗
subscript
𝒜
𝑘
subscript
𝑄
superscript
𝜃
𝑄
𝐬
subscript
𝐚
𝑗
\operatorname{\mathbf{a}}=\operatorname*{arg\,max}_{\operatorname{\mathbf{a}}_{j}\in\operatorname{\mathcal{A}}_{k}}Q_{\theta^{Q}}(\operatorname{\mathbf{s}},\operatorname{\mathbf{a}}_{j})
Apply
𝐚
𝐚
\operatorname{\mathbf{a}}
to environment; receive
r
,
𝐬
′
𝑟
superscript
𝐬
′
r,\operatorname{\mathbf{s}}^{\prime}
.
4.1
Action Generation
Our architecture reasons over actions within a continuous space
ℝ
n
superscript
ℝ
𝑛
\operatorname{\mathbb{R}}^{n}
, and
then maps this output to the discrete action set
𝒜
𝒜
\operatorname{\mathcal{A}}
. We will first define:
f
θ
π
:
𝒮
→
ℝ
n
:
subscript
𝑓
superscript
𝜃
𝜋
→
𝒮
superscript
ℝ
𝑛
\displaystyle f_{\theta^{\pi}}:\operatorname{\mathcal{S}}\rightarrow\operatorname{\mathbb{R}}^{n}
f
θ
π
​
(
𝐬
)
=
𝐚
^
.
subscript
𝑓
superscript
𝜃
𝜋
𝐬
^
𝐚
\displaystyle f_{\theta^{\pi}}(\operatorname{\mathbf{s}})=\hat{\operatorname{\mathbf{a}}}.
f
θ
π
subscript
𝑓
superscript
𝜃
𝜋
f_{\theta^{\pi}}
is a function parametrized by
θ
π
superscript
𝜃
𝜋
\theta^{\pi}
, mapping from the state representation space
ℝ
m
superscript
ℝ
𝑚
\operatorname{\mathbb{R}}^{m}
to the action representation space
ℝ
n
superscript
ℝ
𝑛
\operatorname{\mathbb{R}}^{n}
. This function
provides a proto-action in
ℝ
n
superscript
ℝ
𝑛
\operatorname{\mathbb{R}}^{n}
for a given state, which will likely not
be a valid action, i.e. it is likely that
𝐚
^
∉
𝒜
^
𝐚
𝒜
\hat{\operatorname{\mathbf{a}}}\notin\operatorname{\mathcal{A}}
.
Therefore, we need to be able to map from
𝐚
^
^
𝐚
\hat{\operatorname{\mathbf{a}}}
to an element in
𝒜
𝒜
\operatorname{\mathcal{A}}
. We can do this with:
g
:
ℝ
n
→
𝒜
:
𝑔
→
superscript
ℝ
𝑛
𝒜
\displaystyle g:\operatorname{\mathbb{R}}^{n}\rightarrow\operatorname{\mathcal{A}}
g
k
​
(
𝐚
^
)
=
arg
​
min
𝐚
∈
𝒜
k
⁡
|
𝐚
−
𝐚
^
|
2
.
subscript
𝑔
𝑘
^
𝐚
subscript
superscript
arg
min
𝑘
𝐚
𝒜
subscript
𝐚
^
𝐚
2
\displaystyle g_{k}(\hat{\operatorname{\mathbf{a}}})=\operatorname*{arg\,min}^{k}_{\operatorname{\mathbf{a}}\in\operatorname{\mathcal{A}}}|\operatorname{\mathbf{a}}-\hat{\operatorname{\mathbf{a}}}|_{2}.
g
k
subscript
𝑔
𝑘
g_{k}
is a
k
𝑘
k
-nearest-neighbor mapping from a continuous space to a discrete set
1
1
1
For
k
=
1
𝑘
1
k=1
this is a simple nearest neighbor lookup.
. It returns the
k
𝑘
k
actions in
𝒜
𝒜
\operatorname{\mathcal{A}}
that are closest to
𝐚
^
^
𝐚
\hat{\operatorname{\mathbf{a}}}
by
L
2
subscript
𝐿
2
L_{2}
distance. In the exact case, this lookup is of the same complexity as
the
arg
​
max
arg
max
\operatorname*{arg\,max}
in the value-function derived policies described in Section
3
, but each step of evaluation is an
L
2
subscript
𝐿
2
L_{2}
distance instead of
a full value-function evaluation. This task has been extensively studied in the
approximate nearest neighbor literature, and the lookup can be performed in an
approximate manner in logarithmic time
(Muja & Lowe,
2014
)
. This step is
described by the bottom half of Figure
1
, where we can
see the actor network producing a proto-action, and the
k
𝑘
k
-nearest neighbors
being chosen from the action embedding.
4.2
Action Refinement
Depending on how well the action representation is structured, actions with a
low
Q
𝑄
Q
-value may occasionally sit closest to
𝐚
^
^
𝐚
\hat{\operatorname{\mathbf{a}}}
even in a part of
the space where most actions have a high
Q
𝑄
Q
-value. Additionally, certain
actions may be near each other in the action embedding space, but in certain
states they must be distinguished as one has a particularly low long-term value
relative to its neighbors. In both of these cases, simply selecting the closest
element to
𝐚
^
^
𝐚
\hat{\operatorname{\mathbf{a}}}
from the set of actions generated previously is not
ideal.
To avoid picking these outlier actions, and to generally improve the finally
emitted action, the second phase of the algorithm, which is described by the top
part of Figure
1
, refines the choice of action by
selecting the highest-scoring action according to
Q
θ
Q
subscript
𝑄
superscript
𝜃
𝑄
Q_{\theta^{Q}}
:
π
θ
​
(
𝐬
)
=
arg
​
max
a
∈
g
k
∘
f
θ
π
​
(
𝐬
)
⁡
Q
θ
Q
​
(
𝐬
,
𝐚
)
.
subscript
𝜋
𝜃
𝐬
subscript
arg
max
𝑎
subscript
𝑔
𝑘
subscript
𝑓
superscript
𝜃
𝜋
𝐬
subscript
𝑄
superscript
𝜃
𝑄
𝐬
𝐚
\pi_{\theta}(\operatorname{\mathbf{s}})=\operatorname*{arg\,max}_{a\in g_{k}\circ f_{\theta^{\pi}}(\operatorname{\mathbf{s}})}Q_{\theta^{Q}}(\operatorname{\mathbf{s}},\operatorname{\mathbf{a}}).
(2)
This equation is described more explicitly in Algorithm
1
. It introduces
π
θ
subscript
𝜋
𝜃
\pi_{\theta}
which is the full Wolpertinger policy. The parameter
θ
𝜃
\theta
represents both the parameters of the action generation element in
θ
π
superscript
𝜃
𝜋
\theta^{\pi}
and of the critic in
θ
Q
superscript
𝜃
𝑄
\theta^{Q}
.
As we demonstrate in Section
7
, this second pass makes our
algorithm significantly more robust to imperfections in the choice of action
representation, and is essential in making our system learn in certain domains.
The size of the generated action set,
k
𝑘
k
, is task specific, and allows for an
explicit trade-off between policy quality and speed.
4.3
Training with Policy Gradient
Although the architecture of our policy is not fully differentiable, we argue
that we can nevertheless train our policy by following the policy gradient of
f
θ
π
subscript
𝑓
superscript
𝜃
𝜋
f_{\theta^{\pi}}
. We will first consider the training of a simpler policy, one
defined only as
π
~
θ
=
g
∘
f
θ
π
subscript
~
𝜋
𝜃
𝑔
subscript
𝑓
superscript
𝜃
𝜋
\tilde{\pi}_{\theta}=g\circ f_{\theta^{\pi}}
. In this
initial case we can consider that the policy is
f
θ
π
subscript
𝑓
superscript
𝜃
𝜋
f_{\theta^{\pi}}
and that the
effects of
g
𝑔
g
are a deterministic aspect of the environment. This allows us to
maintain a standard policy gradient approach to train
f
θ
π
subscript
𝑓
superscript
𝜃
𝜋
f_{\theta^{\pi}}
on
its
output
𝐚
^
^
𝐚
\hat{\operatorname{\mathbf{a}}}
, effectively interpreting the effects of
g
𝑔
g
as environmental dynamics. Similarly, the
arg
​
max
arg
max
\operatorname*{arg\,max}
operation in Equation (
2
) can be seen as introducing a non-stationary aspect to the environmental dynamics.
4.4
Wolpertinger Training
The training algorithm’s goal is to find a parameterized policy
π
θ
∗
subscript
𝜋
superscript
𝜃
\pi_{\theta^{*}}
which maximizes its expected return over the episode’s length. To do this, we
find a parametrization
θ
∗
superscript
𝜃
\theta^{*}
of our policy which maximizes its expected
return over an episode:
θ
∗
=
arg
​
max
θ
⁡
𝔼
⁡
[
R
1
|
π
θ
]
superscript
𝜃
subscript
arg
max
𝜃
𝔼
conditional
subscript
𝑅
1
subscript
𝜋
𝜃
\theta^{*}=\operatorname*{arg\,max}_{\theta}\operatorname{\mathbb{E}}[R_{1}|\pi_{\theta}]
.
We perform this optimization using Deep Deterministic Policy Gradient (DDPG)
(Lillicrap et al.,
2015
)
to train both
f
θ
π
subscript
𝑓
superscript
𝜃
𝜋
f_{\theta^{\pi}}
and
Q
θ
Q
subscript
𝑄
superscript
𝜃
𝑄
Q_{\theta^{Q}}
. DDPG draws from
two stability-inducing aspects of Deep Q-Networks
(Mnih et al.,
2015
)
to extend
Deterministic Policy Gradient
(Silver et al.,
2014
)
to neural network function
approximators by introducing a replay buffer
(Lin,
1992
)
and target
networks. DPG is similar to work introduced by NFQCA
(Hafner & Riedmiller,
2011
)
and leverages
the gradient-update originally introduced by ADHDP
(Prokhorov et al.,
1997
)
.
The goal of these algorithms is to perform policy iteration by alternatively
performing policy evaluation on the current policy with Q-learning, and then
improving upon the current policy by following the policy gradient.
The critic is trained from samples stored in a replay buffer
(Mnih et al.,
2015
)
.
Actions stored in the replay buffer are generated by
π
θ
π
subscript
𝜋
superscript
𝜃
𝜋
\pi_{\theta^{\pi}}
, but the
policy gradient
∇
𝐚
Q
θ
Q
​
(
𝐬
,
𝐚
)
subscript
∇
𝐚
subscript
𝑄
superscript
𝜃
𝑄
𝐬
𝐚
\nabla_{\operatorname{\mathbf{a}}}Q_{\theta^{Q}}(\operatorname{\mathbf{s}},\operatorname{\mathbf{a}})
is taken at
𝐚
^
=
f
θ
π
​
(
𝐬
)
^
𝐚
subscript
𝑓
superscript
𝜃
𝜋
𝐬
\hat{\operatorname{\mathbf{a}}}=f_{\theta^{\pi}}(\operatorname{\mathbf{s}})
. This allows the learning algorithm to
leverage the otherwise ignored information of which action was actually executed for
training the critic, while taking the policy gradient at the actual output of
f
θ
π
subscript
𝑓
superscript
𝜃
𝜋
f_{\theta^{\pi}}
. The target action in the Q-update is generated by the full policy
π
θ
subscript
𝜋
𝜃
\pi_{\theta}
and not simply
f
θ
π
subscript
𝑓
superscript
𝜃
𝜋
f_{\theta^{\pi}}
.
A detailed description of the algorithm is available in the supplementary material.
5
Analysis
Time-complexity of the above algorithm scales linearly in the number of selected actions,
k
𝑘
k
. We will see that in practice though, increasing
k
𝑘
k
beyond a certain limit does not provide increased performance. There is a diminishing returns aspect to our approach that provides significant performance gains for the initial increases in
k
𝑘
k
, but quickly renders additional performance gains marginal.
Consider the following simplified scenario. For a random proto-action
a
^
^
𝑎
\hat{a}
, each nearby action has a probability
p
𝑝
p
of being a bad or broken action with a low value of
Q
​
(
s
,
a
^
)
−
c
𝑄
𝑠
^
𝑎
𝑐
Q(s,\hat{a})-c
. The values of the remaining actions are uniformly drawn from the interval
[
Q
​
(
s
,
a
^
)
−
b
,
Q
​
(
s
,
a
^
)
+
b
]
𝑄
𝑠
^
𝑎
𝑏
𝑄
𝑠
^
𝑎
𝑏
[Q(s,\hat{a})-b,Q(s,\hat{a})+b]
, where
b
≤
c
𝑏
𝑐
b\leq c
. The probability distribution for the value of a chosen action is therefore the mixture of these two distributions.
Lemma 1
.
Denote the closest
k
𝑘
k
actions as integers
{
1
,
…
,
k
}
1
…
𝑘
\{1,\ldots,k\}
. Then in the scenario as described above, the expected value of the maximum of the
k
𝑘
k
closest actions is
𝔼
​
[
max
i
∈
{
1
,
…
​
k
}
⁡
Q
​
(
s
,
i
)
∣
s
,
a
^
]
=
Q
​
(
s
,
a
)
+
b
𝔼
delimited-[]
conditional
subscript
𝑖
1
…
𝑘
𝑄
𝑠
𝑖
𝑠
^
𝑎
𝑄
𝑠
𝑎
𝑏
\displaystyle\mathbb{E}\left[\max_{i\in\{1,\ldots k\}}Q(s,i)\mid s,\hat{a}\right]=Q(s,a)+b
−
p
k
​
(
c
−
b
)
−
2
​
b
k
+
1
​
1
−
p
k
+
1
1
−
p
superscript
𝑝
𝑘
𝑐
𝑏
2
𝑏
𝑘
1
1
superscript
𝑝
𝑘
1
1
𝑝
\displaystyle\qquad-p^{k}(c-b)-\frac{2b}{k+1}\frac{1-p^{k+1}}{1-p}
The highest value an action can have is
Q
​
(
s
,
a
^
)
+
b
𝑄
𝑠
^
𝑎
𝑏
Q(s,\hat{a})+b
. The best action within the
k
𝑘
k
-sized set is thus, in expectation,
p
k
​
(
c
−
b
)
+
2
​
b
k
+
1
​
1
−
p
k
+
1
1
−
p
superscript
𝑝
𝑘
𝑐
𝑏
2
𝑏
𝑘
1
1
superscript
𝑝
𝑘
1
1
𝑝
p^{k}(c-b)+\frac{2b}{k+1}\frac{1-p^{k+1}}{1-p}
smaller than this value.
The first term is in
O
​
(
p
k
)
𝑂
superscript
𝑝
𝑘
O(p^{k})
and decreases exponentially with
k
𝑘
k
. The second term is in
O
​
(
1
k
+
1
)
𝑂
1
𝑘
1
O(\frac{1}{k+1})
. Both terms decrease a relatively large amount for each additional action while
k
𝑘
k
is small, but the marginal returns quickly diminish as
k
𝑘
k
grows larger. This property is also observable in experiments in Section
7
, notably in Figures
6
&
7
. Using
5
%
percent
5
5\%
or
10
%
percent
10
10\%
of the maximal number of actions the performance is similar to when the full action set is used. Using the remaining actions would result in relatively small performance benefits while increasing computational time by an order of magnitude.
The proof to Lemma
1
is available in the supplementary material.
6
Related Work
There has been limited attention in the literature with regards to large
discrete action spaces within RL. Most prior work has been concentrated on
factorizing the action space into binary subspaces. Generalized value functions
were proposed in the form of H-value functions
(Pazis & Parr,
2011
)
,
which allow for a policy to evaluate
log
⁡
(
|
𝒜
|
)
𝒜
\log(|\operatorname{\mathcal{A}}|)
binary decisions to act. This learns a factorized value function
from which a greedy policy can be derived for each subspace. This
amounts to performing
log
⁡
(
|
𝒜
|
)
𝒜
\log(|\operatorname{\mathcal{A}}|)
binary operations on each action-selection step.
A similar approach was proposed which leverages Error-Correcting Output Code classifiers
(ECOCs)
(Dietterich & Bakiri,
1995
)
to factorize the policy’s action space and
allow for parallel training of a sub-policy for each action sub-space
(Dulac-Arnold et al.,
2012
)
. In the ECOC-based approach case, a policy is learned
through Rollouts Classification Policy Iteration
(Lagoudakis & Parr,
2003
)
, and the policy is defined as a multi-class
ECOC classifier. Thus, the policy directly predicts
a binary action code, and then a nearest-neighbor lookup is performed according
to Hamming distance.
Both these approaches effectively factorize the action space into
log
⁡
(
|
𝒜
|
)
𝒜
\log(|\operatorname{\mathcal{A}}|)
binary subspaces, and then reason about these subspaces independently.
These approaches can scale to very large action spaces, however, they require a
binary code representation of each action, which is difficult to design
properly. Additionally, the generalized value-function approach uses a Linear
Program and explicitly stores the value function per state, which prevents it
from generalizing over a continuous state space. The ECOC-based approach only
defines an action producing policy and does not allow for refinement with a
Q
𝑄
Q
-function.
These approaches cannot naturally deal with discrete actions that have
associated continuous representations. The closest approach in the literature
uses a continuous-action policy gradient method to learn a policy in a continuous
action space, and then apply the nearest discrete action
(Van Hasselt et al.,
2009
)
.
This is in principle similar to our approach, but was only tested on small
problems with a uni-dimensional continuous action space (at most 21 discrete
actions) and a low-dimensional observation space. In such small discrete action
spaces, selecting the nearest discrete action may be sufficient, but we show in
Section
7
that a more complex action-selection scheme is
necessary to scale to larger domains.
Recent work extends Deep Q-Networks to ‘unbounded’ action spaces
(He et al.,
2015
)
, effectively generating action representations for any action
the environment provides, and picking the action that provides the highest Q.
However, in this setup, the environment only ever provides a small (2-4) number
of actions that need to be evaluated, hence they do not have to explicitly pick
an action from a large set.
This policy architecture has also been leveraged by the authors for learning to
attend to actions in MDPs which take in multiple actions at each state (Slate
MDPs)
(Sunehag et al.,
2015
)
.
7
Experiments
We evaluate the Wolpertinger agent on three environment classes: Discretized Continuous Control, Multi-Step Planning, and Recommender Systems. These are outlined below:
7.1
Discretized Continuous Environments
To evaluate how the agent’s performance and learning speed relate to the number
of discrete actions we use the MuJoCo
(Todorov et al.,
2012
)
physics
simulator to simulate the classic continuous control tasks cart-pole . Each
dimension
d
𝑑
d
in the original continuous control action space is discretized
into
i
𝑖
i
equally spaced values, yielding a discrete action space with
|
𝒜
|
=
i
d
𝒜
superscript
𝑖
𝑑
|\operatorname{\mathcal{A}}|=i^{d}
actions.
In cart-pole swing-up, the agent must balance a pole attached to a cart by
applying force to the cart. The pole and cart start in a random downward position, and a
reward of +1 is received if the pole is within 5 degrees of vertical and the
cart is in the middle 10% of the track, otherwise a reward of zero is received.
The current state is the position and velocity of the cart and pole as well as
the length of the pole. The environment is reset after 500 steps.
We use this environment as a demonstration both that our agent is able to reason
with both a small and large number of actions efficiently, especially when the
action representation is well-formed. In these tasks, actions are represented
by the force to be applied on each dimension. In the cart-pole case, this is
along a single dimension, so actions are represented by a single number.
7.2
Multi-Step Plan Environment
Choosing amongst all possible
n
𝑛
n
-step plans is a general large action problem.
For example, if an environment has
i
𝑖
i
actions available at each time step and
an agent needs to plan
n
𝑛
n
time steps into the future then the number of actions
i
n
superscript
𝑖
𝑛
i^{n}
is quickly intractable for
arg
​
max
arg
max
\operatorname*{arg\,max}
-based approaches. We implement a
version of this task on a puddle world environment, which is a grid world with
four cell types: empty, puddle, start or goal. The agent consistently starts in
the start square, and a reward of -1 is given for visiting an empty square, a
reward of -3 is given for visiting a puddle square, and a reward of 250 is given
and the episode ends if on a goal cell. The agent observes a fixed-size square
window surrounding its current position.
The goal of the agent is to find the shortest path to the goal that trades off
the cost of puddles with distance traveled. The goal is always placed in the
bottom right hand corner of the environment and the base actions are restricted
to moving right or down to guarantee goal discovery with random exploration. The
action set is the set of all possible
n
𝑛
n
-length action sequences. We have 2
base actions:
{
down
,
right
}
down
right
\{\text{down},\text{right}\}
. This means that environments
with a plan of length
n
𝑛
n
have
2
n
superscript
2
𝑛
2^{n}
actions in total, for
n
=
20
𝑛
20
n=20
we have
2
20
≈
1
​
e
​
6
superscript
2
20
1
𝑒
6
2^{20}\approx 1e6
actions.
This environment demonstrates our agent’s abilities with very large number of
actions that are more difficult to discern from their representation, and have less
obvious continuity with regards to their effect on the environment compared to
the MuJoCo tasks. We represent each action with the concatenation of each step
of the plan. There are two possible steps which we represent as either
{
0
,
1
}
0
1
\{0,1\}
or
{
1
,
0
}
1
0
\{1,0\}
. This means that a full plan will be a vector of
concatenated steps, with a total length of
2
​
n
2
𝑛
2n
. This representation was chosen
arbitrarily, but we show that our algorithm is nevertheless able to reason
well with it.
7.3
Recommender Environment
To demonstrate how the agent would perform on a real-world large action space
problem we constructed a simulated recommendation system utilizing data from a
live large-scale recommendation engine. This environment is characterized by a
set of items to recommend, which correspond to the action set
𝒜
𝒜
\operatorname{\mathcal{A}}
and a
transition probability matrix
W
𝑊
W
, such that
W
i
,
j
subscript
𝑊
𝑖
𝑗
W_{i,j}
defines the probability
that a user will accept recommendation
j
𝑗
j
given that the last item they
accepted was item
i
𝑖
i
. Each item also has a reward
r
𝑟
r
associated with it if
accepted by the user. The current state is the item the user is currently
consuming, and the previously recommended items do not affect the current
transition.
At each time-step, the agent presents an item
i
𝑖
i
to the user with action
𝒜
i
subscript
𝒜
𝑖
\operatorname{\mathcal{A}}_{i}
.
The recommended item is then either accepted by the user (according to the
transition probability matrix) or the user selects a random item instead. If the
presented item is accepted then the episode ends with probability 0.1, if the
item is not accepted then the episode ends with probability 0.2. This has the
effect of simulating user patience - the user is more likely to finish their
session if they have to search for an item rather than selecting a
recommendation. After each episode the environment is reset by selecting a
random item as the initial environment state.
7.4
Evaluation
For each environment, we vary the number of nearest neighbors
k
𝑘
k
from
k
=
1
𝑘
1
k=1
,
which effectively ignores the re-ranking step described in Section
4.2
, to
k
=
|
𝒜
|
𝑘
𝒜
k=|\operatorname{\mathcal{A}}|
, which effectively ignores the action
generation step described in Section
4.1
. For
k
=
1
𝑘
1
k=1
, we
demonstrate the performance of the nearest-neighbor element of our policy
g
∘
f
θ
π
𝑔
subscript
𝑓
superscript
𝜃
𝜋
g\circ f_{\theta^{\pi}}
. This is the fastest policy configuration, but as we see in
the section, is not always sufficiently expressive. For
k
=
|
𝒜
|
𝑘
𝒜
k=|\operatorname{\mathcal{A}}|
, we
demonstrate the performance of a policy that is greedy relative to
Q
𝑄
Q
, always
choosing the true maximizing action from
𝒜
𝒜
\operatorname{\mathcal{A}}
. This gives us an upper bound
on performance, but we will soon see that this approach is often computationally
intractable. Intermediate values of
k
𝑘
k
are evaluated to demonstrate the
performance gains of partial re-ranking.
We also evaluate the performance in terms of training time and average reward
for full nearest-neighbor search, and three approximate nearest neighbor
configurations. We use FLANN
(Muja & Lowe,
2014
)
with three settings we refer
to as ‘Slow’, ‘Medium’ and ‘Fast’. ‘Slow’ uses a hierarchical k-means tree with
a branching factor of 16, which corresponds to 99% retrieval accuracy on the
recommender task. ‘Medium’ corresponds to a randomized K-d tree where 39 nearest
neighbors at the leaf nodes are checked. This corresponds to a 90% retrieval
accuracy in the recommender task. ‘Fast’ corresponds to a randomized K-d tree
with 1 nearest neighbor at the leaf node checked. This corresponds to a 70%
retrieval accuracy in the recommender task. These settings were obtained with
FLANN’s auto-tune mechanism.
8
Results
In this section we analyze results from our experiments with the
environments described above.
8.1
Cart-Pole
The cart-pole task was generated with a discretization of one million
actions. On this task, our algorithm is able to find optimal policies. We have a
video available of our final policy with one million actions,
k
=
1
𝑘
1
k=1
, and ‘fast’
FLANN lookup here:
http://goo.gl/3YFyAE
.
We visualize performance of our agent on a one million action cart-pole task with
k
=
1
𝑘
1
k=1
and
k
=
0.5
%
𝑘
percent
0.5
k=0.5\%
in Figure
2
, using an exact lookup. In the relatively simple cart-pole task the
k
=
1
𝑘
1
k=1
agent is able to converge to a good policy. However, for
k
=
0.5
%
𝑘
percent
0.5
k=0.5\%
, which equates to 5,000 actions, training has failed to attain more than 100,000 steps in the same amount of time.
Figure 2:
Agent performance for various settings of
k
𝑘
k
with exact lookup as a function of steps. With 0.5% of neighbors, training time is prohibitively slow and convergence is not achieved.
Figure
3
shows performance as a function of wall-time on the
cart-pole task. It presents the performance of agents with varying neighbor
sizes and FLANN settings after the same number of seconds of training. Agents
with
k
=
1
𝑘
1
k=1
are able to achieve convergence after 150,000 seconds whereas
k
=
5
,
000
𝑘
5
000
k=5,000
(0.5% of actions) trains much more slowly.
Figure 3:
Agent performance for various settings of
k
𝑘
k
and FLANN as a function of wall-time on one million action cart-pole. We can see that with 0.5% of neighbors, training time is prohibitively slow.
# Neighbors
Exact
Slow
Medium
Fast
1
18
2.4
8.5
23
0.5% –
5
,
000
5
000
5,000
0.6
0.6
0.7
0.7
Table 1:
Median steps/second as a function of
k
𝑘
k
& FLANN settings on cart-pole.
Table
1
display the median steps per second for the training
algorithm. We can see that FLANN is only helpful for
k
=
1
𝑘
1
k=1
lookups. Once
k
=
5
,
000
𝑘
5
000
k=5,000
, all the computation time is spent on evaluating
Q
𝑄
Q
instead of
finding nearest neighbors. FLANN performance impacts nearest-neighbor lookup
negatively for all settings except ‘fast’ as we are looking for a nearest
neighbor in a single dimension. We will see in the next section that for more
action dimensions this is no longer true.
8.2
Puddle World
We ran our system on a fixed Puddle World map of size
50
×
50
50
50
50\times 50
. In our
setup the system dynamics are deterministic, our main goal being to show that
our agent is able to find appropriate actions amongst a very large set (up to
more than one million). To begin with we note that in the simple case with two
actions,
n
=
1
𝑛
1
n=1
in Figure (
4
) it is difficult to find a
stable policy. We believe that this is due to a large number of states
producing the same observation, which makes a high-frequency policy more
difficult to learn. As the plans get longer, the policies get significantly
better. The best possible score, without puddles, is 150 (50+50 steps of -1,
and a final score of 250).
Figure 4:
Agent performance for various lengths of plan, a plan of
n
=
20
𝑛
20
n=20
corresponds to
2
20
=
1
,
048
,
576
superscript
2
20
1
048
576
2^{20}=1,048,576
actions. The agent is able to learn faster with longer plan lengths.
k
=
1
𝑘
1
k=1
and ‘slow’ FLANN settings are used.
Figure (
5
) demonstrates performance on a 20-step plan Puddle
World with the number of neighbors
k
=
1
𝑘
1
k=1
and
k
=
52428
𝑘
52428
k=52428
, or
5
%
percent
5
5\%
of actions. In
this figure
k
=
|
𝒜
|
𝑘
𝒜
k=|\operatorname{\mathcal{A}}|
is absent as it failed to arrive to the first evaluation
step. We can see that in this task we are finding a near optimal policy while
never using the
arg
​
max
arg
max
\operatorname*{arg\,max}
pass of the policy. We see that even our most lossy
FLANN setting with no re-ranking converges to an optimal policy in this task.
As a large number of actions are equivalent in value, it is not surprising that
even a very lossy approximate nearest neighbor search returns sufficiently
pertinent actions for the task. Experiments on the recommender system in
Section
8.3
show that this is not always this case.
Figure 5:
Agent performance for various percentages of
k
𝑘
k
in a 20-step plan task in Puddle World with FLANN settings on ‘slow’.
Table
3
describes the median steps per second during training.
In the case of Puddle World, we can see that we can get a speedup for equivalent
performance of up to 1,250 times.
# Neighbors
Exact
Medium
Fast
1
4.8
119
125
0.5% – 5,242
0.2
0.2
0.2
100% –
1
​
e
​
6
1
𝑒
6
1e6
0.1
0.1
0.1
Table 2:
Median steps/second as a function of
k
𝑘
k
& FLANN settings.
8.3
Recommender Task
Experiments were run on 3 different recommender tasks involving 49 elements, 835
elements, and 13,138 elements. These tasks’ dynamics are quite irregular, with
certain actions being good in many states, and certain states requiring a
specific action rarely used elsewhere. This has the effect of rendering agents with
k
=
1
𝑘
1
k=1
quite poor at this task. Additionally, although initial exploration methods were purely
uniform random with an epsilon probability, to better simulate the
reality of the running system — where state transitions are also heavily guided
by user choice — we restricted our epsilon exploration to a likely subset of good
actions provided to us by the simulator. This subset is only used to guide
exploration; at each step the policy must still choose amongst the full set of
actions if not exploring. Learning with uniform exploration converges, but in
the larger tasks performance is typically 50% of that with guided exploration.
Figure 6:
Performance on the 835-element recommender task for varying values of
k
𝑘
k
, with exact nearest-neighbor lookup.
Figure
6
shows performance on the 835-element task using exact
lookup for varying values of
k
𝑘
k
as a percentage of the total number of actions.
We can see a clear progression of performance as
k
𝑘
k
is increased in this task. Although not displayed in the plot, these smaller action sizes have much less significant speedups, with
k
=
|
𝒜
|
𝑘
𝒜
k=|\operatorname{\mathcal{A}}|
taking only twice as long as
k
=
83
𝑘
83
k=83
(1%).
Results on the
13
,
138
13
138
13,138
element task are visualized in Figures (
7
)
for varying values of
k
𝑘
k
, and in Figure (
8
) with varying
FLANN settings. Figure (
7
) shows performance for exact nearest-
neighbor lookup and varying values of
k
𝑘
k
. We note that the agent using all actions
(in yellow) does not train as many steps due to slow training speed. It is
training approximately 15 times slower in wall-time than the 1% agent.
Figure (
8
) shows performance for varying FLANN settings on
this task with a fixed
k
𝑘
k
at 5% of actions. We can quickly see both that
lower-recall settings significantly impact the performance on this task.
Figure 7:
Agent performance for various numbers of nearest neighbors on 13k recommender task. Training with
k
=
1
𝑘
1
k=1
failed to learn.
Figure 8:
Agent performance for various FLANN settings on nearest-neighbor
lookups on the 13k recommender task. In this case, fast and medium FLANN
settings are equivalent.
k
=
656
𝑘
656
k=656
(5%).
Results on the 49-element task with both a 200-dimensional and a 20-dimensional
representation are presented in Figure
9
using a fixed ‘slow’
setting of FLANN and varying values of
k
𝑘
k
. We can observe that when using a small
number of actions, a more compact representation of the action space can be
beneficial for stabilizing convergence.
Figure 9:
Recommender task with 49 actions using 200 dimensional action representation (left) and 20-dimensional action representations (right), for varying values of
k
𝑘
k
and fixed FLANN setting of ‘slow’. The figure intends to show general behavior and not detailed values.
# Neighbors
Exact
Slow
Medium
Fast
1
31
50
69
68
1% – 131
23
37
37
37
5% – 656
10
13
12
14
10% – 1,313
7
7.5
7.5
7
100% – 13,138
1.5
1.6
1.5
1.4
Table 3:
Median steps/second as a function of
k
𝑘
k
& FLANN settings on the 13k recommender task.
Results on this series of tasks suggests that our approach can scale to real-world MDPs with large number of actions, but exploration will remain an issue if
the agent needs to learn from scratch. Fortunately this is generally not the
case, and either a domain-specific system provides a good starting state and action
distribution, or the system’s dynamics constrain transitions to a reasonable
subset of actions for a given states.
9
Conclusion
In this paper we introduce a new policy architecture able to efficiently learn
and act in large discrete action spaces. We describe how this architecture can
be trained using DDPG and demonstrate good performance on a series of tasks with
a range from tens to one million discrete actions.
Architectures of this type give the policy the ability to generalize over the set
of actions with sub-linear complexity relative to the number of actions. We
demonstrate how considering only a subset of the full set of actions is
sufficient in many tasks and provides significant speedups. Additionally, we
demonstrate that an approximate approach to the nearest-neighbor lookup can be
achieved while often impacting performance only slightly.
Future work in this direction would allow the action representations to be
learned during training, thus allowing for actions poorly placed in the
embedding space to be moved to more appropriate parts of the space. We also
intend to investigate the application of these methods to a wider range of real-world control problems.
References
Dietterich & Bakiri (1995)
Dietterich, Thomas G. and Bakiri, Ghulum.
Solving multiclass learning problems via error-correcting output
codes.
Journal of artificial intelligence research
, pp.  263–286,
1995.
Dulac-Arnold et al. (2012)
Dulac-Arnold, Gabriel, Denoyer, Ludovic, Preux, Philippe, and Gallinari,
Patrick.
Fast reinforcement learning with large action sets using
error-correcting output codes for mdp factorization.
In
Machine Learning and Knowledge Discovery in Databases
, pp. 180–194. Springer, 2012.
Hafner & Riedmiller (2011)
Hafner, Roland and Riedmiller, Martin.
Reinforcement learning in feedback control.
Machine learning
, 84(1-2):137–169, 2011.
He et al. (2015)
He, Ji, Chen, Jianshu, He, Xiaodong, Gao, Jianfeng, Li, Lihong, Deng, Li, and
Ostendorf, Mari.
Deep reinforcement learning with an unbounded action space.
arXiv preprint arXiv:1511.04636
, 2015.
Lagoudakis & Parr (2003)
Lagoudakis, Michail and Parr, Ronald.
Reinforcement learning as classification: Leveraging modern
classifiers.
In
ICML
, volume 3, pp.  424–431, 2003.
Lillicrap et al. (2015)
Lillicrap, Timothy P, Hunt, Jonathan J, Pritzel, Alexander, Heess, Nicolas,
Erez, Tom, Tassa, Yuval, Silver, David, and Wierstra, Daan.
Continuous control with deep reinforcement learning.
arXiv preprint arXiv:1509.02971
, 2015.
Lin (1992)
Lin, Long-Ji.
Self-improving reactive agents based on reinforcement learning,
planning and teaching.
Machine learning
, 8(3-4):293–321, 1992.
Mnih et al. (2015)
Mnih, Volodymyr, Kavukcuoglu, Koray, Silver, David, Rusu, Andrei A, Veness,
Joel, Bellemare, Marc G, Graves, Alex, Riedmiller, Martin, Fidjeland,
Andreas K, Ostrovski, Georg, et al.
Human-level control through deep reinforcement learning.
Nature
, 518(7540):529–533, 2015.
Muja & Lowe (2014)
Muja, Marius and Lowe, David G.
Scalable nearest neighbor algorithms for high dimensional data.
Pattern Analysis and Machine Intelligence, IEEE Transactions
on
, 36, 2014.
Pazis & Parr (2011)
Pazis, Jason and Parr, Ron.
Generalized value functions for large action sets.
In
Proceedings of the 28th International Conference on Machine
Learning (ICML-11)
, pp.  1185–1192, 2011.
Prokhorov et al. (1997)
Prokhorov, Danil V, Wunsch, Donald C, et al.
Adaptive critic designs.
Neural Networks, IEEE Transactions on
, 8(5):997–1007, 1997.
Silver et al. (2014)
Silver, David, Lever, Guy, Heess, Nicolas, Degris, Thomas, Wierstra, Daan, and
Riedmiller, Martin.
Deterministic policy gradient algorithms.
In
Proceedings of The 31st International Conference on Machine
Learning
, pp.  387–395, 2014.
Sunehag et al. (2015)
Sunehag, Peter, Evans, Richard, Dulac-Arnold, Gabriel, Zwols, Yori, Visentin,
Daniel, and Coppin, Ben.
Deep reinforcement learning with attention for slate markov decision
processes with high-dimensional states and actions.
arXiv preprint arXiv:1512.01124
, 2015.
Sutton & Barto (1998)
Sutton, Richard S and Barto, Andrew G.
Reinforcement learning: An introduction
, volume 1.
MIT press Cambridge, 1998.
Todorov et al. (2012)
Todorov, Emanuel, Erez, Tom, and Tassa, Yuval.
Mujoco: A physics engine for model-based control.
In
Intelligent Robots and Systems (IROS), 2012 IEEE/RSJ
International Conference on
, pp.  5026–5033. IEEE, 2012.
Van Hasselt et al. (2009)
Van Hasselt, Hado, Wiering, Marco, et al.
Using continuous action spaces to solve discrete problems.
In
Neural Networks, 2009. IJCNN 2009. International Joint
Conference on
, pp.  1149–1156. IEEE, 2009.
Appendix A
Detailed Wolpertinger Algorithm
Algorithm
2
describes the full DDPG algorithm with the notation used in our paper, as well as the distinctions between actions from
𝒜
𝒜
\operatorname{\mathcal{A}}
and prototype actions.
Algorithm 2
Wolpertinger Training with DDPG
1:
Randomly initialize critic network
Q
θ
Q
subscript
𝑄
superscript
𝜃
𝑄
Q_{\theta^{Q}}
and actor
f
θ
π
subscript
𝑓
superscript
𝜃
𝜋
f_{\theta^{\pi}}
with weights
θ
Q
superscript
𝜃
𝑄
\theta^{Q}
and
θ
π
superscript
𝜃
𝜋
\theta^{\pi}
.
2:
Initialize target network
Q
θ
Q
subscript
𝑄
superscript
𝜃
𝑄
Q_{\theta^{Q}}
and
f
θ
π
subscript
𝑓
superscript
𝜃
𝜋
f_{\theta^{\pi}}
with weights
θ
Q
′
←
θ
Q
,
θ
π
′
←
θ
π
formulae-sequence
←
superscript
superscript
𝜃
𝑄
′
superscript
𝜃
𝑄
←
superscript
superscript
𝜃
𝜋
′
superscript
𝜃
𝜋
{\theta^{Q}}^{\prime}\leftarrow\theta^{Q},{\theta^{\pi}}^{\prime}\leftarrow\theta^{\pi}
3:
Initialize
g
𝑔
g
’s dictionary of actions with elements of
𝒜
𝒜
\operatorname{\mathcal{A}}
4:
Initialize replay buffer
B
𝐵
B
5:
for
episode = 1, M
do
6:
Initialize a random process
𝒩
𝒩
\mathcal{N}
for action
exploration
7:
Receive initial observation state
𝐬
1
subscript
𝐬
1
\operatorname{\mathbf{s}}_{1}
8:
for
t = 1, T
do
9:
Select action
𝐚
t
=
π
θ
​
(
𝐬
t
)
subscript
𝐚
𝑡
subscript
𝜋
𝜃
subscript
𝐬
𝑡
\operatorname{\mathbf{a}}_{t}=\pi_{\theta}(\operatorname{\mathbf{s}}_{t})
according to the current policy and exploration method
10:
Execute action
𝐚
t
subscript
𝐚
𝑡
\operatorname{\mathbf{a}}_{t}
and observe
reward
r
t
subscript
𝑟
𝑡
r_{t}
and new state
𝐬
t
+
1
subscript
𝐬
𝑡
1
\operatorname{\mathbf{s}}_{t+1}
11:
Store transition
(
𝐬
t
,
𝐚
t
,
r
t
,
𝐬
t
+
1
)
subscript
𝐬
𝑡
subscript
𝐚
𝑡
subscript
𝑟
𝑡
subscript
𝐬
𝑡
1
(\operatorname{\mathbf{s}}_{t},\operatorname{\mathbf{a}}_{t},r_{t},\operatorname{\mathbf{s}}_{t+1})
in
B
𝐵
B
12:
Sample a random minibatch of
N
𝑁
N
transitions
(
𝐬
i
,
𝐚
i
,
r
i
,
𝐬
i
+
1
)
subscript
𝐬
𝑖
subscript
𝐚
𝑖
subscript
𝑟
𝑖
subscript
𝐬
𝑖
1
(\operatorname{\mathbf{s}}_{i},\operatorname{\mathbf{a}}_{i},r_{i},\operatorname{\mathbf{s}}_{i+1})
from
B
𝐵
B
13:
Set
y
i
=
r
i
+
γ
⋅
Q
θ
Q
′
​
(
𝐬
i
+
1
,
π
θ
′
​
(
𝐬
i
+
1
)
)
subscript
𝑦
𝑖
subscript
𝑟
𝑖
⋅
𝛾
subscript
𝑄
superscript
𝜃
superscript
𝑄
′
subscript
𝐬
𝑖
1
subscript
𝜋
superscript
𝜃
′
subscript
𝐬
𝑖
1
y_{i}=r_{i}+\gamma\cdot Q_{\theta^{Q^{\prime}}}(\operatorname{\mathbf{s}}_{i+1},\pi_{\theta^{\prime}}(\operatorname{\mathbf{s}}_{i+1}))
14:
Update the critic by minimizing the loss:
L
​
(
θ
Q
)
=
1
N
​
∑
i
[
y
i
−
Q
θ
Q
​
(
𝐬
i
,
𝐚
i
)
]
2
𝐿
superscript
𝜃
𝑄
1
𝑁
subscript
𝑖
superscript
delimited-[]
subscript
𝑦
𝑖
subscript
𝑄
superscript
𝜃
𝑄
subscript
𝐬
𝑖
subscript
𝐚
𝑖
2
L(\theta^{Q})=\frac{1}{N}\sum_{i}[y_{i}-Q_{\theta^{Q}}(\operatorname{\mathbf{s}}_{i},\operatorname{\mathbf{a}}_{i})]^{2}
15:
Update the actor using the sampled gradient:
∇
θ
π
f
θ
π
|
𝐬
i
≈
evaluated-at
subscript
∇
superscript
𝜃
𝜋
subscript
𝑓
superscript
𝜃
𝜋
subscript
𝐬
𝑖
absent
\displaystyle\nabla_{\theta^{\pi}}f_{\theta^{\pi}}|_{\operatorname{\mathbf{s}}_{i}}\approx
1
N
​
∑
i
∇
𝐚
Q
θ
Q
​
(
𝐬
,
𝐚
^
)
|
𝐚
^
=
f
θ
π
​
(
𝐬
i
)
⋅
∇
θ
π
f
θ
π
​
(
𝐬
)
|
𝐬
i
evaluated-at
⋅
evaluated-at
1
𝑁
subscript
𝑖
subscript
∇
𝐚
subscript
𝑄
superscript
𝜃
𝑄
𝐬
^
𝐚
^
𝐚
subscript
𝑓
superscript
𝜃
𝜋
subscript
𝐬
𝑖
subscript
∇
superscript
𝜃
𝜋
subscript
𝑓
superscript
𝜃
𝜋
𝐬
subscript
𝐬
𝑖
\displaystyle\frac{1}{N}\sum_{i}\nabla_{\operatorname{\mathbf{a}}}Q_{\theta^{Q}}(\operatorname{\mathbf{s}},\hat{\operatorname{\mathbf{a}}})|_{\hat{\operatorname{\mathbf{a}}}=f_{\theta^{\pi}}(\operatorname{\mathbf{s}}_{i})}\cdot\nabla_{\theta^{\pi}}f_{\theta^{\pi}}(\operatorname{\mathbf{s}})|_{\operatorname{\mathbf{s}}_{i}}
16:
Update the target networks:
θ
Q
′
superscript
superscript
𝜃
𝑄
′
\displaystyle{\theta^{Q}}^{\prime}
←
τ
​
θ
Q
+
(
1
−
τ
)
​
θ
Q
′
←
absent
𝜏
superscript
𝜃
𝑄
1
𝜏
superscript
superscript
𝜃
𝑄
′
\displaystyle\leftarrow\tau{\theta^{Q}}+(1-\tau){\theta^{Q}}^{\prime}
θ
π
′
superscript
superscript
𝜃
𝜋
′
\displaystyle{\theta^{\pi}}^{\prime}
←
τ
​
θ
π
+
(
1
−
τ
)
​
θ
π
′
←
absent
𝜏
superscript
𝜃
𝜋
1
𝜏
superscript
superscript
𝜃
𝜋
′
\displaystyle\leftarrow\tau{\theta^{\pi}}+(1-\tau){\theta^{\pi}}^{\prime}
17:
end
for
18:
end
for
The critic is trained from samples stored in a replay buffer. These samples are generated on lines 9 and 10 of Algorithm
2
. The action
𝐚
t
subscript
𝐚
𝑡
\operatorname{\mathbf{a}}_{t}
is sampled from the full Wolpertinger
policy
π
θ
subscript
𝜋
𝜃
\pi_{\theta}
on line 9. This action is then applied on the environment
on line 10 and the resulting reward and subsequent state are stored along with
the applied action in the replay buffer on line 11.
On line 12, a random transition is sampled from the replay buffer, and line 13
performs Q-learning by applying a Bellman backup on
Q
θ
Q
subscript
𝑄
superscript
𝜃
𝑄
Q_{\theta^{Q}}
, using the target network’s weights for the target Q. Note the target action is generated by the full policy
π
θ
subscript
𝜋
𝜃
\pi_{\theta}
and not simply
f
θ
π
subscript
𝑓
superscript
𝜃
𝜋
f_{\theta^{\pi}}
.
The actor is then trained on line 15 by following the policy gradient:
∇
θ
f
θ
π
subscript
∇
𝜃
subscript
𝑓
superscript
𝜃
𝜋
\displaystyle\nabla_{\theta}f_{\theta^{\pi}}
≈
𝔼
f
′
⁡
[
∇
θ
π
Q
θ
Q
​
(
𝐬
,
𝐚
^
)
|
𝐚
^
=
f
θ
​
(
𝐬
)
]
absent
subscript
𝔼
superscript
𝑓
′
evaluated-at
subscript
∇
superscript
𝜃
𝜋
subscript
𝑄
superscript
𝜃
𝑄
𝐬
^
𝐚
^
𝐚
subscript
𝑓
𝜃
𝐬
\displaystyle\approx\operatorname{\mathbb{E}}_{f^{\prime}}\left[\nabla_{\theta^{\pi}}Q_{\theta^{Q}}(\operatorname{\mathbf{s}},\hat{\operatorname{\mathbf{a}}})|_{\hat{\operatorname{\mathbf{a}}}=f_{\theta}(\operatorname{\mathbf{s}})}\right]
=
𝔼
f
′
[
∇
𝐚
^
Q
θ
Q
(
𝐬
,
f
θ
(
𝐬
)
)
⋅
∇
θ
π
f
θ
π
(
𝐬
)
|
]
.
\displaystyle=\operatorname{\mathbb{E}}_{f^{\prime}}\left[\nabla_{\hat{\operatorname{\mathbf{a}}}}Q_{\theta^{Q}}(\operatorname{\mathbf{s}},f_{\theta}(\operatorname{\mathbf{s}}))\cdot\nabla_{\theta^{\pi}}f_{\theta^{\pi}}(\operatorname{\mathbf{s}})|\right].
Actions stored in the replay buffer are generated by
π
θ
π
subscript
𝜋
superscript
𝜃
𝜋
\pi_{\theta^{\pi}}
, but the
policy gradient
∇
𝐚
^
Q
θ
Q
​
(
𝐬
,
𝐚
^
)
subscript
∇
^
𝐚
subscript
𝑄
superscript
𝜃
𝑄
𝐬
^
𝐚
\nabla_{\hat{\operatorname{\mathbf{a}}}}Q_{\theta^{Q}}(\operatorname{\mathbf{s}},\hat{\operatorname{\mathbf{a}}})
is taken at
𝐚
^
=
f
θ
π
​
(
𝐬
)
^
𝐚
subscript
𝑓
superscript
𝜃
𝜋
𝐬
\hat{\operatorname{\mathbf{a}}}=f_{\theta^{\pi}}(\operatorname{\mathbf{s}})
. This allows the learning algorithm to
leverage otherwise ignored information of which action was actually executed for
training the critic, while taking the policy gradient at the actual output of
f
θ
π
subscript
𝑓
superscript
𝜃
𝜋
f_{\theta^{\pi}}
.
Appendix B
Proof of Lemma 1
Proof.
Without loss of generality we can assume
Q
​
(
s
,
a
)
=
1
2
𝑄
𝑠
𝑎
1
2
Q(s,a)=\frac{1}{2}
,
b
=
1
2
𝑏
1
2
b=\frac{1}{2}
and replace
c
𝑐
c
with
c
′
=
c
2
​
b
superscript
𝑐
′
𝑐
2
𝑏
c^{\prime}=\frac{c}{2b}
, resulting in an affine transformation of the original setting. We undo this transformation at the end of this proof to obtain the general result.
There is a
p
𝑝
p
probability that an action is ‘bad’ and has value
−
c
′
superscript
𝑐
′
-c^{\prime}
. If it is not bad, the distribution of the value of the action is uniform in
[
Q
​
(
s
,
a
)
−
b
,
Q
′
​
(
s
,
a
)
+
b
]
=
[
0
,
1
]
𝑄
𝑠
𝑎
𝑏
superscript
𝑄
′
𝑠
𝑎
𝑏
0
1
[Q(s,a)-b,Q^{\prime}(s,a)+b]=[0,1]
. This implies that the cumulative distribution function (CDF) for the value of an action
i
∈
{
1
,
…
​
k
}
𝑖
1
…
𝑘
i\in\{1,\ldots k\}
is
F
​
(
x
;
s
,
i
)
=
{
0
for
x
<
−
c
p
for
x
∈
[
−
c
,
0
)
p
+
(
1
−
p
)
​
x
for
x
=
[
0
,
1
]
1
for
x
>
1
.
𝐹
𝑥
𝑠
𝑖
cases
0
for
x
<
−
c
𝑝
for
x
∈
[
−
c
,
0
)
𝑝
1
𝑝
𝑥
for
x
=
[
0
,
1
]
1
for
x
>
1
F(x;s,i)=\left\{\begin{array}[]{ll}0&\text{for $x<-c$}\\
p&\text{for $x\in[-c,0)$}\\
p+(1-p)x&\text{for $x=[0,1]$}\\
1&\text{for $x>1$}\,.\end{array}\right.
If we select
k
𝑘
k
such actions, the CDF of the maximum of these actions equals the product of the individual CDFs, because the probability that the maximum value is smaller that some given
x
𝑥
x
is equal to the probability that all of the values is smaller than
x
𝑥
x
, so that the cumulative distribution function for
F
max
​
(
x
;
s
,
a
)
subscript
𝐹
𝑥
𝑠
𝑎
\displaystyle F_{\max}(x;s,a)
=
P
​
(
max
i
∈
{
1
,
…
​
k
}
⁡
Q
​
(
s
,
i
)
≤
x
)
absent
𝑃
subscript
𝑖
1
…
𝑘
𝑄
𝑠
𝑖
𝑥
\displaystyle=P\left(\max_{i\in\{1,\ldots k\}}Q(s,i)\leq x\right)
=
∏
i
∈
{
1
,
…
,
k
}
P
​
(
Q
​
(
s
,
i
)
≤
x
)
absent
subscript
product
𝑖
1
…
𝑘
𝑃
𝑄
𝑠
𝑖
𝑥
\displaystyle=\prod_{i\in\{1,\ldots,k\}}P\left(Q(s,i)\leq x\right)
=
∏
i
∈
{
1
,
…
,
k
}
F
​
(
x
;
s
,
i
)
absent
subscript
product
𝑖
1
…
𝑘
𝐹
𝑥
𝑠
𝑖
\displaystyle=\prod_{i\in\{1,\ldots,k\}}F(x;s,i)
=
F
​
(
x
;
s
,
1
)
k
,
absent
𝐹
superscript
𝑥
𝑠
1
𝑘
\displaystyle=F(x;s,1)^{k}\,,
where the last step is due to the assumption that the distribution is equal for all
k
𝑘
k
closest actions (it is straightforward to extend this result by making other assumptions, e.g., about how the distribution depends on distance to the selected action).
The CDF of the maximum is therefore given by
F
max
​
(
x
;
s
,
a
)
=
{
0
for
x
<
−
c
′
p
k
for
x
∈
[
−
c
′
,
0
)
(
p
+
(
1
−
p
)
​
x
)
k
for
x
∈
[
0
,
1
]
1
for
x
>
1
.
subscript
𝐹
𝑥
𝑠
𝑎
cases
0
for
x
<
−
c
′
superscript
𝑝
𝑘
for
x
∈
[
−
c
′
,
0
)
superscript
𝑝
1
𝑝
𝑥
𝑘
for
x
∈
[
0
,
1
]
1
for
x
>
1
F_{\max}(x;s,a)=\left\{\begin{array}[]{ll}0&\text{for $x<-c^{\prime}$}\\
p^{k}&\text{for $x\in[-c^{\prime},0)$}\\
\left(p+(1-p)x\right)^{k}&\text{for $x\in[0,1]$}\\
1&\text{for $x>1$}\,.\end{array}\right.
Now we can determine the desired expected value as
𝔼
​
[
max
i
∈
{
1
,
…
,
k
}
⁡
Q
​
(
s
,
i
)
]
𝔼
delimited-[]
subscript
𝑖
1
…
𝑘
𝑄
𝑠
𝑖
\displaystyle\mathbb{E}[\max_{i\in\{1,\ldots,k\}}Q(s,i)]
=
∫
−
∞
∞
x
​
d
​
F
max
​
(
x
;
s
,
a
)
absent
superscript
subscript
𝑥
d
subscript
𝐹
𝑥
𝑠
𝑎
\displaystyle=\int_{-\infty}^{\infty}x\,\text{d}F_{\max}(x;s,a)
=
p
k
​
(
1
2
−
c
′
)
+
∫
0
1
x
​
d
​
F
max
​
(
x
;
s
,
a
)
absent
superscript
𝑝
𝑘
1
2
superscript
𝑐
′
superscript
subscript
0
1
𝑥
d
subscript
𝐹
𝑥
𝑠
𝑎
\displaystyle=p^{k}\left(\frac{1}{2}-c^{\prime}\right)+\int_{0}^{1}x\,\text{d}F_{\max}(x;s,a)
=
p
k
​
(
1
2
−
c
′
)
+
[
x
​
F
max
​
(
x
;
s
,
a
)
]
0
1
−
∫
0
1
F
max
​
(
x
;
s
,
a
)
​
d
​
x
absent
superscript
𝑝
𝑘
1
2
superscript
𝑐
′
superscript
subscript
delimited-[]
𝑥
subscript
𝐹
𝑥
𝑠
𝑎
0
1
superscript
subscript
0
1
subscript
𝐹
𝑥
𝑠
𝑎
d
𝑥
\displaystyle=p^{k}\left(\frac{1}{2}-c^{\prime}\right)+\left[xF_{\max}(x;s,a)\right]_{0}^{1}-\int_{0}^{1}F_{\max}(x;s,a)\,\text{d}x
=
p
k
​
(
1
2
−
c
′
)
+
1
−
∫
0
1
(
p
+
(
1
−
p
)
​
x
)
k
​
d
​
x
absent
superscript
𝑝
𝑘
1
2
superscript
𝑐
′
1
superscript
subscript
0
1
superscript
𝑝
1
𝑝
𝑥
𝑘
d
𝑥
\displaystyle=p^{k}\left(\frac{1}{2}-c^{\prime}\right)+1-\int_{0}^{1}\left(p+(1-p)x\right)^{k}\,\text{d}x
=
p
k
​
(
1
2
−
c
′
)
+
1
−
[
1
1
−
p
​
1
k
+
1
​
(
p
+
(
1
−
p
)
​
x
)
k
+
1
]
0
1
absent
superscript
𝑝
𝑘
1
2
superscript
𝑐
′
1
superscript
subscript
delimited-[]
1
1
𝑝
1
𝑘
1
superscript
𝑝
1
𝑝
𝑥
𝑘
1
0
1
\displaystyle=p^{k}\left(\frac{1}{2}-c^{\prime}\right)+1-\left[\frac{1}{1-p}\frac{1}{k+1}\left(p+(1-p)x\right)^{k+1}\right]_{0}^{1}
=
p
k
​
(
1
2
−
c
′
)
+
1
−
(
1
1
−
p
​
1
k
+
1
−
1
1
−
p
​
1
k
+
1
​
p
k
+
1
)
absent
superscript
𝑝
𝑘
1
2
superscript
𝑐
′
1
1
1
𝑝
1
𝑘
1
1
1
𝑝
1
𝑘
1
superscript
𝑝
𝑘
1
\displaystyle=p^{k}\left(\frac{1}{2}-c^{\prime}\right)+1-\left(\frac{1}{1-p}\frac{1}{k+1}-\frac{1}{1-p}\frac{1}{k+1}p^{k+1}\right)
=
1
+
p
k
​
(
1
2
−
c
′
)
−
1
k
+
1
​
1
−
p
k
+
1
1
−
p
,
absent
1
superscript
𝑝
𝑘
1
2
superscript
𝑐
′
1
𝑘
1
1
superscript
𝑝
𝑘
1
1
𝑝
\displaystyle=1+p^{k}\left(\frac{1}{2}-c^{\prime}\right)-\frac{1}{k+1}\frac{1-p^{k+1}}{1-p}\,,
where we have used
∫
0
1
x
​
d
​
μ
​
(
x
)
=
∫
0
1
1
−
μ
​
(
x
)
​
d
​
x
superscript
subscript
0
1
𝑥
d
𝜇
𝑥
superscript
subscript
0
1
1
𝜇
𝑥
d
𝑥
\int_{0}^{1}x\,\text{d}\mu(x)=\int_{0}^{1}1-\mu(x)\,\text{d}x
, which can be proved by integration by parts.
We can scale back to the arbitrary original scale by subtracting
1
/
2
1
2
1/2
, multiplying by
2
​
b
2
𝑏
2b
and then adding
Q
​
(
s
,
a
)
𝑄
𝑠
𝑎
Q(s,a)
back in, yielding
𝔼
​
[
max
i
∈
{
1
,
…
,
k
}
⁡
Q
​
(
s
,
i
)
]
𝔼
delimited-[]
subscript
𝑖
1
…
𝑘
𝑄
𝑠
𝑖
\displaystyle\mathbb{E}\left[\max_{i\in\{1,\ldots,k\}}Q(s,i)\right]
=
Q
​
(
s
,
a
)
+
2
​
b
​
(
1
+
p
k
​
(
1
2
−
c
′
)
−
1
k
+
1
​
1
−
p
k
+
1
1
−
p
−
1
2
)
absent
𝑄
𝑠
𝑎
2
𝑏
1
superscript
𝑝
𝑘
1
2
superscript
𝑐
′
1
𝑘
1
1
superscript
𝑝
𝑘
1
1
𝑝
1
2
\displaystyle=Q(s,a)+2b\left(1+p^{k}\left(\frac{1}{2}-c^{\prime}\right)-\frac{1}{k+1}\frac{1-p^{k+1}}{1-p}-\frac{1}{2}\right)
=
Q
​
(
s
,
a
)
+
b
+
p
k
​
b
−
p
k
​
c
−
2
​
b
k
+
1
​
1
−
p
k
+
1
1
−
p
absent
𝑄
𝑠
𝑎
𝑏
superscript
𝑝
𝑘
𝑏
superscript
𝑝
𝑘
𝑐
2
𝑏
𝑘
1
1
superscript
𝑝
𝑘
1
1
𝑝
\displaystyle=Q(s,a)+b+p^{k}b-p^{k}c-\frac{2b}{k+1}\frac{1-p^{k+1}}{1-p}
=
Q
​
(
s
,
a
)
+
b
−
p
k
​
c
−
b
​
(
2
k
+
1
​
1
−
p
k
+
1
1
−
p
−
p
k
)
∎
absent
𝑄
𝑠
𝑎
𝑏
superscript
𝑝
𝑘
𝑐
𝑏
2
𝑘
1
1
superscript
𝑝
𝑘
1
1
𝑝
superscript
𝑝
𝑘
\displaystyle=Q(s,a)+b-p^{k}c-b\left(\frac{2}{k+1}\frac{1-p^{k+1}}{1-p}-p^{k}\right)\qed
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