---
title: Using Common Random Numbers for Simulation-based Planning with Rollouts
id: using-common-random-numbers-for-simulation-based-planning-with-rollouts
tags:
- kaggriculture-agent-training-techniques-ab3404
created: '2026-08-06T17:17:29.018967Z'
updated: '2026-08-06T19:43:03.812346Z'
source: https://arxiv.org/pdf/2605.04732
source_domain: arxiv.org
fetched_at: '2026-08-06T17:17:29.018682Z'
fetch_provider: builtin
status: review
type: note
tier: institutional
content_type: paper
deprecated: false
summary: Reinforcement Learning Journal 2026
raw_file: raw/using-common-random-numbers-for-simulation-based-planning-with-rollouts.pdf
doi: arXiv:2605.04732
utility_score: 14.0
citation_count: 0
venue: arXiv.org
is_retracted: false
---

Reinforcement Learning Journal 2026
 Cover Page
Using Common Random Numbers for
Simulation-based Planning with Rollouts
Sandarbh Yadav, Frederic J Maliakkal, Harshad Khadilkar, Shivaram
Kalyanakrishnan
Keywords: Simulation-based planning, Stochastic tasks, Rollouts, Common random numbers,
Variance reduction, UCT.
Summary
Simulation-based planning with rollouts is a widely-deployed technique for decision mak-
ing in stochastic environments. The primary instrument of simulation-based planning is a
sampling model, which is repeatedly called to generate trajectories and estimate the utilities of
available actions. Among the actions thus explored, one with the maximum estimated utility
is then executed. In this paper, we examine the effect of using common random numbers in
the simulation process. We obtain a simple recipe for (provably) reducing variance in relative
utility when simulations invoke a rollout policy beyond some depth. Experiments on synthetic
tasks confirm that our scheme improves task performance. The broader significance of our
innovation is apparent from two practical applications: (1) single-step lookahead planning in
a pension-disbursement task, and (2) a deployment of the well-known UCT algorithm for the
game of Ludo.
Contribution(s)
1. We propose and analyse a new estimator of the value difference between policies that are
identical beyond some time step.
Context:
Existing estimators based on “full independence” and “full dependence” can
exhibit higher variance on some tasks.
2. We demonstrate the algorithmic relevance of our proposed estimator and the existing “full
dependence” estimator by highlighting their role in simulation-based planning with rollouts.
Context: Simulation-based planning with rollouts is a general technique, which is used in
a variety of applications.
arXiv:2605.04732v1  [cs.LG]  6 May 2026

Using Common Random Numbers for Simulation-based Planning with Rollouts
Using Common Random Numbers for Simulation-
based Planning with Rollouts
Sandarbh Yadav1, Frederic J Maliakkal1, Harshad Khadilkar1, Shivaram
Kalyanakrishnan1
apexpacesandy@gmail.com, fredericjmaliakkal@gmail.com,
shivaram@cse.iitb.ac.in, harshadk@iitb.ac.in
1Department of Computer Science and Engineering, IIT Bombay, India
Abstract
Simulation-based planning with rollouts is a widely-deployed technique for decision
making in stochastic environments. The primary instrument of simulation-based plan-
ning is a sampling model, which is repeatedly called to generate trajectories and esti-
mate the utilities of available actions. Among the actions thus explored, one with the
maximum estimated utility is then executed. In this paper, we examine the effect of us-
ing common random numbers in the simulation process. We obtain a simple recipe for
(provably) reducing variance in relative utility when simulations invoke a rollout policy
beyond some depth. Experiments on synthetic tasks confirm that our scheme improves
task performance. The broader significance of our innovation is apparent from two
practical applications: (1) single-step lookahead planning in a pension-disbursement
task, and (2) a deployment of the well-known UCT algorithm for the game of Ludo.
1
Estimating Value Difference
The essence of this paper lies in a mathematical problem related to statistical estimation. We mo-
tivate and formalise the problem in this introductory section. The subsequent sections present our
solution to the problem and demonstrate its relevance to simulation-based planning.
Consider a finite-horizon Markov Decision Problem (MDP) M, comprising a set of states S and a
set of actions A. Let H ≥1 be the horizon; we denote as [H] the set {1, 2, . . . , H}. For t ∈[H],
taking action a ∈A from state s ∈S at time step t yields an immediate reward R(s, a, t), and
transitions to a random state s′ for time step t + 1. For t ∈[H] \ {H}, next state s′ is in S, and
is reached with probability P(s, a, t, s′). The episode ends after H steps; a convenient view is that
all transitions from time step H lead to a special terminal state s⊤. To reduce notational clutter, we
assume that our MDP M has a single starting state s1 ∈S, and also that returns are undiscounted
(generalising to a distribution of starting states and a discount factor is relatively straightforward).
Hence, M is fully specified by the tuple (S, A, P, R, H, s1).
For a given policy π : S × [H] →A, the value function V π
M : S × [H] →R is defined by
V π
M(s, t) = R(s, π(s, t), t) +
X
s′∈S∪{s⊤}
P(s, π(s, t), t, s′)V π
M(s′, t + 1)
(1)
for s ∈S and t ∈[H], with the convention that P(s, π(s, H), H, s⊤) = 1 and V π
M(s⊤, H + 1) = 0.
Thus, V π
M(s, t) is the expected return from π if starting at s, with H −t time steps left. Of special
interest to us is V π
M(s1, 1), which we take as the utility of π on M, and denote U(π, M).
U(π, M) can be computed by dynamic programming (starting with t = 1) if S is not too large, and
importantly, if R and P are available as tables or simple functions. Our interest is in the relatively

Reinforcement Learning Journal
2026
common situation that P cannot be accessed as a distribution; however, information about P can
still be obtained by sampling it (Sutton & Barto, 2018, see Chapter 8). In other words, for (s, a, t) ∈
S × A × [H], we can sample a next state s′ from the distribution P(s, a, t, ·). We assume that R is
known exactly, as is common in practice (Ng et al., 2003; Silver et al., 2016; Dam et al., 2022).
1.1
Estimating Value
Now, consider the task of obtaining an estimate E of U(π, M) by sampling P.
The most
natural way to proceed would be to begin at s1, and for t = 1, 2, . . . , H, generate st+1 ∼
P(st, π(st, t), t, ·). Setting E to be the sum of the rewards accumulated along this trajectory—that
is, PH
t=1 R(st, π(st, t), t)—would make it an unbiased estimate of U(π, M). Call this the “forward
process” to obtain the estimate E.
For analytical purposes, we may also view E as the outcome of a “backward process”, in which
we first sample a deterministic MDP M ′ = (S, A, P ′, R, H, s1) from M (we denote this operation
M ′ ∼M). M ′ is obtained by sampling a single state next(s, a, t) ∼P(s, a, t, ·) for each (s, a, t) ∈
S × A × [H], and setting for all s′ ∈S:
P ′(s, a, t, s′) =
(
1
if s′ = next(s, a, t),
0
otherwise.
Notice that P ′(s, a, t, s′) is 1 with probability P(s, a, t, s′). With P ′ so defined, our estimate E
is nothing but the utility of π on M ′: that is, E = U(π, M ′). Since our process ensures that
E[P ′(s, a, t, s′)] = P(s, a, t, s′), it follows that
E
M ′∼M[V π
M ′(s, t)] =
E
M ′∼M[R(s, π(s), t)] +
X
s′∈S
E
M ′∼M[P ′(s, π(s), t, s′)V π
M ′(s′, t + 1)]
= R(s, π(s), t) +
X
s′∈S
E
M ′∼M[P ′(s, π(s), t, s′)]
E
M ′∼M[V π
M ′(s′, t + 1)]
(2)
since P ′(s, π(s), t, s′) and V π
M ′(s′, t + 1) are independent.
Beginning with the base case of
V π
M ′(s⊤, H +1) = 0, an inductive argument that compares the right hand sides of (1) and (2) lets us
replace EM ′∼M[V π
M ′(s′, t + 1)] by V π
M(s′, t + 1), and thereafter replace EM ′∼M[P ′(s, π(s), t, s′)]
by P(s, π(s), t, s′), eventually confirming that EM ′∼M[E] = EM ′∼M[U(π, M ′)] = U(π, M).
1.2
Two Estimators of Value Difference
Our main purpose for value estimation is to inform control: that is, to help select a maximising
action or policy. To focus, for now, on the key question that arises, we restrict ourselves to two given
policies, π1 and π2. Our aim is to furnish an estimator of U(π1, M) −U(π2, M). How to do so?
The value estimation technique from Section 1.1 provides a ready recipe: we can independently
estimate U(π1, M) and U(π2, M) and then supply the difference. Indeed, let XI denote the resulting
estimator (“I” for “independent”); below, we specify the process for generating it.
XI(M, π1, π2). Sample M1 ∼M and M2 ∼M. Return U(π1, M1) −U(π2, M2).
It is clear that XI is an unbiased estimator of U(π1, M) −U(π2, M). In practice, we will typically
draw multiple i.i.d. samples of XI and compare the average with 0 to determine whether π1 or π2
is superior. In turn, the number of samples we need to reach any fixed level of confidence will
scale with the variance of XI. Qualitatively, what factors contribute to this variance? Naturally, the
intrinsic variance of the returns of π1 and π2 on M have a role to play. On the other hand, notice
that π1 and π2 have been evaluated on independent samples of M—which means XI will generally
have variance on stochastic MDPs even when π1 = π2. Can we revise our estimator to eliminate
this second component of the variance? Indeed, the founding principle of variance reduction in

Using Common Random Numbers for Simulation-based Planning with Rollouts
MDPs (Kearns et al., 1999; Ng & Jordan, 2000) is to fix the random MDP on which the candidate
policies are evaluated. In our simplified setting, this amounts to defining a second estimator XD
(“D” for “dependent), as below.
XD(M, π1, π2). Sample M1 ∼M. Return U(π1, M1) −U(π2, M1).
XD is again an unbiased estimator, but are we sure that it will have lower variance than XI? The
starting point of this paper is the somewhat surprising negative result.
Proposition 1. There exist MDP M and corresponding policies π1, π2 such that
var(XD(M, π1, π2)) > var(XI(M, π1, π2)).
Proof. We apply the identity “var(Y −Z) = var(Y ) + var(Z) −2cov(Y, Z)”, to observe
var (XD(M, π1, π2)) =
var
M1∼M (U(π1, M1)) +
var
M1∼M (U(π2, M1))
−2 cov
M1∼M (U(π1, M1), U(π2, M1)) ;
(3)
var (XI(M, π1, π2)) =
var
M1∼M (U(π1, M1)) +
var
M2∼M (U(π2, M2))
−2
cov
M1,M2∼M (U(π1, M1), U(π2, M2)) .
(4)
The variance terms on the right-hand sides of (3) and (4) are identical.
Also, U(π1, M1) and
U(π2, M2) are independent—making their covariance 0. To achieve the proof, it suffices to furnish
an MDP M and corresponding policies π1, π2 such that covM1∼M (U(π1, M1), U(π2, M1)) < 0.
Consider the 2-step MDP M from Figure 1a, which has a minimal set of states and actions to
establish our claim. Upon taking action 0 from the starting state s1, the agent transits uniformly at
random to s2 or s3, receiving no reward. From states s2 and s3 at time step t = 2, actions 0 and 1
both lead to termination, with respective rewards r0, r1, r2, and r3. Our policies π1 and π2 vary in
their actions at s2 and s3. They satisfy π1(s1, 1) = 0, π1(s2, 2) = 0, π1(s3, 2) = 0, π2(s1, 1) = 0,
π2(s2, 2) = 1, π2(s3, 2) = 1. With this setup, we obtain
cov
M1∼M (U(π1, M1), U(π2, M1))
=
E
M1∼M [U(π1, M1)U(π2, M1)] −
E
M1∼M [U(π1, M1)]
E
M1∼M [U(π2, M1)]
=
r0r1
2
+ r2r3
2

−
r0
2 + r2
2
 r1
2 + r3
2

= (r0 −r2)(r1 −r3)
4
.
It is apparent that r0, r1, r2, r3 can be set to make the expression positive, negative, or zero.
The MDP used in the proof can be expanded to have any number of states and actions, and also a
longer horizon, while preserving the variances of XD and XI. Nonetheless, the small MDP itself
conveys the intuition behind how XD can get to have larger variance than XI. Notice that for this
to happen—that is, for covM1∼M (U(π1, M1), U(π2, M1)) to be negative—we must have different
signs for (r0 −r2) and (r1 −r3). The intuition is that if π1 stands to benefit by starting at s2 instead
of s3, then π2 stands to lose by starting at s2 instead of s3. This sort of structure is not common in
practical tasks—typically, the order between two states’ values stays the same for different policies.
In our upcoming experiments on real-world tasks, XD invariably delivers better results than XI.
Our investigation in this section leaves us with a question to resolve: is there an unbiased estimator
of value difference, which makes no more calls to the simulator than XI, but which is guaranteed to
have a smaller variance than XI on all MDPs? We obtain a positive answer for a special class of
policies, which, interestingly, arises quite naturally in rollout-based planning.

Reinforcement Learning Journal
2026
2
Depth-based Dependence for Rollouts
In this section, we propose XDD, a new estimator of value difference whose variance is upper-
bounded by that of XI for all pairs of policies π1, π2, on all MDPs. Further, if π1 and π2 share
a special structure, then XDD exploits the structure to achieve a strictly lower variance than XI.
Concretely, we say policies π1, π2 : S × [H] →A “agree after d steps”, for some d ∈[H], if for all
t ∈{d + 1, d + 2, . . . , H} the policies take the same action at every state at time step t: that is, for
s ∈S, π1(s, t) = π2(s, t). The policies are free to take different actions at states when t ≤d.
Our difference estimator XDD, given policies π1 and π2 that agree after d steps, uses the knowledge
of d, as follows. For transitions up to (and including) time step d, the policies are simulated indepen-
dently (like in XI). However, for time steps d + 1 and after, both policies are evaluated on the same
transitions (like in XD). The corresponding backward process to define XDD works out as follows.
Suppose M = (S, A, P, R, H, s1). Let M1 ∼M have transition function P1, and M2 ∼M have
transition function P2. Let M3 be the MDP (S, A, P3, R, H, s1), where for (s, a, t) ∈S × A × [H]
and s′ ∈S ∪{s⊤},
P3(s, a, t, s′) =
(
P2(s, a, t, s′)
if t ≤d,
P1(s, a, t, s′)
if t > d.
In other words, M3 uses the same samples as M2 for t ≤d, and the same samples as M1 for t > d.
For brevity we encode this relation as M3 = M2(1 : d) · M1(d + 1 : H). We have our definition of
XDD (“DD” since the MDPs on which π1 and π2 are evaluated are “dependent” after “depth” d).
XDD(M, π1, π2, d). Sample M1 ∼M and M2 ∼M. Let M3 = M2(1 : d)·M1(d+1 : H).
Return U(π1, M1) −U(π2, M3).
Figures 1b,1c, and 1d visually convey the difference between XI, XD, and XDD. Observe that
policies π1 and π2 defined for the MDP in Figure 1a (in the preceding proof) do not agree for the
entire horizon. In this case, XDD becomes identical to XI. Note, however, that the estimator XD
can have a larger or smaller variance depending on the rewards. In contrast, XDD “plays safe”, by
assessing the policies’ structure. On MDPs in which policies agree after depth d < H, and reachable
states at d + 1 have variance in their returns, XDD can strictly improve over XI.
Theorem 2. Let M = (S, A, T, R, H, s1) be an arbitrary MDP. Suppose policies π1, π2 : S ×
[H] →A agree after d steps for some d ∈[H]. Then
(i) var(XDD(M, π1, π2), d) ≤var(XI(M, π1, π2)), and moreover
(ii) the inequality in (i) is strict if π1 and π2 both have a positive probability of reaching from
starting state s1 some state sd+1 after d-steps, such that the (H −d)-step return from sd+1
(identical under π1 and π2) has strictly positive variance.
s1
s2
s3
s⊤
1
2, 0
1
2, 0
1, r1
1, r0
1, r2
1, r3
(a) MDP in proof of Proposition 1
π1
π2 × × × × ×
t = 1 2 3 4 5
(b) XI
π1
π2
t = 1 2 3 4 5
(c) XD
π1
π2 × ×
t = 1 2 3 4 5
(d) XDD
Figure 1: Figure (a) shows the MDP defined in the proof of Proposition 1; each transition is labeled
with “probability, reward”. Figures (b), (c), and (d) pictorially illustrate the sampling process under
XI, XD, and XDD (introduced in Section 2), respectively. The figures depict a task with horizon 5,
and assume π1 and π2 are identical for steps t = 3, 4, 5 (that is, they agree after 2 steps). Each small
square is a time step. If corresponding squares for the policies are blank, then both policies use the
same transition sample for each (state, action) pair at that time step. When one square has a cross, it
means the policies are evaluated on different (independently generated) samples for that time step.

Using Common Random Numbers for Simulation-based Planning with Rollouts
Proof. We first prove (i). We use “M3” as shorthand for the MDP M2(1 : d) · M1(d + 1 : H),
which is derived from M1 and M2. As in the proof of Proposition 1, we begin by splitting XDD
and XI into variance and covariance terms as in (3) and (4). For this proof, we have to show that
covM1∼M,M2∼M (U(π1, M1), U(π1, M3)) ≥0. We prove the following more general claim.
cov
M1∼M,M2∼M
 V π1
M1(s, t), V π2
M3(s, t)

≥0 for all s, s ∈S and t ∈[H].
(5)
The proof is by induction on t. The base case of t = H + 1 is trivially true since V π1
M1(s, H + 1) =
V π2
M3(s, H + 1) = 0. Now suppose that (5) is true for t + 1. Our proof splits into two cases.
Case 1.
Suppose t > d and s = s. Since π1 and π2 agree after d steps, and since s = s, we
have that π1(s) = π2(s). By our design of XDD, transitions in M1 and M3 are identical for steps
d + 1 onwards. Hence V π1
M1(s, t) and V π2
M3(s, t) are the same random variable, and the LHS reduces
to varM1∼MV π1
M1(s, t), which must be non-negative.
Case 2.
Consider the complementary case that t ≤d or s ̸= s. Recall the definition cov(Y, Z) =
E[Y Z] −E[Y ]E[Z]. If we apply the Bellman equation in (1) to expand V π1
M1(s, t) and V π2
M3(s, t),
and then cancel out terms containing the reward, we are left with
cov
M1,M2∼M
 V π1
M1(s, t), V π2
M3(s, t)

=
X
s′,s′∈S∪{s⊤}

E
M1,M2∼M

P1(s, π1(s, t), t, s′)V π1
M1(s′, t + 1)P3(s, π2(s, t), t, s′)V π2
M3(s′, t + 1)

−
E
M1,M2∼M

P1(s, π1(s, t), t, s′)V π1
M1(s′, t + 1)

E
M1,M2∼M

P3(s, π2(s, t), t, s′)V π2
M3(s′, t + 1)

.
If t ≤d, notice that we have ensured independent samples for evaluating our policies: π1 on M1
and π2 on M3. Samples are anyway independent if s ̸= s, even if t ≥d. Thus, P1(s, π1(s, t), t, s′)
and P3(s, π2(s, t), t, s′) are independent of each other. They are also independent of V π1
M1(s′, t + 1)
and V π2
M3(s′, t + 1), which use samples only from t + 1 and onwards. Applying this independence
and substituting the expected values of the transition probabilities, we obtain
cov
M1∼M,M2∼M
 V π1
M1(s, t), V π2
M3(s, t)

=
X
s′,s′∈S∪{s⊤}
P(s, π1(s, t), t, s′)P(s, π2(s, t), t, s′)
cov
M1,M2∼M
 V π1
M1(s′, t + 1), V π2
M3(s′, t + 1)

.
By our induction hypothesis, the covariance quantities in the right-hand side are non-negative; since
they are scaled by non-negative factors and summed up, the left-hand side must also be non-negative,
completing the proof of (i). On the other hand, if even a single covariance term in the right-hand side
is strictly positive, and also multiplied by positive probabilities, it would yield a positive left-hand
side. Positive covariance originates from the variance terms discussed in case 1: that is, when some
state with a positive variance in its return is reached at t = d + 1 by both policies. Tracking the
progress of positive covariances through our inductive argument delivers the proof of (ii).
In summary, XDD dominates XI in the sense that its variance is never larger on any MDP, and for
certain MDPs and sets of policies, its variance is strictly smaller. As indicated by the proof above,
the variance that XDD eliminates is from the returns of states reached after d steps, at which point
the two policies take identical decisions. A common setting in which policies do agree after a finite
number of steps is simulation-based planning with rollouts, which we consider in the next section.
Indeed, our use of the term “depth” to describe the number of steps d beyond which the policies
agree is in anticipation of this application.

Reinforcement Learning Journal
2026
Whereas so far we have primarily used the backward process to define our estimators, we shall
furnish an equivalent forward process that is more suited for algorithms. As we proceed, it is also
worth bearing in mind that the (full-dependence-) estimator XD could yet outperform XDD and XI
on specific MDPs; all we have shown in Proposition 1 is that XD must be worse than XI (hence also
worse than XDD) on some MDPs.
3
Simulation-based Planning with Rollouts
Planning is the cognitive process by which an agent “imagines” the possible trajectories resulting
from different behaviours, and selects an action that is calculated to lead to the most promising
future. In “decision-time planning” (Sutton & Barto, 2018, see Chapter 8), the agent plans towards
its action selection at every time step, usually only getting a limited amount of time for computation.
Suppose the agent is in state s at time step t. A natural formulation of a “good” action would be one
that leads to maximum state value V (s, t), defined recursively by:
V (s, t) = max
a∈A
 
R(s, a, t) +
X
s′∈S
P(s, a, t, s′)V (s′, t + 1)
!
.
(6)
1. The first challenge in identifying the maximising action is computational. Since the computation
branches by a factor of |A| at every reachable state, its tree structure has to be curtailed to some
manageable “depth” d. This leaves the agent with having to approximate V (s′, t + d).
2. The second challenge, which we have already discussed, is the non-availability of the probabili-
ties in P. Rather, P is only accessible by sampling.
Simulation-based planning with rollouts (Bertsekas et al., 1997; Bertsekas, 1999; 2013) is an elegant
approach to simultaneously address both challenges. First, V (s′, t+1) is approximated by the value
of (s′, t + 1) under a “rollout” policy πR. Rollout policies are quick to implement at each state: for
example, they could be rules (Bertsekas, 1999), or a dot product between state features as weights
(Silver et al., 2016). Second, although the exact function in (6) involves maximising and averaging,
it can still be approximated using simulation. The well-known UCT algorithm (Kocsis & Szepesvári,
2006) is a common choice for concentrating the sampling around decisions that are likely to figure
in maximising subtrees, and avoiding wasteful simulations.
An alternative to using rollouts is to approximate V (s′, t + d) using an evaluation function (Russell
& Norvig, 2010, see Chapter 3), which can itself be manually tuned (Campbell et al., 2002), or
learned (Silver et al., 2016). On the one hand, evaluation functions are usually faster to compute
than generating multiple trajectories of rollout policies and averaging the returns. On the other
hand, the latter approach may eventually result in better decisions being taken, in part because
it yields an unbiased estimate of the rollout policy. The need to balance between computational
speed and decision quality stands out in the original AlphaGo program (Silver et al., 2016), which
approximates V (s′, t + d) with a convex combination of a state-evaluation and a rollout average.
However, subsequent iterations of the program (Silver et al., 2017; 2018) have relied solely on a
learned evaluation function.
In the last 1–2 decades, simulation-based planning has become a mainstay of agents operating in a
variety of domains. Table 1 provides a brief snapshot. Notice that, indeed, many implementations
use rollouts. It is in this context that our estimators from the previous sections become relevant.
3.1
Efficient Forward Process
Our formulation of the value difference estimator in sections 1 and 2 was to select the better of
two policies, but the same principle generalises to selecting the best from a larger set of policies.
Moreover, one usually executes each policy multiple times and averages the returns to cut down
variance while estimating value. Concretely, suppose we aim to select the best among m policies
after running each policy n times. In the “independent” setting, every policy would be evaluated on

Using Common Random Numbers for Simulation-based Planning with Rollouts
Table 1: Representative applications of simulation-based planning.
Application
Reference
Uses rollouts
Uses evaluation function
Real-time strategy games
Balla & Fern (2009)
Yes
No
Go
Silver et al. (2016)
Yes
Yes
Chess, Go & Shogi
Silver et al. (2017; 2018)
No
Yes
Task & Motion planning
Paxton et al. (2017)
Yes
No
Vehicle routing
Ma´ndziuk & ´Swiechowski (2017)
Yes
No
Chemical synthesis
Segler et al. (2018)
Yes
No
Autonomous driving
Hoel et al. (2019)
No
Yes
Task scheduling
Hu et al. (2019)
Yes
No
Forest management
Neto et al. (2020)
Yes
No
Trading & Hedging
Vittori et al. (2021)
Yes
No
Robot path planning
Dam et al. (2022)
No
Yes
Fast matrix multiplication
Fawzi et al. (2022)
No
Yes
Fast sorting
Mankowitz et al. (2023)
No
Yes
Path replanning
Trotti et al. (2024)
Yes
No
its own n independently-sampled MDPs, while in the “dependent” setting, all m policies would get
evaluated on the same set of n independently-sampled MDPs. Meanwhile, if all the policies agree
after d steps, the “depth-dependent” setting would require each policy to have its own n d-horizon
MDPs for d steps, then revert to a common set of n (H −d)-horizon MDPs for steps d + 1 to H.
In practice, simulations are performed using (pseudo)random number generators (RNGs), which can
be controlled by setting a seed. (1) Initialised with the same seed, an RNG produces the same deter-
ministic outcome; (2) the process generating the outcome for any seed is independent of the process
emanating from any other seed. Although it is customary to seed RNGs with integers, we may equiv-
alently use strings for seeding, since strings can be uniformly hashed to a range of integers. With
this setup, all we have to do to implement independent, dependent, or depth-dependent sampling is
to seed each call to the RNG appropriately. The pseudocode below shows the forward process to
obtain a random return from a policy under the three sampling regimes; the variable “simulationIn-
dex” varies from 1 to n. Policies may be encoded as distinct numbers or state-to-action mappings;
including the policy index in the seed is the main difference between the regimes.
Evaluate(M, π, d, simulationIndex, estimator).// Assume that M = (S, A, P, R, H, s1).
s ←s1.
ρ ←0.
For t = 1, 2, . . . , H:
a ←π(s, t).
ρ ←ρ + R(s, a).
seed = string(s) + string(a) + string(t) + string(simulationIndex).
If (estimator == “independent”) or (estimator == “depth-dependent” and t ≤d ):
seed = seed + string(π).
s′ ←sample(P(s, a, t, ·), seed).
s ←s′.
Return ρ.
The usage of a common seed for different policies makes ours an instance of the general principle of
using “common random numbers” (Jucker & Gomez, 1975; Glasserman & Yao, 1992). We assume
that an outer loop of simulation-based planning invokes the routine above with the appropriate set-
ting of d. For fixed n and m, we expect the probability of identifying the best policy to be consistent
with the variance of our estimators, as analysed in the previous sections. For algorithms such as UCT
that explore the d-depth search tree dynamically—and hence do not sample policies equally—it is

Reinforcement Learning Journal
2026
less apparent how estimation and control interact. For now, our assessment of the dynamic setting
comes from experiments; we defer theoretical analysis to future work.
3.2
Empirical Evaluation
We conduct preliminary experiments on a synthetic MDP with |S| = 7 states, |A| = 4 actions, and
horizon H = 20. The transition probabilities P and rewards R are generated uniformly at random
from [0, 1], with the former then normalised appropriately.
For our first experiment, we randomly generate a fixed set of m = 100 deterministic policies, which
all agree after the initial d = 2 steps. We run each policy n times, and select the policy with the best
estimated utility. Figure 2a shows the true value of the selected policy as a function of the number of
simulated episodes n. As predicted, depth-dependent seeding consistently outperforms independent
seeing; both methods converge to the optimal value as n increases.
In our second experiment, we implement depth-limited UCT for decision-time planning on the same
MDP. At each decision step, UCT is invoked, and the root action with the highest action value is
executed. The values of the root actions are estimated using simulations. In each simulation, actions
are selected on the basis of UCB values up to depth d = 2; thereafter, actions are chosen according
to a uniform random rollout policy. At each step, the UCT algorithm has to pick a single action,
rather than a policy, to execute, before replanning for the next step. While planning, the “policy”
following this action is constantly updated to balance exploration with exploitation up to depth d. In
our simulations with “independent” and “depth-dependent” seeding, we pass only the root action,
rather than an entire policy, to determine the seed. Although this approach does not find theoretical
support, it still results in clear empirical gains, seen in Figure 2b. Although all three methods perform
better with more simulations, the advantage of (depth-)dependence is pronounced when the number
of simulations is small, inevitable when the agent’s “think time” is limited (Zilberstein, 1996).
In both our experiments, we notice that the dependent seeding scheme outperforms the independent
variant and is indistinguishable from the depth-dependent variant. This is not surprising. However,
to be sure, we also compare the schemes for selecting between π1 and π2 in the MDP constructed
in the proof of Proposition 1, taking care to set rewards to achieve a negative covariance under XD.
Since π1 and π2 do not agree for the entire horizon of H = 2, the independent and depth-dependent
variants are identical. As expected, we observe that the dependent variant performs worse.
We achieve consistent results in our experiments (not shown here) when we vary |S|, |A|, H, and d.
We now progress from our synthetic setup to applications of interest to practitioners. The applica-
tions presented in the next two sections both require planning under significant stochasticity.
(a) Synthetic MDP: Fixed policies.
(b) Synthetic MDP: UCT.
(c) MDP from Figure 1a: π1, π2.
Figure 2: Performance metrics against the number of simulations on synthetic tasks. Results (here
and in Figure 3b) are averages from 200 runs, and show one standard error. In Figure (c), the rewards
are set to r0 = 2, r1 = 4, r2 = 3, r3 = 2, which gives XD a larger variance than XI.

Using Common Random Numbers for Simulation-based Planning with Rollouts
4
Payouts for a Fixed-Term Variable Annuity Fund
A fixed-term variable annuity fund (FTVAF) (Bacinello et al., 2011) is a financial product that
enables retirees to invest in high-yield, high-risk assets such as stocks, which are typically excluded
from conventional retirement schemes due to their volatility. In this collective investment scheme,
participants contribute to a pooled fund and, in return, receive post-retirement annual payments that
vary based on the performance of the underlying investments. Unlike traditional lifelong annuity
products, which provide fixed payments, FTVAF operates over a predetermined, fixed term, and
features variable annual payments. Variable annuities offer the potential for higher payouts. Since
the fund targets retirees, there is a significant probability that some members might pass away during
the fund’s term. In such scenarios, their beneficiaries receive a proportional sum of the corpus. The
challenge in FTVAF management is to negotiate its significantly stochastic environment, made so
both by market volatility (Bacinello et al., 2011) and by mortality (Aalen, 1992).
Managing an FTVAF is a sequential decision-making problem where, every year, we are required to
choose how much to pay as annuity to the members of the fund. The primary objective in FTVAF
management is to maximise the total annuity received by members while they are alive, rather than
maximising the residual wealth passed on to beneficiaries. When a member dies, their share of
the fund ( 1
N of the total corpus, if there are N members) is distributed to their beneficiaries, but
this does not factor into the main optimisation goal. The core challenge is to determine an optimal
strategy for distributing the initial corpus W1 as annuities over the fund’s lifespan, accounting for the
randomness in both investment returns and member mortality. A compact snapshot of the problem
is given in Figure 3a.
Problem.
The MDP (S, A, P, R, H, s1) for the FTVAF problem is expanded as follows. Without
loss of generality, we start with an initial corpus of W1 = 1, since all transitions are proportional.
• Each state is specified by s = (Wh, h, lh, Lh,d) where Wh is the current corpus amount, h is
the elapsed number of years, lh is the fraction of the original member set who are still alive, and
Lh,d = {Lh(x)} is a vector containing the proportion of people of age x in the member set.
• Action ah is a scalar in the range [0, 1], where 0 represents “no payout” and 1 represents “entire
remaining corpus paid out”.
• Each variable of the state evolves, with an increment in h, as follows.
– For the subset of members of age x alive at time h, the number remaining in the next year
Lh+1(x + 1) = Lh(x)

1 −Poisson(Nxλx)
Nx

,
(a) Logical flow of the FTVAF environment.
(b) Average episodic rewards.
Figure 3: Figure (a) explains the sequence of steps in the FTVAF task, while Figure (b) records the
performance of different seeding techniques.

Reinforcement Learning Journal
2026
where λx is the Poisson rate for the particular age x and Nx is the current number of members
in this age group. Simulating mortality using a Poisson process is a standard approach (Aalen,
1992). We set the parameter λx based on the 2003 US vital statistics report (Arias, 2006).
– The revised fraction of people alive is given by lh+1 = P
x Lh+1(x).
– Wh+1 is computed from Wh by first deducting the amount paid as annuity in the current year,
followed by a proportional payment to beneficiaries of expired members, and then accounting
for the growth of the remaining wealth. For the latter, we use the standard model of Geometric
Brownian Motion (Samuelson, 1973), setting parameters of µ = 0.15 and σ = 0.2. Using “Z”
to denote a a standard Gaussian variable, the overall corpus transition is thus
Wh+1 = Wh(1 −ah) ·
lh+1
lh

· e(µ−σ2
2 )+σZ.
• The reward Rh at each time step is the total amount paid out as annuity in the current year: that
is, Wh ah. Additionally, we provide terminal rewards for the two ways in which a simulation path
can terminate,
– A large penalty of lh (h−(H+1)) C1 in case the corpus drops below 5% of the original amount,
relative to the fraction of live subscribers, before the end of tenure. This penalty encourages the
agent to keep the fund solvent throughout the tenure. C1 is set as 5.
– A smaller penalty of WH C2 to discourage the agent from keeping too much wealth in the
corpus up to the end of the tenure. C2 is set as 0.03.
Solution.
We define a simulation-based planning approach that satisfies the assumptions in Section
2, specifically that the policies being considered vary only in the first d = 1 step. This amounts to
single-step lookahead, which is commonly used in applications (Bertsekas & Castanon, 1999; Doshi
et al., 2024). We divide the action space A into 101 steps from 0% of the original amount to 100% of
the original amount. Then we evaluate all 101 branches (values of ah) at the current time, followed
by a simple rollout policy that annually pays out a constant 11% of the remaining corpus. The action
ah with the highest average reward is then chosen for each decision step. The FTVAF environment
is such that the random growth and mortality rates do not depend on the state and action taken. We
only have to set predetermined sequences of samples from the standard Gaussian variables Z and
the mortality outcomes for each year. In the dependent case, the ith simulation of each root action
is evaluated on the same sequence, while in the independent case, the ith simulation of each root
action is evaluated on a different sequence. Under depth-dependence, only the very first transition
of any root action gets its own, independent sample.
Figure 3b compares the episodic reward achieved under the three sampling regimes, when the hori-
zon is fixed to H = 20 years. The simulation also requires an initial population of subscribers; we
draw the ages of these members uniformly at random from [60, 70] years. The plot demonstrates
that dependent and depth-dependent schemes are more effective, especially when the number of
simulations is small. Given the high stochasticity and the large number of actions, independence
even in just the first time step appears to hurt performance.
5
Ludo
Ludo is a strategy-based board game for 2–4 players. As shown in Figure 4a, each player has
4 pieces, distinguished by colour from other players’ pieces. All 4 pieces of a player begin in a
designated starting area. The players then take turns to advance their pieces through a circuit on the
ludo board; the first player to get all 4 of its pieces home is declared the winner. In general, pieces
move on the board according to the outcome of a die roll. For example, if a 3 comes up from a
player’s roll, the player must move one of its eligible pieces by 3 squares. The decision to make is
which piece to advance. There are several special cases in the game, such as repeated moves upon
a “6” outcome, sending an opponent’s piece back to the start by landing on the same square, and

Using Common Random Numbers for Simulation-based Planning with Rollouts
(a) Ludo board
(b) Win percentage (across 5000 games).
Figure 4: Ludo: Figure (a) shows the board, and Figure (b) the performance of simulation-based
planning against an opponent that selects from available actions uniformly at random.
avoiding this very event by occupying designated “safe” squares. We refer the reader to Sorensen
(2023) (creator of “LUDOpy”) for a detailed description of the rules of the game.
We consider a 2-player game in which an agent plays against an opponent that takes random actions.
We use the LUDOpy (Sorensen, 2023) simulator and model the opponent as part of the environment.
In this formulation, there are two main sources of stochasticity: die rolls and opponent moves.
Problem.
The MDP (S, A, P, R, H, s1) for Ludo is formulated as follows.
• The state space is given by S = (δ, p1, p2, p3, p4, ˆp1, ˆp2, ˆp3, ˆp4), where 1 ≤δ ≤6 denotes the
outcome of die roll, and for 1 ≤i ≤4, pi and ˆpi denote the board position of ith piece of agent
and opponent, respectively. This leads to ≈1011 states (Alvi & Ahmed, 2011).
• The action space for agent is given by A = {a1, a2, a3, a4} where executing ai means moving the
ith piece according to die outcome δ. Note that in some states, not all four actions are available.
• For a given (state, action) pair, state transitions depend on three components: game rules, the
outcome of the die roll, and the opponent’s move. Given a state, the chosen action of the agent is
executed on the basis of the outcome δ. If δ ̸= 6, the die is rolled for the opponent, which then
makes its move. The LUDOpy simulator automatically implements exceptions such as repeated
moves on getting a 6. Finally, the die is rolled to obtain the agent’s next state.
• The agent is given a reward of 1 if it wins the game and 0 otherwise.
• The actual length of each game is variable, but we seldom see games exceeding 300 moves.
• s1 is the designated start state of the game when all pieces are in their respective starting area.
Solution.
We implement an agent that uses depth-limited UCT for decision time planning against
an opponent making moves uniformly at random. At each decision step, where at least 2 valid
actions are available, the agent invokes UCT and takes the action with the highest utility, as estimated
using simulations. The search tree comprises decision nodes for the agent’s actions and chance
nodes for die outcomes. In each simulation, actions are selected on the basis of UCB values up to
depth d = 2, and thereafter actions are chosen uniformly at random (this is the rollout phase). We
use predetermined sequences of die outcomes and opponent moves for each round. As before, the
jth simulation of each root action is evaluated on the same sequence in the dependent setting (or
depth-dependent beyond d), otherwise on an independently-sampled sequence.
To blunt the high stochasticity in Ludo games, we run 5000 games between the agent and opponent,
with the opponent always being the first player. Figure 4b reports the win percentage as the number
of simulations is varied. The dependent seeding scheme clearly dominates, highlighting that a simple
seeding trick can provide a significant performance boost for UCT. The less-convincing performance
of the depth-dependent scheme motivates an expansion of our theoretical analysis to UCT.

Reinforcement Learning Journal
2026
6
Related Work
Low variance is a desirable property for simulation-based stochastic estimation procedures.
A
straightforward approach to reduce variance is to simply use more samples or simulations. How-
ever, k2 extra simulations are needed to reduce the standard error by a factor of k. Thus, this
approach is computationally expensive, sometimes even infeasible when compute time is limited.
Over the years, researchers have come up with variance-reduction techniques for various stochastic
estimation (James, 1985; McGeoch, 1992). Prominent approaches include control variates (Laven-
berg & Welch, 1981; Glynn & Szechtman, 2002), antithetic variates (Hammersley & Morton, 1956;
Cheng, 1982), common random numbers (Jucker & Gomez, 1975; Glasserman & Yao, 1992), quasi-
Monte Carlo methods (Niederreiter, 1992; Hung, 2024), stratified sampling and importance sam-
pling (Glasserman, 2004, see Chapter 4), conditioning (Brandimarte, 2014, see Chapter 8), and
moment matching (Jäckel, 2002, see Chapter 10).
Our work focuses on variance reduction using common random numbers (CRN). The idea of us-
ing CRN was originally proposed from a control theoretic perspective (Jucker & Gomez, 1975;
Glasserman & Yao, 1992; Spall, 2003). It was used to improve the comparison between stochastic
simulation outcomes and is broadly equivalent to the practice of setting the seeds of RNGs in rein-
forcement learning and planning. The primary reference for the application of CRN in MDPs is the
thesis of Ng (2003). The main related algorithmic contribution is PEGASUS (Policy Evaluation of
Goodness and Search Using Scenarios) (Ng & Jordan, 2000), designed for efficient policy search
in MDPs and Partially Observable MDPs (POMDPs). The authors illustrate the perspective that by
using CRN, a stochastic MDP can effectively be treated as a distribution of deterministic MDPs.
This same view explains the backward process that we described in sections 1 and 2. However, the
focus of our theoretical analysis is somewhat different from that of PEGASUS (Ng & Jordan, 2000).
The latter argues that the optimiser of an infinite set of policies cannot be found by simulation-based
evaluation unless the simulations are dependent, in the manner of our XD. Our own focus has been
to improve the winner-identification process on a specific family of policies (which agree beyond
some depth) by reducing variance in their evaluations. Interestingly, other theoretical studies have
used CRN as a means to develop sample-efficient PAC reinforcement learning algorithms (Kearns
et al., 1999; Kalyanakrishnan et al., 2025).
The most well-known application of PEGASUS is its use in a model-based reinforcement learn-
ing algorithm for autonomous helicopter flight (Ng et al., 2003). The concept of CRN has also
been used in robotics (Wang et al., 2010) and disease simulation modelling (Stout & Goldie, 2008).
Implementations of many popular optimisation algorithms—such as Trust Region Policy Optimisa-
tion (Schulman et al., 2015) and Evolutionary Strategies (Salimans et al., 2017)—also incorporate
CRN into their workflows. As our own demonstrations on FTVAF and Ludo reinforce, the concept
of CRN is simple to implement and can offer significant performance gains.
7
Conclusion and Future Work
Simulation-based planning is widely used by agents operating in stochastic environments. Imple-
mentations invariably rely on RNGs to generate pseudorandom samples. The question motivating
our work is whether planning can be made more efficient by deliberately controlling the seed of the
underlying RNG. We provide an affirmative response, along with theoretical and empirical support.
All our proposal requires is that the seed for each sampling operation be set as a function of certain
variables (such as the state, action, time step, simulation number, and the policy or root action),
which are typically quite easy to store and update during simulations.
Our theoretical analysis shows that an “obvious” way of seeding, by which the policies being com-
pared are evaluated on the same set of MDPs, can potentially lead to a higher variance in the value
difference estimate. However, this anomaly appears to require a certain interaction between the poli-
cies and the underlying task, which is quite uncommon in practice, including in our own evaluations

Using Common Random Numbers for Simulation-based Planning with Rollouts
on two real-world applications. We also develop a “depth-dependent” alternative that is safer in
theory, and remains quite effective in practice.
Our current analysis stops at upper-bounding the variance of our proposed estimator, and does not
explicitly incorporate this property into sample-complexity bounds. Also, our simplification does
not model dynamic algorithms such as UCT, which do not explore policies uniformly. These are av-
enues for future work. On the practical side, extending evaluations to an even broader range of tasks
could provide pointers for refining our framework. We publish code to replicate all our experiments
(submitted for review) and to enable researchers to implement CRN in other applications.
References
Odd O Aalen. Modelling Heterogeneity in Survival Analysis by the Compound Poisson Distribution.
The Annals of Applied Probability, pp. 951–972, 1992.
Faisal Alvi and Moataz Ahmed. Complexity Analysis and Playing Strategies for Ludo and its Variant
Race Games. In 2011 IEEE Conference on Computational Intelligence and Games (CIG’11), pp.
134–141. IEEE, 2011.
Elizabeth Arias. United States Life Tables, 2003. National Vital Statistics Reports Vol. 54, No. 14,
National Center for Health Statistics, Hyattsville, MD, 2006.
Anna Rita Bacinello, Pietro Millossovich, Annamaria Olivieri, and Ermanno Pitacco. Variable an-
nuities: A unifying valuation approach. Insurance: Mathematics and Economics, 49(3):285–297,
2011.
Radha-Krishna Balla and Alan Fern. UCT for Tactical Assault Planning in Real-Time Strategy
Games. In Proceedings of the 21st International Joint Conference on Artificial Intelligence, pp.
40–45, 2009.
Dimitri P Bertsekas. Rollout Algorithms: An Overview. In IEEE Conference on Decision and
Control, volume 1, pp. 448–449. IEEE, 1999.
Dimitri P Bertsekas. Rollout Algorithms for Discrete Optimization: A Survey. In Handbook of
Combinatorial Optimization, volume 5, pp. 2989–3013. Springer New York, 2013.
Dimitri P Bertsekas and David A Castanon. Rollout Algorithms for Stochastic Scheduling Problems.
Journal of Heuristics, 5(1):89–108, 1999.
Dimitri P Bertsekas, John N Tsitsiklis, and Cynara Wu. Rollout Algorithms for Combinatorial
Optimization. Journal of Heuristics, 3(3):245–262, 1997.
Paolo Brandimarte. Handbook in Monte Carlo Simulation: Applications in Financial Engineering,
Risk Management, and Economics. John Wiley & Sons, 2014.
Murray Campbell, A Joseph Hoane Jr, and Feng-hsiung Hsu. Deep Blue. Artificial Intelligence, 134
(1-2):57–83, 2002.
Russell CH Cheng. The Use of Antithetic Variates in Computer Simulations. Journal of the Opera-
tional Research Society, 33(3):229–237, 1982.
Tuan Dam, Georgia Chalvatzaki, Jan Peters, and Joni Pajarinen. Monte-Carlo Robot Path Planning.
IEEE Robotics and Automation Letters, 7(4):11213–11220, 2022.
Hastyn Doshi, Ayush Tripathi, Keshav Agarwal, Harshad Khadilkar, and Shivaram Kalyanakrish-
nan. Linear-time optimal deadlock detection for efficient scheduling in multi-track railway net-
works. In Thirty-third International Joint Conference on Artificial Intelligence (IJCAI 2024), pp.
5799–5807. ijcai.org, 2024.

Reinforcement Learning Journal
2026
Alhussein Fawzi, Matej Balog, Aja Huang, Thomas Hubert, Bernardino Romera-Paredes, Moham-
madamin Barekatain, Alexander Novikov, Francisco J R. Ruiz, Julian Schrittwieser, Grzegorz
Swirszcz, et al. Discovering faster matrix multiplication algorithms with reinforcement learning.
Nature, 610(7930):47–53, 2022.
Paul Glasserman. Monte Carlo Methods in Financial Engineering. Springer, 2004.
Paul Glasserman and David D. Yao. Some Guidelines and Guarantees for Common Random Num-
bers. Management Science, 38:884–908, 1992.
Peter W Glynn and Roberto Szechtman. Some New Perspectives on the Method of Control Variates.
In Monte Carlo and Quasi-Monte Carlo Methods 2000: Proceedings of a Conference held at
Hong Kong Baptist University, Hong Kong SAR, China, November 27–December 1, 2000, pp.
27–49. Springer, 2002.
John Michael Hammersley and Keith William Morton. A New Monte Carlo Technique: Antithetic
Variates. In Mathematical Proceedings of the Cambridge Philosophical Society, volume 52, pp.
449–475. Cambridge University Press, 1956.
Carl-Johan Hoel, Katherine Driggs-Campbell, Krister Wolff, Leo Laine, and Mykel J Kochender-
fer. Combining Planning and Deep Reinforcement Learning in Tactical Decision Making for
Autonomous Driving. IEEE Transactions on Intelligent Vehicles, 5(2):294–305, 2019.
Zhiming Hu, James Tu, and Baochun Li. Spear: Optimized Dependency-Aware Task Scheduling
with Deep Reinforcement Learning. In International Conference on Distributed Computing Sys-
tems, pp. 2037–2046, 2019.
Ying-Chao Hung. A review of Monte Carlo and quasi-Monte Carlo sampling techniques. Wiley
Interdisciplinary Reviews: Computational Statistics, 16(1):e1637, 2024.
Peter Jäckel. Monte Carlo Methods in Finance. John Wiley & Sons, 2002.
BAP James. Variance Reduction Techniques. Journal of the Operational Research Society, 36(6):
525–530, 1985.
James V. Jucker and Jorge Alberto Garcia Gomez. Policy-comparing Simulation Experiments: De-
sign and Analysis. Decision Sciences, 6:631–645, 1975.
Shivaram Kalyanakrishnan, Sheel Shah, and Santhosh Kumar Guguloth. A view of the certainty-
equivalence method for pac rl as an application of the trajectory tree method. In Proceedings
of the Twenty-fourth International Conference on Autonomous Agents and Multiagent Systems
(AAMAS 2025), pp. 1079–1087. IFAAMAS/ACM, 2025.
Michael Kearns, Yishay Mansour, and Andrew Ng. Approximate Planning in Large POMDPs via
Reusable Trajectories. Advances in Neural Information Processing Systems, 12, 1999.
Levente Kocsis and Csaba Szepesvári. Bandit based Monte-Carlo Planning. In European Conference
on Machine Learning, pp. 282–293. Springer, 2006.
Stephen S Lavenberg and Peter D Welch. A Perspective on the Use of Control Variables to Increase
the Efficiency of Monte Carlo Simulations. Management Science, 27(3):322–335, 1981.
Jacek Ma´ndziuk and Maciej ´Swiechowski.
UCT in Capacitated Vehicle Routing Problem with
Traffic Jams. Information Sciences, 406:42–56, 2017.
Daniel J Mankowitz, Andrea Michi, Anton Zhernov, Marco Gelmi, Marco Selvi, Cosmin Paduraru,
Edouard Leurent, Shariq Iqbal, Jean-Baptiste Lespiau, Alex Ahern, et al. Faster sorting algorithms
discovered using deep reinforcement learning. Nature, 618(7964):257–263, 2023.

Using Common Random Numbers for Simulation-based Planning with Rollouts
Catherine McGeoch. Analyzing Algorithms by Simulation: Variance Reduction Techniques and
Simulation Speedups. ACM Computing Surveys (CSUR), 24(2):195–212, 1992.
Teresa Neto, Miguel Constantino, Isabel Martins, and João Pedro Pedroso. A multi-objective Monte
Carlo tree search for forest harvest scheduling. European Journal of Operational Research, 282
(3):1115–1126, 2020.
Andrew Ng.
Shaping and policy search in Reinforcement learning.
Dissertation of Andrew
Ng, 2003. URL https://rail.eecs.berkeley.edu/deeprlcourse-fa17/docs/
ng-thesis.pdf.
Andrew Ng and Michael Jordan.
PEGASUS: A Policy Search Method for Large MDPs and
POMDPs. In Proceedings of the Sixteenth Conference on Uncertainty in Artificial Intelligence,
pp. 406–415, 2000.
Andrew Ng, H jin Kim, Michael Jordan, and Shankar Sastry. Autonomous Helicopter Flight via
Reinforcement Learning. Neural Information Processing Systems, 2003.
Harald Niederreiter. Random Number Generation and Quasi-Monte Carlo Methods. SIAM, 1992.
Chris Paxton, Vasumathi Raman, Gregory D Hager, and Marin Kobilarov. Combining Neural Net-
works and Tree Search for Task and Motion Planning in Challenging Environments. In 2017
IEEE/RSJ International Conference on Intelligent Robots and Systems (IROS), pp. 6059–6066.
IEEE, 2017.
Stuart Russell and Peter Norvig. Artificial Intelligence: A Modern Approach. Prentice Hall, 2010.
Tim Salimans, Jonathan Ho, Xi Chen, and Ilya Sutskever. Evolution Strategies as a Scalable Alter-
native to Reinforcement Learning. ArXiv, abs/1703.03864, 2017.
Paul A Samuelson. Mathematics of Speculative Price. SIAM Review, 15(1):1–42, 1973.
John Schulman, Sergey Levine, Pieter Abbeel, Michael Jordan, and Philipp Moritz. Trust Region
Policy Optimization. In International Conference on Machine Learning, pp. 1889–1897. PMLR,
2015.
Marwin HS Segler, Mike Preuss, and Mark P Waller. Planning chemical syntheses with deep neural
networks and symbolic AI. Nature, 555(7698):604–610, 2018.
David Silver, Aja Huang, Chris J Maddison, Arthur Guez, Laurent Sifre, George Van Den Driessche,
Julian Schrittwieser, Ioannis Antonoglou, Veda Panneershelvam, Marc Lanctot, et al. Mastering
the game of Go with deep neural networks and tree search. Nature, 529(7587):484–489, 2016.
David Silver, Julian Schrittwieser, Karen Simonyan, Ioannis Antonoglou, Aja Huang, Arthur Guez,
Thomas Hubert, Lucas Baker, Matthew Lai, Adrian Bolton, et al. Mastering the game of Go
without human knowledge. Nature, 550(7676):354–359, 2017.
David Silver, Thomas Hubert, Julian Schrittwieser, Ioannis Antonoglou, Matthew Lai, Arthur Guez,
Marc Lanctot, Laurent Sifre, Dharshan Kumaran, Thore Graepel, et al. A general reinforcement
learning algorithm that masters chess, shogi, and Go through self-play. Science, 362(6419):1140–
1144, 2018.
Simon L.B. Sorensen. LUDOpy. https://github.com/SimonLBSoerensen/LUDOpy,
2023. Accessed: 2026-02-04.
James C. Spall. Introduction to Stochastic Search and Optimization: Estimation, Simulation, and
Control. Wiley, 2003.
Natasha K Stout and Sue J Goldie. Keeping the Noise Down: Common Random Numbers for
Disease Simulation Modeling. Health Care Management Science, 11(4):399–406, 2008.

Reinforcement Learning Journal
2026
Richard S Sutton and Andrew G Barto. Reinforcement Learning: An Introduction. MIT Press, 2018.
Francesco Trotti, Alessandro Farinelli, and Riccardo Muradore. Path Re-Planning with Stochastic
Obstacle Modeling: A Monte Carlo Tree Search Approach. In 2024 IEEE/RSJ International
Conference on Intelligent Robots and Systems (IROS), pp. 8017–8022. IEEE, 2024.
Edoardo Vittori, Amarildo Likmeta, and Marcello Restelli. Monte Carlo Tree Search for Trading
and Hedging. In Proceedings of the Second ACM International Conference on AI in Finance, pp.
1–9, 2021.
Jack M. Wang, David J. Fleet, and Aaron Hertzmann. Optimizing Walking Controllers for Uncertain
Inputs and Environments. ACM Transactions on Graphics, 29(4), 2010.
Shlomo Zilberstein. Using anytime algorithms in intelligent systems. AI magazine, 17(3):73–73,
1996.