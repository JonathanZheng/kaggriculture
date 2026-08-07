---
title: '[2006.14171] A Closer Look at Invalid Action Masking in Policy Gradient Algorithms'
id: 200614171-a-closer-look-at-invalid-action-masking-in-policy-gradient-algorithm-2
tags:
- kaggriculture-agent-training-techniques-ab3404
created: '2026-08-06T16:49:50.225161Z'
updated: '2026-08-06T19:43:03.920147Z'
source: https://ar5iv.labs.arxiv.org/html/2006.14171
source_domain: ar5iv.labs.arxiv.org
fetched_at: '2026-08-06T16:49:50.224342Z'
fetch_provider: builtin
status: evergreen
type: note
tier: institutional
content_type: paper
deprecated: false
summary: '[2006.14171] A Closer Look at Invalid Action Masking in Policy Gradient
  Algorithms'
utility_score: 18.0
---

[2006.14171] A Closer Look at Invalid Action Masking in Policy Gradient Algorithms
A Closer Look at Invalid Action Masking in Policy Gradient Algorithms
Shengyi Huang and Santiago Ontañón
College of Computing & Informatics,
Drexel University
Philadelphia, PA 19104
{sh3397,so367}@drexel.edu
Currently at Google
Abstract
In recent years, Deep Reinforcement Learning (DRL) algorithms have achieved state-of-the-art performance in many challenging strategy games. Because these games have complicated rules, an action sampled from the full discrete action distribution predicted by the learned policy is likely to be invalid according to the game rules (e.g., walking into a wall). The usual approach to deal with this problem in policy gradient algorithms is to “mask out” invalid actions and just sample from the set of valid actions. The implications of this process, however, remain under-investigated.
In this paper, we 1) show theoretical justification for such a practice, 2) empirically demonstrate its importance as the space of invalid actions grows, and 3) provide further insights by evaluating different action masking regimes, such as removing masking after an agent has been trained using masking.
Introduction
Deep Reinforcement Learning (DRL) algorithms have yielded state-of-the-art game playing agents in challenging domains such as Real-time Strategy (RTS) games (
?
;
?
) and Multiplayer Online Battle Arena (MOBA) games (
?
;
?
). Because these games have complicated rules, the valid discrete action spaces of different states usually have different sizes. That is, one state might have 5 valid actions and another state might have 7 valid actions. To formulate these games as a standard reinforcement learning problem with a singular action set, previous work combines these discrete action spaces to a
full discrete action space
that contains available actions of all states (
?
;
?
;
?
). Although such a full discrete action space makes it easier to apply DRL algorithms, one issue is that an action sampled from this full discrete action space could be invalid for some game states, and this action will have to be discarded.
To make matters worse, some games have extremely large full discrete action spaces and an action sampled will typically be invalid. As an example, the full discrete action space of Dota 2 has a size of 1,837,080 (
?
), and an action sampled might be to buy an item, which can be
valid
in some game states but will become
invalid
when there is not enough gold.
To avoid repeatedly sampling invalid actions in full discrete action spaces, recent work applies policy gradient algorithms in conjunction with a technique known as invalid action masking, which “masks out” invalid actions and then just samples from those actions that are valid (
?
;
?
;
?
). To the best of our knowledge, however, the theoretical foundations of invalid action masking have not been studied and its empirical effect is under-investigated.
Figure 1:
A screenshot of
μ
𝜇
\mu
RTS. Square units are “bases” (light grey, that can produce workers), “barracks” (dark grey, that can produce military units), and “resources mines” (green, from where workers can extract resources to produce more units), the circular units are “workers” (small, dark grey) and military units (large, yellow or light blue), and on the right is the
10
×
10
10
10
10\times 10
map we used to train agents to harvest resources. The agents could control units at the top left, and the units in the bottom left will remain stationary.
In this paper, we take a closer look at invalid action masking in the context of games, pointing out the gradient produced by invalid action masking corresponds to a valid policy gradient. More interestingly, we show that in fact, invalid action masking can be seen as applying a
state-dependent differentiable function
during the calculation of the action probability distribution, to produce a behavior policy. Next, we design experiments to compare the performance of
invalid action masking
versus
invalid action penalty
, which is a common approach that gives negative rewards for invalid actions so that the agent learns to maximize reward by not executing any invalid actions. We empirically show that, when the space of invalid actions grows, invalid action masking scales well and the agent solves our desired task while invalid action penalty struggles to explore even the very first reward. Then, we design experiments to answer two questions: (1) What happens if we remove the invalid action mask once the agent was trained with the mask?
(2) What is the agent’s performance when we implement the invalid action masking naively by sampling the action from the masked action probability distribution but updating the policy gradient using the unmasked action probability distribution? Finally, we made our source code available at GitHub for the purpose of reproducibility
1
1
1
https://github.com/vwxyzjn/invalid-action-masking
.
Background
In this paper, we use policy gradient methods to train agents.
Let us consider the Reinforcement Learning problem in a Markov Decision Process (MDP) denoted as
(
S
,
A
,
P
,
ρ
0
,
r
,
γ
,
T
)
𝑆
𝐴
𝑃
subscript
𝜌
0
𝑟
𝛾
𝑇
(S,A,P,\rho_{0},r,\gamma,T)
, where
S
𝑆
S
is the state space,
A
𝐴
A
is the discrete action space,
P
:
S
×
A
×
S
→
[
0
,
1
]
:
𝑃
→
𝑆
𝐴
𝑆
0
1
P:S\times A\times S\rightarrow[0,1]
is the state transition probability,
ρ
0
:
S
→
[
0
,
1
]
:
subscript
𝜌
0
→
𝑆
0
1
\rho_{0}:S\rightarrow[0,1]
is the initial state distribution,
r
:
S
×
A
→
ℝ
:
𝑟
→
𝑆
𝐴
ℝ
r:S\times A\rightarrow\mathbb{R}
is the reward function,
γ
𝛾
\gamma
is the discount factor, and
T
𝑇
T
is the maximum episode length. A stochastic policy
π
θ
:
S
×
A
→
[
0
,
1
]
:
subscript
𝜋
𝜃
→
𝑆
𝐴
0
1
\pi_{\theta}:S\times A\rightarrow[0,1]
, parameterized by a parameter vector
θ
𝜃
\theta
, assigns a probability value to an action given a state. The goal is to maximize the expected discounted return of the policy:
J
=
𝔼
τ
​
[
∑
t
=
0
T
−
1
γ
t
​
r
t
]
𝐽
subscript
𝔼
𝜏
delimited-[]
superscript
subscript
𝑡
0
𝑇
1
superscript
𝛾
𝑡
subscript
𝑟
𝑡
\displaystyle J=\mathbb{E}_{\tau}\left[\sum_{t=0}^{T-1}\gamma^{t}r_{t}\right]
where
​
τ
​
is the trajectory
​
(
s
0
,
a
0
,
r
0
,
…
,
s
T
−
1
,
a
T
−
1
,
r
T
−
1
)
,
where
𝜏
is the trajectory
subscript
𝑠
0
subscript
𝑎
0
subscript
𝑟
0
…
subscript
𝑠
𝑇
1
subscript
𝑎
𝑇
1
subscript
𝑟
𝑇
1
\displaystyle\text{ where }\tau\text{ is the trajectory }\left(s_{0},a_{0},r_{0},\dots,s_{T-1},a_{T-1},r_{T-1}\right),
s
0
∼
ρ
0
,
s
t
∼
P
(
⋅
|
s
t
−
1
,
a
t
−
1
)
,
a
t
∼
π
θ
(
⋅
|
s
t
)
,
r
t
=
r
(
s
t
,
a
t
)
\displaystyle\text{s}_{0}\sim\rho_{0},s_{t}\sim P(\cdot|s_{t-1},a_{t-1}),a_{t}\sim\pi_{\theta}(\cdot|s_{t}),r_{t}=r\left(s_{t},a_{t}\right)
The core idea behind policy gradient algorithms is to obtain the
policy gradient
∇
θ
J
subscript
∇
𝜃
𝐽
\nabla_{\theta}J
of the expected discounted return with respect to the policy parameter
θ
𝜃
\theta
. Doing gradient ascent
θ
=
θ
+
∇
θ
J
𝜃
𝜃
subscript
∇
𝜃
𝐽
\theta=\theta+\nabla_{\theta}J
therefore maximizes the expected discounted reward.
Earlier work proposes the following policy gradient estimate to the objective
J
𝐽
J
(
?
):
∇
θ
J
=
𝔼
τ
∼
π
θ
​
[
∑
t
=
0
T
−
1
∇
θ
log
⁡
π
θ
​
(
a
t
|
s
t
)
​
G
t
]
,
G
t
=
∑
k
=
0
∞
γ
k
​
r
t
+
k
formulae-sequence
subscript
∇
𝜃
𝐽
subscript
𝔼
similar-to
𝜏
subscript
𝜋
𝜃
delimited-[]
superscript
subscript
𝑡
0
𝑇
1
subscript
∇
𝜃
subscript
𝜋
𝜃
conditional
subscript
𝑎
𝑡
subscript
𝑠
𝑡
subscript
𝐺
𝑡
subscript
𝐺
𝑡
superscript
subscript
𝑘
0
superscript
𝛾
𝑘
subscript
𝑟
𝑡
𝑘
\displaystyle\nabla_{\theta}J=\mathbb{E}_{\tau\sim\pi_{\theta}}\left[\sum_{t=0}^{T-1}\nabla_{\theta}\log\pi_{\theta}(a_{t}|s_{t})G_{t}\right]\mathrm{,}\ G_{t}=\sum_{k=0}^{\infty}\gamma^{k}r_{t+k}
Invalid Action Masking
Invalid action masking is a common technique implemented to avoid repeatedly generating invalid actions in large discrete action spaces (
?
;
?
;
?
). To the best of our knowledge, there is no literature providing detailed descriptions of the implementation of invalid action masking. Existing work (
?
;
?
) seems to treat invalid action masking as an auxiliary detail, usually describing it using only a few sentences. Additionally, there is no literature providing theoretical justification to explain why it works with policy gradient algorithms. In this section, we examine how invalid action masking is implemented and prove it indeed corresponds to valid policy gradient updates (
?
). More interestingly, we show it works by applying a
state-dependent differentiable function
during the calculation of action probability distribution.
First, let us see how a discrete action is typically generated through policy gradient algorithms. Most policy gradient algorithms employ a neural network to represent the policy, which usually outputs unnormalized scores (logits) and then converts them into an action probability distribution using a softmax operation or equivalent, which is the framework we will assume in the rest of the paper. For illustration purposes, consider an MDP with the action set
A
=
{
a
0
,
a
1
,
a
2
,
a
3
}
𝐴
subscript
𝑎
0
subscript
𝑎
1
subscript
𝑎
2
subscript
𝑎
3
A=\{a_{0},a_{1},a_{2},a_{3}\}
and
S
=
{
s
0
,
s
1
}
𝑆
subscript
𝑠
0
subscript
𝑠
1
S=\{s_{0},s_{1}\}
, where the MDP reaches the terminal state
s
1
subscript
𝑠
1
s_{1}
immediately after an action is taken in the initial state
s
0
subscript
𝑠
0
s_{0}
and the reward is always +1. Further, consider a policy
π
θ
subscript
𝜋
𝜃
\pi_{\theta}
parameterized by
θ
=
[
l
0
,
l
1
,
l
2
,
l
3
]
=
[
1.0
,
1.0
,
1.0
,
1.0
]
𝜃
subscript
𝑙
0
subscript
𝑙
1
subscript
𝑙
2
subscript
𝑙
3
1.0
1.0
1.0
1.0
\theta=[l_{0},l_{1},l_{2},l_{3}]=[1.0,1.0,1.0,1.0]
that, for the sake of this example, directly produces
θ
𝜃
\theta
as the output logits. Then in
s
0
subscript
𝑠
0
s_{0}
we have:
π
θ
(
⋅
|
s
0
)
\displaystyle\pi_{\theta}(\cdot|s_{0})
=
[
π
θ
​
(
a
0
|
s
0
)
,
π
θ
​
(
a
1
|
s
0
)
,
π
θ
​
(
a
2
|
s
0
)
,
π
θ
​
(
a
3
|
s
0
)
]
absent
subscript
𝜋
𝜃
conditional
subscript
𝑎
0
subscript
𝑠
0
subscript
𝜋
𝜃
conditional
subscript
𝑎
1
subscript
𝑠
0
subscript
𝜋
𝜃
conditional
subscript
𝑎
2
subscript
𝑠
0
subscript
𝜋
𝜃
conditional
subscript
𝑎
3
subscript
𝑠
0
\displaystyle=[\pi_{\theta}(a_{0}|s_{0}),\pi_{\theta}(a_{1}|s_{0}),\pi_{\theta}(a_{2}|s_{0}),\pi_{\theta}(a_{3}|s_{0})]
=
softmax
​
(
[
l
0
,
l
1
,
l
2
,
l
3
]
)
absent
softmax
subscript
𝑙
0
subscript
𝑙
1
subscript
𝑙
2
subscript
𝑙
3
\displaystyle=\text{softmax}([l_{0},l_{1},l_{2},l_{3}])
(1)
=
[
0.25
,
0.25
,
0.25
,
0.25
]
,
absent
0.25
0.25
0.25
0.25
\displaystyle=[0.25,0.25,0.25,0.25],
where
​
π
θ
​
(
a
i
|
s
0
)
=
exp
⁡
(
l
i
)
∑
j
exp
⁡
(
l
j
)
where
subscript
𝜋
𝜃
conditional
subscript
𝑎
𝑖
subscript
𝑠
0
subscript
𝑙
𝑖
subscript
𝑗
subscript
𝑙
𝑗
\displaystyle\text{where }\pi_{\theta}(a_{i}|s_{0})=\frac{\exp(l_{i})}{\sum_{j}\exp(l_{j})}
At this point, regular policy gradient algorithms will sample an action from
π
θ
(
⋅
|
s
0
)
\pi_{\theta}(\cdot|s_{0})
. Suppose
a
0
subscript
𝑎
0
a_{0}
is sampled from
π
θ
(
⋅
|
s
0
)
\pi_{\theta}(\cdot|s_{0})
, and the policy gradient can be calculated as follows:
g
policy
=
𝔼
τ
​
[
∇
θ
​
∑
t
=
0
T
−
1
log
⁡
π
θ
​
(
a
t
|
s
t
)
​
G
t
]
=
∇
θ
log
⁡
π
θ
​
(
a
0
|
s
0
)
​
G
0
=
[
0.75
,
−
0.25
,
−
0.25
,
−
0.25
]
subscript
𝑔
policy
absent
subscript
𝔼
𝜏
delimited-[]
subscript
∇
𝜃
superscript
subscript
𝑡
0
𝑇
1
subscript
𝜋
𝜃
conditional
subscript
𝑎
𝑡
subscript
𝑠
𝑡
subscript
𝐺
𝑡
missing-subexpression
absent
subscript
∇
𝜃
subscript
𝜋
𝜃
conditional
subscript
𝑎
0
subscript
𝑠
0
subscript
𝐺
0
missing-subexpression
absent
0.75
0.25
0.25
0.25
\displaystyle\begin{aligned} g_{\text{policy}}&=\mathbb{E}_{\tau}\left[\nabla_{\theta}\sum_{t=0}^{T-1}\log\pi_{\theta}(a_{t}|s_{t})G_{t}\right]\\
&=\nabla_{\theta}\log\pi_{\theta}(a_{0}|s_{0})G_{0}\\
&=[0.75,-0.25,-0.25,-0.25]\end{aligned}
(
∇
θ
log
⁡
softmax
​
(
θ
)
j
)
i
=
{
(
1
−
exp
⁡
(
l
j
)
∑
j
exp
⁡
(
l
j
)
)
if
i
=
j
−
exp
⁡
(
l
j
)
∑
j
exp
⁡
(
l
j
)
otherwise
subscript
subscript
∇
𝜃
softmax
subscript
𝜃
𝑗
𝑖
cases
1
subscript
𝑙
𝑗
subscript
𝑗
subscript
𝑙
𝑗
if
i
=
j
subscript
𝑙
𝑗
subscript
𝑗
subscript
𝑙
𝑗
otherwise
\displaystyle(\nabla_{\theta}\log\text{softmax}(\theta)_{j})_{i}=\begin{cases}(1-\frac{\exp(l_{j})}{\sum_{j}\exp(l_{j})})&\text{if $i=j$}\\
\frac{-\exp(l_{j})}{\sum_{j}\exp(l_{j})}&\text{otherwise}\end{cases}
Now suppose
a
2
subscript
𝑎
2
a_{2}
is invalid for state
s
0
subscript
𝑠
0
s_{0}
, and the only valid actions are
a
0
,
a
1
,
a
3
subscript
𝑎
0
subscript
𝑎
1
subscript
𝑎
3
a_{0},a_{1},a_{3}
. Invalid action masking helps to avoid sampling invalid actions by “masking out” the logits corresponding to the invalid actions. This is usually accomplished by replacing the logits of the actions to be masked by a large negative number
M
𝑀
M
(e.g.
M
=
−
1
×
10
8
𝑀
1
superscript
10
8
M=-1\times 10^{8}
). Let us use
m
​
a
​
s
​
k
:
ℝ
→
ℝ
:
𝑚
𝑎
𝑠
𝑘
→
ℝ
ℝ
mask:\mathbb{R}\rightarrow\mathbb{R}
to denote this masking process, and we can calculate the re-normalized probability distribution
π
θ
′
(
⋅
|
s
0
)
\pi^{\prime}_{\theta}(\cdot|s_{0})
as the following:
π
θ
′
(
⋅
|
s
0
)
=
softmax
(
m
a
s
k
(
[
l
0
,
l
1
,
l
2
,
l
3
]
)
)
\displaystyle\pi^{\prime}_{\theta}(\cdot|s_{0})=\text{softmax}(mask([l_{0},l_{1},l_{2},l_{3}]))
(2)
=
softmax
​
(
[
l
0
,
l
1
,
M
,
l
3
]
)
absent
softmax
subscript
𝑙
0
subscript
𝑙
1
𝑀
subscript
𝑙
3
\displaystyle=\text{softmax}([l_{0},l_{1},M,l_{3}])
(3)
=
[
π
θ
′
​
(
a
0
|
s
0
)
,
π
θ
′
​
(
a
1
|
s
0
)
,
ϵ
,
π
θ
′
​
(
a
3
|
s
0
)
]
absent
subscript
superscript
𝜋
′
𝜃
conditional
subscript
𝑎
0
subscript
𝑠
0
subscript
superscript
𝜋
′
𝜃
conditional
subscript
𝑎
1
subscript
𝑠
0
italic-ϵ
subscript
superscript
𝜋
′
𝜃
conditional
subscript
𝑎
3
subscript
𝑠
0
\displaystyle=[\pi^{\prime}_{\theta}(a_{0}|s_{0}),\pi^{\prime}_{\theta}(a_{1}|s_{0}),\epsilon,\pi^{\prime}_{\theta}(a_{3}|s_{0})]
(4)
=
[
0.33
,
0.33
,
0.0000
,
0.33
]
absent
0.33
0.33
0.0000
0.33
\displaystyle=[0.33,0.33,0.0000,0.33]
where
ϵ
italic-ϵ
\epsilon
is the resulting probability of the masked invalid action, which should be a small number. If
M
𝑀
M
is chosen to be sufficiently negative, the probability of choosing the masked invalid action
a
2
subscript
𝑎
2
a_{2}
will be virtually zero. After finishing the episode, the policy is updated according to the following gradient, which we refer to as the
invalid action policy gradient
.
g
invalid action policy
subscript
𝑔
invalid action policy
\displaystyle g_{\text{invalid action policy}}
=
𝔼
τ
​
[
∇
θ
​
∑
t
=
0
T
−
1
log
⁡
π
θ
′
​
(
a
t
|
s
t
)
​
G
t
]
absent
subscript
𝔼
𝜏
delimited-[]
subscript
∇
𝜃
superscript
subscript
𝑡
0
𝑇
1
subscript
superscript
𝜋
′
𝜃
conditional
subscript
𝑎
𝑡
subscript
𝑠
𝑡
subscript
𝐺
𝑡
\displaystyle=\mathbb{E}_{\tau}\left[\nabla_{\theta}\sum_{t=0}^{T-1}\log\pi^{\prime}_{\theta}(a_{t}|s_{t})G_{t}\right]
(5)
=
∇
θ
log
⁡
π
θ
′
​
(
a
0
|
s
0
)
​
G
0
absent
subscript
∇
𝜃
subscript
superscript
𝜋
′
𝜃
conditional
subscript
𝑎
0
subscript
𝑠
0
subscript
𝐺
0
\displaystyle=\nabla_{\theta}\log\pi^{\prime}_{\theta}(a_{0}|s_{0})G_{0}
(6)
=
[
0.67
,
−
0.33
,
0.0000
,
−
0.33
]
absent
0.67
0.33
0.0000
0.33
\displaystyle=[0.67,-0.33,0.0000,-0.33]
This example highlights that invalid action masking appears to do more than just “renormalizing the probability distribution”; it in fact makes the gradient corresponding to the logits of the invalid action to zero.
Masking Still Produces a Valid Policy Gradient
The action selection process is affected by a process that seems external to
π
θ
subscript
𝜋
𝜃
\pi_{\theta}
that calculates the mask. It is therefore natural to wonder how does the policy gradient theorem (
?
) apply.
As a matter of fact, our analysis shows that the process of invalid action masking can be considered as a state-dependent differentiable function applied for the calculation of
π
θ
′
subscript
superscript
𝜋
′
𝜃
\pi^{\prime}_{\theta}
, and therefore
g
invalid action policy
subscript
𝑔
invalid action policy
g_{\text{invalid action policy}}
can be considered as a policy gradient update for
π
θ
′
subscript
superscript
𝜋
′
𝜃
\pi^{\prime}_{\theta}
.
Proposition 1
.
g
invalid action policy
subscript
𝑔
invalid action policy
g_{\text{invalid action policy}}
is the policy gradient of policy
π
θ
′
subscript
superscript
𝜋
′
𝜃
\pi^{\prime}_{\theta}
.
Proof.
Let
s
∈
S
𝑠
𝑆
s\in S
to be arbitrary and consider the process of invalid action masking as a differentiable function
m
​
a
​
s
​
k
𝑚
𝑎
𝑠
𝑘
mask
to be applied to the logits
l
​
(
s
)
𝑙
𝑠
l(s)
outputted by policy
π
θ
subscript
𝜋
𝜃
\pi_{\theta}
given state
s
𝑠
s
. Then we have:
π
θ
′
(
⋅
|
s
)
\displaystyle\pi^{\prime}_{\theta}(\cdot|s)
=
softmax
​
(
m
​
a
​
s
​
k
​
(
l
​
(
s
)
)
)
absent
softmax
𝑚
𝑎
𝑠
𝑘
𝑙
𝑠
\displaystyle=\text{softmax}(mask(l(s)))
m
​
a
​
s
​
k
​
(
l
​
(
s
)
)
i
𝑚
𝑎
𝑠
𝑘
subscript
𝑙
𝑠
𝑖
\displaystyle mask(l(s))_{i}
=
{
l
i
if
a
i
is valid in
s
M
otherwise
absent
cases
subscript
𝑙
𝑖
if
a
i
is valid in
s
𝑀
otherwise
\displaystyle=\begin{cases}l_{i}&\text{if $a_{i}$ is valid in $s$}\\
M&\text{otherwise}\end{cases}
Clearly,
m
​
a
​
s
​
k
𝑚
𝑎
𝑠
𝑘
mask
is either an identity function or a constant function for elements in the logits. Since these two kinds of functions are differentiable,
π
θ
′
subscript
superscript
𝜋
′
𝜃
\pi^{\prime}_{\theta}
is differentiable to its parameters
θ
𝜃
\theta
. That is,
∂
π
θ
′
​
(
a
|
s
)
∂
θ
subscript
superscript
𝜋
′
𝜃
conditional
𝑎
𝑠
𝜃
\frac{\partial\pi^{\prime}_{\theta}(a|s)}{\partial\theta}
exists for all
a
∈
A
,
s
∈
S
formulae-sequence
𝑎
𝐴
𝑠
𝑆
a\in A,s\in S
, which satisfies the assumption of policy gradient theorem (
?
). Hence,
g
invalid action policy
subscript
𝑔
invalid action policy
g_{\text{invalid action policy}}
is the policy gradient of policy
π
θ
′
subscript
superscript
𝜋
′
𝜃
\pi^{\prime}_{\theta}
.
∎
Note that
m
​
a
​
s
​
k
𝑚
𝑎
𝑠
𝑘
mask
is
not
a piece-wise linear function. If we plot
m
​
a
​
s
​
k
𝑚
𝑎
𝑠
𝑘
mask
, it is either an identity function or a constant function, depending on the state
s
𝑠
s
, going from
−
∞
-\infty
to
+
∞
+\infty
. We therefore call
m
​
a
​
s
​
k
𝑚
𝑎
𝑠
𝑘
mask
a state-dependent differentiable function. That is, given a vector
x
𝑥
x
and two states
s
,
s
′
𝑠
superscript
𝑠
′
s,s^{\prime}
with different number of invalid actions available in these states,
m
​
a
​
s
​
k
​
(
s
,
x
)
≠
m
​
a
​
s
​
k
​
(
s
′
,
x
)
𝑚
𝑎
𝑠
𝑘
𝑠
𝑥
𝑚
𝑎
𝑠
𝑘
superscript
𝑠
′
𝑥
mask(s,x)\neq mask(s^{\prime},x)
.
Table 1:
Observation features and action components.
Observation Features
Planes
Description
Hit Points
5
0, 1, 2, 3,
≥
4
absent
4
\geq 4
Resources
5
0, 1, 2, 3,
≥
4
absent
4
\geq 4
Owner
3
player 1, -, player 2
Unit Types
8
-, resource, base, barrack, worker, light, heavy, ranged
Current Action
6
-, move, harvest, return, produce, attack
Action Components
Range
Description
Source Unit
[
0
,
h
×
w
−
1
]
0
ℎ
𝑤
1
[0,h\times w-1]
the location of the unit selected to perform an action
Action Type
[
0
,
5
]
0
5
[0,5]
NOOP, move, harvest, return, produce, attack
Move Parameter
[
0
,
3
]
0
3
[0,3]
north, east, south, west
Harvest Parameter
[
0
,
3
]
0
3
[0,3]
north, east, south, west
Return Parameter
[
0
,
3
]
0
3
[0,3]
north, east, south, west
Produce Direction Parameter
[
0
,
3
]
0
3
[0,3]
north, east, south, west
Produce Type Parameter
[
0
,
6
]
0
6
[0,6]
resource, base, barrack, worker, light, heavy, ranged
Attack Target Unit
[
0
,
h
×
w
−
1
]
0
ℎ
𝑤
1
[0,h\times w-1]
the location of unit that will be attacked
(a)
4
×
4
4
4
4\times 4
Map
(b)
10
×
10
10
10
10\times 10
Map
(c)
4
×
4
4
4
4\times 4
Map
(d)
10
×
10
10
10
10\times 10
Map
Figure 2:
The first two figures show the episodic return over the time steps, and the remaining two show the Kullback–Leibler (KL) divergence between the target and current policy of PPO over the time steps. The shaded area represents one standard deviation of the data over 4 random seeds. Curves are exponentially smoothed with a weight of 0.9 for readability.
Experimental Setup
In the remainder of this paper, we provide a series of empirical results showing the practical implications of invalid action masking.
Evaluation Environment
We use
μ
𝜇
\mu
RTS
2
2
2
https://github.com/santiontanon/microrts
as our testbed, which is a minimalistic RTS game maintaining the core features that make RTS games challenging from an AI point of view: simultaneous and durative actions, large branching factors, and real-time decision-making. A screenshot of the game can be found in Figure
1
.
It is the perfect testbed for our experiments because the action space in
μ
𝜇
\mu
RTS grows combinatorially and so does the number of invalid actions that could be generated by the DRL agent.
We now present the technical details of the environment for our experiments.
•
Observation Space.
Given a map of size
h
×
w
ℎ
𝑤
h\times w
, the observation is a tensor of shape
(
h
,
w
,
n
f
)
ℎ
𝑤
subscript
𝑛
𝑓
(h,w,n_{f})
, where
n
f
subscript
𝑛
𝑓
n_{f}
is a number of feature planes that have binary values. The observation space used in this paper uses 27 feature planes as shown in Table
1
, similar to previous work in
μ
𝜇
\mu
RTS (
?
;
?
;
?
). A feature plane can be thought of as a concatenation of multiple one-hot encoded features. As an example, if there is a worker with hit points equal to 1, not carrying any resources, the owner being Player 1, and currently not executing any actions, then the one-hot encoding features will look like the following:
[
0
,
1
,
0
,
0
,
0
]
,
[
1
,
0
,
0
,
0
,
0
]
,
[
1
,
0
,
0
]
,
0
1
0
0
0
1
0
0
0
0
1
0
0
\displaystyle[0,1,0,0,0],[1,0,0,0,0],[1,0,0],
[
0
,
0
,
0
,
0
,
1
,
0
,
0
,
0
]
,
[
1
,
0
,
0
,
0
,
0
,
0
]
0
0
0
0
1
0
0
0
1
0
0
0
0
0
\displaystyle[0,0,0,0,1,0,0,0],[1,0,0,0,0,0]
The 27 values of each feature plane for the position in the map of such worker will thus be the concatenation of the arrays above.
•
Action Space.
Given a map of size
h
×
w
ℎ
𝑤
h\times w
, the action is an 8-dimensional vector of discrete values as specified in Table
1
. The action space is designed similar to the action space formulation by Hausknecht, et al., (
?
). The first component of the action vector represents the unit in the map to issue actions to, the second is the action type, and the rest of the components represent the different parameters different action types can take. Depending on which action type is selected, the game engine will use the corresponding parameters to execute the action.
•
Rewards.
We are evaluating our agents on the simple task of harvesting resources as fast as they can for Player 1 who controls units at the top left of the map. A
+
1
1
+1
reward is given when a worker harvests a resource, and another
+
1
1
+1
is received once the worker returns the resource to a base.
•
Termination Condition.
We set the maximum game length to be 200 time steps, but the game could be terminated earlier if all the resources in the map are harvested first.
Notice that the space of invalid actions becomes significantly larger in larger maps. This is because the range of the first and last discrete values in the action space, corresponding to
Source Unit
and
Attack Target Unit
selection, grows linearly with the size of the map. To illustrate, in our experiments, there are usually only two units that can be selected as the
Source Unit
(the base and the worker). Although it is possible to produce more units or buildings to be selected, the production behavior has no contribution to reward and therefore is generally not learned by the agent. Note the range of
Source Unit
is
4
×
4
=
16
4
4
16
4\times 4=16
and
24
×
24
=
576
24
24
576
24\times 24=576
, in maps of size
4
×
4
4
4
4\times 4
and
24
×
24
24
24
24\times 24
, respectively. Selecting a valid
Source Unit
at random has a probability of
2
/
16
=
0.125
2
16
0.125
2/16=0.125
in the
4
×
4
4
4
4\times 4
map and
2
/
576
=
0.0034
2
576
0.0034
2/576=0.0034
in the
24
×
24
24
24
24\times 24
map. With such action space, we can examine the scalability of invalid action masking.
Table 2:
Results averaged over 4 random seeds. The symbol “-” means “not applicable”. Higher is better for
r
episode
subscript
𝑟
episode
r_{\text{episode}}
and lower is better for
a
null
subscript
𝑎
null
a_{\text{null}}
,
a
busy
subscript
𝑎
busy
a_{\text{busy}}
,
a
owner
subscript
𝑎
owner
a_{\text{owner}}
,
t
solve
subscript
𝑡
solve
t_{\text{solve}}
, and
t
first
subscript
𝑡
first
t_{\text{first}}
.
Strategies
Map size
r
invalid
subscript
𝑟
invalid
r_{\text{invalid}}
r
episode
subscript
𝑟
episode
r_{\text{episode}}
a
null
subscript
𝑎
null
a_{\text{null}}
a
busy
subscript
𝑎
busy
a_{\text{busy}}
a
owner
subscript
𝑎
owner
a_{\text{owner}}
t
solve
subscript
𝑡
solve
t_{\text{solve}}
t
first
subscript
𝑡
first
t_{\text{first}}
Invalid action penalty
4
×
4
4
4
4\times 4
-1.00
0.00
0.00
0.00
0.00
-
0.53%
-0.10
30.00
0.02
0.00
0.00
50.94%
0.52%
-0.01
40.00
0.02
0.00
0.00
14.32%
0.51%
0.00
30.25
2.17
0.22
2.70
36.00%
0.60%
10
×
10
10
10
10\times 10
-1.00
0.00
0.00
0.00
0.00
-
3.43%
-0.10
0.00
0.00
0.00
0.00
-
2.18%
-0.01
0.50
0.00
0.00
0.00
-
1.57%
0.00
0.25
90.10
0.00
102.95
-
3.41%
16
×
16
16
16
16\times 16
-1.00
0.25
0.00
0.00
0.00
-
0.44%
-0.10
0.75
0.00
0.00
0.00
-
0.44%
-0.01
1.00
0.02
0.00
0.00
-
0.44%
0.00
1.00
184.68
0.00
2.53
-
0.40%
24
×
24
24
24
24\times 24
-1.00
0.00
49.72
0.00
0.02
-
1.40%
-0.10
0.25
0.00
0.00
0.00
-
1.40%
-0.01
0.50
0.00
0.00
0.00
-
1.92%
0.00
0.50
197.68
0.00
0.90
-
1.83%
Invalid action masking
04x04
-
40.00
-
-
-
8.67%
0.07%
10x10
-
40.00
-
-
-
11.13%
0.05%
16x16
-
40.00
-
-
-
11.47%
0.08%
24x24
-
40.00
-
-
-
18.38%
0.07%
Masking removed
04x04
-
33.53
63.57
0.00
17.57
76.42%
-
10x10
-
25.93
128.76
0.00
7.75
94.15%
-
16x16
-
17.32
165.12
0.00
0.52
-
-
24x24
-
17.37
150.06
0.00
0.94
-
-
Naive invalid action
4
×
4
4
4
4\times 4
-
59.61
-
-
-
11.74%
0.07%
masking
10
×
10
10
10
10\times 10
-
40.00
-
-
-
13.97%
0.05%
16
×
16
16
16
16\times 16
-
40.00
-
-
-
30.59%
0.10%
24
×
24
24
24
24\times 24
-
38.50
-
-
-
49.14%
0.07%
Training Algorithm
We use Proximal Policy Optimization (
?
) as the DRL algorithm to train our agents.
Strategies to Handle Invalid Actions
To examine the empirical importance of invalid action masking, we compare the following four strategies to handle invalid actions.
1.
Invalid action penalty.
Every time the agent issues an invalid action, the game environment adds a non-positive reward
r
invalid
≤
0
subscript
𝑟
invalid
0
r_{\text{invalid}}\leq 0
to the reward produced by the current time step. This technique is standard in previous work (
?
). We experiment with
r
invalid
∈
{
0
,
−
0.01
,
−
0.1
,
−
1
}
subscript
𝑟
invalid
0
0.01
0.1
1
r_{\text{invalid}}\in\{0,-0.01,-0.1,-1\}
, respectively, to study the effect of the different scales on the negative reward.
2.
Invalid action masking.
At each time step
t
𝑡
t
, the agent receives a mask on the
Source Unit
and
Attack Target Unit
features such that only valid units can be selected and targeted. Note that in our experiments, invalid actions still could be sampled because the agent could still select incorrect parameters for the current action type. We didn’t provide a feature-complete invalid action mask for simplicity, as the mask on
Source Unit
and
Attack Target Unit
already significantly reduce the action space.
3.
Naive invalid action masking.
At each time step
t
𝑡
t
, the agent receives the same mask on the
Source Unit
and
Attack Target Unit
as described for invalid action masking. The action shall still be sampled according to the re-normalized probability calculated in Equation
4
, which ensures no invalid actions could be sampled, but the gradient is updated according to the probability calculated in Equation
1
. We call this implementation
naive invalid action masking
because its gradient does not replace the gradient of the logits corresponds to invalid actions with zero.
4.
Masking removed.
At each time step
t
𝑡
t
, the agent receives the same mask on the
Source Unit
and
Attack Target Unit
as described for invalid action masking, and trains in the same way as the agent trained under invalid action masking. However, we then evaluate the agent without providing the mask. In other words, in this scenario, we evaluate what happens if we train with a mask, but then perform without it.
We evaluate the agent’s performance in maps of sizes
4
×
4
4
4
4\times 4
,
10
×
10
10
10
10\times 10
,
16
×
16
16
16
16\times 16
, and
24
×
24
24
24
24\times 24
. All maps have one base and one worker for each player, and each worker is located near the resources.
Evaluation Metrics
We used the following metrics to measure the performance of the agents in our experiments:
r
episode
subscript
𝑟
episode
r_{\text{episode}}
is the average episodic return over the last 10 episodes.
a
null
subscript
𝑎
null
a_{\text{null}}
is the average number of actions that select a
Source Unit
that is not valid over the last 10 episodes.
a
busy
subscript
𝑎
busy
a_{\text{busy}}
is the average number of actions that select a
Source Unit
that is already busy executing other actions over the last 10 episodes.
a
owner
subscript
𝑎
owner
a_{\text{owner}}
is the average number of actions that select a
Source Unit
that does not belong to Player 1 over the last 10 episodes.
t
solve
subscript
𝑡
solve
t_{\text{solve}}
is the percentage of total training time steps that it takes for the agents’ moving average episodic return of the last 10 episodes to exceed 40.
t
first
subscript
𝑡
first
t_{\text{first}}
is the percentage of the total training time step that it takes for the agent to receive the first positive reward.
Evaluation Results
We report the results in Figure
2
and in Table
2
. Here we present a list of important observations:
Invalid action masking scales well.
Invalid action masking is shown to scale well as the number of invalid actions increases;
t
solve
subscript
𝑡
solve
t_{\text{solve}}
is roughly 12% and very similar across different map sizes. In addition, the
t
first
subscript
𝑡
first
t_{\text{first}}
for invalid action masking is not only the lowest across all experiments (only taking about
0.05
−
0.08
%
0.05
percent
0.08
0.05-0.08\%
of the total time steps), but also consistent against different map sizes. This would mean the agent was able to find the first reward very quickly regardless of the map sizes.
Invalid action penalty does not scale.
Invalid action penalty is able to achieve good results in
4
×
4
4
4
4\times 4
maps, but it does not scale to larger maps. As the space of invalid action gets larger, sometimes it struggles to even find the very first reward. E.g. in the
10
×
10
10
10
10\times 10
map, agents trained with invalid action penalty with
r
invalid
=
−
0.01
subscript
𝑟
invalid
0.01
r_{\text{invalid}}=-0.01
spent 3.43% of the entire training time just discovering the first reward, while agents trained with invalid action masking take roughly 0.06% of the time in all maps. In addition, the hyper-parameter
r
invalid
subscript
𝑟
invalid
r_{\text{invalid}}
can be difficult to tune. Although having a negative
r
invalid
subscript
𝑟
invalid
r_{\text{invalid}}
did encourage the agents not to execute any invalid actions (e.g.
a
null
subscript
𝑎
null
a_{\text{null}}
,
a
busy
subscript
𝑎
busy
a_{\text{busy}}
,
a
owner
subscript
𝑎
owner
a_{\text{owner}}
are usually very close to zero for these agents), setting
r
invalid
=
−
1
subscript
𝑟
invalid
1
r_{\text{invalid}}=-1
seems to have an adverse effect of discouraging exploration by the agent, therefore achieving consistently the worst performance across maps.
KL divergence explodes for naive invalid action masking.
According to Table
2
, the
r
episode
subscript
𝑟
episode
r_{\text{episode}}
of naive invalid action masking is the best across almost
all maps. In the
4
×
4
4
4
4\times 4
map, the agent trained with naive invalid action masking even learns to travel to the other side of the map to harvest additional resources. However, naive invalid action masking has two main issues: 1) As shown in the second row of Figure
3
, the average Kullback–Leibler (KL) divergence (
?
) between the target and current policy of PPO for naive invalid action masking is significantly higher than that of any other experiments. Since the policy changes so drastically between policy updates, the performance of naive invalid action masking might suffer when dealing with more challenging tasks. 2) As shown in Table
2
, the
t
solve
subscript
𝑡
solve
t_{\text{solve}}
of naive invalid action masking is more volatile and sensitive to the map sizes. In the
24
×
24
24
24
24\times 24
map, for example, the agents trained with naive invalid action masking take 49.14% of the entire training time to converge. In comparison, agents trained with invalid action masking exhibit a consistent
t
solve
≈
12
%
subscript
𝑡
solve
percent
12
t_{\text{solve}}\approx 12\%
in all maps.
Masking removed still behaves to some extent.
As shown in Figures
3d
, masking removed is still able to perform well to a certain degree. As the map size gets larger, its performance degrades and starts to execute more invalid actions by, most prominently, selecting an invalid
Source Unit
. Nevertheless, its performance is significantly better than that of the agents trained with invalid action penalty even though they are evaluated without the use of invalid action masking. This shows that the agents trained with invalid action masking can, to some extent, still produce useful behavior when the invalid action masking can no longer be provided.
Related Work
There have been other approaches to deal with invalid actions. Dulac-Arnold, Evans, et al. (
?
) suggest embedding discrete action spaces into a continuous action space, using nearest-neighbor methods to locate the nearest valid actions. In the field of games with natural language, others propose to train an Action Elimination Network (AEN) (
?
) to reduce the action set.
The purpose of avoiding executing invalid actions arguably is to boost exploration efficiency. Some less related work achieves this purpose by reducing the full discrete action space to a simpler action space. Kanervisto, et al. (
?
) describes this kind of work as “action space shaping”, which typically involves 1) action removals (e.g. Minecraft RL environment removes non-useful actions such as “sneak” (
?
)), and 2) discretization of continuous action space (e.g. the famous CartPole-v0 environment discretize the continuous forces to be applied to the cart (
?
)). Although a well-shaped action space could help the agent efficiently explore and learn a useful policy, action space shaping is shown to be potentially difficult to tune and sometimes detrimental in helping the agent solve the desired tasks (
?
).
Lastly, Kanervisto, et al. (
?
) and Ye, et al. (
?
) provide ablation studies to show invalid action masking could be important to the performance of agents, but they do not study the empirical effect of invalid action masking as the space of invalid action grows, which is addressed in this paper.
Conclusions
In this paper, we examined the technique of invalid action masking, which is a technique commonly implemented in policy gradient algorithms to avoid executing invalid actions. Our work shows that: 1) the gradient produced by invalid action masking is a valid policy gradient, 2) it works by applying a
state-dependent differentiable function
during the calculation of action probability distribution, 3) invalid action masking empirically scales well as the space of invalid action gets larger; in comparison, the common technique of giving a negative reward when an invalid action is issued fails to scale, sometimes struggling to find even the first reward in our environment, 4) the agent trained with invalid action masking was still able to produce useful behaviors with masking removed.
Given the clear effectiveness of invalid action masking demonstrated in this paper, we believe the community would benefit from wider adoption of this technique in practice. Invalid action masking empowers the agents to learn more efficiently, and we ultimately hope that it will accelerate research in applying DRL to games with large and complex discrete action spaces.
References
[Berner et al
.
2019]
Berner, C.; Brockman, G.; Chan, B.; Cheung, V.; Debiak, P.; Dennison, C.;
Farhi, D.; Fischer, Q.; Hashme, S.; Hesse, C.; Józefowicz, R.; Gray, S.;
Olsson, C.; Pachocki, J. W.; Petrov, M.; de Oliveira Pinto, H. P.; Raiman,
J.; Salimans, T.; Schlatter, J.; Schneider, J.; Sidor, S.; Sutskever, I.;
Tang, J.; Wolski, F.; and Zhang, S.
2019.
Dota 2 with large scale deep reinforcement learning.
ArXiv preprint
abs/1912.06680.
[Brockman et al
.
2016]
Brockman, G.; Cheung, V.; Pettersson, L.; Schneider, J.; Schulman, J.; Tang,
J.; and Zaremba, W.
2016.
Openai gym.
ArXiv preprint
abs/1606.01540.
[Dhariwal et al
.
2017]
Dhariwal, P.; Hesse, C.; Klimov, O.; Nichol, A.; Plappert, M.; Radford, A.;
Schulman, J.; Sidor, S.; Wu, Y.; and Zhokhov, P.
2017.
Openai baselines.
https://github.com/openai/baselines
.
[Dietterich 2000]
Dietterich, T. G.
2000.
Hierarchical reinforcement learning with the maxq value function
decomposition.
Journal of artificial intelligence research
13:227–303.
[Dulac-Arnold et al
.
2015]
Dulac-Arnold, G.; Evans, R.; van Hasselt, H.; Sunehag, P.; Lillicrap, T.; Hunt,
J.; Mann, T.; Weber, T.; Degris, T.; and Coppin, B.
2015.
Deep reinforcement learning in large discrete action spaces.
ArXiv preprint
abs/1512.07679.
[Engstrom et al
.
2020]
Engstrom, L.; Ilyas, A.; Santurkar, S.; Tsipras, D.; Janoos, F.; Rudolph, L.;
and Madry, A.
2020.
Implementation matters in deep RL: A case study on PPO and
TRPO.
In
8th International Conference on Learning Representations,
ICLR 2020, Addis Ababa, Ethiopia, April 26-30, 2020
.
OpenReview.net.
[Hausknecht and
Stone 2016]
Hausknecht, M. J., and Stone, P.
2016.
Deep reinforcement learning in parameterized action space.
In Bengio, Y., and LeCun, Y., eds.,
4th International Conference
on Learning Representations, ICLR 2016, San Juan, Puerto Rico, May 2-4,
2016, Conference Track Proceedings
.
[Huang and
Ontañón 2019]
Huang, S., and Ontañón, S.
2019.
Comparing observation and action representations for deep
reinforcement learning in
μ
𝜇
\mu
rts.
[Johnson et al
.
2016]
Johnson, M.; Hofmann, K.; Hutton, T.; and Bignell, D.
2016.
The malmo platform for artificial intelligence experimentation.
In Kambhampati, S., ed.,
Proceedings of the Twenty-Fifth
International Joint Conference on Artificial Intelligence, IJCAI 2016, New
York, NY, USA, 9-15 July 2016
, 4246–4247.
IJCAI/AAAI Press.
[Kanervisto, Scheller, and
Hautamäki 2020]
Kanervisto, A.; Scheller, C.; and Hautamäki, V.
2020.
Action space shaping in deep reinforcement learning.
ArXiv preprint
abs/2004.00980.
[Kingma and Ba 2015]
Kingma, D. P., and Ba, J.
2015.
Adam: A method for stochastic optimization.
In Bengio, Y., and LeCun, Y., eds.,
3rd International Conference
on Learning Representations, ICLR 2015, San Diego, CA, USA, May 7-9, 2015,
Conference Track Proceedings
.
[Kullback and
Leibler 1951]
Kullback, S., and Leibler, R. A.
1951.
On information and sufficiency.
The annals of mathematical statistics
22(1):79–86.
[Nair and Hinton 2010]
Nair, V., and Hinton, G. E.
2010.
Rectified linear units improve restricted boltzmann machines.
In Fürnkranz, J., and Joachims, T., eds.,
Proceedings of
the 27th International Conference on Machine Learning (ICML-10), June 21-24,
2010, Haifa, Israel
, 807–814.
Omnipress.
[Ranzato et al
.
2007]
Ranzato, M.; Huang, F. J.; Boureau, Y.-L.; and LeCun, Y.
2007.
Unsupervised learning of invariant feature hierarchies with
applications to object recognition.
In
2007 IEEE Conference on Computer Vision and Pattern
Recognition
, 1–8.
[Schulman et al
.
2016]
Schulman, J.; Moritz, P.; Levine, S.; Jordan, M. I.; and Abbeel, P.
2016.
High-dimensional continuous control using generalized advantage
estimation.
In Bengio, Y., and LeCun, Y., eds.,
4th International Conference
on Learning Representations, ICLR 2016, San Juan, Puerto Rico, May 2-4,
2016, Conference Track Proceedings
.
[Schulman et al
.
2017]
Schulman, J.; Wolski, F.; Dhariwal, P.; Radford, A.; and Klimov, O.
2017.
Proximal policy optimization algorithms.
ArXiv preprint
abs/1707.06347.
[Stanescu et al
.
2016]
Stanescu, M.; Barriga, N. A.; Hess, A.; and Buro, M.
2016.
Evaluating real-time strategy game states using convolutional neural
networks.
[Sutton and
Barto 2018]
Sutton, R. S., and Barto, A. G.
2018.
Reinforcement learning: An introduction
.
MIT press.
[Sutton et al
.
2000]
Sutton, R. S.; McAllester, D. A.; Singh, S. P.; and Mansour, Y.
2000.
Policy gradient methods for reinforcement learning with function
approximation.
In
Advances in neural information processing systems
,
1057–1063.
[Vinyals et al
.
2017]
Vinyals, O.; Ewalds, T.; Bartunov, S.; Georgiev, P.; Vezhnevets, A. S.; Yeo,
M.; Makhzani, A.; Küttler, H.; Agapiou, J.; Schrittwieser, J.; et al.
2017.
Starcraft ii: A new challenge for reinforcement learning.
ArXiv preprint
abs/1708.04782.
[Vinyals et al
.
2019]
Vinyals, O.; Babuschkin, I.; Czarnecki, W. M.; Mathieu, M.; Dudzik, A.; Chung,
J.; Choi, D. H.; Powell, R.; Ewalds, T.; Georgiev, P.; et al.
2019.
Grandmaster level in starcraft ii using multi-agent reinforcement
learning.
Nature
575(7782):350–354.
[Yang and
Ontañón 2018]
Yang, Z., and Ontañón, S.
2018.
Learning map-independent evaluation functions for real-time strategy
games.
2018 IEEE Conference on Computational Intelligence and Games
(CIG)
1–7.
[Ye et al
.
2020]
Ye, D.; Liu, Z.; Sun, M.; Shi, B.; Zhao, P.; Wu, H.; Yu, H.; Yang, S.; Wu, X.;
Guo, Q.; Chen, Q.; Yin, Y.; Zhang, H.; Shi, T.; Wang, L.; Fu, Q.; Yang, W.;
and Huang, L.
2020.
Mastering complex control in MOBA games with deep reinforcement
learning.
In
The Thirty-Fourth AAAI Conference on Artificial
Intelligence, AAAI 2020, The Thirty-Second Innovative Applications of
Artificial Intelligence Conference, IAAI 2020, The Tenth AAAI Symposium
on Educational Advances in Artificial Intelligence, EAAI 2020, New York,
NY, USA, February 7-12, 2020
, 6672–6679.
AAAI Press.
[Zahavy et al
.
2018]
Zahavy, T.; Haroush, M.; Merlis, N.; Mankowitz, D. J.; and Mannor, S.
2018.
Learn what not to learn: Action elimination with deep reinforcement
learning.
In Bengio, S.; Wallach, H. M.; Larochelle, H.; Grauman, K.;
Cesa-Bianchi, N.; and Garnett, R., eds.,
Advances in Neural
Information Processing Systems 31: Annual Conference on Neural Information
Processing Systems 2018, NeurIPS 2018, December 3-8, 2018, Montréal,
Canada
, 3566–3577.
Appendices
Details on the Training Algorithm Proximal Policy Optimization
The DRL algorithm that we use to train the agent is Proximal Policy Optimization (PPO) (
?
), one of the state of the art algorithms available. There are two important details regarding our PPO implementation that warrants explanation, as those details are not elaborated in the original paper. The first detail concerns how to generate an action in the
MultiDiscrete
action space as defined in the OpenAI Gym environment (
?
) of gym-microrts (
?
), while the second detail is about the various code-level optimizations utilized to augment performance. As pointed out by Engstrom, Ilyas, et al. (
?
), such code-level optimizations could be critical to the performance of PPO.
Multi Discrete Action Generation
To perform an action
a
t
subscript
𝑎
𝑡
a_{t}
in
μ
𝜇
\mu
RTS, according to Table
1
, we have to select a Source Unit, Action Type, and its corresponding action parameters. So in total, there are
h
​
w
×
6
×
4
×
4
×
4
×
4
×
6
×
h
​
w
=
9216
​
(
h
​
w
)
2
ℎ
𝑤
6
4
4
4
4
6
ℎ
𝑤
9216
superscript
ℎ
𝑤
2
hw\times 6\times 4\times 4\times 4\times 4\times 6\times hw=9216(hw)^{2}
number of possible discrete actions (including invalid ones), which grows exponentially as we increase the map size. If we apply the PPO directly to this discrete action space, it would be computationally expensive to generate the distribution for
9216
​
(
h
​
w
)
2
9216
superscript
ℎ
𝑤
2
9216(hw)^{2}
possible actions. To simplify this combinatorial action space,
openai/baselines
(
?
) library proposes an idea to consider this discrete action to be composed from some smaller
independent
discrete actions. Namely,
a
t
subscript
𝑎
𝑡
a_{t}
is composed of smaller actions
a
t
Source Unit
,
a
t
Action Type
,
a
t
Move Parameter
,
a
t
Harvest Parameter
,
superscript
subscript
𝑎
𝑡
Source Unit
superscript
subscript
𝑎
𝑡
Action Type
superscript
subscript
𝑎
𝑡
Move Parameter
superscript
subscript
𝑎
𝑡
Harvest Parameter
\displaystyle a_{t}^{\text{Source Unit}},a_{t}^{\text{Action Type}},a_{t}^{\text{Move Parameter}},a_{t}^{\text{Harvest Parameter}},
a
t
Return Parameter
,
a
t
Produce Direction Parameter
,
a
t
Produce Type Parameter
,
a
t
Attack Target Unit
superscript
subscript
𝑎
𝑡
Return Parameter
superscript
subscript
𝑎
𝑡
Produce Direction Parameter
superscript
subscript
𝑎
𝑡
Produce Type Parameter
superscript
subscript
𝑎
𝑡
Attack Target Unit
\displaystyle a_{t}^{\text{Return Parameter}},a_{t}^{\text{Produce Direction Parameter}},a_{t}^{\text{Produce Type Parameter}},a_{t}^{\text{Attack Target Unit}}
And the policy gradient is updated in the following way (without considering the PPO’s clipping for simplicity)
∑
t
=
0
T
−
1
∇
θ
log
⁡
π
θ
​
(
a
t
|
s
t
)
​
G
t
=
∑
t
=
0
T
−
1
∇
θ
(
∑
d
∈
D
log
⁡
π
θ
​
(
a
t
d
|
s
t
)
)
⁡
G
t
=
∑
t
=
0
T
−
1
∇
θ
log
⁡
(
∏
d
∈
D
π
θ
​
(
a
t
d
|
s
t
)
)
​
G
t
superscript
subscript
𝑡
0
𝑇
1
subscript
∇
𝜃
subscript
𝜋
𝜃
conditional
subscript
𝑎
𝑡
subscript
𝑠
𝑡
subscript
𝐺
𝑡
absent
superscript
subscript
𝑡
0
𝑇
1
subscript
∇
𝜃
subscript
𝑑
𝐷
subscript
𝜋
𝜃
conditional
subscript
superscript
𝑎
𝑑
𝑡
subscript
𝑠
𝑡
subscript
𝐺
𝑡
missing-subexpression
absent
superscript
subscript
𝑡
0
𝑇
1
subscript
∇
𝜃
subscript
product
𝑑
𝐷
subscript
𝜋
𝜃
conditional
subscript
superscript
𝑎
𝑑
𝑡
subscript
𝑠
𝑡
subscript
𝐺
𝑡
\displaystyle\begin{aligned} \sum_{t=0}^{T-1}\nabla_{\theta}\log\pi_{\theta}(a_{t}|s_{t})G_{t}&=\sum_{t=0}^{T-1}\nabla_{\theta}\left(\sum_{d\in D}\log\pi_{\theta}(a^{d}_{t}|s_{t})\right)G_{t}\\
&=\sum_{t=0}^{T-1}\nabla_{\theta}\log\left(\prod_{d\in D}\pi_{\theta}(a^{d}_{t}|s_{t})\right)G_{t}\end{aligned}
D
=
{
Source Unit
,
Action Type
,
Move Parameter
,
Harvest Parameter
,
Return Parameter
,
\displaystyle D=\{\text{Source Unit},\text{Action Type},\text{Move Parameter},\text{Harvest Parameter},\text{Return Parameter},
Produce Direction Parameter
,
Produce Type Parameter
,
Attack Target Unit
,
}
\displaystyle\text{Produce Direction Parameter},\text{Produce Type Parameter},\text{Attack Target Unit},\}
Implementation wise, for each Action Component of range
[
0
,
x
−
1
]
0
𝑥
1
[0,x-1]
, the logits of the corresponding shape
x
𝑥
x
is generated, which we call Action Component logits, and each
a
t
d
subscript
superscript
𝑎
𝑑
𝑡
a^{d}_{t}
is sampled from this Action Component logits. Because of this idea, the algorithm now only has to generate
h
​
w
+
6
+
4
+
4
+
4
+
4
+
6
+
h
​
w
=
2
​
h
​
w
+
36
ℎ
𝑤
6
4
4
4
4
6
ℎ
𝑤
2
ℎ
𝑤
36
hw+6+4+4+4+4+6+hw=2hw+36
number of logits, which is significantly less than
9216
​
(
h
​
w
)
2
9216
superscript
ℎ
𝑤
2
9216(hw)^{2}
. To the best of our knowledge, this approach of handling large multi discrete action space is only mentioned by Kanervisto et, al (
?
).
Code-level Optimizations
Here is a list of code-level optimizations utilized in this experiments. For each of these optimizations, we include a footnote directing the readers to the files in the
openai/baselines
(
?
) that implements these optimization.
1.
Normalization of Advantages
3
3
3
https://github.com/openai/baselines/blob/ea25b9e8b234e6ee1bca43083f8f3cf974143998/baselines/ppo2/model.py#L139
:
After calculating the advantages based on GAE, the advantages vector is normalized by subtracting its mean and divided by its standard deviation.
2.
Normalization of Observation
4
4
4
https://github.com/openai/baselines/blob/ea25b9e8b234e6ee1bca43083f8f3cf974143998/baselines/common/vec_env/vec_normalize.py#L4
:
The observation is pre-processed before feeding to the PPO agent. The raw observation was normalized by subtracting its running mean and divided by its variance; then the raw observation is clipped to a range, usually
[
−
10
,
10
]
10
10
[-10,10]
.
3.
Rewards Scaling
5
5
5
https://github.com/openai/baselines/blob/ea25b9e8b234e6ee1bca43083f8f3cf974143998/baselines/common/vec_env/vec_normalize.py#L4
:
Similarly, the reward is pre-processed by dividing the running variance of the discounted the returns, following by clipping it to a range, usually
[
−
10
,
10
]
10
10
[-10,10]
.
4.
Value Function Loss Clipping
6
6
6
https://github.com/openai/baselines/blob/ea25b9e8b234e6ee1bca43083f8f3cf974143998/baselines/ppo2/model.py#L68-L75
:
The PPO implementation of
openai/baselines
clips the value function loss in a manner that is similar to the PPO’s clipped surrogate objective:
V
l
​
o
​
s
​
s
=
max
⁡
[
(
V
θ
t
−
V
t
​
a
​
r
​
g
)
2
,
(
V
θ
t
−
1
+
clip
​
(
V
θ
t
−
V
θ
t
−
1
,
−
ε
,
ε
)
)
2
]
subscript
𝑉
𝑙
𝑜
𝑠
𝑠
superscript
subscript
𝑉
subscript
𝜃
𝑡
subscript
𝑉
𝑡
𝑎
𝑟
𝑔
2
superscript
subscript
𝑉
subscript
𝜃
𝑡
1
clip
subscript
𝑉
subscript
𝜃
𝑡
subscript
𝑉
subscript
𝜃
𝑡
1
𝜀
𝜀
2
V_{loss}=\max\left[\left(V_{\theta_{t}}-V_{targ}\right)^{2},\left(V_{\theta_{t-1}}+\mbox{clip}\left(V_{\theta_{t}}-V_{\theta_{t-1}},-\varepsilon,\varepsilon\right)\right)^{2}\right]
where
V
t
​
a
​
r
​
g
subscript
𝑉
𝑡
𝑎
𝑟
𝑔
V_{targ}
is calculated by adding
V
θ
t
−
1
subscript
𝑉
subscript
𝜃
𝑡
1
V_{\theta_{t-1}}
and the
A
𝐴
A
calculated by General Advantage Estimation(
?
).
5.
Adam Learning Rate Annealing
7
7
7
https://github.com/openai/baselines/blob/ea25b9e8b234e6ee1bca43083f8f3cf974143998/baselines/ppo2/ppo2.py#L135
:
The Adam (
?
) optimizer’s learning rate is set to decay as the number of timesteps agent trained increase.
6.
Mini-batch updates
8
8
8
https://github.com/openai/baselines/blob/ea25b9e8b234e6ee1bca43083f8f3cf974143998/baselines/ppo2/ppo2.py#L160-L162
:
The PPO implementation of the
openai/baselines
also uses minibatches to compute the gradient and update the policy instead of the whole batch data such as in
open/spinningup
.
The mini-batch sampling scheme, however, still makes sure that every transition is sampled only once, and that the all the transitions sampled are actually for the network update.
7.
Global Gradient Clipping
9
9
9
https://github.com/openai/baselines/blob/ea25b9e8b234e6ee1bca43083f8f3cf974143998/baselines/ppo2/model.py#L107
:
For each update iteration in an epoch, the gradients of the policy and value network are clipped so that the “global
ℓ
2
subscript
ℓ
2
\ell_{2}
norm” (i.e. the norm of the concatenated gradients of all parameters) does not exceed 0.5.
8.
Orthogonal Initialization of weights
10
10
10
https://github.com/openai/baselines/blob/ea25b9e8b234e6ee1bca43083f8f3cf974143998/baselines/a2c/utils.py#L58
:
The weights and biases of fully connected layers use with orthogonal initialization scheme with different scaling. For our experiments, however, we always use the scaling of 1 for historical reasons.
Additional Details on the
μ
𝜇
\mu
RTS Environment Setup
Each action in
μ
𝜇
\mu
RTS takes some internal game time, measured in ticks, for the action to be completed.
gym-microrts
(
?
) sets the time of performing harvest action, return action, and move action to be 10 game ticks. Once an action is issued to a particular unit, the unit would be considered as a “busy” unit and would therefore no longer be able to execute any actions until its current action is finished. To prevent the DRL algorithms from repeatedly issuing actions to “busy” units,
gym-microrts
allows performing frame skipping of 9 frames such that from the agent’s perspective, once it executes the harvest action, return action, or move action given the current observation, those actions would be finished in the next observation. Such frame skipping is used for all of our experiments.
(a)
4
×
4
4
4
4\times 4
Map
(b)
10
×
10
10
10
10\times 10
Map
(c)
16
×
16
16
16
16\times 16
Map
(d)
24
×
24
24
24
24\times 24
Map
(e)
4
×
4
4
4
4\times 4
Map
(f)
10
×
10
10
10
10\times 10
Map
(g)
16
×
16
16
16
16\times 16
Map
(h)
24
×
24
24
24
24\times 24
Map
Figure 3:
The first row shows the episodic return over the time steps, and the second row shows the Kullback–Leibler (KL) divergence between the target and current policy of PPO over the time steps. The shaded area represents one standard deviation of the data over 4 random seeds. Curves are exponentially smoothed with a weight of 0.9 for readability.
Reproducibility
It is important to for the research work to be reproducible. We now present the list of hyperparameters used in Table
4
and the list of neural network architecture in Table
5
. In addition, we provide the source code to reproduce our experiments at GitHub
11
11
11
https://github.com/neurips2020submission/invalid-action-masking
.
Table 3:
The list of feature maps and their descriptions.
Features
Planes
Description
Hit Points
5
0, 1, 2, 3,
≥
4
absent
4
\geq 4
Resources
5
0, 1, 2, 3,
≥
4
absent
4
\geq 4
Owner
3
player 1, -, player 2
Unit Types
8
-, resource, base, barrack,
worker, light, heavy, ranged
Current Action
6
-, move, harvest,
return, produce, attack
Table 4:
The list of experiment parameters and their values.
Parameter Names
Parameter Values
Total Time steps
500,000 time steps
γ
𝛾
\gamma
(Discount Factor)
0.99
λ
𝜆
\lambda
(for GAE)
0.97
ε
𝜀
\varepsilon
(PPO’s Clipping Coefficient)
0.2
η
𝜂
\eta
(Entropy Regularization Coefficient)
0.01
ω
𝜔
\omega
(Gradient Norm Threshold)
0.5
K
𝐾
K
(Number of PPO Update Iteration Per Epoch)
10
α
π
subscript
𝛼
𝜋
\alpha_{\pi}
Policy’s Learning Rate
0.0003
α
v
subscript
𝛼
𝑣
\alpha_{v}
Value Function’s Learning Rate
0.0003
Table 5:
Neural Network Architecture. To explain the notation, let us provide detailed description of the architecture used in
24
×
24
24
24
24\times 24
map as an example. The input to the neural network is a tensor of shape
(
24
,
24
,
27
)
24
24
27
(24,24,27)
.
The first hidden layer convolves 16
3
×
3
3
3
3\times 3
filters with stride 1 with the input tensor followed by a
2
×
2
2
2
2\times 2
max pooling layer (
?
)
and applies a rectifier nonlinearity (
?
). The second hidden layer similarly convolves 32
2
×
2
2
2
2\times 2
filters with stride 1 followed by a
2
×
2
2
2
2\times 2
max pooling layer and applies a rectifier nonlinearity. The final hidden layer is a fully connected linear layer consisting of 128 rectifier units. The output layer is a fully connected linear layer with
2
​
h
​
w
+
36
=
1188
2
ℎ
𝑤
36
1188
2hw+36=1188
number of output.
4
×
4
4
4
4\times 4
10
×
10
10
10
10\times 10
Conv2d(27, 16, kernel_size=2,),
Conv2d(27, 16, kernel_size=3,),
MaxPool2d(1),
MaxPool2d(1),
ReLU()
ReLU(),
Flatten()
Conv2d(16, 32, kernel_size=3),
Linear(144, 128),
MaxPool2d(1),
ReLU(),
ReLU()
Linear(128, 68)
Flatten()
Linear(1152, 128),
ReLU(),
Linear(128,
236
236
236
)
16
×
16
16
16
16\times 16
24
×
24
24
24
24\times 24
Conv2d(27, 16, kernel_size=3),
Conv2d(27, 16, kernel_size=3, stride=1),
MaxPool2d(1),
MaxPool2d(2),
ReLU(),
ReLU(),
Conv2d(16, 32, kernel_size=3),
Conv2d(16, 32, kernel_size=2, stride=1),
MaxPool2d(1),
MaxPool2d(2),
ReLU()
ReLU()
Flatten()
Flatten()
Linear(4608, 128),
Linear(800, 128),
ReLU(),
ReLU(),
Linear(128, 548)
Linear(128, 1188)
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