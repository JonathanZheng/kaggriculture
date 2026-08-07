---
title: '[1910.09259] Bayesian Optimization Allowing for Common Random Numbers'
id: pdf-document-3
tags:
- kaggriculture-agent-training-techniques-ab3404
created: '2026-08-06T17:17:29.580918Z'
updated: '2026-08-06T19:43:03.813374Z'
source: https://arxiv.org/pdf/1910.09259
source_domain: arxiv.org
fetched_at: '2026-08-06T17:17:29.580546Z'
fetch_provider: builtin
status: review
type: note
tier: institutional
content_type: paper
deprecated: false
summary: Allowing for Common Random Numbers
raw_file: raw/pdf-document-3.pdf
doi: arXiv:1910.09259
utility_score: 14.0
citation_count: 27
venue: Operational Research
is_retracted: false
---

Bayesian Optimization
Allowing for Common Random Numbers
Michael Pearce
Complexity Science
University of Warwick
Coventry, UK
Matthias Poloczek ∗
Uber AI
San Francisco, CA
Juergen Branke
Wawrwick Business School
Coventry, UK
October 22, 2019
Abstract
Bayesian optimization is a powerful tool for expensive stochastic black-box optimization
problems such as simulation-based optimization or machine learning hyperparameter tuning.
Many stochastic objective functions implicitly require a random number seed as input.
By
explicitly reusing a seed a user can exploit common random numbers, comparing two or more
inputs under the same randomly generated scenario, such as a common customer stream in a job
shop problem, or the same random partition of training data into training and validation set for a
machine learning algorithm. With the aim of ﬁnding an input with the best average performance
over inﬁnitely many seeds, we propose a novel Gaussian process model that jointly models both
the output for each seed and the average.
We then introduce the Knowledge Gradient for
Common Random Numbers that iteratively determines a combination of input and random
seed to evaluate the objective and automatically trades oﬀreusing old seeds and querying
new seeds, thus overcoming the need to evaluate inputs in batches or measuring diﬀerences of
pairs as suggested in previous methods. We investigate the Knowledge Gradient for Common
Random Numbers both theoretically and empirically, ﬁnding it achieves signiﬁcant performance
improvements with only moderate added computational cost.
1
Introduction
We consider the problem of expensive stochastic optimization with limited evaluations,
arg max
x∈X
E[θ(x, s)],
(1)
where θ(x, s) is a real valued output, X ⊂Rd is the solution space, usually given by box constraints
for continuous variables, or a set of discrete alternatives. The parameter s represents all of the
stochasticity in the objective, i.e., θ(x, s) is deterministic. For example, s may be the seed of a
pseudo random number generator that is called within a simulator. Hence evaluating multiple x
with the same s will reuse a set of common random numbers (CRN). Alternatively, the seed s and
random number stream uniquely deﬁne a “scenario” passed to the objective function, and the aim
of optimization is to ﬁnd an x ∈X that is the best averaged over all possible randomly generated
scenarios. Example applications include
∗work was performed whilst at University of Arizona, Tuscon, AZ
1
arXiv:1910.09259v1  [stat.ML]  21 Oct 2019

Control and Reinforcement Learning: x are parameters of a control policy, s deﬁnes a
randomly generated environment (e.g. maze, race track, terrain) and θ(x, s) is ﬁnal reward.
Machine Learning: x are hyperparameters of a machine learning algorithm or model, s
deﬁnes a random split of training data into train and validation sets, and θ(x, s) is accuracy.
Simulation Optimization: In many optimization problems, a solution x can only be eval-
uated by a stochastic simulator θ(x, s) whose seed s we may choose.
In this work we empirically investigate the following two simulation optimization applications.
Inventory Management: x are target inventory levels below which more stock is ordered,
s deﬁnes a random stream of customers and θ(x, s) is proﬁt.
Base Location: x are spatial locations of ambulance bases, s deﬁnes times and locations of
patients randomly appearing across the map, and θ(x, s) is average ambulance journey time.
From a surrogate modelling perspective, as a result of using CRN, the noise corrupting the objective
output has covariance for outputs with the same seed. This is in contrast to the common assumption
of independent noise for the objective outputs. For example, the seed s may inﬂuence the diﬃculty
of a randomly generated scenario, and the performance of all solutions x ∈X degrades for diﬃcult
scenarios and improves for easy scenarios.
Traditionally, CRN has been exploited by considering the reduction in variance of performance
diﬀerences, θ(x, s) −θ(x′, s), as CRN typically induces a positive correlation in noise, and
Var(θ(x, ·) −θ(x′, ·)) = Var(θ(x, ·)) + Var(θ(x′, ·)) −2Cov(θ(x, ·), θ(x′, ·)).
There have been several previous works that focus on evaluating pairs of candidates or multiple
comparisons either “with CRN” or “without CRN”.
In this work we take a diﬀerent perspective. The domain of the objective is the cross-product
of the solution space and positive integer seeds X × {1, 2, ....} and we refer to this domain as
the acquisition space. Therefore, the surrogate model is deﬁned over X × N+ and an optimization
algorithm needs to propose input pairs (x, s) ∈X ×N+ and evaluate θ(x, s) to learn argmaxx¯θ(x) =
arg maxx E[θ(x, ·)]. Given this perspective, we emphasize that the beneﬁt in using CRN comes from
the emergent structure in the noise, i.e., how the output for a single seed is uniquely diﬀerent from
the average over seeds,
ϵs(x) = θ(x, s) −¯θ(x).
(2)
In particular, if ϵ1(x) = o1 is the constant function, this implies that argmaxx¯θ(x) = argmaxxθ(x, 1)
and it is suﬃcient to optimize the single seed s = 1. Thus, ﬁrst we propose a Gaussian process
model for θ(x, s) that also yields a method for inferring ¯θ(x) and is a generalization of standard
models. Second, we propose the Knowledge Gradient for Common Random Numbers (KGCRN)
that quantiﬁes the value of a new point in X × N+ for learning the optimizer of the average over
inﬁnitely many seeds, argmax ¯θ(x). Optimizing KGCRN determines the most beneﬁcial combination
of solution x executed with seed s to eﬃciently learn argmaxx¯θ(x).
The KGCRN algorithm is
therefore able to automatically trade-oﬀthe beneﬁts of evaluating x with a previously evaluated
seed, thereby utilizing CRN, and of evaluating x with a fresh new seed, by simply maximizing the
expected beneﬁt. This removes both, the need to observe multiple x simultaneously in a batch
2

with CRN or the need to consider diﬀerences in pairs of outputs evaluated with CRN. However, we
point out that our KGCRN algorithm can easily be extended to batch acquisition, e.g., using the
technique of [26].
In the following section we brieﬂy summarize related work, then formally deﬁne the problem in
Section 3. Section 4 describes and motivates the proposed surrogate model and Section 5 derives the
new acquisition procedure and discuses practicalities. In Section 6 we draw parallels with a previous
approach based on pairwise sampling. An empirical evaluation on both synthetic experiments and
the two simulation optimization applications mentioned above are presented in Section 7. The
paper concludes in Section 8.
2
Literature Review
The use of common random numbers (CRN) can be applied to any stochastic optimization problem
where the user can control the randomness of the objective.
A typical use case in stochastic
computer simulation is Ranking and Selection, the problem of ﬁnding the best from a ﬁnite (small)
set of uncorrelated solutions. In such a problem setting, a user is able to perform repeated evaluation
of all solutions, see [13] and [5] for a summary of frequentist and Bayesian techniques respectively.
Combining CRN with ranking and selection has been considered with two-stage methods [14, 3] that
initially sample all solutions multiple times to learn noise covariance structure and a second stage
to exploit the learnt structure. [7] further investigate the second stage of the two stage process.
More recently, a sequential method has been proposed by [8] that keeps track of all sampled seeds
and uses the same series of seeds for all candidates.
When the candidate solutions have associated features that can inform simulation output, then
surrogate models can aid the optimization and enable search over much larger (possibly inﬁnite)
spaces X. Gaussian Random Fields allow to deﬁne a correlated prior over outputs that depends
on similarity in inputs across the space. Gaussian processes (GP) [19], or Kriging [1], are often em-
ployed when the search space is numerical, i.e., continuous or integer. [11] consider the optimization
of a deterministic function using a Gaussian process. [10] and [21] among many others consider
noisy functions assuming independent noise. For integer ordered spaces, or any lattice/network,
one may employ Gaussian Markov Random Fields [20] for faster computation. The consequence
of GP modelling with correlated noise has been considered by [2] when assuming constant noise
correlation across the solution space X. [28] propose a method to combine a GP with CRN for
optimization. They sample either a single solution or a pair under a new seed in each iteration.
In this work we consider the seed s a (categorical) input to the objective θ(x, s) and the target of
optimization ¯θ(x) is the objective with the s argument “integrated out”. Hence this work is related
to optimization of functions with (continuous) integrals [24] or simulation optimization with an
uncertain simulation input parameter [16]. Both methods sequentially determine a solution and
input parameter in order to optimize the objective integrated over input parameters. In such a
problem setting the surrogate model and data collection are deﬁned over the multidimensional
domain of decision variables and input parameters. However, in the CRN setting, the variable
to be averaged out is categorical and there is no “similarity” over seeds. In this work we show
how the structural assumptions of CRN lead to a speciﬁc model design and interactions with the
acquisition procedure. This results in a dynamic acquisition search space yet the algorithm still
maintains minimal computational increase over an equivalent non-CRN algorithm.
3

3
Problem Deﬁnition
Let θ : X × N+ →R be an expensive-to-evaluate, real valued function with arguments composed
of a real valued solution x ∈X ⊂Rd and a nominal positive integer seed s ∈N+ and the domain is
the acquisition space ˜X = X × N+. We refer to θ(x, s) as the objective function. The random seed
s controls all stochasticity in the function, i.e., θ(x, s) is deterministic. The aim is to identify the
solution x from the solution space X that maximizes the expectation of the objective over random
number streams
arg max
x
¯θ(x) = arg max
x
E[θ(x, ·)]
and we refer to ¯θ(x) as the target. There is a limited budget of N objective function calls, and for
each call, the user can choose a seed s and a decision variable x, then observe y = θ(x, s). Function
evaluations may be collected sequentially so that after n measurements the user may determine the
x and s for the (n + 1)th function evaluation.
If every call to the function uses a new unique random seed, the problem reduces to standard
stochastic optimization and the user only needs to determine x values for each evaluation of θ(x, s).
The problem considered here is therefore a more general setting that allows the reuse of random
number seeds by making the argument s explicit.
4
A Surrogate Model for Simulation with Common Random
Numbers
Given a budget of N calls to θ(x, s), the proposed Bayesian optimization algorithm has two phases,
an initialization phase where we evaluate a small number of candidates ninit ≪N, chosen as a
space ﬁlling design in X × {1, 2, 3, 4, 5}. That is, we instantiate ﬁve (randomly chosen) seeds to
collect data points that are then used to ﬁt a Gaussian process model. The GP model is combined
with an acquisition function (inﬁll criterion) to sequentially allocate the remaining N −ninit points
of the budget, updating the model after each new point and determining the next point. We ﬁrst
describe our model for θ(x, s) and then propose the Knowledge Gradient for Common Random
Numbers in Section 5.
4.1
The Gaussian Process Generative Model
A generative model is a probability distribution over all observable and unobservable quantities
and such a model can be sampled to generate realizations of all variables thereby synthesizing
data. Inference is the task of estimating the unobserved variables that are consistent with the
generative model and the observed quantities. In the case of optimization with CRN, we desire a
generative model with two properties. First, sampling outputs from the generative model assuming
each output comes from a diﬀerent seed must recover a model used without CRN. Second, the seeds
are labeled with arbitrary numbers, in particular, there is no exploitable “neighborhood” between
seeds.
Following previous works without CRN, we ﬁrst assume that the target, ¯θ(x), is a realization of
a Gaussian process with constant prior mean ¯µ and covariance given by a kernel such as a 5
2-Mat´ern
or squared exponential,
¯θ(x) ∼GP
 ¯µ, k¯θ(x, x′)

.
(3)
4

When all seeds are unique, e.g., si = i, output y values are generated by adding independent and
identically distributed Gaussian noise y ∼N(¯θ(x), σ2
ϵ (x)). Given n solutions Xn = (x1, ..., xn),
the vector of outputs, Y n = (θ(x1, 1), ..., θ(xn, n)), is assumed to be a single multivariate Gaussian
random vector with the same and a covariance matrix composed of a kernel matrix and diagonal
noise matrix
Y n ∼N
 ¯µ, k¯θ(Xn, Xn) + diag(σ2
ϵ (Xn))

.
(4)
For θ(x, s) in the CRN setting, we require a kernel over ˜X = X × N+ that when evaluated for
unique seeds recovers the above covariance matrix. To satisfy all zero oﬀ-diagonal elements for
unequal seeds, we require a Kronecker delta function over seeds (white noise), to model covariance
in outputs for the same seed we require another kernel over X × X. We propose the following
model for the objective,
θ(x, s) ∼GP
 ¯µ, k¯θ(x, x′) + δs′skϵ(x, x′)

,
(5)
where kϵ(x, x′) is the diﬀerence kernel of the diﬀerence function ϵs(x) between the target and
the objective function for a particular seed and must satisfy kϵ(x, x) = σ2
ϵ (x).
We return to
design of kϵ(x, x′) shortly. µ0(x, s) = ¯µ is the constant prior mean. Given a tuple of input pairs
˜Xn = ((x, s)1, ..., (x, s)n), the generative distribution of Y n is thus
Y n ∼N
 ¯µ, k¯θ(Xn, Xn) + 1Sn ◦kϵ(Xn, Xn)

,
(6)
where ◦denotes matrix element-wise (Hadamard) product and 1Sn ∈[0, 1]n×n is a binary mask-
ing matrix with elements equal to one at (i, j) when si = sj.
Hence for the noise matrix,
1Sn ◦kϵ(Xn, Xn), the diagonal and also any oﬀ-diagonal pairs where si = sj are non-zero with
corresponding covariance kϵ(xi, xj). The model encodes the functional form of the objective as
target and diﬀerence functions, ϵs(x),
θ(x, s)
=
¯θ(x) + ϵs(x)
(7)
where the ϵs(x) are independent and identically distributed GP realizations
ϵ1(x), ϵ2(x), ... ∼GP
 0, kϵ(x, x′)

.
(8)
This model structure has multiple desirable properties. Firstly, by design it mirrors the standard
model for non-CRN use cases, y = ¯θ(x)+ϵ, where it is commonly assumed that all ϵ are independent
Gaussian variable realizations.
With CRN, the “noise” terms ϵs(x) are independent Gaussian
process realizations. Secondly, kϵ(x, x′) dictates the covariance in diﬀerences from the target at x
and x′ induced by CRN, we discuss our choice below. Thirdly, kϵ(x, x′) is typically a parametric
function whose hyperparameters are learnt from multiple realizations, ϵ1(x), ϵ2(x), ..., of a single
GP and each seed may be viewed as a task in a multi-task model. This diﬀers slightly from other
multi-task models commonly used for multi-ﬁdelity optimization [23, 18], or for multi-objective
optimization [17], where one task is not necessarily the same as others and a unique GP model
for each task may be more suitable. However, because all ϵs(x) come from a single common GP,
the kernel kϵ(x, x′) must have the ﬂexibility to model how the objective for any seed may diﬀer
from the target. We assume a decomposition of the diﬀerence functions, ϵs(x), into three parts: a
constant oﬀset os, a bias function bs(·), and white noise ws(·):
θ(x, s)
=
¯θ(x) + ϵs(x) =
¯θ(x) + os + bs(x) + ws(x).
(9)
5

Firstly, to capture the notion that some seeds may result in scenarios that are “easy” and others
“hard” for all inputs x, ϵs(x) may contain a global oﬀset modeled by the constant kernel,
os(x) ∼GP(0, k(x, x′) = η2),
(10)
where the sample function is constant for all x and hence denoted by os ∼N(0, η2). Secondly,
to capture the notion that similar solutions should have similar outputs given the same seed, we
include a “bias” function modelled with another Mat´ern or squared exponential kernel,
bs(x) ∼GP
 0, k(x, x′) = kb(x, x′)

.
(11)
Thirdly, to capture any other eﬀects not modelled by os and bs(x), such as discontinuities, we follow
[2] and [28] and include a realization of white noise
ws(x) ∼GP
 0, k(x, x′) = δx′xσ2
w

.
(12)
Therefore, this functional form of θ(x, s) is a realization of the Gaussian process
θ(x, s)
∼
GP
 ¯µ, k¯θ(x, x′) + δss′(η2 + kb(x, x′) + σ2
wδxx′)

(13)
=
GP
 ¯µ, k(x, s, x′, s′)

.
(14)
See Figure 1 for example realizations. Although this is a general model, to simplify parameter
learning in practice we assume parameter sharing between k¯θ(x, x′) and kb(x, x′) such that a CRN
model has only two more hyperparameters than its corresponding non-CRN model. We discuss
in more detail in Section 5.2.1. For the rest of this section, we assume that all kernels are known
functions and the unknown θ(x, s) are to be inferred.
4.2
Inferring the Objective θ(x, s)
We denote an observation at time n as (xn, sn, yn), the sequence of observed solutions as (x1, ..., xn) =
Xn, the sequence of observed seed values as Sn and the sequence of input pairs, ˜xi = (xi, si), as
(˜x1, , ..., ˜xn) = ˜Xn. The vector of observed outputs is denoted (y1, ..., yn) = Y n. And, abusing nota-
tion, we also treat these as sets, e.g., ˜x ∈˜Xn, and use both (x, s) and ˜x interchangeably to represent
an input pair. The dataset of observed inputs and outputs we denote Dn = ((˜x1, y1), ..., (˜xn, yn)).
Inferring the underlying realization of θ(x, s) can be done analytically using the Bayesian update
equations for multivariate Gaussian random variables,
θ(x, s)|Dn
∼
GP
 µn(x, s), kn(x, s, x′s′)

µn(x, s)
=
µ0(x, s) −k0(x, s, ˜Xn)K−1(Y n −µ0( ˜Xn))
(15)
kn(x, s, x′, s′)
=
k0(x, s, x′, s′) −k0(x, s, ˜Xn)K−1k0( ˜Xn, x′, s′)
(16)
where k0(x, s, x′s′) is any positive semi-deﬁnite kernel over X × N+. The matrix K = k0( ˜Xn, ˜Xn)
is the generative covariance for Y n. For the rest of this work, we use the shorthand E[1] . Note that
there is no added identity matrix as in Equation (4), thus the model assumes deterministic outputs
for any given input pair (x, s). At ﬁrst, this may appear at odds with the white-noise assumption.
The posterior mean predicts a sum of GP realizations µn(x, s) = En
¯θ(x) + os + bs(x) + ws(x)

.
White noise has zero spatial correlation; at observed input pairs, (xi, si) ∈˜Xn, the predicted white
noise realization is informed by data and En[wsi(xi)] ̸= 0 (almost surely), while at unobserved input
pairs, it is not informed by data and En[ws(x)] = 0. As a result, the posterior mean discontinuously
interpolates the data as shown in Figure 2.
6

G
G
0
20
40
60
80
100
−2
−1
0
1
2
3
General Model
X
Y
G G
G
G G
G G
G G
G
G
G
G
G
G
G
G G G
G G G G
G G
G G
G
G G
G G
G G
G
G
G
G
G
G
G
G G G
G G G G
G G
G G
G G
G
G
G G
G
G G G
G G
G
G
G
G G
G
G
G
G G
G
G G
G G
G
G
G G
G
G G G
G G
G
G
G
G G
G
G
G
G G
G
G
G
Target
s=1
s=2
G
G
0
20
40
60
80
100
−3
−2
−1
0
1
2
3
Biases Only
X
Y
G
G
G
G G G G
G
G G G G G
G
G
G
G G
G
G
G G G G
G
G
G
G
G G G G
G
G G G G G
G
G
G
G G
G
G
G G G G
G
G G G G
G
G G G G G
G
G
G G
G
G
G
G G
G
G
G
G
G G
G G G G
G
G G G G G
G
G
G G
G
G
G
G G
G
G
G
G
G G
G
G
0
20
40
60
80
100
−2
−1
0
1
2
3
Offsets Only
X
Y
G G G G
G
G G
G
G G G
G
G G
G
G
G
G G
G G G G G G
G G G G
G
G G
G
G G G
G
G G
G
G
G
G G
G G G G G G
G G G G
G
G G
G
G G G
G
G G
G
G
G
G G
G G G G G G
G G G G
G
G G
G
G G G
G
G G
G
G
G
G G
G G G G G G
G
G
0
20
40
60
80
100
−3
−2
−1
0
1
2
3
Offsets and White Noise, Dense X
X
Y
GG
GGGGGG
G
GGG
G
G
GGGG
G
GG
G
G
GGGGG
G
G
G
G
G
G
GGGGG
GGG
G
G
G
GGGGGG
GG
G
GGGG
GG
GG
GGGG
GG
GGG
G
GGG
GG
G
G
GG
G
GG
G
G
GGGG
GGGGGG
G
G
GG
GGGGG
G
GGGG
GG
GG
GG
GGG
G
G
G
GGGGGGG
G
GG
GG
GG
GG
GG
GG
GG
G
GG
GGG
G
GG
GG
GG
GGGGG
GGG
G
G
G
G
GGG
G
G
G
G
GG
GG
GGGG
GGGGG
G
GG
GGGGG
GG
GGGG
G
G
G
G
GGGG
G
GGGGGGGGGG
GG
G
GGGG
G
GG
GGGG
GG
G
GG
G
G
G
GGG
GG
G
GGG
G
G
G
GG
GGGG
G
GGGG
G
G
GGGG
G
GGGGGGGGGGGGGG
GG
G
GGG
G
G
G
GGGGG
GG
G
G
GG
GGG
GGG
G
GG
GGGGG
GGG
G
GGGGG
G
GG
G
GG
G
GG
GGGGG
G
G
GGGGG
GGG
GG
G
G
G
GGGG
G
GGGGG
GG
G
GGG
G
GGG
G
G
G
G
GG
GGG
G
GGGGG
G
GGG
G
G
GGG
G
G
GGG
GGGG
G
GG
G
GG
G
G
G
GGG
G
GG
GG
GG
G
GGG
GG
G
G
GGG
G
GG
GGGGGGGGGGGG
G
GGG
G
GGG
GGG
G
GGG
G
G
GGG
GGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGG
GGG
G
GG
GGGG
G
GG
G
G
GGGGG
GGG
G
G
G
GG
GGG
G
GGGG
G
G
G
GGG
GGGGGGG
G
GG
GGGGGG
GG
G
G
GG
G
G
G
G
GG
G
G
G
G
GGGGGG
G
GGGG
G
GGG
GG
G
G
G
GG
GGGGG
GG
GG
GG
G
G
G
G
G
G
G
G
GGG
GG
GG
G
G
GG
G
GGG
GG
G
G
GGGG
GG
GG
G
G
GG
GGGG
GG
G
GG
GG
G
G
GG
GG
GGGGG
G
GGGG
G
G
G
GGG
GG
GGG
G
GGGGG
GGG
GGG
G
GGG
G
G
G
GGG
G
G
G
G
G
GG
GG
G
GG
GG
G
G
GGGG
GG
G
G
GG
G
GG
G
GG
GG
GGGG
GG
G
GG
GG
G
GGGG
GGG
G
GGGGG
GG
GGGGG
G
GG
GG
GGGGGG
G
GG
G
G
G
G
GG
G
GGG
G
G
G
GGGGGGG
G
GGG
G
G
G
G
G
G
GGGGGG
G
G
G
GGG
GG
G
G
G
G
G
GGGGG
GGG
GGG
GGG
G
G
GG
GG
G
GGGGG
G
GG
GGGGGGGG
GGGGG
G
G
G
GGG
G
GGG
G
G
GG
G
GGG
G
GG
GG
G
G
GGGGGG
GGGGGGG
GGGG
GG
G
GG
G
GGG
G
G
G
G
G
GGG
G
G
G
GGGGG
G
G
G
GG
GGG
GG
GGG
GGGG
G
G
G
G
GGG
GG
GGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGG
Figure 1: Samples from the generative model.
In all plots, lines show ¯θ(x) and ¯θ(x) + os +
bs(x) (no white noise), points show θ(x, s) (including white noise). Left plots: an algorithm must
evaluate multiple seeds to ﬁnd optimum. Right plots: an algorithm can optimize one seed to ﬁnd
arg max ¯θ(x).
4.3
Inferring the Target ¯θ(x)
The model of θ(x, s) and collected data is over the acquisition space X × N+ while the aim of the
optimization is to maximize ¯θ(x) over solution space X. The target is the objective averaged over
inﬁnite seeds and therefore the GP model of θ(x, s) averaged over inﬁnite seeds induces another
GP for the target ¯θ(x) as follows.
Lemma 1 For any given kernel over X × N+ that is of the form k¯θ(x, x′) + δss′kϵ(x, x′), and a
dataset of n input-output triplets Dn, the posterior over the target is a Gaussian process given by
¯θ(x)|Dn
∼
GP(µn¯θ (x), kn¯θ (x, x′))
(17)
µn¯θ (x)
=
µn(x, s′)
(18)
kn¯θ (x, x′)
=
kn(x, s′, x′, s′′)
(19)
where s′, s′′ ∈N+ \ Sn with s′ ̸= s′′ are any two unobserved unequal seeds.
The intermediate steps and proof are given in the Electronic Companion EC.0.1. For the sake of a
simple notation, we assume that seeds are labeled by positive integers, and let s′ = 0 and s′′ = −1.
Then µn(x, 0) is the posterior expectation of the target ¯θ(x).
7

5
Knowledge Gradient for Common Random Numbers
5.1
Acquisition Function
Evaluations of θ : X × N+ →R are collected in order to optimize ¯θ : X →R. Given a joint model
of both functions, the acquisition function quantiﬁes the beneﬁt of a new hypothetical observation
at (x, s) ∈˜X. This function is then optimized to obtain the best (x, s)n+1 and the objective is
evaluated yn+1 = θ(xn+1, sn+1). The surrogate model is deﬁned over the space of non-negative
seeds X × {0, 1, ...}, the model of the target is over X × {0} while the objective, and acquisition, is
over X ×{1, 2, ..}. Therefore we require a ‘correlation aware’ acquisition function that computes the
beneﬁt of a sample at (x, s)n+1 for sn+1 > 0 by measuring changes in the model at other locations
(x′, 0) ̸= (x, s)n+1. This requirement excludes certain acquisition functions in their unmodiﬁed form
such as Expected Improvement [11], Upper Conﬁdence Bound [22] and Thompson sampling [12].
Two popular families of acquisition functions that naturally account for how the whole surrogate
model changes include Entropy Search [25], and Knowledge Gradient [6].
Knowledge Gradient
quantiﬁes the beneﬁt of a new hypothetical point (x, s, y)n+1 as the expected incremental increase in
the predicted outcome for the user, peak posterior mean E[maxx µn+1(x)−maxx µn(x)|Dn, xn+1]. In
this work we adopt the Knowledge Gradient for its principled value of information-based approach
and provable performance guarantees.
In our setting the value of information is the expected increase in the predicted peak of the
target, max µn+1(x, 0) −max µn(x, 0), caused by a new sample yn+1 at (x, s)n+1. The Knowledge
Gradient for Common Random Numbers, KGCRN
n
: ˜X →R+, is given by
KGCRN
n
(x, s)
=
En

max
x′∈X µn+1(x′, 0) −max
x′′∈X µn(x′′, 0)
(x, s)n+1 = (x, s)

(20)
=
En

max
x′∈X µn(x′, 0) + ˜σn(x′, 0; x, s)Z −max
x′′∈X µn(x′′, 0)

(21)
where, conditioned on Dn, the expectation is only over Z ∼N(0, 1) and
˜σn(x, 0; (x, s)n+1) =
kn(x, 0, (x, s)n+1)
p
kn((x, s)n+1, (x, s)n+1)
.
A full derivation can be found in multiple previous works [6, 16]. The next input to the objective,
(x, s)n+1, is determined by optimizing the above acquisition function (x, s)n+1 = arg maxx,s KGCRN
n
(x, s).
Evaluation of KGCRN is the expectation of a maximization and can be evaluated analytically when
X is a ﬁnite set. For the general case, approximations are required that we discuss in Section 5.2.2.
Moreover, we show in Section 5.2.3 how to cheaply compute arg maxx,s KGCRN
n
(x, s).
The acquisition space, X × N+, contains an inﬁnite number of seeds. However as a result of the
assumed form of the GP, the posterior mean and correlation are identical for all unobserved new
seeds s ∈N+ \ Sn. Thus, the value under the acquisition criterion is identical for all new seeds,
KGCRN
n
(x, s) = KGCRN
n
(x, s′) for all s, s′ ∈N+ \ Sn. Hence, it suﬃces to consider the acquisition
criterion on all observed seeds s ∈Sn and only a single new seed s = max{Sn} + 1. Over multiple
iterations, new seeds may be evaluated and added to the set of observed seeds and the acquisition
space grows accordingly by always including one new seed. Note that the acquisition criterion is
maximized jointly over the old and new seeds. In particular, no heuristics or user input is used to
make the exploration-exploitation trade-oﬀover old and new seeds.
8

G
G
0
20
40
60
80
100
−1
0
1
2
GP Model, n=4
X
Y
truth
s=0
s=1
s=2
G
G
G
G
G
G
0
20
40
60
80
100
0.00
0.10
0.20
KGCRN, n=4
X
KGCRN(x,s)
max  
s=1
s=2
s=3
G
G
0
20
40
60
80
100
−1
0
1
2
GP Model, n=8
X
Y
G
G
G
G
G
G
G
G
G
G
0
20
40
60
80
100
0.00
0.10
0.20
KGCRN, n=8
X
KGCRN(x,s)
Figure 2: (top) The GP model with oﬀsets, bias functions and white noise. (bottom) KGCRN after
4 initial points on seeds s = 1, 2 (left) and an added 4 sequential points by KGCRN (right). All new
points were allocated to seeds s = 1, 2 and the next point will be allocated to s = 1.
A connection can be drawn between our algorithm and recent work on multi-information source
optimization [23, 18]. At a given iteration, each seed in the acquisition space may be viewed as an
information source and s = 0 is the target, and a user must choose a solution x and an information
source s in order to optimize a target s = 0. However in the CRN case, the target itself cannot
be observed, all sources have equal budget consumption, and the number of available sources is
inﬁnite.
5.2
Implementation Details
In Section 4 we assume that k¯θ(x, x′) and kϵ(x, x′) are known while in practice they require hy-
perparameters estimated from data. Also in Section 5 we assume KGCRN
n
(x, s) can be evaluated
and maximized. These practical issues apply to non-CRN and CRN algorithms, however the CRN
model has both more hyperparameters and a larger acquisition space. Ideally, incorporating CRN
should not require signiﬁcantly more computational resources and we discuss such solutions below.
9

5.2.1
Gaussian Process Hyperparameters.
In this work we assume that the target is modeled with the popular squared exponential (SE) kernel
k¯θ(x, x′) = σ2¯θ exp(−(x −x′)⊺L(x −x′)/2)
where L = diag(1/l2
1, ..., 1/l2
d) is a diagonal matrix of inverse length scales. We also assume that the
bias functions come from a squared exponential kernel kb(x, x′) = σ2
b exp(−(x −x′)⊺L(x −x′)/2)
that shares the diagonal matrix L. The constant kernel and white noise kernel each have a single
parameter η2 and σ2
w. The constant kernel, over X, models inﬁnitely long range correlation in
diﬀerences while the white noise kernel models inﬁnitely short range. Therefore the bias kernel only
needs to model intermediate ranges. When determining an intermediate range, one option is to
learn hyperparameters for the bias kernel, however in preliminary testing this led to unstable model
ﬁtting. Instead we simply share such bias kernel hyperparameters, i.e. length scales, with the kernel
of the target. This greatly simpliﬁes model learning and still allows the GP to capture the necessary
intermediate range correlation. For any k¯θ(x, x′), one may use kb(x, x′) ∝k¯θ(x, x′) where the ratio is
a hyperparameter. Therefore, the only design choice to be made for the CRN model is k¯θ(x, x′). In
total, the model has parameters L, σ¯θ, η2, σ2
b, σ2
w, two more than a non-CRN model. All parameters
are learnt by ﬁrst maximizing the marginal likelihood for a non-CRN model (i.e. clamping η2 =
σ2
b = 0), using multi-start gradient ascent. This is followed by ﬁne tuning the hyperparameters
of the diﬀerence kernel, η2, σ2
b, σ2
w, with the constraint η2 + σ2
b + σ2
w = σ2
w,non-CRN such that the
variance of the diﬀerence functions is the same as the variance of the noise in the independent
model. This is a single Nelder-Mead local hill-climb over a two dimensional optimization. In a ﬁnal
step, we ﬁne-tune all hyperparameters simultaneously (one more gradient ascent). Overall, the only
diﬀerence between ﬁtting a non-CRN model and a CRN model is in the added two local optimization
steps. For details, see the Electronic Companion C.2. In future work, especially with more complex
models, we will study a Bayesian treatment of the hyperparameters: such an approach can improve
algorithm performance especially for very small budgets when hyperparameters are most uncertain.
5.2.2
Evaluation of KGCRN
n
(x, s).
The acquisition function, Equation (20), is a one-step look-ahead expected peak posterior mean,
an expectation of maximizations over X. This may be evaluated analytically when X is a feasibly
small ﬁnite set using Algorithm 1 from [6]. Alternatively, when X is a continuous set, one may
replace the expectation over the inﬁnite Z with a Monte-Carlo average. For each Z sample, the
inner maximization is performed over X numerically, yielding a stochastic unbiased estimate of
KGCRN
n
(x, s) [27].
In this work, we follow [18] and [28] that use a deterministic approximation. This allows us to
reliably test a conjecture and allows direct comparison with prior work both described in Section 6.2.
The inner maximization over X may be replaced with a smaller random subset A that is frozen
between iterations thus approximating KGCRN with
KGCRN
n
(x, s; A) = En

max
x′∈A∪{x} µn(x′, 0) + ˜σn(x′, 0; x, s)Z −
max
x′′∈A∪{x} µ(x′′, 0)

.
(22)
We desire a discretization, A ⊂X, that is both dense around promising regions in X while still
accounting for unexplored regions.
Thus, we propose to construct A from a union of a latin
hypercube over X with n points, An
LHC, and random perturbations of previously sampled points
10

An
P = {xi + γ|xi ∈Xn} where γ ∼N(0, I) is Gaussian noise scaled for the application at hand.
Finally, we let An = An
LHC ∪An
P .
5.2.3
Optimization over the Acquisition Space.
Typically, acquisition functions are multi-modal functions over X and maximized by multi-start
gradient ascent. For KGCRN
n
(x, s), the acquisition space is larger ˜Xn
acq = X × {1, ..., max Sn + 1},
suggesting KGCRN
n
(x, s) needs to be optimized over X for each s. However, recall the fundamental
CRN modelling assumption that all seeds have the same latent ¯θ(x). As a result, KGCRN
n
(x, s) for
each seed often has peaks and troughs in similar locations, see Figure 2. Therefore, to maximize
KGCRN
n
(x, s), one may use the same multi-start gradient ascent method for a non-CRN method
where instead each start is allocated to a random seed si and optimizes x over X × {si}. Using
the best point so far, (xga, sga), the same xga is evaluated for all seeds to ﬁnd sfinal and one run
of gradient ascent over X × {sfinal} starting from xga yields xfinal. Thus, the only diﬀerence in
computational cost of acquisition optimisation between a non-CRN method optimizing over X and
a CRN method optimizing over X × N+ is in the ﬁnal phase from (xga, sga) to (xfinal, sfinal).
Algorithm 1 The KGCRN Algorithm.
Require: θ(x, s), X, ninit, N, k¯θ(x, x′),
method to evaluate E[{maxx′ a(x′) + b(x′, x)Z}] and
∇xE[{maxx′ a(x′) + b(x′, x)Z}],
Optimizer() over X × N+
1: ˜Xninit ←ninit sampled points by LHC over X × {1, 2, 3, 4, 5}
2: Y ninit ←θ( ˜Xninit)
3: for n = ninit to N −1 do
4:
µn(x, s), kn(x, s, x′, s′) ←GP
 θ(x, s)
 ˜Xn, Y n, L, σ2¯θ, η2, σ2
b, σ2
w

with MLE hyperparameters
5:
KGCRN
n
(x, s) ←E[{maxx′ µn(x′, 0) + ˜σn(x′, 0, x, s)Z}] −maxx′′ µn(x′′, 0) and gradient w.r.t.
x
6:
(x, s)n+1 ←Optimizer(KGCRN
n
(x, s))
7:
yn+1 ←θ(xn+1, sn+1)
8:
˜Xn+1, Y n+1 ←( ˜Xn, (x, s)n+1), (Y n, yn+1)
9: end for
10: µN(x, s) ←GP
 θ(x, s)
 ˜XN, Y N, L, σ2¯θ, η2, σ2
b, σ2
w

with MLE hyperparameters
11: return xN
r = argmaxxµN(x, 0)
5.3
Algorithm Properties
The acquisition beneﬁt obtained by sampling solution x with seed s is the expected gain in the
quality of the best solution that can be selected given all the available information. In this regard,
the KGCRN is one-step Bayes optimal by construction. The following observation is trivial yet
worth highlighting: standard Knowledge Gradient (KG) is reproduced by constraining KGCRN to
only acquire data for a new seed in each iteration. Thus, we have
max
x,s∈N+ KGCRN
n
(x, s) ≥
max
x,s∈N+\Sn KGCRN
n
(x, s) = max
x
KG(x)
(23)
and sampling without CRN is a lower bound on the acquisition beneﬁt achievable by KGCRN.
11

Given an inﬁnite budget, it is a desirable property for any algorithm to be able to discover the
true optimum xOPT = argmaxx∈X ¯θ(x) (assuming there is only one optimizer). Here we give an
additive bound on the loss when applying KGCRN to a ﬁnite subset, A, of continuous space X. Let
k¯θ(x, x′) be a Mat´ern class kernel, and d = maxx′∈X minx∈A dist(x, x′) the largest distance from
any point in the continuous domain X to its nearest neighbor in A.
Theorem 1 Let xN
r ∈A be the point that KGCRN recommends in iteration N. For each p ∈[0, 1),
there is a constant Kp such that with probability p
lim
N→∞
¯θ(xr
N) > ¯θ(xOPT ) −Kpd
holds.
The proof is given in the Electronic Companion EC.0.2. Note that this establishes consistency for
the ﬁnite case as A = X and d = 0. Clearly, this bound is conservative as A is randomized at
each iteration to avoid “overﬁtting” and KGCRN recommends the best predicted solution in X, not
restricted to A.
6
Comparison with Previous Work
We ﬁrst show how to recover the generative model considered by [28] and [2] as a special case of
our proposed model. We then discuss the method of [28] that also extended Knowledge Gradient
to account for common random numbers.
6.1
Compound Sphericity
If there are no bias functions, kb(x, x′) = 0, the diﬀerences kernel reduces to kϵ(x, x′) = η2 +
σ2
wδxx′ and each diﬀerence function ϵs(x) is an oﬀset and white noise. Thus, the diﬀerences matrix
kϵ(Xn, Xn) is η2 + σ2
w on the diagonal and constant η2 for all oﬀ-diagonal terms, this matrix
composition is referred to as compound sphericity. The correlation in diﬀerences may be written
as ρ = η2/(η2 +σ2
w). Let ∆n = Y n −µ0( ˜Xn) and 1s = 1s∈Sn ∈{0, 1}n be a binary masking vector.
1x is deﬁned analogously. Then the posterior mean has the following simple form:
µn(x, s)
=
µ0(x) −(k¯θ(x, Xn) + η21s + σ2
w1s1x)K−1∆n
=
k¯θ(x, Xn)K−1∆n
|
{z
}
µn(x,0)
+ η21sK−1∆n
|
{z
}
independent of x
+
σ2
w1s1xK−1∆n
|
{z
}
=0 except for (xi,si)∈˜
Xn
=
µn(x, 0) + As + Bs1(x,s)∈˜
Xn
(24)
and the posterior mean function for a given seed, s > 0, diﬀers from the target, s = 0, by two
additive terms. The ﬁrst is a constant As and the second is non-zero for singletons (x, s) ∈˜Xn. This
leads to the following two Lemmas, both cases correspond to the second additive term equating to
zero. Firstly, if there is no white noise (σ2
w = 0) then for all seeds ϵs(x) = os is only a constant
oﬀset and a user may simply optimize a single seed to learn arg max ¯θ(x). This corresponds to
compound sphericity with full correlation, ρ = 1, and may be viewed as a “best case” scenario for
CRN.
12

Lemma 2 Let the function θ(x, s) be a realization of a Gaussian process with compound sphericity
with full correlation, ρ = 1. Then for all s ∈N+, the posterior mean functions have the same
optimizer as the target estimate
arg max
x∈X
En[¯θ(x)] = arg max
x∈X
µn(x, s′)
∀s′ ∈N+.
Proof By setting σ2
w = Bs = 0 in Equation (24), the posterior means for all seeds diﬀer by only an
additive constant, As, therefore the maximizer of any two seeds is the same and by Lemma 1 the
same maximizer as the estimate of En[¯θ(x)]. □
Secondly, when there is white noise and the set of solutions X is large and dense, a user may
simply optimize a single seed to learn arg max ¯θ(x) as above.
Lemma 3 Let the function θ(x, s) be a realization of a Gaussian process with compound sphericity
over a continuous set of solutions X, then for all s ∈N+, the posterior mean functions have the
same optimizer excluding past observation singletons ˜Xn
arg max
x∈X\Xn En[¯θ(x)] = arg max
x∈X\Xn µn(x, s′)
∀s′ ∈N+.
Proof By excluding singletons x ∈Xn, the second additive term in Equation (24) vanishes
(Bs1(x,s)∈˜
Xn = 0).
The posterior means for all seeds diﬀer by only an additive constant, As,
therefore the maximizer of any two seeds is the same and by Lemma 1 the same as En[¯θ(x)]. □
The right column of Figure 1 illustrates example functions for these cases and top row of
Figure 2 shows how the posterior mean is discontinuous at evaluated points. If there are no bias
functions and these discontinuities are excluded, the posterior mean has the same shape for all
seeds. Consequently, for a function that is a realization of a GP with the compound spheric noise
model, if there is high correlation or a large and dense number of solutions X, allocating samples
to a single seed can be much more eﬃcient than allocating to multiple seeds. This result agrees
with those found by [2]: in the case ρ = 1 with data collected on seed s = 1, the intercept of the
function ¯θ(x) is less accurately known while derivatives ∇x¯θ(x) are more accurately known. This
is because in the ρ = 1 case, the generative modelling assumption imposes the functional form as
θ(x, s) = ¯θ(x) + os implying ∇xθ(x, s) = ∇x¯θ(x). It is due to the presence of the bias functions,
bs(x), that the optimizer of one seed, arg maxx θ(x, s), is not an accurate estimate of the optimizer
of the target function, arg maxx ¯θ(x), and an optimization algorithm must evaluate multiple seeds.
Next, in Lemma 4 we show that if all solutions of a ﬁnite set X have been evaluated there is no
more acquisition beneﬁt according to KGCRN, the optimizer is known even though its underlying
value is unknown.
Lemma 4 Let θ(x, s) be a realization of a Gaussian process with the compound spheric kernel
and ρ = 1.
Let X = {x1, ..., xd} and evaluated points ˜Xn = {(x1, 1), ..., (xd, 1)}, then for all
(x, s) ∈X × N+, there is no more value of any measurement
KGCRN
n
(x, s) = 0
(25)
and the maximizer arg max x¯θ(x) is known.
Proof is given in the Electronic Companion EC.0.3.
13

Next, KGCRN may be evaluated according to the method proposed by [21]. The method dis-
cretizes the inner maximization over X with past evaluated points, Xn, and the new proposed point
so that the integral over Z is analytically tractable. This may be viewed as a noise-generalized
Expected Improvement (EI) because it reduces to EI [11] when outputs are deterministic. By aug-
menting this KG evaluation method with the ability to choose the seed, in the full correlation case
it is guaranteed to never evaluate a new seed and the KGCRN
n
(x, s) function also simpliﬁes to EI
applied to seed s = 1.
Lemma 5 Let θ(x, s) be a realization of a Gaussian process with the compound spheric kernel with
ρ = 1. Let X ⊂Rd be the set of possible solutions, ˜Xn = {(x1, 1), ..., (xn, 1)} be the set of sampled
locations and Xn = (x1, ..., xn). Deﬁne
KGCRN
n
(x, s; A) = En

max
x′∈A∪{x} µn+1(x′, 0) −
max
x′∈A∪{x} µn(x′, 0)
(x, s)n+1 = (x, s)

.
(26)
Then for all x ∈X
KGCRN
n
(x, 1; Xn) > KGCRN
n
(x, 2; Xn)
and therefore maxx KGCRN
n
(x, 1; Xn) > maxx KGCRN
n
(x, 2; Xn) and seed s = 2 will never be evalu-
ated. Further
KGCRN
n
(x, 1; Xn) = E

max{0, yn+1 −max Y n}
Dn, xn+1 = x, sn+1 = 1

.
The proof is given in the Electronic Companion EC.0.3.
In the more general case, evaluating KGCRN
n
(x, s) by any method, when using compound spheric
with either full correlation or in a continuous domain X, we conjecture that the true myopically
optimal behaviour is to never go to a new seed,
max
x∈X,sold∈Sn KGCRN
n
(x, sold) >
max
x∈X,snew /∈Sn KGCRN
n
(x, snew)
and a new seed s /∈Sn will never be sampled. However, the above inequality cannot be proven be-
cause maxx∈X KGCRN(x, s) has no analytic expression and must be found numerically via gradient
ascent algorithms. (Note that KGCRN
n
(x, sold) > KGCRN
n
(x, snew) is not true in general, xi ∈Xn
are counter examples.) Therefore we numerically demonstrate this conjecture in Section 7.
However, this conjectured behaviour comes with the risk that if the modelling assumption is
incorrect for a given application, the algorithm will try to optimize a single seed and never ﬁnd the
true optimum of ¯θ(x). We observe this phenomenon in Section 7 where compound sphericity on a
continuous search space encourages greedy resampling of only observed seeds. However this does
not happen with the inclusion of bias functions, bias functions allow for more intelligent modelling
of noise structure that can then be exploited more appropriately.
6.2
Comparison with Knowledge Gradient with Pairwise Sampling
The method proposed by [28] was also an extension of Knowledge Gradient to use common ran-
dom Numbers. For the generative model, the method assumes that ¯θ(x) is a realization of a GP
and considers compound spheric covariance for diﬀerence functions.
For acquisition, the stan-
dard Knowledge Gradient acquisition function quantiﬁes the value of a single observation without
CRN (on a new seed) and this is extended with a second acquisition function that quantiﬁes the
14

value of a pair of observations with CRN (on the same new seed). The acquisition space is thus
˜XPW = {X, X ×X}. The method switches between the serial mode and the batch mode depending
on which mode promises the larger value per sample. Since the value of a pair cannot be computed
analytically, a lower bound is given by considering the diﬀerence between the pair of outcomes
KGPW
n
(xi, xj)
=
1
2

En

max
x′∈X µn(x′, 0) + ˜˜σn(x′, 0; xi, xj)Z −max
x′′∈X µn(x′′, 0)

(27)
˜˜σn(x, 0; xi, xj)
=
kn(x, 0, xi, sn+1) −kn(x, 0, xj, sn+1)
p
kn(xi, sn+1, xi, sn+1) + kn(xj, sn+1, xj, sn+1) −2kn(xi, sn+1, xj, sn+1)
(28)
where sn+1 = n+1 is a new seed and KGPW
n
(x, x′) is optimized over X ×X. Note we have adapted
the notation from the original work where the seed is not an explicit argument to the formulation
presented in this work.
In the original work, numerical evaluation of KGPW is performed by
discretizing the inner maximization, as discussed in Section 5.2.2.
One call to KGPW requires
evaluating both kn(x, 0, xi, sn+1) and kn(x, 0, xj, sn+1) for each x and is thus more expensive than
one call to KG or KGCRN.
In the large |X| setting, it is eﬃcient to use GP regression, with compound sphericity in the high
ρ setting it is eﬃcient to use CRN. Within both of these regimes, it is doubly beneﬁcial to revisit
old seeds as implied by both Lemmas 2 and 3. Therefore, the Knowledge Gradient with Pairwise
Sampling combines an acquisition procedure that can only sample new seeds with a diﬀerences
model for which it is eﬃcient to only sample old seeds. From a value of information perspective,
both serial and batch modes of KGPW yield equal or lower value of information than sequential
allocation by KGCRN.
Lemma 6 Let Dn be a dataset of observation triplets. For a Gaussian process with a kernel of the
form k¯θ(x, x′) + δss′kϵ(x, x′), the expected increase in value after two steps allocated according to
KGCRN is at least as big as two steps allocated according to KGPW,
En

max
x′
µn+2(x′, 0) −max
x′′ µn(x′′, 0)
(x, s)n+1, (x, s)n+2 ∼KGCRN

≥
En

max
x′
µn+2(x′, 0) −max
x′′ µn(x′′, 0)
(x, s)n+1, (x, s)n+2 ∼KGPW

Proof The suboptimality of one or two steps of the serial mode of KGPW is clear by noting it
is constrained to a new seed, a subset of the same acquisition space considered by KGCRN as
15

mentioned in Equation (23). We focus on the suboptimality of one step of the batch mode
En

max
x′
µn+2(x′, 0) −max
x′′ µn(x′′, 0)
(x, s)n+1, (x, s)n+2 ∼KGCRN

=
max
(x,s)n+1 En

max
(x,s)n+2 En+1

max
x′
µn+2(x′, 0)
(x, s)n+2
−max
x′′ µn(x′′, 0)
(x, s)n+1

≥
max
xn+1 En

max
xn+2 En+1

max
x′
µn+2(x′, 0)
xn+2
−max
x′′ µn(x′′, 0)
xn+1, sn+1 = sn+2 = n + 1

(29)
≥
max
xn+1,xn+2 En

max
x′
µn+2(x′, 0) −max
x′′ µn(x′′, 0)
xn+1, xn+2, sn+1 = sn+2 = n + 1

(30)
≥
En

max
x′
µn+2(x′, 0) −max
x′′ µn(x′′, 0)
(xn+1, xn+2) = arg max KGPW
n
(x, x′), sn+1, sn+2 = n + 1

=
En

max
x′
µn+2(x′, 0) −max
x′′ µn(x′′, 0)
(x, s)n+1, (x, s)n+2 ∼KGPW

where the ﬁrst inequality is due to constraining the acquisition space to a new seed, the second is
by Jensen’s inequality and the convexity of the max operator implying sub-optimality due to batch
pre-allocation, and the third inequality is due to the approximation with diﬀerences used in KGPW
as pairs are not allocated to maximize the true batch value. □
Sequentially allocating two singles to the same new seed is guaranteed to have higher value than
a corresponding batch mode pre-allocating a pair to a single seed as shown by Equations (29) and
(30). However the serial and batch mode of KGPW compute the value over diﬀerent subsets of the
full acquisition space and therefore the batch mode can return higher value per sample.
Instead, we make explicit the domain for the objective function as both a decision variable x
and a seed s and build a surrogate model and acquisition procedure over the same space. This
approach has many advantages. Firstly there is no need to consider batches/pairs, reducing the
search space for the acquisition from X × X, reducing the cost per call to the acquisition function,
and increasing the theoretical value of information. Secondly the structure in the noise, diﬀerence
functions, can be more aggressively exploited allocating budget to either a few seeds or many new
seeds as necessary. Thirdly, the GP model allows a user to replace KG with any multi-ﬁdelity/multi-
information source [9, 18] or ‘correlation aware’ serial acquisition procedure and a corresponding
parallel batch acquisition function is not required.
On the other hand, when enabling resampling of old seeds, assuming compound sphericity
incentivises sampling of old seeds. The KGCRN algorithm includes bias functions enabling accurate
modelling and the appropriate trade-oﬀbetween old and new seeds. The KGPW does not encounter
such pitfalls as it does not sample old seeds.
7
Numerical Experiments
We perform three sets of experiments, ﬁrst using synthetic GP sample functions and known hyper-
parameters, allowing perfect comparison of just the acquisition procedures. The next two problems
are taken from the SimOpt library (http://simopt.org), the Assemble-to-order problem (ATO)
and the Ambulances in a Square problem (AIS). The code for all experiments will be made public
upon publication.
16

7.1
Compared Algorithms and Variants
We aim to investigate the empirical eﬀects of including bias functions and the ability of the acquisi-
tion procedure to revisit old seeds whilst holding all other experimental factors constant. Therefore
we consider the following ﬁve algorithms.
Knowledge Gradient (KG): A GP model with independent homoskedastic noise is ﬁtted,
η2 = σ2
b = 0, σ2
w > 0. Acquisition is according to KGCRN artiﬁcially constrained to a new
seed.
KG with Pairwise Sampling (KGPW): Proposed by [28]. A GP with the compound
spheric diﬀerences kernel is ﬁtted σ2
b = 0, η2, σ2
w ≥0. For acquisition, the value of a single
sample is given by KGCRN and pairs by KGPW, both are constrained to a new seed.
KG with Pairwise Sampling and Bias Functions (KGPW-bias): A GP with both
oﬀsets and bias functions is ﬁtted, σ2
b, η2, σ2
w ≥0. Acquisition is the same as above.
KG for Common Random Numbers with Compound Sphericity (KGCRN-CS): A
GP with σ2
b = 0 and η2, σ2
w ≥0 is ﬁtted. Acquisition can sample any seed according to
KGCRN.
KG for Common Random Numbers (KGCRN): A GP with both oﬀsets and bias
functions is ﬁtted, σ2
b, η2, σ2
w ≥0. Acquisition can sample any seed according to KGCRN.
7.2
Synthetic Data, no Bias Functions
We set X = {1, .., 100} and generate synthetic data from a multivariate Gaussian ¯θ(X) ∼N(0, k¯θ(X, X))
where k¯θ(x, x′) = 1002 exp

−(x−x′)2
2·52

. The oﬀsets are sampled os ∼N(0, ρ502) and the white noise
ws(x) ∼N(0, (1 −ρ)502). We vary ρ ∈{0, 0.1, ..., 0.9, 1.0} holding the total noise constant such
that standard KG will always perform the same. For algorithms we compare normal KG, KGPW
and KGCRN all without bias functions. For each method we evaluate the KG by Equation 22 and
set A = X. We optimize the acquisition function by exhaustive search. In all cases we ﬁt the GP
regression model with known kernel hyperparameters except for KG where we force ρ = 0. This
allows us to fully focus on diﬀerences in the generative model and acquisition function. We measure
opportunity cost, let xn
r = arg maxx µn(x, 0),
Opportunity Cost at time n = max ¯θ(x) −¯θ(xn
r ).
(31)
We report the frequency of seed reuse, how often at an iteration n the next sampled seed sn+1 was
in the current history of observed seeds Sn. If KGPW samples a pair for every iteration, the ﬁrst
sample of each pair would be new and the second would be old hence the average reuse frequency
is upper bounded by 0.5.
From top row plots of Figure 3, for low ρ values, all algorithms have similar opportunity cost
as there is no exploitable CRN structure. As ρ increases there is more CRN structure to exploit
and KGPW performance improves for larger budgets while KGCRN performance improves for all
budgets.
The bottom row plots of Figure 3 show seed reuse which we interpret as how much an algorithm
uses CRN. For all ρ, KGCRN starts by resampling old seeds, utilizing CRN, and later samples more
17

G
G
10
20
30
40
50
0
5
10
15
20
25
30
Opportunity Cost for Full Correlation
N
OC
KG
KG−PW
KG−CRN
G
G
0.0
0.2
0.4
0.6
0.8
1.0
0
1
2
3
4
5
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
OC after 50
ρ
OC
G
G
10
20
30
40
50
0.0
0.2
0.4
0.6
0.8
1.0
Frequency
Seed Reuse Frequency
ρ= 1
ρ= 0
N
G
G
0.0
0.2
0.4
0.6
0.8
1.0
0.0
0.2
0.4
0.6
0.8
1.0
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
Seed Reuse after 50
ρ
Frequency
Figure 3: (top left) Opportunity Cost for the ρ = 1 case, the ρ = 0 case all algorithms equal
KG. KGCRN aggressively optimizes a single seed. (top right) ﬁnal OC for a range of ρ values.
For increasing ρ both CRN methods improve. (bottom left) the average seed reuse for the cases
ρ = 0, 1. For large ρ, KGPW is upper bounded by 0.5, KGCRN never samples a new seed. (bottom
right) ﬁnal seed reuse over a range of ρ.
new seeds only for low ρ, seed reuse dropping to 0.8, or querying new seeds 20% of the time. We
see that this results in signiﬁcantly faster convergence in the ρ = 1 case plotted.
KGPW instead starts by sampling singles on new seeds, ignoring CRN reproducing KG. For
larger budgets KGPW uses more pairs and improves upon KG for the range of ρ. However for the
best case for CRN, ρ = 1, KGPW quickly hits its seed reuse upper bound of 0.5, querying new seeds
50% of the time, and cannot fully utilize CRN.
In the Electronic Companion 7, we present the same experiment using only bias functions, and
observe no improvement over standard KG, suggesting that local diﬀerences correlation is not as
beneﬁcial as global, i.e. constant, correlation.
7.3
Assemble to Order Benchmark
The Assemble to Order (ATO) simulator was introduced by [29] and a slightly modiﬁed version has
been used in [28] to test the KGPW algorithm. A shop sells ﬁve products assembled from eight items
held in inventory. A random stream of customers arrives into the shop, each buying a product and
consuming inventory. When an item in inventory drops below a user deﬁned threshold, an order for
more is placed. The shop aims to maximize proﬁt, product sales minus storage cost, by optimizing
18

the reorder thresholds for each item. A seed deﬁnes the stream of customers and the item delivery
times. For this problem, the solution space is X = {1, .., 20}8.
KGCRN
n
(x, s) is evaluated and optimized as described in Section 5.2. The expectation of the
maximizations within KGPW(xn+1, xn+2) is evaluated exactly the same way and the function is
optimized in two ways. First, xn+1 is found using KGCRN on the new seed. KGPW(xn+1, xn+2) is
then optimized over X for xn+2 only with the same multi-start gradient ascent optimizer. Second,
including the best pair so far as one start, we use multi-start gradient ascent over the full X × X.
All methods start with ninit = 20. All hyperparameters are learnt by maximum likelihood and
ﬁne tuned after each new sample. We record the quality of the recommended xn
r = argmaxxµn(x, 0)
on a held-out test set of seeds. ATO results are reported in Figure 4.
G
G
100
200
300
400
500
80
90
100
110
120
N
Average Profit
Profit
KG
KG−PW
KG−PW−bias
KG−CRN−CS
KG−CRN
G
G
100
200
300
400
500
0.0
0.2
0.4
0.6
0.8
1.0
N
Seed Reuse
Frequency
1
2
3
4
5
6
Seed
Samples
0
100
200
300
400
500
KGCRN−CS Seed Allocation
1
2
3
4
5
6
Seed
Samples
0
100
200
300
400
500
KGCRN Seed Allocation
Figure 4: Top left: proﬁt of xN
r evaluated on a held-out set of 2,000 test seeds. Top right: average
seed reuse over iterations. Bottom: seed allocation for KGCRN without bias functions (left) and
with bias functions (right). Both KGCRN variants mostly sample a single seed.
Both algorithms with KGCRN acquisition yield the largest proﬁts and the KGPW variants
marginally improve upon KG. In this application, the KGCRN variants never use new seeds af-
ter the initial ﬁve seeds, instead allocating almost all budget to a single seed suggesting that this
ATO problem strongly beneﬁts from reuse of seeds. From the previous experiment we observed
that KGCRN samples old seeds early and moves onto new seeds for large budgets. In this learnt
hyperparameter case, as reported in the Electronic Companion EC.1, the oﬀset hyperparameter,
η2, grows over time as model ﬁt improves and data collection focuses on the peak. Consequently, for
larger budgets KGCRN is even more likely to resample old seeds. With KGPW, the early behavior
19

samples singles (as opposed to pairs) on new seeds which cannot inform any CRN hyperparameters
and the algorithm never learns a larger oﬀset parameter. As a result it allocates very little of the
budget to pairs failing to signiﬁcantly exploit the CRN structure and hence producing marginally
superior results to KG. In this application, the ability to revisit old seeds clusters observations on
fewer seeds which allows for more robust learning of CRN hyperparameters.
7.4
Ambulances in a Square Problem
This simulator (AIS) was introduced by [15]. Given a city over a 30km by 30km square, one must
optimize the location of three ambulance bases to reduce the journey time to patients that appear
across the city as a Poisson point process. The seed deﬁnes the times and locations of patients. The
solution space is X = [0, 30]6, the valid (x,y) locations for each of three ambulance bases. We run
the simulator for 1800 simulated time units in which on average 30 patients appear. This problem
is over a continuous search space and the optimal result for each realization of patients is to place
the ambulance bases near the patients. Hence the peak x of one seed is not the same as the average
of seeds and bias functions are required. Results are summarized in Figure 5
G
G
0
200
400
600
800
1000
0.142
0.146
0.150
0.154
N
Time
Average Time to Patients
KG
KG−PW
KG−PW−bias
KG−CRN−CS
KG−CRN
G
G
0
200
400
600
800
1000
0.0
0.2
0.4
0.6
0.8
1.0
N
Seed Reuse
1
2
3
4
5
6
7
8
9
10
Seed
Samples
0
100
300
500
KGCRN−CS Seed Allocation
1
3
5
7
9
12
15
18
21
24
27
30
Seed
Samples
0
50
150
250
KGCRN Seed Allocation
Figure 5: Top left: average journey time to patients. Top right: seed reuse over iterations. Bottom:
seed allocation by KGCRN without (left) and with (right) bias functions. The algorithms with bias
functions provide the best results. The compound spheric assumption, which is violated in this
benchmark, leads to greedy sampling of observed seeds and sub optimal performance.
Both algorithms with the surrogate model that includes bias functions provide the best results
in this benchmark, marginally improving upon KG. The KGCRN −CS algorithm that has the com-
20

pound sphericity assumption in a continuous search space leads to excessive sampling of observed
seeds agreeing with Lemma 3 and the conjectured behaviour of KGCRN acquisition. Our proposed
KGCRN with bias functions on the other hand does not suﬀer and automatically queries many new
seeds. Again, both KGPW variants sample far more seeds which is less penalized in this benchmark.
We also performed experiments where the sum of ambulance journey times was optimized and
where the number of patients was ﬁxed. All results, including ATO, are summarized in Table 1. In
all experiments, the KGCRN-CS without bias functions never sampled a new seed. In the Electronic
Companion we also report running time of all experiments and in all cases KG was quickest, followed
by the KGCRN variants and the KGPW variants used the most computational time.
Table 1: Mean ± 2 standard errors of average performance for all benchmarks, results that do not
signiﬁcantly diﬀer from the best are in bold. The ability to revisit seeds improves the ATO results
and including bias functions improves AIS results (or compound sphericity signiﬁcantly harms AIS).
KG
KGPW
KGPW-bias
KGCRN-CS
KGCRN
ATO, N=500
109.35 ± 1.88
111.86 ± 0.65
112.69 ± 0.67
120.99 ± 0.71
119.84 ± 1.13
AIS, N=500
.1498 ± .0011
.1483 ± 0.0010
.1477 ± .0010
.1512 ± .0010
.1482± .0010
AIS, N=1000
.1455 ± .0010
.1450 ± 0.0010
.1435 ± .0009
.1481 ± .0009
.1436 ± .0008
AIS, sum time
4.66 ± 0.33
4.611 ± .045
4.449± .030
4.515 ± .035
4.430 ± .034
AIS, 30 patients
.1498 ± .0009
.1468 ± .0008
.1467 ± .0009
.1482 ± .0008
.1467 ± .0009
Therefore both the ability to revisit old seeds and the modelling of bias functions are necessary
to make a robust algorithm that works across a variety of problems.
8
Conclusion
We proposed a Bayesian approach to simulation optimization with common random numbers where
the seed of the random number generator used within a stochastic objective function is an input to
be chosen by the optimization algorithm. We augment a standard Gaussian process model with two
extra hyperparameters to model structured noise (seed/scenario inﬂuence), while maintaining the
ability to predict the average output of the target function in closed form. Matching this augmented
model, we propose KGCRN that quantiﬁes the beneﬁt of evaluating the objective for a given solution
and seed, providing a clean framework that allows Bayesian optimization to automatically exploit
CRN where this is beneﬁcial, and recovers standard KG where not. Moreover, the proposed KGCRN
algorithm structure does not add signiﬁcant computational burden over the equivalent non-CRN
Knowledge Gradient due to the fundamental structure of CRN.
In this work we focus on global optimisation, in future work we plan to augment other problem
settings with common random numbers, such as multi-ﬁdelity optimization, simulations with input
uncertainty, and multi-objective optimization.
References
[1] Bruce Ankenman, Barry L Nelson, and Jeremy Staum.
Stochastic kriging for simulation
metamodeling. Operations research, 58(2):371–382, 2010.
[2] Xi Chen, Bruce E Ankenman, and Barry L Nelson. The eﬀects of common random numbers
21

on stochastic kriging metamodels. ACM Transactions on Modeling and Computer Simulation
(TOMACS), 22(2):7, 2012.
[3] Stephen E Chick and Koichiro Inoue. New two-stage and sequential procedures for selecting
the best simulated system. Operations Research, 49(5):732–743, 2001.
[4] Erhan C¸ınlar. Probability and stochastics, volume 261. Springer Science & Business Media,
2011.
[5] Peter Frazier. Tutorial: Optimization via simulation with bayesian statistics and dynamic
programming. In Proceedings of the 2012 Winter Simulation Conference (WSC), pages 1–16.
IEEE, 2012.
[6] Peter Frazier, Warren Powell, and Savas Dayanik. The knowledge-gradient policy for correlated
normal beliefs. INFORMS journal on Computing, 21(4):599–613, 2009.
[7] Michael C Fu, J-Q Hu, C-H Chen, and Xiaoping Xiong. Optimal computing budget allocation
under correlated sampling. In Proceedings of the 2004 Winter Simulation Conference, volume 1.
IEEE, 2004.
[8] Bj¨urn G¨order and Michael Kolonko. Ranking and selection: A new sequential bayesian proce-
dure for use with common random numbers. ACM Transactions on Modeling and Computer
Simulation (TOMACS), 29(1):2, 2019.
[9] Deng Huang, Theodore T Allen, William I Notz, and R Allen Miller.
Sequential kriging
optimization using multiple-ﬁdelity evaluations. Structural and Multidisciplinary Optimization,
32(5):369–382, 2006.
[10] Deng Huang, Theodore T Allen, William I Notz, and Ning Zeng.
Global optimization of
stochastic black-box systems via sequential kriging meta-models. Journal of global optimiza-
tion, 34(3):441–466, 2006.
[11] Donald R Jones, Matthias Schonlau, and William J Welch. Eﬃcient global optimization of
expensive black-box functions. Journal of Global optimization, 13(4):455–492, 1998.
[12] Kirthevasan Kandasamy, Akshay Krishnamurthy, JeﬀSchneider, and Barnab´as P´oczos. Paral-
lelised bayesian optimisation via thompson sampling. In International Conference on Artiﬁcial
Intelligence and Statistics, pages 133–142, 2018.
[13] Seong-Hee Kim. Statistical ranking and selection. Encyclopedia of Operations Research and
Management Science, pages 1459–1469, 2013.
[14] Barry L Nelson and Frank J Matejcik. Using common random numbers for indiﬀerence-zone
selection and multiple comparisons in simulation.
Management Science, 41(12):1935–1945,
1995.
[15] Raghu Pasupathy and Shane G Henderson. A testbed of simulation-optimization problems.
In Proceedings of the 2006 winter simulation conference, pages 255–263. IEEE, 2006.
[16] Michael Pearce and Juergen Branke. Bayesian simulation optimization with input uncertainty.
In 2017 Winter Simulation Conference (WSC), pages 2268–2278. IEEE, 2017.
22

[17] Victor Picheny. Multiobjective optimization using gaussian process emulators via stepwise
uncertainty reduction. Statistics and Computing, 25(6):1265–1280, 2015.
[18] Matthias Poloczek, Jialei Wang, and Peter Frazier. Multi-information source optimization. In
Advances in Neural Information Processing Systems, pages 4288–4298, 2017.
[19] Carl Edward Rasmussen.
Gaussian processes in machine learning.
In Summer School on
Machine Learning, pages 63–71. Springer, 2003.
[20] Peter L Salemi, Eunhye Song, Barry L Nelson, and Jeremy Staum. Gaussian markov ran-
dom ﬁelds for discrete optimization via simulation: Framework and algorithms. Operations
Research, 67(1):250–266, 2019.
[21] Warren Scott, Peter Frazier, and Warren Powell. The correlated knowledge gradient for simu-
lation optimization of continuous parameters using gaussian process regression. SIAM Journal
on Optimization, 21(3):996–1026, 2011.
[22] Niranjan Srinivas, Andreas Krause, Sham M Kakade, and Matthias Seeger. Gaussian pro-
cess optimization in the bandit setting: No regret and experimental design. arXiv preprint
arXiv:0912.3995, 2009.
[23] Kevin Swersky, Jasper Snoek, and Ryan P Adams.
Multi-task Bayesian optimization.
In
Advances in Neural Information Processing Systems, pages 2004–2012, 2013.
[24] Saul Toscano-Palmerin and Peter I Frazier. Bayesian optimization with expensive integrands.
arXiv preprint arXiv:1803.08661, 2018.
[25] Julien Villemonteix, Emmanuel Vazquez, and Eric Walter.
An informational approach to
the global optimization of expensive-to-evaluate functions. Journal of Global Optimization,
44(4):509, 2009.
[26] Jian Wu and Peter Frazier. The parallel knowledge gradient method for batch bayesian opti-
mization. In Advances in Neural Information Processing Systems, pages 3126–3134, 2016.
[27] Jian Wu, Matthias Poloczek, Andrew G Wilson, and Peter Frazier. Bayesian optimization with
gradients. In Advances in Neural Information Processing Systems, pages 5267–5278, 2017.
[28] Jing Xie, Peter I Frazier, and Stephen E Chick. Bayesian optimization via simulation with
pairwise sampling and correlated prior beliefs. Operations Research, 64(2):542–559, 2016.
[29] Jie Xu, Barry L Nelson, and JEFF Hong.
Industrial strength compass: A comprehensive
algorithm and software for optimization via simulation. ACM Transactions on Modeling and
Computer Simulation (TOMACS), 20(1):3, 2010.
A
Proofs of Statements
A.1
Estimating the Target
The data collected and the surrogate model are over the domain X × N+ whereas the target of
optimization is a function over X and we show how to derive an estimate for the target. This
23

result is an immediate consequence of the symmetry of the model across unobserved seeds proven
in Lemma 7. As a result of this symmetry, when taking the limit over inﬁnite seeds, unobserved
seeds dominate proving in Lemma 1 yielding a simple form of the GP posterior for the target. This
result is consistent with other CRN and non-CRN methods that do not make the seed explicit but
do incorporate oﬀ-diagonal noise covariance matrix.
Restated Lemma 1 (Lemma 1) For any given kernel over the domain X × N+ that is of the
form k¯θ(x, x′) + δss′kϵ(x, x′), and a dataset of n input-output triplets Dn, the posterior over the
target is a Gaussian process given by
¯θ(x)|Dn
∼
GP(µn¯θ (x), kn¯θ (x, x′)),
(32)
µn¯θ (x)
=
µn(x, s′),
(33)
kn¯θ (x, x′)
=
kn(x, s′, x′, s′′),
(34)
where s′, s′′ ∈N+ \ Sn with s′ ̸= s′′ any two unobserved unequal seeds.
The Gaussian process model is over the domain X × N+, with inﬁnite seeds. The following
result states that the Gaussian process model makes identical predictions for all the unobserved
seeds.
Lemma 7 Let θ(x, s) be a realization of a Gaussian Process with µ0(x, s) = 0 and any positive
semi-deﬁnite kernel of the form k(x, s, x′, s′) = k¯θ(x, x′) + δss′kϵ(x, x′). For all x ∈X, sobs ∈Sn,
and unobserved seeds s, s′, s′′ ∈N+ \ Sn, the posterior mean and kernel satisfy
µn(x, s)
=
µn(x, s′),
(35)
kn(x, sobs, x′, s)
=
kn(x, sobs, x′, s′),
(36)
kn(x, s, x′, s′)
=
kn(x, s, x′, s′′) = kn(x, s′, x′, s′′).
(37)
Proof Writing out the posterior mean in full from Equation 15,
µn(x, s)
=
k0(x, s, ˜Xn)K−1Y n
=
( k¯θ(x, Xn) + (1⊺
s=Sn ◦kϵ(x, Xn))

K−1Y n
s ∈Sn
k¯θ(x, Xn)K−1Y n
s ∈N+ \ Sn
where a◦b is element-wise product 1s=Sn ∈{0, 1}n is a binary masking column vector that is zeros
for all s ∈N+ \ Sn. The proofs for Equations 36 and 37 follow similarly from Equation 16. □
We next prove the main lemma. The target of optimization is the inﬁnite average over seeds,
and the Gaussian process model makes identical predictions for unobserved seeds. The inﬁnite
average is dominated by unobserved seeds with identical predictions. Hence we may simply use the
prediction of any one unobserved seed as a model for the inﬁnite average/target. Proof of Lemma 1
The target of optimization, ¯θ(x), is given by the average output over inﬁnitely many seeds which
may be written as the limit
¯θ(x)
=
lim
Ns→∞
1
Ns
Ns
X
s=1
θ(x, s).
(38)
24

Adopting the shorthand En[...] = E[...|Dn], we ﬁrst consider the posterior expected performance,
En[¯θ(x)]
=
En
"
lim
Ns→∞
1
Ns
Ns
X
s=1
θ(x, s)
#
(39)
=
lim
Ns→∞
1
Ns
Ns
X
s=1
En [θ(x, s)]
(40)
=
lim
Ns→∞
1
Ns
Ns
X
s=1
µn(x, s).
(41)
Let ns = max{Sn} be the largest observed seed. The sum of posterior means can be split into
sampled seeds s ∈{1, ..., ns} and unsampled seeds s ∈{ns + 1, ...., Ns},
En[¯θ(x)]
=
lim
Ns→∞
1
Ns


ns
X
s=1
µn(x, s) +
Ns
X
s′=ns+1
µn(x, s′)


(42)
=
lim
Ns→∞
1
Ns
 ns
X
s=1
µn(x, s) + (Ns −ns)µn(x, ns + 1)
!
(43)
=
lim
Ns→∞
1
Ns
 ns
X
s=1
µn(x, s) −nsµn(x, ns + 1)
!
+ µn(x, ns + 1)
(44)
=
µn(x, ns + 1),
(45)
where we have used Lemma 7 to simplify. Similarly for the covariance, writing each ¯θ(x) term as
the limit of a sum over seeds,
En
 ¯θ(x) −En[¯θ(x)]
 ¯θ(x′) −En[¯θ(x′)]

(46)
=
En
" 
lim
Ns→∞
1
Ns
Ns
X
s=1
θ(x, s) −µ(x, s)
!  
lim
Nt→∞
1
Nt
Nt
X
s′=1
θ(x′, s′) −µ(x′, s′)
!#
(47)
=
lim
Ns,Nt→∞
1
NsNt
Ns,Nt
X
s,s′=1
En

(θ(x, s) −µ(x, s))
 θ(x′, s′) −µ(x′, s′)

(48)
=
lim
Ns,Nt→∞
1
NsNt
Ns,Nt
X
s,s′=1
kn(x, s, x′s′).
(49)
The domain in the limit of the summation, N+ × N+, is unaﬀected by setting Nt = Ns.
The
25

summation decomposes into four terms,
Ns
X
s,s′=1
kn(x, s, x′, s′)
=
ns
X
s,s′=1
kn(x, s, x′, s′)
|
{z
}
observed seeds full covariance
+
Ns
X
s′=ns+1
ns
X
s=1
kn(x, s, x′, s′)
|
{z
}
observed-unobserved covariance
+
Ns
X
s=ns+1
kn(x, s, x′, s)
|
{z
}
unobserved seeds variance
+
X
ns<s̸=s′≤Ns
kn(x, s, x′, s′)
|
{z
}
unobserved seeds covariance
=
ns
X
s,s′=1
kn(x, s, x′, s′)
|
{z
}
constant with Ns
+ 2(Ns −ns)
ns
X
s=1
kn(x, s, x′, s′)
|
{z
}
linear with Ns
+ (Ns −ns)kn(x, s′, x′, s′)
|
{z
}
linear with Ns
+ (Ns −ns)2kn(x, s′, x′, s′′),
|
{z
}
quadratic with Ns
where s′ and s′′ are two unequal unobserved seeds. Dividing the ﬁnal Equation by N2
s and taking
the limit Ns →∞, only the ﬁnal term remains. □
Given the assumed kernel with independent and identically distributed diﬀerence functions,
the average of inﬁnitely many seeds includes ﬁnite observed seeds and inﬁnitely many identical
unobserved seeds and unobserved seeds. Unobserved seeds dominate the inﬁnite average and the
performance under any unobserved seed is an estimator for the objective function. Likewise the
posterior covariance between inﬁnite averages is the posterior covariance between any two unique
unobserved seeds. Also note that the prior kernel for the objective evaluated at diﬀerent seeds
returns the prior kernel for the target ¯k0(x, x′) = k0(x, 1, x′, 2) = k¯θ(x, x′) as desired.
A.2
Proof of Theorem 1
We next show that, under certain assumptions on the target function, given an inﬁnite sampling
budget, N →∞, the KGCRN algorithm will discover the true optimum. We ﬁrst restate the result.
Theorem 1 (Theorem 1) Let xN
r ∈A be the point that KGCRN recommends in iteration N. For
each p ∈[0, 1) there is a constant Kp such that with probability p
lim
N→∞
¯θ(xN
r ) > ¯θ(xOPT ) −Kpd.
We ﬁrst prove properties of the KGCRN
n
(x, s) function and then consider the error due to discretiza-
tion.
Lemma 8 ensures the GP model exists in the limit of inﬁnite data.
We then show that
KGCRN
n
(x, s) is non-negative in Lemma 9 and that it is zero for sampled input pairs in Lemma 10.
We then show that if a single x is sampled for inﬁnitely many (not necessarily consecutive) seeds,
again KGCRN
n
(x, s) tends to zero also for all unevaluated seeds in Lemma 11. Then in Lemma 12
we show the opposite direction, if KGCRN
n
(x, s) is zero, this implies that the peak of the target
prediction will not change by sampling (x, s). This is extended in Lemma 13 that states that if for
26

a new seed s, KGCRN
n
(x, s) = 0 for all X then no more samples will change the peak prediction of
the target and the the true peak is known when X is a discrete set.
The error due to discretization relies on the assumption of a diﬀerentiable GP kernel, such as
Mat´ern, and a using a Lipschitz continuity argument, the error may be bounded proving Theorem 1.
The following result simply states that the GP model exists in the limit of inﬁnite data. First we
deﬁne V n(x, x′) = En[¯θ(x)¯θ(x′)].
Lemma 8 Let x, x′ ∈X. Then the limits of the series (¯µn(x))n and (V n(x, x′))n exist and are
denoted by ¯µ∞(x) and V ∞(x, x′), respectively. Then we have
lim
n→∞¯µn(x)
=
¯µ∞(x)
(50)
lim
n→∞V n(x, x′)
=
V ∞(x, x′)
(51)
almost surely.
Proof ¯θ(x) and ¯θ(x)¯θ(x′) are integrable random variables for all x, x′ ∈X by choice of ¯θ. Proposition
2.7 in [4] states that any sequence of conditional expectations of an integrable random variable under
an increasing ﬁltration is uniformly integrable martingale. Thus, both sequences converge almost
surely to their respective limit. □
The next result states the KGCRN(x, s) is non-negative for all input pairs.
Lemma 9 KGCRN
n
(x, s) ≥0 holds for all (x, s) ∈X × N+.
Proof Adopting the shorthand xn
r = argmaxx∈Xµn(x, 0), we may write maxx µn(x, 0) = µn(xn
r , 0)
and
KGCRN
n
(x, s)
=
E

max
x′∈X µn(x′, 0) + ˜σn(x′, 0; x, s)Z −µn(xn
r , 0)

=
E

max
x′∈X µn(x′, 0) + (˜σn(x′, 0; x, s) −c)Z −µn(xn
r , 0)

where the expectation is over Z ∼N(0, 1) and c is an arbitrary constant. In particular, by setting
c = ˜σn(xn
r , 0; x, s), the inner expression, when evaluated at xn
r ∈X, satisﬁes
µn(xn
r , 0) + (˜σn(xn
r , 0; x, s) −˜σn(xn
r , 0; x, s))Z −µn(xn
r , 0) = 0
for all Z ∈R and
max
x′∈X{µ(x′, 0) + (˜σn(x′, 0; x, s) −c)Z −µ0} ≥µ(xn
r , 0) + (˜σn(xn
r , 0; x, s) −c)Z −µn(xn
r , 0) = 0
for all Z and KGCRN
n
(x, s) may be written as the expectation of a non-negative random variable.
□
The following result states that once an input pair (x, s) has been observed, θ(x, s) is known
and KGCRN
n
(x, s) is zero. Combined with the result that KGCRN
n
(x, s) is non-negative, it follows
that observed input pairs (x, s) are minima of the function KGCRN
n
(x, s).
Lemma 10 Given deterministic simulation outputs, there is no improvement in re-sampling a
sampled point.
KGCRN
n
(xi, si) = 0
for all (xi, si) ∈˜Xn.
27

Proof The posterior covariance between the output at any point and the output at an observed
point is zero, writing out the full matrix multiplication for the posterior kernel and simplifying
yields
kn(xi, si; x, s)
=
k0(xi, si; x, s) −k0(xi, si; ˜Xn)

k0( ˜Xn; ˜Xn)
−1
k0( ˜Xn; x, s)
=
k0(xi, si; x, s) −
h
k0( ˜Xn; ˜Xn)
i
i

k0( ˜Xn; ˜Xn)
−1
k0( ˜Xn; x, s)
=
k0(xi, si; x, s) −1n
i
⊺k0( ˜Xn; x, s)
=
k0(xi, si; x, s) −k0(xi, si; x, s)
=
0
where [·]i is the ith row. The second line contains the ith row of a matrix multiplied by its inverse
returning the ith row of the identity matrix denoted 1n
i
⊺. Therefore ˜σn(x, s; xi, si) = 0 for all (x, s)
and KGCRN
n
(x, s) = 0. □
Let ω denote an arbitrary sample path, ω = ((x, s)1, (x, s)2, ......), determining an input pair
for each query to the objective as n →∞. Lemmas 9 and 10 imply sampled point inputs are
minima of KGCRN and recall that according to the algorithm, new samples are allocated to maxima
(x, s)n+1 = argmaxKGCRN
n
(x, s). These facts together imply that no input (x, s) will be sampled
more than once. We need only to consider sample paths ω where all sampled inputs pairs (xi, si)
are unique. Recall that we suppose a (ﬁnite) discretization of X, thus there must be an x ∈X that
is observed for an inﬁnite number of seeds on ω as n →∞. We study the asymptotic behaviour
KGCRN
n
(x, s) for n →∞as a function of µn(x, 0), ˜σn(x′, 0, x, s).
If s is an new seed and x has been observed for inﬁnitely many seeds, the next result states
that KGCRN
n
(x, s) tends to zero, there is less/no value in re-evaluating x for another new seed.
Lemma 11 If x is sampled for inﬁnitely many (not necessarily consecutive) seeds, then ˜σ∞(x′, 0; x, s) =
0 for all x′ ∈X and all s ∈N+ and KGCRN
∞
(x, s) = 0 for all s ∈N+ almost surely.
Proof Setting xn+1 = x and assuming (xi, si) pairs are arranged such that sn+1 is always a new
seed, the posterior variance reduces to zero
lim
n→∞|˜σn(x′, 0; x, sn+1)|
=
lim
n→∞
|kn(x′, 0, x, sn+1)|
p
kn(x, sn+1, x, sn+1)
=
lim
n→∞
¯kn(x′, x)
p¯kn(x, x) + kϵ(x, x)
≤
lim
n→∞
q
¯kn(x′, x′)
p¯kn(x, x)
p¯kn(x, x) + kϵ(x, x)
=
0
where the ﬁnal line is by noting that ¯kn(x, x) + kϵ(x, x) > 0 for all n and x. □
The following result states that if there is no beneﬁt of a new measurement for an input pair
(x, s), then the change in the posterior mean, ˜σn(x′, 0; x, s) must be constant, i.e. the new sample
at (x, s) will only have the eﬀect of adding a constant to the prediction of the target, hence
learning nothing about the peak of the target. The contrapositive is that for input points for which
˜σn(x′, 0; x, s) varies with x′, KGCRN is strictly positive.
28

Lemma 12 Let (x, s) be an input pair for which KGCRN
n
(x, s) = 0. Then for all x′ ∈X
˜σn(x′, 0; x, s) = c
where c is a constant.
Proof From Equation 52, KGCRN
n
(x, s) can be written as the expectation of a non-negative random
variable. Therefore the random variable itself must equate to zero almost surely implying
max
x′∈X{µ(x′, 0) + (˜σ(x′, 0; x, s) −c)Z −µn(xn
r , 0)}
=
0
max
x′∈X{µ(x′, 0) + (˜σ(x′, 0; x, s) −c)Z}
=
max
x′′∈X{µ(x′′, 0)}
for all Z ∈R. This implies ˜σ(x′, 0; x, s) = c for all x′ ∈X. □
Note the case where (x, s) ∈˜Xn we have that ˜σn(x′, 0; x, s) = 0 for all x′ ∈X.
We next show that is there is no value in evaluating any input pair, then the optimizer of the
target is known.
Lemma 13 Let s ∈N+ \ Sn be an unobserved seed, if KGCRN
n
(x, s) = 0 for all x ∈X, then
argmaxxµn(x, 0) = argmaxx¯θ(x)
Proof By Lemma 12, we have that ¯kn(x, x′) = c for all x, x′ ∈X and the covariance matrix
¯kn(X, X) is proportional to the all ones matrix. Hence ¯θ(x) −µn(x, 0) is a normal random variable
that is constant across all x ∈X and argmaxx∈Xµ(x, 0) = argmaxx∈X ¯θ(x) holds. □
Lemmas 10, 11, consider evaluating KGCRN as the sampling budget increases in a speciﬁc way.
More generally, recall that KGCRN picks (x, s)n+1 ∈argmaxKGCRN
n
(x, s) in each iteration n. Since
θ(x, ·) is evaluated inﬁnitely often (by choice of x), KGCRN
n
(x, ·) →0 for all x ∈A holds almost
surely and by Lemma 13 the true optimizer is known.
Next, we consider a bound on the loss due to discretization of a continuous search space. Suppose
that X ⊂Rd is a compact inﬁnite set and A ⊂X is a ﬁnite set of discretization points. Suppose that
¯µ0(x) = 0 for all x, and k¯θ(x, x′) is a four times diﬀerentiable Mat´ern kernel e.g. the popular squared
exponential kernel. Suppose that ¯θ(x) is drawn from the prior, i.e. let ¯θ(x) ∼GP(¯µ0(x), k¯θ(x, x′))
then the sample ¯θ(x) over the set of functions is itself twice diﬀerentiable in X with probability
one. Let xOPT = argmaxx∈X ¯θ(x) and d = maxx′∈X minx∈A dist(x, x′) be the largest distance from
any point in the continuous domain X to it’s nearest neighbor in A.
Proof The extrema of
δ
δxi ¯θ(x) over X are bounded, the partial derivatives of ¯θ(x) are also GPs
for our choice of k0¯θ(x, x).
Thus we can compute for every p ∈[0, 1) a constant Kp such that
¯θ(x) is Kp Lipschitz continuous on X with probability at least p, then there exists an ¯x ∈A with
dist(¯x, xOPT ) ≤d and
¯θ(¯x) > ¯θ(xOPT ) −Kpd
holds with probability p. Finally the point recommended by KGCRN is the maximizer of xN
r
∈
argmaxx∈A¯θ(x) and therefore is not worse than ¯x
lim
N→∞
¯θ(xN
r )
≥
¯θ(¯x)
≥
¯θ(xOPT ) −Kpd
□
Thus when applying the KGCRN algortihm to a disctretized search space, the true optimizer be-
comes known is the sampling budget increases without bound and if the underlying target function
is continuous, the error is bounded simply due to Lipschitz continuity.
29

A.3
Proof of Lemmata 4 and 5
We next provide proofs for the KGCRN algorithm behaviour in the case of compound sphericity
with full noise correlation, recall this corresponds to the diﬀerence functions reducing to constant
oﬀsets and an algorithm may optimize one seed as a single seed is a deterministic function with the
same optimizer as the target. This is essentially a best-case scenario for optimization with common
random numbers. Lemma 2 of the main paper states that the diﬀerence µn(x, s) −µn(x, s′) =
As−As′ is constant for all x. Likewise the same relationship applies to ˜σn(x′, s′; x, s) that quantiﬁes
changes in the posterior mean and therefore must also maintain the symmetry over seeds s′. All
results in this section assume θ(x, s) is a realization of a Gaussian process with the compound
spheric kernel and full correlation kϵ(x, x′) = η2.
This ﬁrst result states that, when sampling a point (x, s) the update in the prediction for one
seed diﬀers from the update in prediction for another seed by an additive constant. Predictions for
all seeds have the same shape/gradient and diﬀer only by global constants.
Lemma 14 Let x, x′ ∈X, s, s′ ∈N+, then the diﬀerence in posterior mean updates satisﬁes
˜σn(x′, s′; x, s) = ˜σn(x′, 0; x, s) + hn(s′, x, s).
Proof
˜σn(x′, s′; x, s)
=
kn(x′, s′; x, s)
p
kn(x, s, x, s)
=
1
p
kn(x, s, x, s)

k¯θ(x′, x) + η2δss′ −

k¯θ(x′, Xn) + η21⊺
s′=Sn

K−1

k¯θ(Xn, x) + η21s=Sn

=
˜σn(x′, 0; x, s) +
η2δss′ −η21⊺
s′=SnK−1

k¯θ(Xn, x) + η21s=Sn

p
kn(x, s, x, s)
|
{z
}
independent of x′
=
˜σn(x′, 0; x, s) + hn(s′, x, s)
□
As a result of the symmetry over seeds it is possible to use any seed s ∈N+ as the target of
optimization formalized in the following Lemma.
Lemma 15 Let x ∈X, s, s′ ∈N+, then
KGCRN
n
(x, s) = E[max
x′∈X µn(x′, s′) + ˜σn(x′, s′; x, s)Z −max
x′′∈X µn(x′′, s′)].
Proof
KGCRN
n
(x, s)
=
E[max
x′∈X µn(x′, 0) + ˜σn(x′, 0; x, s)Z −max
x′′∈X µn(x′′, 0)]
=
E[max
x′∈X µn(x′, s′) −As′ + (˜σn(x′, s′; x, s) −h(s′, x, s))Z −max
x′′∈X µn(x′′, s′) −As′]
=
E[max
x′∈X µn(x′, s′) + ˜σn(x′, s′; x, s)Z −max
x′′∈X µn(x′′, s′)] −h(s′, x, s)E[Z]
=
E[max
x′∈X µn(x′, s′) + ˜σn(x′, s′; x, s)Z −max
x′′∈X µn(x′′, s′)]
We next prove Lemma 4 from the main paper: if there are ﬁnite solutions X and all have been
evaluated on a common seed, then there is no more value of sampling any solution on any seed.
30

Restated Lemma 2 (Lemma 4) Let X = {x1, ..., xd} and ˜Xn = {(x1, 1), ..., (xd, 1)} then for all
(x, s) ∈X × N+
KGCRN
n
(x, s) = 0
and the maximizer arg max x¯θ(x) is known.
Proof Lemma 15 shows that any seed can be used as the target of optimization. Therefore we
may choose s = 1 as the target. All x have been sampled for s = 1 therefore ˜σn(x, 1; x′, s′) = 0 for
all x ∈X and s′ ∈N+. Hence
KGCRN(x, s)
=
E[max
x′∈X µn(x′, 1) + 0Z −max
x′′∈X µn(x′′, 1)]
=
0
for all x, s ∈X × N+.
By Lemma 13 the maximizer argmaxx∈X ¯θ(x) is known (although it’s
underlying value, max ¯θ(x), is not known). □
We next prove the result from the main paper that KGCRN, when evaluated as in [21], never
samples a new seed and reduces to Expected Improvement (EI) of [11].
Restated Lemma 3 (Lemma 5) Let X ⊂Rd be a set of possible solutions, ˜Xn = {(x1, 1), ..., (xn, 1)}
be the set of sampled input pairs and Xn = (x1, ..., xn). Deﬁne
KGCRN
n
(x, s; A) = E

max
x′∈A∪{x} µn+1(x′, 0) −
max
x′∈A∪{x} µn(x′, 0)
Dn, (x, s)n+1 = (x, s)

.
Then for all x ∈X
KGCRN
n
(x, 1; Xn) > KGCRN
n
(x, 2; Xn)
and therefore maxx KGCRN
n
(x, 1; Xn) > maxx KGCRN
n
(x, 2; Xn) and seed s = 2 will never be evalu-
ated. Further
KGCRN
n
(x, 1; Xn) = E

max{0, yn+1 −max Y n}
Dn, xn+1 = x, sn+1 = 1

.
Proof By Lemma 15, we may set s = 1 as the target of optimization. For all sampled points
i = 1, ..., n, we have that ˜σn(xi, 1; x, s) = 0 and µn(xi, 1) = yi therefore max µn( ˜Xn) = max Y n.
Deﬁne ¯Y n = max Y n. The expression for Knowledge Gradient becomes
KGCRN
n
(x, s; Xn)
=
E

max{ ¯Y n, µn(x, 1) + ˜σn(x, 1; x, s)Z}

−max{ ¯Y n, µn(x, 1)}
=
E

max{0, µn(x, 1) + ˜σn(x, 1; x, s)Z −¯Y n}

=
∆(x)Φ

∆(x)
|˜σn(x, 1; x, s)|

−|˜σn(x, 1; x, s)|φ

∆(x)
|˜σn(x, 1; x, s)|

=
f
 ∆(x), |˜σn(x, 1; x, s)|

where Φ(·), φ(·) are cumulative and density functions of the Gaussian distribution, ∆(x) = µn(x, 1)−
¯Y n and f(a, b) is the well known expected improvement acquisition function derived from the ex-
pectation of a truncated Gaussian random variable. Note that the function f(a, b) is monotonically
increasing in b,
d
dbf(a, b) = φ(−a/b) > 0. Hence, to prove the lemma, it is suﬃcient to show
|˜σn(x, 1; x, 1)| > |˜σn(x, 1; x, 2)| for all x ∈X. Firstly we may simplify ˜σn(x, 1; x, 1) as follows
˜σn(x, 1; x, 1)
=
kn(x, 1, x, 1)/
p
kn(x, 1, x, 1)
(52)
=
p
kn(x, 1, x, 1).
(53)
31

Substituting this into the inequality yields
|˜σn(x, 1; x, 1)|
>
|˜σn(x, 1; x, 2)|
p
kn(x, 1, x, 1)
>
|kn(x, 1, x, 2)|
p
kn(x, 2, x, 2)
1
>
|kn(x, 1, x, 2)|
p
kn(x, 2, x, 2)kn(x, 1, x, 1)
−1
<
corr(θ(x, 1), θ(x, 2)|Dn) ≤1
where the last line is true by the positive semi-deﬁniteness of the kernel, the correlation between
two random variables cannot be greater than one. The above result demonstrates that allocating
samples according to KGCRN will always sample seed s = 1. The target is stochastic however the
objective is deterministic and the new output yn+1 ∼N(µn(x, 1), kn(x, 1, x, 1)). The acquisition
function simpliﬁes to
KGCRN
n
(x, 1; Xn)
=
E

max{0, µn(x, 1) +
p
kn(x, 1, x, 1)Z −¯Y n}

=
E

max{0, yn+1 −¯Y n}
Dn, xn+1 = x, sn+1 = 1

where the last line is exactly the EI acquisition criterion of [11]. □
32

B
Further Experimental Results
G
G
10
20
30
40
50
0
5
10
15
20
25
30
Opportunity Cost for ρ=1
N
OC
KG
KG−PW
KG−CRN
G
G
0.0
0.2
0.4
0.6
0.8
1.0
0
5
10
15
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
Opportunity Cost, n=20
ρ
OC
G
G
0.0
0.2
0.4
0.6
0.8
1.0
0
1
2
3
4
5
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
Opportunity Cost, n=50
ρ
OC
G
G
10
20
30
40
50
0.0
0.2
0.4
0.6
0.8
1.0
ρ= 1
ρ= 0
Seed Reuse Frequency
N
Frequency
G
G
0.0
0.2
0.4
0.6
0.8
1.0
0.0
0.2
0.4
0.6
0.8
1.0
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
Seed Reuse, n=20
ρ
Frequency
G
G
0.0
0.2
0.4
0.6
0.8
1.0
0.0
0.2
0.4
0.6
0.8
1.0
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
Seed Reuse, n=50
ρ
Frequency
Figure 6: GP synthetic data with oﬀsets and white noise (η, σw ≥0, σb = 0) only ρ = η2/(η2 + σ2
w)
holding η2 +σ2
w = 502 constant. For low ρ, all algorithms perform similarly. As ρ increases, KGCRN
samples more old seeds and outperforms other methods, KGPW samples singles ﬁrst, duplicating
KG and sampling doubles later improving upon KG.
G
G
10
20
30
40
50
0
5
10
15
20
25
30
Opportunity Cost for ρ=1
N
OC
KG
KG−PW
KG−CRN
G
G
0.0
0.2
0.4
0.6
0.8
1.0
9
10
11
12
13
14
15
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
Opportunity Cost, n=20
ρ
OC
G
G
0.0
0.2
0.4
0.6
0.8
1.0
2.0
2.5
3.0
3.5
4.0
4.5
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
Opportunity Cost, n=50
ρ
OC
G
G
10
20
30
40
50
0.0
0.2
0.4
0.6
0.8
1.0
ρ= 1
ρ= 0
Seed Reuse Frequency
N
Frequency
G
G
0.0
0.2
0.4
0.6
0.8
1.0
0.0
0.2
0.4
0.6
0.8
1.0
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
Seed Reuse, n=20
ρ
Frequency
G
G
0.0
0.2
0.4
0.6
0.8
1.0
0.0
0.2
0.4
0.6
0.8
1.0
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
G
Seed Reuse, n=50
ρ
Frequency
Figure 7:
GP synthetic data generated with η2 = 0 and ρ = σ2
b/(σ2
b + σ2
w) holding σ2
b + σ2
w = 502
constant. There is no signiﬁcant beneﬁt from bias functions alone in case of no oﬀsets.
33

G
G
100
200
300
400
500
80
90
100
110
120
Average Profit
N
KG
KG_PW
KG−PW−Bias
KG−CRN−CS
KG−CRN
G
G
100
200
300
400
500
0.0
0.2
0.4
0.6
0.8
1.0
Seed Reuse Frequency
N
G
G
100
200
300
400
500
0
1
2
3
4
5
6
7
Cumulative Time, hours
N
G
G
100
200
300
400
500
0
200
600
1000
Bias Parameter,σb
2
N
G
G
100
200
300
400
500
0
200
600
1000
Offset Parameter,η2
N
G
G
100
200
300
400
500
0
200
600
1000
White Noise Parameter,σw
2
N
Figure 8:
ATO results. KGPW samples singles early on, and never learns a large oﬀset parameter
η2. KGCRN samples old seeds and eventually learns a large oﬀset parameter and never samples any
new seeds. KG has smallest runtime, followed by KGCRN variants then KGPW variants.
G
G
0
200
400
600
800
1000
0.142
0.146
0.150
0.154
Average Journey Time
N
KG
KG_PW
KG−PW−Bias
KG−CRN−CS
KG−CRN
G
G
0
200
400
600
800
1000
0.0
0.2
0.4
0.6
0.8
1.0
Seed Reuse Frequency
N
G
G
0
200
400
600
800
1000
0
5
10
20
30
Cumulative Time, hours
N
G
G
0
200
400
600
800
1000
0e+00
2e−04
4e−04
6e−04
Bias Parameter,σb
2
N
G
G
0
200
400
600
800
1000
0e+00
2e−04
4e−04
6e−04
Offset Parameter,η2
N
G
G
0
200
400
600
800
1000
0e+00
2e−04
4e−04
6e−04
White Noise Parameter,σw
2
N
Figure 9:
Ambulances in a square problem (AIS). The bias functions provide signiﬁcant beneﬁt to
both KGCRN and KGPW. Excluding bias functions, KGCRN −CS, leads to ineﬃciently sampling
only old seeds. The KGCRN variants learn larger oﬀset parameters and require less computation
time.
34

G
G
100
200
300
400
500
4.4
4.5
4.6
4.7
4.8
4.9
Sum of Journey Times
N
G
G
100
200
300
400
500
0.0
0.2
0.4
0.6
0.8
1.0
Seed Reuse Frequency
N
G
G
100
200
300
400
500
0
1
2
3
4
Cumulative Time, hours
N
KG
KG_PW
KG−PW−Bias
KG−CRN−CS
KG−CRN
G
G
100
200
300
400
500
0.0
0.5
1.0
1.5
Bias Parameter,σb
2
N
G
G
100
200
300
400
500
0.0
0.5
1.0
1.5
Offset Parameter,η2
N
G
G
100
200
300
400
500
0.0
0.5
1.0
1.5
White Noise Parameter,σw
2
N
Figure 10: The AIS problem with the sum of journey times in a simulation as the objective. KGCRN
variants improve performance over KG, and bias functions improve performance over compound
spheric variants. Seed reuse is almost maximized by all methods.
G
G
100
200
300
400
500
0.145
0.150
0.155
0.160
Average Journey Time
N
KG
KG_PW
KG−PW−Bias
KG−CRN−CS
KG−CRN
G
G
100
200
300
400
500
0.0
0.2
0.4
0.6
0.8
1.0
Seed Reuse Frequency
N
G
G
100
200
300
400
500
0
1
2
3
4
Cumulative Time, hours
N
G
G
100
200
300
400
500
0e+00
2e−04
4e−04
Bias Parameter,σb
2
N
G
G
100
200
300
400
500
0e+00
2e−04
4e−04
Offset Parameter,η2
N
G
G
100
200
300
400
500
0e+00
2e−04
4e−04
White Noise Parameter,σw
2
N
Figure 11:
All algorithm variants perform similarly and the oﬀset and bias parameters are much
lower than the white noise parameter suggesting there is little exploitable structure in the noise for
this problem.
35

C
Algorithm Implementation Details
C.1
Hyperparameter Learning
The hyperparameters of the GP prior are estimated by multi-start conjugate gradient ascent of the
marginal likelihood [19]. 1000 random points are randomly uniformly distributed in a box bounded
below by zero in all dimensions above by double the bounding box side length for length scales,
and 1.5(max Y n −min Y n)2 for all other parameters. The best 20 points are used for 100 steps
of conjugate gradient ascent. This expensive search is used for all iterations up to 200, then at
decreasing intervals thereafter to save computation time. iterations that are not in schedule, 20
steps of gradient ascent is applied using the current best hyperparameters as a starting point.
P[Y n| ˜Xn, L, σ2¯θ, η2, σ2
b, σ2
w]
=
−1
2
 (Y n −¯Y )⊺K−1(Y n −¯Y ) + log(|K|) + n log(2π)

Kij
=
σ2¯θ exp

−1
2(xi −xj)⊺L(xi −xj)

+1si=sj

η2 + σ2
b exp

−1
2(xi −xj)⊺L(xi −xj)

+ 1xi=xjσ2
w

.
Firstly, an independent noise model (IND) is ﬁtted by clamping η2 = σ2
b = 0 to yield
LIND, σ2¯θ
IND, σ2
w
IND = argmaxP[Y n| ˜Xn, L, σ2¯θ, η2 = σ2
b = 0, σ2
w].
(54)
Secondly, the noise parameters η2, σ2
b, σ2
w are optimized whilst keeping the total noise ﬁxed
η2 + σ2
b + σ2
w = σ2
w
IND which is a two-dimensional optimization, we reparameterize as follows
η2(α, β)
=
β(1 −α)σ2
w
IND
σ2
b(α, β)
=
(1 −β)(1 −α)σ2
w
IND
σ2
w(β)
=
ασ2
w
IND
α, β
=
argmax[0,1]2P[Y n| ˜Xn, LIND, σ2¯θ
IND, η2(α, β), σ2
b(α, β), σ2
w(β)]
Thirdly, the ﬁnal estimates of all hyperparameters are simultaneously ﬁne-tuned by gradient
ascent. This three-stage method guarantees that the found likelihood is greater than the equivalent
non-CRN parameter estimates. Note that the second extra step of optimization is performed only
over the unit square and is thus cheaper than learning all hyperparameters from scratch.
C.2
Optimization of KGCRN
n
(x, s)
Derivatives of KGCRN and KGPW, when evaluated by discretization over X as we do, are easily (but
tediously) derived and can be found in multiple previous works [21, 28]. Alternatively, any auto-
matic diﬀerentiation package, (Autograd, TensorFlow, PyTorch) may be used as the mathematical
operations are all common functions. We propose the following optimization procedure:
1. Evaluate KGCRN(x, s) across an initial Latin Hypercube design with 1000 points over the
acquisition space ˜Xacq = X × {1, ..., max Sn + 1}.
2. Use the top 20 initial points to initialize 100 steps of conjugate gradient ascent over X, holding
the seed constant within each run.
36

3. For the largest (x, s) pair found, evaluate KGCRN(x, s) for the same x on all seeds s ∈
{1, ..., max Sn + 1}
4. Perform 20 steps of gradient ascent to ﬁne tune the x from the best seed.
When not using common random numbers, stages one and two use the same new seed and stages
three and four are omitted.
37