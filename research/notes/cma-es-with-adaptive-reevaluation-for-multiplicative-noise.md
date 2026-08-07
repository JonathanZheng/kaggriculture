---
title: CMA-ES with Adaptive Reevaluation for Multiplicative Noise
id: cma-es-with-adaptive-reevaluation-for-multiplicative-noise
tags:
- kaggriculture-agent-training-techniques-ab3404
created: '2026-08-06T17:58:53.876946Z'
updated: '2026-08-06T19:43:03.853816Z'
source: https://arxiv.org/pdf/2405.11471
source_domain: arxiv.org
fetched_at: '2026-08-06T17:58:53.876679Z'
fetch_provider: crawl4ai
status: review
type: note
tier: institutional
content_type: paper
deprecated: false
summary: 'CMA-ES with adaptive reevaluation for multiplicative noise (2024): extends
  noise handling to multiplicative noise with adaptive sample count; confirms plain
  CMA-ES mis-sizes the covariance under multiplicative noise. Relevant since Kaggriculture
  opponent-driven market noise is multiplicative-ish.'
raw_file: raw/cma-es-with-adaptive-reevaluation-for-multiplicative-noise.pdf
doi: arXiv:2405.11471
utility_score: 15.0
---

CMA-ES with Adaptive Reevaluation for Multiplicative Noise
Kento Uchida
uchida-kento-fz@ynu.ac.jp
Yokohama National University
Yokohama, Kanagawa, Japan
Kenta Nishihara
nishihara-kenta-xt@ynu.jp
Yokohama National University
Yokohama, Kanagawa, Japan
Shinichi Shirakawa
shirakawa-shinichi-bg@ynu.ac.jp
Yokohama National University
Yokohama, Kanagawa, Japan
ABSTRACT
The covariance matrix adaptation evolution strategy (CMA-ES) is a
powerful optimization method for continuous black-box optimiza-
tion problems. Several noise-handling methods have been proposed
to bring out the optimization performance of the CMA-ES on noisy
objective functions. The adaptations of the population size and the
learning rate are two major approaches that perform well under
additive Gaussian noise. The reevaluation technique is another
technique that evaluates each solution multiple times. In this paper,
we discuss the difference between those methods from the perspec-
tive of stochastic relaxation that considers the maximization of
the expected utility function. We derive that the set of maximizers
of the noise-independent utility, which is used in the reevalua-
tion technique, certainly contains the optimal solution, while the
noise-dependent utility, which is used in the population size and
leaning rate adaptations, does not satisfy it under multiplicative
noise. Based on the discussion, we develop the reevaluation adapta-
tion CMA-ES (RA-CMA-ES), which computes two update directions
using half of the evaluations and adapts the number of reevaluations
based on the estimated correlation of those two update directions.
The numerical simulation shows that the RA-CMA-ES outperforms
the comparative method under multiplicative noise, maintaining
competitive performance under additive noise.
CCS CONCEPTS
• Mathematics of computing →Continuous mathematics;
Information theory; Probabilistic algorithms.
ACM Reference Format:
Kento Uchida, Kenta Nishihara, and Shinichi Shirakawa. 2024. CMA-ES with
Adaptive Reevaluation for Multiplicative Noise. In Genetic and Evolutionary
Computation Conference (GECCO ’24), July 14–18, 2024, Melbourne, VIC,
Australia. ACM, New York, NY, USA, 11 pages. https://doi.org/10.1145/
3638529.3654182
1
INTRODUCTION
The covariance matrix adaptation evolution strategy (CMA-ES) [8]
is a probabilistic model-based evolutionary algorithm that employs
a multivariate Gaussian distribution as the sampling distribution.
CMA-ES is known as a powerful optimization method for contin-
uous black-box optimization. The update procedure of CMA-ES
Permission to make digital or hard copies of all or part of this work for personal or
classroom use is granted without fee provided that copies are not made or distributed
for profit or commercial advantage and that copies bear this notice and the full citation
on the first page. Copyrights for components of this work owned by others than the
author(s) must be honored. Abstracting with credit is permitted. To copy otherwise, or
republish, to post on servers or to redistribute to lists, requires prior specific permission
and/or a fee. Request permissions from permissions@acm.org.
GECCO ’24, July 14–18, 2024, Melbourne, VIC, Australia
© 2024 Copyright held by the owner/author(s). Publication rights licensed to ACM.
ACM ISBN 979-8-4007-0494-9/24/07...$15.00
https://doi.org/10.1145/3638529.3654182
consists of three steps: sampling the solutions from the multivari-
ate Gaussian distribution, evaluating the solutions on the objective
function, and updating the distribution parameters. All the hy-
perparameters of the CMA-ES have recommended default values
depending only on the search dimensions 𝑑and population size
𝜆[4], which is given as 𝜆= 4 + ⌊3 ln𝑑⌋by default. Based on the
concept of stochastic relaxation [13], the update rule of CMA-ES is
partially considered as the natural gradient descent to maximize
the expectation of the utility function [2], and the ranking-based
weights in CMA-ES are regarded as the estimated utility function
values.
Objective functions often contain noise in real-world applica-
tions of evolutionary algorithms. This noise disturbs the update
direction of the distribution parameters and deteriorates the perfor-
mance of the CMA-ES. Several variants of the CMA-ES have been
developed to improve the performance in noisy optimization prob-
lems. The major categories of noise-handling methods for evolution
strategies are categorized into three approaches: the reevaluations
of solutions [3, 9], population size adaptation [10, 11], and learning
rate adaptation [12]. Recently, adaptation methods of the popula-
tion size [11] and the learning rate [12] for CMA-ES have been
developed. These methods maintain the signal-to-noise ratio (SNR)
of the update directions of the distribution parameters and were
evaluated using benchmark functions with additive Gaussian noise
and demonstrated outstanding performance. However, reevalua-
tion adaptation, which adapts the number of evaluations for each
solution, has not been actively investigated.
In this study, we discuss the difference between these noise-
handling methods from the stochastic relaxation perspective. We
introduce two types of utility functions: the noise-dependent utility,
which considers the maximization of the expectation under the joint
distribution of the sampling and noise distributions, and the noise-
independent utility, which is designed to maximize the expectation
under the sampling distribution. The population size and the learn-
ing rate adaptations employ the noise-dependent utility, whereas
the reevaluation adaptation uses the noise-independent utility. We
also derive that the set of maximizers with noise-dependent utility
does not contain the optimal solution certainly under multiplicative
noise. By contrast, the set of maximizers with noise-independent
utility always contains the optimal solution under any type of noise.
We also propose a novel CMA-ES with a reevaluation adaptation
mechanism, termed RA-CMA-ES. Considering the success of adap-
tation using update directions, RA-CMA-ES computes two update
directions using half of the evaluations and adapts the number
of reevaluations based on the estimated correlation of those two
update directions. RA-CMA-ES also employs the learning rate adap-
tation to improve the estimation accuracy of the correlation. We
arXiv:2405.11471v1  [cs.NE]  19 May 2024


---

GECCO ’24, July 14–18, 2024, Melbourne, VIC, Australia
K. Uchida et al.
evaluated the performance of RA-CMA-ES on the benchmark func-
tions under the additive noise and multiplicative noise. Experimen-
tal results show that the RA-CMA-ES outperforms the comparative
methods under multiplicative noise, while maintaining competitive
performance under additive noise.
2
RELATED WORKS
2.1
CMA-ES
The CMA-ES is a black-box optimization method for noiseless objec-
tive functions in R𝑑. The CMA-ES employs a multivariate Gaussian
distribution
N

𝒎(𝑡), (𝜎(𝑡))2𝑪(𝑡)
,
(1)
which is parameterized by the mean vector 𝒎(𝑡) ∈R𝑑, covariance
matrix 𝑪(𝑡) ∈R𝑑×𝑑, and step-size 𝜎(𝑡) ∈R>0. CMA-ES also has
two evolution paths, 𝒑(𝑡)
𝜎
∈R𝑑and 𝒑(𝑡)
𝑐
∈R𝑑which are initialized
as 𝒑(0)
𝜎
= 𝒑(0)
𝑐
= 0.
In each iteration, CMA-ES generates 𝜆solutions 𝒙1, · · · , 𝒙𝜆from
the multivariate Gaussian distribution as
𝒛𝑖∼N (0, I)
(2)
𝒚𝑖=
√︁
𝑪(𝑡)𝒛𝑖
(3)
𝒙𝑖= 𝒎(𝑡) + 𝜎(𝑡)𝒚𝑖.
(4)
The CMA-ES then evaluates the solutions on the objective function
and computes their rankings. In the following, we denote the index
of 𝑖-th best solution as 𝑖: 𝜆. The CMA-ES assigns the weights
𝑤1, · · · ,𝑤𝜇to the 𝜇= ⌊𝜆/2⌋best solutions as
𝑤𝑖=
ln((𝜆+ 1)/2) −ln𝑖
Í𝜇
𝑘=1 ln((𝜆+ 1)/2) −ln𝑘
.
(5)
Next, the CMA-ES updates two evolution paths using the weighted
averages Δ𝒚= Í𝜇
𝑖=1 𝑤𝑖𝒚𝑖:𝜆and Δ𝒛= Í𝜇
𝑖=1 𝑤𝑖𝒛𝑖:𝜆as
𝒑(𝑡+1)
𝜎
= (1 −𝑐𝜎)𝒑(𝑡)
𝜎
+
√︁
𝑐𝜎(2 −𝑐𝜎)𝜇wΔ𝒛
(6)
𝒑(𝑡+1)
𝑐
= (1 −𝑐𝑐)𝒑(𝑡)
𝑐
+ ℎ(𝑡+1)
𝜎
√︁
𝑐𝑐(2 −𝑐𝑐)𝜇wΔ𝒚,
(7)
where 𝑐𝜎and 𝑐𝑐are accumulation factors and 𝜇w = (Í𝜇
𝑖=1 𝑤2
𝑖)−1
is the variance effective selection mass and ℎ(𝑡+1)
𝜎
is the Heaviside
function. We use the Heaviside function introduced in [5] as
ℎ(𝑡+1)
𝜎
=


1
if
∥𝒑(𝑡+1)
𝜎
∥2
1−(1−𝑐𝜎)2(𝑡+1) <

2 +
4
𝑑+1

𝑑
0
otherwise .
(8)
Finally, CMA-ES updates the distribution parameters as
𝒎(𝑡+1) = 𝒎(𝑡) + 𝑐𝑚𝜎(𝑡)Δ𝒚
(9)
𝜎(𝑡+1) = 𝜎(𝑡) exp
 
𝑐𝜎
𝑑𝜎
 
∥𝒑(𝑡+1)
𝜎
∥
E[∥N (0, I)∥] −1
!!
(10)
𝑪(𝑡+1) =

1 + 𝑐1𝛿(𝑡+1)
𝑪(𝑡) + 𝑐1

𝒑(𝑡+1)
𝑐

𝒑(𝑡+1)
𝑐
T
−𝑪(𝑡)

+ 𝑐𝜇
𝜇
∑︁
𝑖=1
𝑤𝑖

𝒚𝑖:𝜆𝒚T
𝑖:𝜆−𝑪(𝑡)
,
(11)
where 𝑐𝑚, 𝑐1, and 𝑐𝜇are the learning rates, 𝑑𝜎is the damping factor,
and 𝛿(𝑡+1) = (1 −ℎ(𝑡+1)
𝜎
)𝑐𝑐(2 −𝑐𝑐). The expectation E[∥N (0, I)∥]
is typically approximated by
√
𝑑(1 −1
4𝑑+
1
21𝑑2 ).
CMA-ES has recommended settings for each hyperparameter [4,
5], which makes the CMA-ES a pseudo hyperparameter-free opti-
mization method.
2.2
Noise-Resilient Variants of CMA-ES
In this section, we introduce several variants of the CMA-ES effi-
cient on noisy optimization problems. We consider the minimization
of the expectation of the noisy objective function 𝑓: R𝑑× Z →R
that receives the solution 𝒙∈R𝑑and the noise 𝒛∈Z generated
from 𝑃𝑛(𝒛| 𝒙), that is,
𝒙∗= arg min
𝒙∈X
E𝒛|𝒙[𝑓(𝒙, 𝒛)] ,
(12)
where we denote E𝒛|𝒙= E𝒛∼𝑃𝑛(𝒛|𝒙) for short.
Uncertainty Handling CMA-ES. Uncertainty handling CMA-ES
(UH-CMA-ES) [7, 9] is a variant of CMA-ES for noisy optimization
problems. UH-CMA-ES measures the uncertainty level to incorpo-
rate the noise handling. For 𝜆reev solutions selected from 𝜆solutions
randomly, UH-CMA-ES performs the evaluation process twice and
obtains two evaluation values 𝑓𝑖,1 and 𝑓𝑖,2 for each solution 𝒙𝑖. The
evaluation processes for the other 𝜆−𝜆reev solution are performed
once, and the evaluation values are copied as 𝑓𝑖,1 = 𝑓𝑖,2. Subse-
quently, the UH-CMA-ES computes the uncertainty level using the
ranking in the union set {𝑓𝑖,1}𝜆
𝑖=1 ∪{𝑓𝑖,2}𝜆
𝑖=1. Denoting the ranking
of 𝑓𝑖,1 and 𝑓𝑖,2 as 𝑟𝑖,1 and 𝑟𝑖,2, respectively, the uncertainty level is
computed using the rank change Δ𝑖= |𝑟𝑖,1 −𝑟𝑖,2| −1 as
𝑠=
1
𝜆reev
∑︁
𝑖∈𝐼reev

2Δ𝑖−Δlim
𝜃
 𝑟𝑖,2 −I{𝑓𝑖,2 > 𝑓𝑖,1}
−Δlim
𝜃
 𝑟𝑖,1 −I{𝑓𝑖,1 > 𝑓𝑖,2}
(13)
where 𝐼reev denotes the set of the indices of the 𝜆reev solutions. The
function Δlim
𝜃
(𝑟) denotes the (𝜃/2)-quantile of the possible values
of the rank change, that is, (𝜃/2)-quantile in the set {|1 −𝑟|, |2 −
𝑟|, · · · , |2𝜆−1 −𝑟|}.
For noisy black-box optimization problem, the uncertainty level
is often used to adapt the number of reevaluations 𝑛eval for each
solution. In the evaluation step of solutions, UH-CMA-ES evaluates
each solution 𝑛eval times and uses the average evaluation value to
compute the ranking of the solutions as
¯𝑓𝑖=
1
𝑛eval
𝑛eval
∑︁
𝑗=1
𝑓(𝒙𝑖, 𝒛𝑖,𝑗) .
(14)
The number of reevaluations is increased by a factor 𝛼when the
uncertainty level is positive, and it is decreased by a factor 1/𝛼
otherwise. See the detailed settings in [9].
Population Size Adaptation CMA-ES. Population size adaptation
CMA-ES (PSA-CMA-ES) [11] is a variant of CMA-ES with popula-
tion size adaptation mechanism. PSA-CMA-ES defines two update
directions for the mean vector 𝒎and the covariance 𝚺= 𝜎2𝑪of


---

CMA-ES with Adaptive Reevaluation for Multiplicative Noise
GECCO ’24, July 14–18, 2024, Melbourne, VIC, Australia
the sampling distribution as
Δ(𝑡+1)
𝒎
= 𝒎(𝑡+1)
ori
−𝒎(𝑡)
(15)
Δ(𝑡+1)
𝚺
= vec

(𝜎(𝑡+1)
ori
)2𝑪(𝑡+1)
ori
−(𝜎(𝑡))2𝑪(𝑡)
,
(16)
where 𝒎(𝑡+1)
ori
, 𝜎(𝑡+1)
ori
, and 𝑪(𝑡+1)
ori
are the updated distribution pa-
rameters in (9), (10), and (11).1 PSA-CMA-ES updates the popula-
tion size so as to maintain the accuracy of the natural gradient
estimation at a fixed target level. PSA-CMA-ES introduces another
evolution path 𝒑𝜃for each update direction Δ𝜽= (ΔT𝒎, ΔT
𝚺)T and
its normalization factor 𝛾𝜃∈R as
𝒑(𝑡+1)
𝜃
= (1 −𝛽)𝒑(𝑡)
𝜃
+
√︁
2(2 −𝛽)
𝑭
1
2
𝜽(𝑡) Δ(𝑡+1)
𝜽
E

𝑭
1
2
𝜽(𝑡) Δ(𝑡+1)
𝜽

(17)
𝛾(𝑡+1)
𝜃
= (1 −𝛽)2𝛾(𝑡)
𝜃
+ 𝛽(2 −𝛽) ,
(18)
where 𝛽= 0.4 is accumulation factor and 𝑭𝜽(𝑡) is the Fisher infor-
mation matrix of the sampling distribution. The expectation in (17)
is the expected norm under random selection, and the authors pro-
vide an approximation value. PSA-CMA-ES updates the population
size 𝜆(𝑡) as
𝜆(𝑡+1) = 𝜆(𝑡) exp ©­
«
𝛽©­
«
𝛾(𝑡+1)
𝜃
−
∥𝒑(𝑡+1)
𝜃
∥2
𝛼
ª®
¬
ª®
¬
(19)
𝜆(𝑡+1) ←min{max{𝜆(𝑡+1), 𝜆min}, 𝜆max} ,
(20)
where 𝛼= 1.4 and 𝜆min and 𝜆max are the target value of the norm of
the evolution path and the minimum and the maximum population
sizes, respectively. After adapting the population size, the PSA-
CMA-ES corrects the step-size using the optimal standard deviation
derived from quality gain analysis [1].
Learning Rate Adaptation CMA-ES. Learning rate adaptation
CMA-ES (LRA-CMA-ES) [12] is a variant of CMA-ES that intro-
duces a learning rate adaptation mechanism for the mean vector 𝒎
and covariance 𝚺= 𝜎2𝑪of the sampling distribution. LRA-CMA-ES
maintains the SNRs of those update directions in (15) and (16) by
updating the learning rates. To estimate the SNRs, LRA-CMA-ES
computes the update directions ˜Δ𝜽= √𝑭𝜽Δ𝜽on the local coordi-
nate system for 𝜽∈{𝒎, 𝚺}, which are given by
˜Δ(𝑡+1)
𝒎
=

𝚺(𝑡)−1
2 Δ(𝑡+1)
𝒎
(21)
˜Δ(𝑡+1)
𝚺
= 1
√
2
vec

𝚺(𝑡)−1
2 vec−1 
Δ(𝑡+1)
𝚺
 
𝚺(𝑡)−1
2

.
(22)
The LRA-CMA-ES also introduces two accumulations as
E (𝑡+1)
𝜽
= (1 −𝛽𝜽)E (𝑡)
𝜽
+ 𝛽𝜽˜Δ(𝑡+1)
𝜽
(23)
V (𝑡+1)
𝜽
= (1 −𝛽𝜽)V (𝑡)
𝜽
+ 𝛽𝜽∥˜Δ(𝑡+1)
𝜽
∥2 ,
(24)
where 𝛽𝜽denotes the accumulation factor. Assuming that the dis-
tribution does not change significantly for some iterations, the
1 The operation vec(·) transforms a given matrix 𝑨∈R𝑑×𝑑to 𝑑2-dimensional vector
as (𝑨1,1, · · · , 𝑨1,𝑑, 𝑨2,1, · · · , 𝑨2,𝑑, 𝑨3,1, · · · , 𝑨𝑑,𝑑)T.
LRA-CMA-ES estimates the SNR as
∥E[ ˜Δ(𝑡+1)
𝜽
]∥2
Tr(Cov[ ˜Δ(𝑡+1)
𝜽
])
≈
∥E (𝑡+1)
𝜽
∥2 −
𝛽𝜽
2−𝛽𝜽V (𝑡+1)
𝜽
V (𝑡+1)
𝜽
−∥E (𝑡+1)
𝜽
∥2
:= d
SNR .
(25)
LRA-CMA-ES updates the learning rate 𝜂𝜽such that the SNR is
maintained at approximately 𝛼𝜂𝜽as
𝜂(𝑡+1)
𝜽
= 𝜂(𝑡)
𝜽
exp ©­
«
min
n
𝛾𝜂(𝑡)
𝜽, 𝛽𝜽
o
Π[−1,1] ©­
«
d
SNR
𝛼𝜂(𝑡)
𝜽
−1ª®
¬
ª®
¬
,
(26)
where Π[−1,1] is the projection onto [−1, 1], and 𝛼= 1.4 and𝛾= 0.1
are hyperparameters. The accumulation factor is set 𝛽𝒎= 0.1 in
the update for 𝒎and 𝛽𝚺= 0.03 in the update for 𝚺. Subsequently,
the distribution parameters are updated as
𝒎(𝑡+1) = 𝒎(𝑡) + 𝜂(𝑡+1)
𝒎
Δ(𝑡+1)
𝒎
(27)
𝚺(𝑡+1) = 𝚺(𝑡) + 𝜂(𝑡+1)
𝚺
Δ(𝑡+1)
𝚺
(28)
𝜎(𝑡+1) = det(𝚺(𝑡+1))
1
2𝑑
(29)
𝑪(𝑡+1) = 𝚺(𝑡+1)/(𝜎(𝑡+1))2 .
(30)
Like PSA-CMA-ES, LRA-CMA-ES corrects the step-size 𝜎(𝑡+1) by
multiplying 𝜂(𝑡+1)
𝒎
/𝜂(𝑡)
𝒎such that the step-size is proportional to
𝜂(𝑡+1)
𝒎
.
3
STOCHASTIC RELAXATION IN NOISY
OPTIMIZATION
Based on stochastic relaxation [13], we can reformulate the mini-
mization problem in (12) as
𝜽∗= arg min
𝜽∈Θ
E𝒙

E𝒛|𝒙[𝑓(𝒙, 𝒛)]

,
(31)
where E𝒙= E𝒙∼𝑃𝜽(𝒙). For CMA-ES, the distribution 𝑃𝜽is the
multivariate Gaussian distribution in (1). Some update rules of the
CMA-ES can be explained by the natural gradient decent [2] as
𝜽(𝑡+1) = 𝜽(𝑡) + 𝜂𝜽˜∇𝜽E𝒙

E𝒛|𝒙[𝑓(𝒙, 𝒛)]

.
(32)
Under weak assumptions, the optimal distribution 𝑃𝜽∗is given by
the delta distribution around the optimal solution 𝒙∗in (12).
In stochastic relaxation, the ranking-based weights are consid-
ered as the estimated utilities of the solutions, which are determined
by the utility function using their quantile with respect to (w.r.t.)
the current distribution. Stochastic relaxation derives the update
rules for the distribution parameters to maximize the expected util-
ity function value. For CMA-ES in noisy optimization, there are
two possible choices for the distribution: the Gaussian distribution
𝑃𝜽(𝒙) and the joint distribution ˆ𝑃𝜽(𝒙, 𝒛) = 𝑃𝜽(𝒙)𝑃𝑛(𝒛| 𝒙) of the
Gaussian and noise distributions. In this section, we explain their
differences and discuss the preferable setting for noisy optimization.
3.1
Possible Setting of Utility Functions
We discuss two possible settings for utility function: the noise-
dependent utility𝑣(𝒙, 𝒛;𝜽) and the noise-independent utility𝑢(𝒙;𝜽).
The noise-dependent utility computes the quantile w.r.t. the joint
distribution ˆ𝑃𝜽(𝒙, 𝒛) whereas the noise-independent utility 𝑢(𝒙;𝜽)
computes the quantile w.r.t. the Gaussian distribution 𝑃𝜽(𝒙).


---

GECCO ’24, July 14–18, 2024, Melbourne, VIC, Australia
K. Uchida et al.
Noise-dependent utility: The noise-dependent utility is applied to
the CMA-ES with the population size and learning rate adaptations.
The noise-dependent utility has two definitions of the quantile on
𝑓w.r.t. ˆ𝑃𝜽(𝒙, 𝒛) as
𝑞<
𝑣(𝒙, 𝒛;𝜽) =
Pr
𝒙′,𝒛′∼ˆ𝑃𝜽
 𝑓(𝒙′, 𝒛′) < 𝑓(𝒙, 𝒛)
(33)
𝑞≤
𝑣(𝒙, 𝒛;𝜽) =
Pr
𝒙′,𝒛′∼ˆ𝑃𝜽
 𝑓(𝒙′, 𝒛′) ≤𝑓(𝒙, 𝒛) .
(34)
Introducing a non-increasing function 𝑤: [0, 1] →R, called the
selection scheme, we obtain the utility function as
𝑣(𝒙, 𝒛;𝜽) =


𝑤(𝑞<
𝑣(𝒙, 𝒛;𝜽))
if 𝑞<
𝑣= 𝑞≤
𝑣
1
𝑞≤𝑣−𝑞<𝑣
∫𝑞=𝑞≤
𝑣
𝑞=𝑞<𝑣
𝑤(𝑞)d𝑞
otherwise ,
(35)
where we denote 𝑞<𝑣(𝒙, 𝒛;𝜽) and 𝑞≤𝑣(𝒙, 𝒛;𝜽) as 𝑞<𝑣and 𝑞≤𝑣for short,
respectively. We note that the quantile on the black-box function
𝑓cannot be computed analytically. Practically, the utility values
are estimated using the Monte Carlo approximation with 𝜆pairs of
solutions and random vectors {(𝒙𝑖, 𝒛𝑖)}𝜆
𝑖=1 using (35) replacing the
quantiles 𝑞<𝑣and 𝑞≤𝑣with the estimated quantiles
¯𝑞<
𝑣(𝒙𝑖, 𝒛𝑖) = 1
𝜆
𝜆
∑︁
𝑘=1
I{𝑓(𝒙𝑘,𝒛𝑘)<𝑓(𝒙𝑖,𝒛𝑖)}
(36)
¯𝑞≤
𝑣(𝒙𝑖, 𝒛𝑖) = 1
𝜆
𝜆
∑︁
𝑘=1
I{𝑓(𝒙𝑘,𝒛𝑘)≤𝑓(𝒙𝑖,𝒛𝑖)} ,
(37)
respectively. This utility can recover the weights (5) used in the
CMA-ES with corresponding selection scheme 𝑤.
Noise-independent utility: The noise-independent utility is the
formulation for CMA-ES with reevaluation mechanism such as
UH-CMA-ES. The quantiles on 𝑓w.r.t. 𝑃𝜽are defined as
𝑞<
𝑢(𝒙;𝜽) = Pr

E𝒛|𝒙′ [𝑓(𝒙′, 𝒛)] < E𝒛|𝒙[𝑓(𝒙, 𝒛)]

(38)
𝑞≤
𝑢(𝒙;𝜽) = Pr

E𝒛|𝒙′ [𝑓(𝒙′, 𝒛)] ≤E𝒛|𝒙[𝑓(𝒙, 𝒛)]

.
(39)
The noise-independent utility function is then given by
𝑢(𝒙;𝜽) =


𝑤(𝑞<
𝑢)
if 𝑞<
𝑢= 𝑞≤
𝑢
1
𝑞≤𝑢−𝑞<𝑢
∫𝑞=𝑞≤
𝑢
𝑞=𝑞<
𝑢
𝑤(𝑞)d𝑞
otherwise ,
(40)
where we denote 𝑞<𝑢(𝒙, 𝒛;𝜽) and 𝑞≤𝑢(𝒙, 𝒛;𝜽) as 𝑞<𝑢and 𝑞≤𝑢for short,
respectively. The utilities are estimated using the Monte Carlo
approximation with the evaluation values obtained by 𝑛eval reeval-
uations {𝑓(𝒙𝑖, 𝒛𝑖,𝑗)}𝑛eval
𝑗=1 for each of 𝜆solutions 𝒙1, · · · , 𝒙𝜆. The
estimated utilities are given by (40) replacing the quantiles 𝑞<𝑢and
𝑞≤𝑢with the estimated quantiles
¯𝑞<
𝑢(𝒙𝑖) = 1
𝜆
𝜆
∑︁
𝑘=1
I{ ¯𝑓𝑘< ¯𝑓𝑖}
and
¯𝑞≤
𝑢(𝒙𝑖) = 1
𝜆
𝜆
∑︁
𝑘=1
I{ ¯𝑓𝑘≤¯𝑓𝑖} ,
(41)
where ¯𝑓𝑖denotes the average evaluation value in the reevaluations
defined in (14), respectively.
3.2
Discussion on Preferable Utility Function
The natural gradient descents using these utilities maximize their
expectations, which are expected to result in the distributions on
the sets 2
arg max
𝒙∈X
E𝑧|𝒙[𝑣(𝒙,𝑧;𝜽)]
and
arg max
𝒙∈X
𝑢(𝒙;𝜽) ,
(42)
respectively. In this section, we present three lemmas to discuss the
preferable utility setting for noisy optimization by comparing the
set of maximizers in (42). The proofs of those lemmas are provided
in the supplementary material. First, we provide a lemma related
to the noise-dependent utility.
Lemma 3.1. Assume the following conditions:
• For any 𝜽∈Θ and any set 𝑆of a finite elements in X, it holds
Pr𝒙∼𝑃𝜽(𝒙∈𝑆) = 0.
• The noise distribution generates scalar noise 𝑧∈R with posi-
tive expectation E[𝑧] > 0.
• The selection scheme 𝑤is a strictly convex or strictly concave
function.
Then, for any distribution parameter 𝜽∈Θ, there exist a function 𝑓
and a noise distribution 𝑃𝑛that hold
𝒙∗∉arg max
𝒙∈X
E𝑧|𝒙[𝑣(𝒙,𝑧;𝜽)] ,
(43)
where 𝒙∗is an arbitrary optimal solution in (12).
Remark 1. The function 𝑓in Lemma 3.1 is given in the form
𝑓(𝒙,𝑧) = 𝑧𝑓𝒙(𝒙) + 𝑏with some 𝑓𝒙: R𝑑→R and 𝑏∈R.
Lemma 3.1 and Remark 1 show that maximizing the expected
value of the noise-dependent utility may not agree with the minimiz-
ing the objective function with multiplicative noise. This indicates
that the performance of the PSA-CMA-ES and LRA-CMA-ES may
be deteriorated by some type of noise, including the multiplicative
noise.
In the next lemma, we also show a case in which the noise-
dependent utility works efficiently.
Lemma 3.2. Consider the objective function is given in the form
𝑓(𝒙,𝑧) = 𝑓𝒙(𝒙)+𝑧with some 𝑓𝒙: R𝑑→R and noise𝑧∈R generated
from Gaussian distribution N (0, 𝜎2𝑛) with zero mean and standard
deviation 𝜎𝑛> 0. Then, for any function 𝑓𝒙, distribution parameter
𝜽∈Θ, and selection scheme 𝑤, it holds
𝒙∗∈arg max
𝒙∈X
E𝑧|𝒙[𝑣(𝒙,𝑧;𝜽)] ,
(44)
where 𝒙∗is an arbitrary optimal solution in (12).
We note that several studies, including the references [11, 12] of
PSA-CMA-ES and LRA-CMA-ES, investigate the performance of
their noise-handling methods under the additive Gaussian noise.
Lemma 3.2 implies that the noise-dependent utility is preferable for
such a situation. However, considering Lemma 3.1, the performance
using the noise-dependent utility is unreliable for other types of
noise.
Finally, we provide a lemma related to the noise-independent
utility.
2We implicitly assume the existence of the expectations E𝑧|𝒙[𝑓(𝒙,𝑧)] and
E𝑧|𝒙[𝑣(𝒙,𝑧;𝜽)].


---

CMA-ES with Adaptive Reevaluation for Multiplicative Noise
GECCO ’24, July 14–18, 2024, Melbourne, VIC, Australia
Lemma 3.3. For any objective function 𝑓with a unique optimal
solution 𝒙∗= arg min
𝒙∈X
E𝒛|𝒙[𝑓(𝒙, 𝒛)], distribution parameter 𝜽∈Θ,
and selection scheme 𝑤, it holds
𝒙∗∈arg max
𝒙∈X
𝑢(𝒙;𝜽) .
(45)
Lemma 3.3 indicates that the set of maximizers of the noise-
independent utility constantly contains the optimal solution.
4
ADAPTIVE REEVALUATION
Because the performance of CMA-ES using noise-independent util-
ity is affected by the number of reevaluations 𝑛eval, an adaptation
mechanism is necessary. Considering the success of the CMA-ES
with the adaptation mechanisms using the update directions of the
distribution parameters, such as the PSA-CMA-ES and LRA-CMA-
ES, we develop an adaptation mechanism for the number of reeval-
uation 𝑛eval using the update directions for 𝒎and 𝚺. We compute
two update directions Δ𝜽,1 and Δ𝜽,2 for 𝜽∈{𝒎, 𝚺} using different
ranking of the average evaluation values over 𝑛half = ⌊𝑛eval/2⌋
reevaluations for the common solutions as
¯𝑓𝑖,1 =
Í𝑛half
𝑗=1 𝑓(𝒙𝑖, 𝒛𝑖,𝑗)
𝑛half
and
¯𝑓𝑖,2 =
Í2𝑛half
𝑗=𝑛half 𝑓(𝒙𝑖, 𝒛𝑖,𝑗)
𝑛half
.
(46)
we then estimate the correlation 𝜌𝜽of Δ𝜽,1 and Δ𝜽,2 and adapt the
number of reevaluation to maintain a smaller correlation in 𝜌𝒎and
𝜌𝚺close to the target value.
4.1
Estimation of Update Correlation
We define the correlation between Δ𝜽,1 and Δ𝜽,2 as
Tr(𝑭𝜽Cov[Δ𝜽,1, Δ𝜽,2])
√︁
Tr(𝑭𝜽Cov[Δ𝜽,1])
√︁
Tr(𝑭𝜽Cov[Δ𝜽,2])
,
(47)
where 𝑭𝜽denotes the Fisher information matrix. The concept of the
adaptation mechanism is as follows: When the correlation is large,
because the update direction is robust to noise, we decrease the
number of reevaluations 𝑛eval to reduce the number of evaluations.
Otherwise, we increase 𝑛eval to more precisely estimate the update
direction on the noise-independent utility.
As we cannot obtain the correlation analytically, we introduce
three accumulations to estimate the correlation as
E (𝑡+1)
𝜽,ℓ
= (1 −𝛽𝜽)E (𝑡)
𝜽,ℓ+ 𝛽𝜽˜Δ(𝑡)
𝜽,ℓ
(48)
V (𝑡+1)
𝜽,ℓ
= (1 −𝛽𝜽)V (𝑡)
𝜽,ℓ+ 𝛽𝜽∥˜Δ(𝑡)
𝜽,ℓ∥2
(49)
I(𝑡+1)
𝜽
= (1 −𝛽𝜽)I(𝑡)
𝜽
+ 𝛽𝜽( ˜Δ(𝑡)
𝜽,1)T ˜Δ(𝑡)
𝜽,2 ,
(50)
where ℓ∈{1, 2}. As well as LRA-CMA-ES, the accumulation fac-
tors are set as 𝛽𝒎= 0.1 and 𝛽𝚺= 0.03. We consider the case in
which the distribution parameter stays around the same point for 𝑛
iterations, which allows us to regard the update directions Δ(𝑡+𝑘)
𝜽,ℓ
for 𝑘∈{1, · · · ,𝑛} as independent and identically distributed (i.i.d.)
samples from the same distribution with the expectation E[ ˜Δ𝜽,ℓ]
and covariance Cov[ ˜Δ𝜽,ℓ]. Subsequently, we have the expectations
Algorithm 1: The Reevaluation Adaptation CMA-ES
Require: The objective function 𝑓to be optimized
Require: 𝒎(0), 𝑪(0), 𝜎(0),𝑛min = 1.2,𝑛eval = 1.2, 𝜌base = 0.8
1: while termination conditions are not met do
2:
Compute the number of reevaluations ¯𝑛eval as (56).
3:
for 𝑖= 1 to 𝜆do
4:
Generate 𝒚𝑖= (𝑪(𝑡))
1
2 𝒛𝑖with 𝒛𝑖∼N (0, I).
5:
Compute 𝒙𝑖= 𝒎(𝑡) + 𝜎(𝑡)𝒚𝑖.
6:
Evaluate 𝑓(𝒙𝑖) for ¯𝑛eval times.
7:
end for
8:
Compute Δ𝒎and Δ𝚺with ¯𝑛eval reevaluations.
9:
if ¯𝑛eval ≠1 then
10:
Compute two update directions Δ𝒎,1, Δ𝚺,1 and
Δ𝒎,2, Δ𝚺,2 with ⌊¯𝑛eval/2⌋reevaluations for 𝒎and 𝚺,
respectively.
11:
else
12:
Set Δ𝒎,1 = Δ𝒎,2 = Δ𝒎and Δ𝚺,1 = Δ𝚺,2 = Δ𝚺.
13:
end if
14:
Update accumulations E (𝑡)
𝜽,1, E (𝑡)
𝜽,2, V (𝑡)
𝜽,1 , V (𝑡)
𝜽,2 and I(𝑡)
𝜽
using Δ𝜽,1 and Δ𝜽,2 as (48), (49) and (50).
15:
Compute target correlation in (58).
16:
Update number of reevaluation 𝑛eval as (60) and (61).
17:
Update the learning rates 𝜂𝒎and 𝜂𝚺as (26).
18:
Update distribution parameters 𝒎(𝑡+1), 𝑪(𝑡+1) and 𝜎(𝑡+1)
using (27), (29), and (30), respectively.
19:
𝑡←𝑡+ 1
20: end while
of ∥Eℓ∥2 and Vℓas
lim
𝑛→∞E[∥E (𝑡+𝑛)
𝜽,ℓ
∥2] = ∥E[ ˜Δ𝜽,ℓ]∥2 +
𝛽𝜽
2 −𝛽𝜽
Tr(Cov[ ˜Δ𝜽,ℓ])
(51)
lim
𝑛→∞E[V (𝑡+𝑛)
𝜽,ℓ
] = ∥E[ ˜Δ𝜽,ℓ]∥2 + Tr(Cov[ ˜Δ𝜽,ℓ])
(52)
Similarly, we have
lim
𝑛→∞E[(E (𝑡+𝑛)
𝜽,1
)T𝑭(𝑡)
𝜽E (𝑡+𝑛)
𝜽,2
]
= E[ ˜Δ𝜽,1]TE[ ˜Δ𝜽,2] +
𝛽𝜽
2 −𝛽𝜽
Tr(Cov[ ˜Δ𝜽,1, ˜Δ𝜽,2])
(53)
lim
𝑛→∞E[I(𝑡+𝑛)
𝜽
] = E[ ˜Δ𝜽,1]TE[ ˜Δ𝜽,2] + Tr(Cov[ ˜Δ𝜽,1, ˜Δ𝜽,2]) (54)
Finally, we estimate the correlation as
𝜌(𝑡+1)
𝜽
=
I(𝑡+1)
𝜽
−(E (𝑡+1)
1
)T𝑭(𝑡)
𝜽E (𝑡+1)
2
√︂
V (𝑡+1)
1
−∥E (𝑡+1)
1
∥2
 
V (𝑡+1)
2
−∥E (𝑡+1)
2
∥2
 . (55)
4.2
Proposed Method: RA-CMA-ES
We propose the reevaluation adaptation CMA-ES (RA-CMA-ES)
using the estimation mechanism of the correlation. Algorithm 1
shows the pseudocode of the RA-CMA-ES. RA-CMA-ES introduces
a relaxed number of reevaluations 𝑛(𝑡)
eval ∈R>0 and determines the


---

GECCO ’24, July 14–18, 2024, Melbourne, VIC, Australia
K. Uchida et al.
Table 1: List of benchmark functions used in our experiment
Definitions
Initial Distribution Parameters
𝑓Sphere (𝑥) = Í𝑑
𝑖=1 𝑥2
𝑖
𝑚(0) = [3, . . . , 3], 𝜎(0) = 2
𝑓Ellipsoid (𝑥) = Í𝑑
𝑖=1

1000
𝑖−1
𝑑−1 𝑥𝑖
2
𝑚(0) = [3, . . . , 3], 𝜎(0) = 2
𝑓Rosenbrock (𝑥) = Í𝑑−1
𝑖=1

100  𝑥𝑖+1 −𝑥2
𝑖
2 + (𝑥𝑖−1)2
𝑚(0) = [0, . . . , 0], 𝜎(0) = 0.1
𝑓Ackley (𝑥) = 20 −20 · exp

−0.2
√︃
1
𝑑
Í𝑑
𝑖=1 𝑥2
𝑖

+ 𝑒−exp

1
𝑑
Í𝑑
𝑖=1 cos (2𝜋𝑥𝑖)

𝑚(0) = [15.5, . . . , 15.5], 𝜎(0) = 14.5
𝑓Schaffer (𝑥) = Í𝑑−1
𝑖=1 (𝑥2
𝑖+ 𝑥2
𝑖+1)0.25 ·
h
sin2 
50 · (𝑥2
𝑖+ 𝑥2
𝑖+1)0.1
+ 1
i
𝑚(0) = [55, . . . , 55], 𝜎(0) = 45
𝑓Rastrigin (𝑥) = 10𝑑+ Í𝑑
𝑖=1
 𝑥2
𝑖−10 cos (2𝜋𝑥𝑖)
𝑚(0) = [3, . . . , 3], 𝜎(0) = 2
𝑓Bohachevsky (𝑥) = Í𝑑−1
𝑖=1

𝑥2
𝑖+ 2𝑥2
𝑖+1 −0.3 cos (3𝜋𝑥𝑖) −0.4 cos (4𝜋𝑥𝑖+1) + 0.7

𝑚(0) = [8, . . . , 8], 𝜎(0) = 7
𝑓Griewank (𝑥) =
1
4000
Í𝑑
𝑖=1 𝑥2
𝑖−Π𝑑
𝑖=1 cos(𝑥𝑖/
√
𝑖) + 1
𝑚(0) = [305, . . . , 305], 𝜎(0) = 295
number of reevaluations ¯𝑛(𝑡)
eval stochastically as
¯𝑛(𝑡)
eval =
(
⌊𝑛(𝑡)
eval⌋+ 1
with probability 𝑛(𝑡)
eval −⌊𝑛(𝑡)
eval⌋
⌊𝑛(𝑡)
eval⌋
otherwise .
(56)
When ¯𝑛(𝑡)
eval = 1, which is preferable for noiseless optimization,
RA-CMA-ES computes the update directions Δ𝜽,1 and Δ𝜽,2 using
the same evaluation values. Otherwise, Δ𝜽,1 and Δ𝜽,2 are computed
using the average evaluation values in 𝑛half = ⌊¯𝑛(𝑡)
eval/2⌋reevalua-
tions as (46). Notably, the distribution parameters are updated using
¯𝑛(𝑡)
eval reevaluations as in (14).
Next, RA-CMA-ES computes the target correlation 𝜌(𝑡+1)
target using
𝑛(𝑡)
eval. Because the reevaluation mechanism requires many evalu-
ations, the update with a low-accuracy update direction is more
reasonable than the additional increase of reevaluations when 𝑛(𝑡)
eval
is overly large. Therefore, we set the target correlation 𝜌(𝑡+1)
target as
𝜉(𝑡) =

1 + ln𝑛(𝑡)
eval −ln𝑛min

· min
n
𝑛(𝑡)
eval −1, 1
o
(57)
𝜌(𝑡+1)
target = (𝜌base)𝜉(𝑡)
(58)
where 𝜌base = 0.8. The first factor of 𝜉(𝑡) prevents the unnecessary
increase of the number of reevaluation, whereas the second factor
corrects the target correlation when 𝑛(𝑡)
eval < 2, where ¯𝑛(𝑡)
eval may be
set as ¯𝑛(𝑡)
eval = 1.
RA-CMA-ES adapts 𝑛(𝑡)
eval such that both correlations of the up-
date directions for 𝒎and 𝚺are maintained above the target corre-
lation. The RA-CMA-ES computes a smaller correlation as
𝜌(𝑡+1)
min
= min
n
𝜌(𝑡+1)
𝒎
, 𝜌(𝑡+1)
𝚺
o
.
(59)
RA-CMA-ES updates the number of reevaluation 𝑛(𝑡+1)
eval
as
𝑛(𝑡+1)
eval
= 𝑛(𝑡)
eval exp ©­
«
𝛾Π[−1,1] ©­
«
𝜌(𝑡+1)
min
𝜌(𝑡+1)
target
−1ª®
¬
ª®
¬
(60)
𝑛(𝑡+1)
eval
←max
n
𝑛(𝑡+1)
eval ,𝑛min
o
,
(61)
where we set 𝛾= 0.1 and 𝑛min = 1.2.
To improve the performance on multimodal problems, we in-
corporate the learning rate adaptation of the LRA-CMA-ES. The
estimation mechanism of the correlation regards the update direc-
tion in different iterations as i.i.d. samples, and the learning rate
adaptation restricts the change of the distribution such that the SNR
of the update direction is close to the target value. Therefore, we
consider the learning rate adaptation also improves the estimation
accuracy of the correlation
5
EXPERIMENT
We compare the optimization performance of the RA-CMA-ES with
other variants of the CMA-ES on benchmark problems with additive
noise and multiplicative noise.
5.1
Experimental Setting
We consider the three types of noisy objective functions.
• Multiplicative Gaussian noise:
𝑓(𝒙,𝑧) = 𝑓𝒙(𝒙) × (1 + 𝜎𝑛𝑧)
where
𝑧∼N (0, 1)
(62)
• Multiplicative uniform noise:
𝑓(𝒙,𝑧) = 𝑓𝒙(𝒙) × (1 + 𝜎𝑛𝑧)
where
𝑧∼Uni(−1, 1)
(63)
• Additive Gaussian noise:
𝑓(𝒙,𝑧) = 𝑓𝒙(𝒙) + 𝜎𝑛𝑧
where
𝑧∼N (0, 1)
(64)
We note that Uni(𝑎,𝑏) denotes the uniform distribution on [𝑎,𝑏].
We used the benchmark functions listed in Table 1 as the noiseless
objective function 𝑓𝒙, which was used in [12]. Table 1 also lists the
initial mean vector and the initial step-size. The initial covariance
matrix is given by the identity matrix 𝑪(0) = I for all the settings.
We set the number of dimensions to 𝑑= 10.
We compare RA-CMA-ES with UH-CMA-ES, PSA-CMA-ES, and
LRA-CMA-ES. 3 In addition, we prepared pcCMSA-ES [10] for com-
parison. The pcCMSA-ES controls the population size based on the
estimated noise strength on the objective function. We evaluated
the optimization performance of each method using the empirical
cumulative density function used in the COCO platform [6]. We
3These
implementations
were
used
in
this
study.
https://gist.github.com/
youheiakimoto/f342a139a6dfcfd55dbc5e345dbf4f9f
for
the
PSA-CMA-ES
and
https://github.com/nomuramasahir0/cma-learning-rate-adaptation for the LRA-CMA-
ES.


---

CMA-ES with Adaptive Reevaluation for Multiplicative Noise
GECCO ’24, July 14–18, 2024, Melbourne, VIC, Australia
0.0
0.5
1.0
σn = 0.5
Sphere
Ellipsoid
Rosenbrock
Rastrigin
Schaffer
Bohachevsky
Ackley
Griewank
0.0
0.5
1.0
σn = 1
0.0
0.5
1.0
σn = 1.5
103
105
107
0.0
0.5
1.0
σn = 2
103
105
107
103
105
107
103
105
107
103
105
107
103
105
107
103
105
107
103
105
107
proportion of reached target values
# evaluations
UH-CMA-ES
PSA-CMA-ES
pcCMSA-ES
LRA-CMA-ES
RA-CMA-ES
Figure 1: Result with multiplicative Gaussian noise on 10-dimensional benchmark problems
0.0
0.5
1.0
σn = 0.5
Sphere
Ellipsoid
Rosenbrock
Rastrigin
Schaffer
Bohachevsky
Ackley
Griewank
0.0
0.5
1.0
σn = 1
0.0
0.5
1.0
σn = 2
103
105
107
0.0
0.5
1.0
σn = 4
103
105
107
103
105
107
103
105
107
103
105
107
103
105
107
103
105
107
103
105
107
proportion of reached target values
# evaluations
UH-CMA-ES
PSA-CMA-ES
pcCMSA-ES
LRA-CMA-ES
RA-CMA-ES
Figure 2: Result with multiplicative uniform noise on 10-dimensional benchmark problems
introduced 𝑁target = 500 target evaluation values on the noiseless
objective function 𝑓𝒙and recorded the proportion of target values
reached by the evaluation value 𝑓𝒙(𝒎(𝑡)) at the mean vector in 20
independent trials. We set the target evaluation values using points
with even intervals on a log scale between 𝑓𝒙(𝒎(0)) and 10−3.
5.2
Result with Multiplicative Noise
Figures 1 and 2 show the results for multiplicative Gaussian and
uniform noises, respectively. We varied the noise strength as 𝜎𝑛=
0.5, 1, 1.5, 2 for multiplicative Gaussian noise and 𝜎𝑛= 0.5, 1, 2, 4
for multiplicative uniform noise. We observed that RA-CMA-ES
and UH-CMA-ES, which also uses a reevaluation technique, could
improve the evaluation value at the mean vector with the strongest
multiplicative noise. Although the UH-CMA-ES achieved superior
evaluation values compared to RA-CMA-ES in the early phase of
the optimization, the RA-CMA-ES outperformed it at the end of the
optimization on several functions. The UH-CMA-ES uses the rank-
ing information for the adaptation, whereas the RA-CMA-ES uses
the accumulations of the update directions. We contend that the up-
date direction offers more insight than the ranking of the solution
because the update directions computed with different rankings
can be analogous. On the Ackley function, however, RA-CMA-ES


---

GECCO ’24, July 14–18, 2024, Melbourne, VIC, Australia
K. Uchida et al.
0.0
0.5
1.0
σn = 100
Sphere
Ellipsoid
Rosenbrock
Rastrigin
Schaffer
Bohachevsky
Ackley
Griewank
0.0
0.5
1.0
σn = 101
0.0
0.5
1.0
σn = 102
103
105
107
0.0
0.5
1.0
σn = 103
103
105
107
103
105
107
103
105
107
103
105
107
103
105
107
103
105
107
103
105
107
proportion of reached target values
# evaluations
UH-CMA-ES
PSA-CMA-ES
pcCMSA-ES
LRA-CMA-ES
RA-CMA-ES
Figure 3: Result with additive Gaussian noise on 10-dimensional benchmark problems
was significantly worse than the UH-CMA-ES. We note that LRA-
CMA-ES failed to optimize the Ackley function even under weak
multiplicative noise. We consider that the learning rate adaptation
was not effective on the Ackley function with multiplicative noise,
which makes a performance gap between the UH-CMA-ES and RA-
CMA-ES. Focusing on the results under weak noise 𝜎𝑛= 0.5, the
RA-CMA-ES worked better or competitive with the UH-CMA-ES.
We believe that UH-CMA-ES may increase the number of reevalua-
tions than necessary.
5.3
Result with Additive Noise
Figure 3 shows the results for additive Gaussian noise. We varied
the noise strength as 𝜎𝑛= 100, 101, 102, 103. Compared with the
UH-CMA-ES, the RA-CMA-ES outperformed the UH-CMA-ES with
most of the experiment settings. Focusing on the CMA-ES without
reevaluation technique, we observe that the RA-CMA-ES was com-
petitive with the PSA-CMA-ES and LRA-CMA-ES. As discussed in
Section 3.2, we consider that the utility functions of PSA-CMA-ES
and LRA-CMA-ES are preferable for additive Gaussian noise. In
contrast, the performance of RA-CMA-ES was powerful under both
multiplicative and additive noises.
6
CONCLUSION
In this study, we analyzed the existing noise-handling methods
from the stochastic relaxation perspective. We showed that the
noise-dependent utility used in PSA-CMA-ES and LRA-CMA-ES
is not suitable for some noisy optimization problems, particularly
under multiplicative noise. Subsequently, we focused on the reeval-
uation adaptation as a preferable approach for noisy optimization
problems and proposed a novel reevaluation adaptation method for
CMA-ES. The proposed method, RA-CMA-ES, computes two up-
date directions using half of the evaluations and adapts the number
of reevaluations based on the estimated correlation of those two
update directions. RA-CMA-ES employs the learning rate adapta-
tion to meet the assumption in the estimation mechanism of the
correlation, thereby enhancing the correlation estimation accuracy.
We evaluated the performance of RA-CMA-ES on the benchmark
functions under the additive noise and multiplicative noise. Ex-
perimental results showed that the RA-CMA-ES outperformed the
comparative method under multiplicative noise, while maintaining
competitive performance under additive noise.
Given that our adaptation mechanism incorporates heuristic
elements like target correlation adaptation, we must refine or justify
these components in future work. In addition, the performance
evaluation of the RA-CMA-ES with other types of noise, including
the input noise and solution-dependent noise 𝑃𝑛(𝒛| 𝒙), is another
topic for future work.
ACKNOWLEDGEMENT
This work was partially supported by JSPS KAKENHI (JP23H00491,
JP23H03466), JST PRESTO (JPMJPR2133), and NEDO (JPNP18002,
JPNP20006).
REFERENCES
[1] Youhei Akimoto, Anne Auger, and Nikolaus Hansen. 2020. Quality gain analysis
of the weighted recombination evolution strategy on general convex quadratic
functions. Theoretical Computer Science 832 (2020), 42–67. https://doi.org/10.
1016/j.tcs.2018.05.015
[2] Youhei Akimoto, Yuichi Nagata, Isao Ono, and Shigenobu Kobayashi. 2010. Bidi-
rectional Relation between CMA Evolution Strategies and Natural Evolution
Strategies. In Parallel Problem Solving from Nature, PPSN XI. Springer Berlin
Heidelberg, Berlin, Heidelberg, 154–163.
[3] Hans-Georg Beyer and Bernhard Sendhoff. 2007. Evolutionary Algorithms in
the Presence of Noise: To Sample or Not to Sample. In 2007 IEEE Symposium on
Foundations of Computational Intelligence. IEEE, 17–24. https://doi.org/10.1109/
FOCI.2007.372142
[4] Nikolaus Hansen. 2016. The CMA Evolution Strategy: A Tutorial. arXiv:1604.00772
(2016). arXiv:1604.00772
[5] Nikolaus Hansen and Anne Auger. 2014. Principled Design of Continuous Stochastic
Search: From Theory to Practice. Springer Berlin Heidelberg, Berlin, Heidelberg,
145–180. https://doi.org/10.1007/978-3-642-33206-7_8


---

CMA-ES with Adaptive Reevaluation for Multiplicative Noise
GECCO ’24, July 14–18, 2024, Melbourne, VIC, Australia
[6] Nikolaus Hansen, Anne Auger, Raymond Ros, Olaf Mersmann, Tea Tušar, and
Dimo Brockhoff. 2020. COCO: a platform for comparing continuous optimizers
in a black-box setting. Optimization Methods and Software 36, 1 (2020), 114–144.
https://doi.org/10.1080/10556788.2020.1808977
[7] Nikolaus Hansen, AndrÉ S. P. Niederberger, Lino Guzzella, and Petros Koumout-
sakos. 2009. A Method for Handling Uncertainty in Evolutionary Optimization
With an Application to Feedback Control of Combustion. IEEE Transactions on
Evolutionary Computation 13, 1 (2009), 180–197. https://doi.org/10.1109/TEVC.
2008.924423
[8] Nikolaus Hansen and Andreas Ostermeier. 1996. Adapting arbitrary normal
mutation distributions in evolution strategies: the covariance matrix adaptation.
In Proceedings of IEEE International Conference on Evolutionary Computation.
IEEE, 312–317. https://doi.org/10.1109/ICEC.1996.542381
[9] Verena Heidrich-Meisner and Christian Igel. 2009. Uncertainty Handling CMA-
ES for Reinforcement Learning. In Proceedings of the 11th Annual Conference on
Genetic and Evolutionary Computation. Association for Computing Machinery,
New York, NY, USA, 1211–1218. https://doi.org/10.1145/1569901.1570064
[10] Michael Hellwig and Hans-Georg Beyer. 2016. Evolution Under Strong Noise:
A Self-Adaptive Evolution Strategy Can Reach the Lower Performance Bound -
The pcCMSA-ES. In Proceedings of Parallel Problem Solving from Nature (PPSN)
(Lecture Notes in Computer Science, Vol. 9921). Springer, 26–36.
[11] Kouhei Nishida and Youhei Akimoto. 2018. PSA-CMA-ES: CMA-ES with Popula-
tion Size Adaptation. In Proceedings of the Genetic and Evolutionary Computation
Conference (GECCO). Association for Computing Machinery, 865–872.
[12] Masahiro Nomura, Youhei Akimoto, and Isao Ono. 2023. CMA-ES with Learning
Rate Adaptation: Can CMA-ES with Default Population Size Solve Multimodal
and Noisy Problems?. In Proceedings of the Genetic and Evolutionary Computation
Conference. Association for Computing Machinery, New York, NY, USA, 839–847.
https://doi.org/10.1145/3583131.3590358
[13] Yann Ollivier, Ludovic Arnold, Anne Auger, and Nikolaus Hansen. 2017.
Information-Geometric Optimization Algorithms: A Unifying Picture via In-
variance Principles. Journal of Machine Learning Research 18, 1 (2017), 564–628.


---

GECCO ’24, July 14–18, 2024, Melbourne, VIC, Australia
K. Uchida et al.
A
PROOF OF LEMMAS
A.1
Proof of Lemma 3.1
Proof. Let us consider the objective function in the form 𝑓(𝒙,𝑧) =
𝑧𝑓𝒙(𝒙)+𝑏with a constant value𝑏∈R. We consider the case that the
noise 𝑧takes 1 or −1 only, i.e. 𝑧∈{−1, 1}, and given independently
from 𝒙. We will construct a function 𝑓𝒙satisfying
𝒙∗∉arg max
𝒙∈X
E𝑧|𝒙[𝑣(𝒙,𝑧;𝜽)] .
(65)
for arbitrary optimal solution 𝒙∗in (12) with convex and concave
selection scheme 𝑤separately.
Convex case: Consider the objective function is given with a
unique optimal solution 𝒙∗as
𝑓𝒙(𝒙) =
(
0
if 𝒙= 𝒙∗
1
otherwise .
(66)
Considering Pr𝒙′∼𝑃𝜽(𝒙′ ≠𝒙∗) = 1, the quantiles 𝑞<𝑣and 𝑞≤𝑣are
given by
𝑞<
𝑣(𝒙,𝑧) =


𝑝−𝑧
if 𝒙= 𝒙∗
0
if 𝒙≠𝒙∗
and
𝑧= −1
𝑝−𝑧
if 𝒙≠𝒙∗
and
𝑧= 1
(67)
𝑞≤
𝑣(𝒙,𝑧) =


𝑝−𝑧
if 𝒙= 𝒙∗
𝑝−𝑧
if 𝒙≠𝒙∗
and
𝑧= −1
1
if 𝒙≠𝒙∗
and
𝑧= 1
.
(68)
where we denote 𝑝−𝑧= Pr𝑧′∼𝑃𝑛(𝑧′ = −1) for short. The utility value
is determined for 𝒙∗and 𝒙′ ≠𝒙∗as
𝑣(𝒙∗,𝑧;𝜃) = 𝑤(𝑝−
𝑧)
(69)
𝑣(𝒙′, −1;𝜃) = 1
𝑝−𝑧
∫𝑝−
𝑧
0
𝑤(𝑞)d𝑞
(70)
𝑣(𝒙′, 1;𝜃) =
1
1 −𝑝−𝑧
∫1
𝑝−𝑧
𝑤(𝑞)d𝑞
(71)
The expected utility is given by
E𝒛|𝒙[𝑣(𝒙,𝑧;𝜃) | 𝒙= 𝒙∗] = 𝑤(Pr(𝑧= −1))
(72)
E𝒛|𝒙[𝑣(𝒙,𝑧;𝜃) | 𝒙≠𝒙∗]
=
∫𝑝−
𝑧
0
𝑤(𝑞)d𝑞+
∫1
𝑝−𝑧
𝑤(𝑞)d𝑞=
∫1
0
𝑤(𝑞)d𝑞.
(73)
Since 𝑤is strictly convex, Jensen’s inequality shows that there
exists 𝜖> 0 that holds
∫1
0
𝑤(𝑞)d𝑞= 𝑤
 1
2

+ 𝜖.
(74)
Moreover, we can consider arbitrary small 𝛿∈(0, 1/2) which satis-
fies 𝑝−𝑧= Pr(𝑧= −1) = 1/2 −𝛿. We have
E𝒛|𝒙[𝑣(𝒙,𝑧;𝜃) | 𝒙≠𝒙∗] −E𝒛|𝒙[𝑣(𝒙,𝑧;𝜃) | 𝒙= 𝒙∗]
=
∫1
0
𝑤(𝑞)d𝑞−𝑤(𝑝−
𝑧)
(75)
= 𝜖−

𝑤
 1
2 −𝛿

−𝑤
 1
2

(76)
Since 𝑤is convex function on the open interval (0, 1), it is con-
tinuous on (0, 1). Therefore, for any 𝜖, there exists 𝛿> 0 which
holds
E𝒛|𝒙[𝑣(𝒙,𝑧;𝜃) | 𝒙≠𝒙∗] > E𝒛|𝒙[𝑣(𝒙,𝑧;𝜃) | 𝒙= 𝒙∗] .
(77)
Concave case: Consider the objective function is given with a
unique optimal solution 𝒙∗as
𝑓𝒙(𝒙) =
(
−1
if 𝒙= 𝒙∗
0
otherwise
.
(78)
In this case, the quantiles 𝑞< and 𝑞≤are give by
𝑞<(𝒙,𝑧) =


0
if 𝒙= 𝒙∗
and
𝑧= 1
1
if 𝒙= 𝒙∗
and
𝑧= −1
1
otherwise
(79)
𝑞≤(𝒙,𝑧) =


0
if 𝒙= 𝒙∗
and
𝑧= 1
1
if 𝒙= 𝒙∗
and
𝑧= −1
0
otherwise
.
(80)
Then, the expected utility is given by
E𝒛|𝒙[𝑣(𝒙,𝑧;𝜃) | 𝒙= 𝒙∗] = Pr(𝑧= 1)𝑤(0) + Pr(𝑧= −1)𝑤(1) (81)
E𝒛|𝒙[𝑣(𝒙,𝑧;𝜃) | 𝒙≠𝒙∗] =
∫1
0
𝑤(𝑞)d𝑞.
(82)
For strictly concave function, we have
∫1
0
𝑤(𝑞)d𝑞>
∫1
0
((1 −𝑞)𝑤(0) + 𝑞𝑤(1)) d𝑞
(83)
= 3
4𝑤(0) + 1
4𝑤(1) .
(84)
Therefore, setting Pr(𝑧= 1) = 3/4 satisfies
E𝒛|𝒙[𝑣(𝒙,𝑧;𝜃) | 𝒙≠𝒙∗] > E𝒛|𝒙[𝑣(𝒙,𝑧;𝜃) | 𝒙= 𝒙∗] .
(85)
This is end of the proof.
□
A.2
Proof of Lemma 3.2
Proof. Because the probability of the event 𝑓(𝒙,𝑧) = 𝑓(𝒙′,𝑧′)
is zero for any 𝑥and 𝑥′ under additive Gaussian noise, we have
E𝒛|𝒙[𝑣(𝒙,𝑧;𝜃)] = E𝒛|𝒙

𝑤 𝑞<
𝑣(𝒙,𝑧;𝜃)
(86)
= E𝒛|𝒙
"
𝑤
 
Pr
𝒙′,𝑧′∼ˆ𝑃𝜽
 𝑓(𝒙′,𝑧′) < 𝑓(𝒙,𝑧)
!#
(87)
Fixing the noise 𝒛, an optimal solution 𝒙∗in (12) satisfies 𝑓(𝒙∗,𝑧) ≤
𝑓(𝒙,𝑧) for any 𝒙, and we have
Pr
𝒙′,𝑧′∼ˆ𝑃𝜽
 𝑓(𝒙′,𝑧′) < 𝑓(𝒙∗,𝑧) ≤
Pr
𝒙′,𝑧′∼ˆ𝑃𝜽
 𝑓(𝒙′,𝑧′) < 𝑓(𝒙,𝑧)
Finally, because the selection scheme 𝑤is non-increasing function,
it holds for any 𝒙as
E𝒛|𝒙[𝑣(𝒙∗,𝑧;𝜃)] ≥E𝒛|𝒙[𝑣(𝒙,𝑧;𝜃)]
(88)
This is end of the proof.
□


---

CMA-ES with Adaptive Reevaluation for Multiplicative Noise
GECCO ’24, July 14–18, 2024, Melbourne, VIC, Australia
A.3
Proof of Lemma 3.3
Proof. Because the optimal solution 𝒙∗= arg min
𝒙∈X
E𝒛|𝒙[𝑓(𝒙, 𝒛)]
is unique, we have 𝑞<𝑢(𝒙∗;𝜽) = 𝑞≤𝑢(𝒙∗;𝜽) = 0 for any 𝜽∈Θ.
Then, reminding the utility function 𝑢( · ;𝜽) is non-increasing w.r.t.
𝑞<𝑢( · ;𝜽), the proof is finished.
□
