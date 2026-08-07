---
title: 'CMA-ES with Learning Rate Adaptation: Can CMA-ES with'
id: cma-es-with-learning-rate-adaptation-can-cma-es-with
tags:
- kaggriculture-agent-training-techniques-ab3404
created: '2026-08-06T17:58:48.509668Z'
updated: '2026-08-06T19:43:03.851333Z'
source: https://arxiv.org/pdf/2304.03473
source_domain: arxiv.org
fetched_at: '2026-08-06T17:58:48.509401Z'
fetch_provider: crawl4ai
status: review
type: note
tier: institutional
content_type: paper
deprecated: false
summary: 'GECCO 2023 (Nomura, Akimoto, Ono): vanilla CMA-ES with default population
  size FAILS on noisy problems - under strong additive noise (sigma^2=1e6) even small-learning-rate
  CMA-ES stalls before the optimum; their LRA (learning rate adaptation maintaining
  constant signal-to-noise ratio) recovers convergence. Direct negative result for
  plain pycma under noisy fitness; supports CRN/frozen-pool mitigation or LRA-style
  mechanisms.'
raw_file: raw/cma-es-with-learning-rate-adaptation-can-cma-es-with.pdf
doi: arXiv:2304.03473
utility_score: 15.0
---

CMA-ES with Learning Rate Adaptation: Can CMA-ES with
Default Population Size Solve Multimodal and Noisy Problems?
Masahiro Nomura∗
nomura.m.ad@m.titech.ac.jp
Tokyo Institute of Technology
Yokohama, Kanagawa, Japan
Youhei Akimoto
akimoto@cs.tsukuba.ac.jp
University of Tsukuba & RIKEN AIP
Tsukuba, Ibaraki, Japan
Isao Ono
isao@c.titech.ac.jp
Tokyo Institute of Technology
Yokohama, Kanagawa, Japan
ABSTRACT
The covariance matrix adaptation evolution strategy (CMA-ES) is
one of the most successful methods for solving black-box contin-
uous optimization problems. One practically useful aspect of the
CMA-ES is that it can be used without hyperparameter tuning. How-
ever, the hyperparameter settings still have a considerable impact,
especially for difficult tasks such as solving multimodal or noisy
problems. In this study, we investigate whether the CMA-ES with
default population size can solve multimodal and noisy problems.
To perform this investigation, we develop a novel learning rate
adaptation mechanism for the CMA-ES, such that the learning rate
is adapted so as to maintain a constant signal-to-noise ratio. We
investigate the behavior of the CMA-ES with the proposed learning
rate adaptation mechanism through numerical experiments, and
compare the results with those obtained for the CMA-ES with a
fixed learning rate. The results demonstrate that, when the pro-
posed learning rate adaptation is used, the CMA-ES with default
population size works well on multimodal and/or noisy problems,
without the need for extremely expensive learning rate tuning.
CCS CONCEPTS
• Mathematics of computing →Continuous optimization.
KEYWORDS
covariance matrix adaptation evolution strategy, black-box opti-
mization
ACM Reference Format:
Masahiro Nomura, Youhei Akimoto, and Isao Ono. 2023. CMA-ES with
Learning Rate Adaptation: Can CMA-ES with Default Population Size Solve
Multimodal and Noisy Problems?. In Genetic and Evolutionary Computation
Conference (GECCO ’23), July 15–19, 2023, Lisbon, Portugal. ACM, New York,
NY, USA, 11 pages. https://doi.org/10.1145/3583131.3590358
1
INTRODUCTION
Among the existing methods for solving black-box continuous op-
timization problems, the covariance matrix adaptation evolution
∗Corresponding author
Permission to make digital or hard copies of all or part of this work for personal or
classroom use is granted without fee provided that copies are not made or distributed
for profit or commercial advantage and that copies bear this notice and the full citation
on the first page. Copyrights for components of this work owned by others than the
author(s) must be honored. Abstracting with credit is permitted. To copy otherwise, or
republish, to post on servers or to redistribute to lists, requires prior specific permission
and/or a fee. Request permissions from permissions@acm.org.
GECCO ’23, July 15–19, 2023, Lisbon, Portugal
© 2023 Copyright held by the owner/author(s). Publication rights licensed to ACM.
ACM ISBN 979-8-4007-0119-1/23/07...$15.00
https://doi.org/10.1145/3583131.3590358
strategy (CMA-ES) [8, 12] is one of the most successful. In the CMA-
ES, optimization is performed by updating the multivariate normal
distribution. That is, the CMA-ES first samples candidate solutions
from the distribution and then updates the distribution parameters
(i.e., the mean vector 𝑚and covariance matrix Σ = 𝜎2𝐶) based on
the objective function 𝑓value. The CMA-ES update is partly based
on the natural gradient descent [3, 21] of the expected 𝑓, and 𝑚and
𝐶in the CMA-ES are updated to decrease the expected evaluation
value. One practically useful aspect of the CMA-ES is that it is a
quasi-hyperparameter-free algorithm; that is, practitioners can use
the CMA-ES without tuning its hyperparameters, because default
values are provided for all hyperparameters based on theoretical
analysis and extensive empirical evaluations. In detail, the hyper-
parameter values are automatically computed from the dimension
𝑑and population size 𝜆where, by default, 𝜆= 4 + ⌊3 ln(𝑑)⌋.
While the default 𝜆works well for a wide range of unimodal
problems, increasing 𝜆from this default value can be helpful for
difficult tasks such as solving multimodal and additive noisy prob-
lems [11, 18, 19]. However, in a black-box scenario, determining the
problem structure of 𝑓is challenging and, thus, determining the
appropriate 𝜆in advance is similarly challenging. To resolve this
issue, online adaptation of 𝜆has been proposed [13, 15, 17–19]. The
population size adaptation (PSA)-CMA-ES [19] is a representative 𝜆
adaptation mechanism with promising performance when applied
to difficult tasks, including multimodal and additive noisy problems.
It has been observed that, in the CMA-ES, increasing 𝜆has an
effect similar to decreasing the 𝑚learning rate, i.e., 𝜂𝑚[16]1. In-
deed, the 𝑚and Σ learning rate, i.e., 𝜂, is another hyperparameter
that critically impacts performance. If 𝜂is too high, the parame-
ter update is unstable; however, an excessively small 𝜂degrades
the search efficiency. Miyazawa and Akimoto [16] reported that
the CMA-ES with even a relatively small 𝜆(e.g., 𝜆=
√
𝑑) solves
multimodal problems, through appropriate setting of 𝜂. However,
discovery of such an appropriate 𝜂is difficult in practice, as prior
knowledge is often limited and hyperparameter tuning requires
extremely expensive numerical investigations. Therefore, the real-
ization of online 𝜂adaptation depending on the problem difficulty
will constitute an important advance, as practitioners can then use
the CMA-ES safely, without the need for prior knowledge or ex-
pensive trial-and-error calculations. In particular, we believe that 𝜂
adaptation has advantages over 𝜆adaptation from a practical per-
spective, as the former is more suited to parallel implementation.
For example, practitioners often wish to specify a certain number
of workers as the value of 𝜆, to avoid wasting computing resources.
1Note that, in Ref. [16], the rank-one update was excluded from the CMA-ES. In this
study, however, we consider the CMA-ES that includes the rank-one update. As an
additional note, in [16], the notation 𝑐𝑚is used instead of 𝜂𝑚.
arXiv:2304.03473v3  [cs.NE]  14 Sep 2023


---

GECCO ’23, July 15–19, 2023, Lisbon, Portugal
Masahiro Nomura, Youhei Akimoto, and Isao Ono
However, 𝜆adaptation may not fully utilize the available comput-
ing resources, depending on the variations in this value that occur
during optimization. In contrast, with 𝜂adaptation, the available
resources can be fully exploited, as 𝜆is fixed to the maximum num-
ber of workers. Moreover, with 𝜂adaptation, the parameter update
is regularly performed, whereas the CMA-ES with 𝜆adaptation
produces no progress until all 𝜆solutions are evaluated. This fact
makes it difficult to determine when to terminate the search.
Online adaptation of𝜂itself is not new, and several previous stud-
ies attempted to adapt the 𝜂values in CMA-ES variants; however,
those adaptations targeted speed-up [7, 15, 20]. One notable excep-
tion is the 𝜂adaptation proposed by Krause [14], which aims to
solve additive noisy problems by introducing new evolution strate-
gies2. However, in this approach, the problem difficulty is estimated
through resampling, i.e., by repeating an evaluation of the same
solution; thus, it is not suitable for solving (noiseless) multimodal
problems. Furthermore, the internal parameters of the evolution
strategies are greatly modified and, thus, their direct application to
the CMA-ES is difficult.
The aim of this study is to determine whether the CMA-ES
with default 𝜆can solve multimodal and additive noisy problems
without the need for extremely expensive 𝜂tuning, and without
adjusting the CMA-ES apart from 𝜂. To achieve this, we propose an
𝜂adaptation mechanism for the CMA-ES, which we call the learn-
ing rate adaptation (LRA)-CMA-ES, through which 𝜂is adapted to
maintain a constant signal-to-noise ratio (SNR). The key feature
of the proposed method is that specific knowledge of the internal
mechanism of the distribution parameter update is not required
in order to estimate the SNR. As a result, the proposed method is
widely applicable to different CMA-ES variants (e.g., diagonal de-
coding (dd)-CMA [2]). This is despite the fact that the present study
considers the most commonly used CMA-ES, which combines the
weighted recombination, step-size 𝜎adaptation, rank-one update,
and rank-𝜇update.
The remainder of this paper is organized as follows: Section 2
explains the CMA-ES algorithm, Section 3 presents the proposed 𝜂
adaptation mechanism based on the SNR estimation, Section 4 eval-
uates the proposed 𝜂adaptation on noiseless and noisy problems
and, finally, Section 5 concludes with a summary and a discussion
of future work.
2
CMA-ES
We consider minimization of the objective function 𝑓: R𝑑→R.
The CMA-ES uses a multivariate normal distribution to generate
candidate solutions, where the N (𝑚, 𝜎2𝐶) distribution is parame-
terized by three elements: the mean vector 𝑚∈R𝑑, the step-size
𝜎∈R>0, and the covariance matrix 𝐶∈R𝑑×𝑑.
The CMA-ES first initializes the 𝑚(0), 𝜎(0), and 𝐶(0) parameters.
Then, the following steps are repeated until a pre-defined stopping
criterion is satisfied.
Step 1. Sampling and Evaluation
At iteration 𝑡+ 1 (where 𝑡begins at 0), 𝜆candidate solutions 𝑥𝑖(𝑖=
1, 2, · · · , 𝜆) are sampled independently from N (𝑚(𝑡), (𝜎(𝑡))2𝐶(𝑡)),
2Note that there are already ESs that use a (fixed) 𝜂smaller than one (i.e., rescaled
mutations) [5, 6, 22].
as follows:
𝑦𝑖=
√︁
𝐶(𝑡)𝑧𝑖,
(1)
𝑥𝑖= 𝑚(𝑡) + 𝜎(𝑡)𝑦𝑖,
(2)
where 𝑧𝑖∼N (0, 𝐼), with 𝐼being the identity matrix. The solutions
are evaluated on 𝑓and sorted in ascending order. We let 𝑥𝑖:𝜆be
the 𝑖-th best candidate solution 𝑓(𝑥1:𝜆) ⩽𝑓(𝑥2:𝜆) ⩽· · · ⩽𝑓(𝑥𝜆:𝜆).
Additionally, we let 𝑦𝑖:𝜆and 𝑧𝑖:𝜆be random vectors corresponding
to 𝑥𝑖:𝜆.
Step 2. Computation of Evolution Paths
Using the weight function 𝑤𝑖and the parent number 𝜇⩽𝜆, the
weighted averages 𝑑𝑦= Í𝜇
𝑖=1 𝑤𝑖𝑦𝑖:𝜆and 𝑑𝑧= Í𝜇
𝑖=1 𝑤𝑖𝑧𝑖:𝜆are cal-
culated. Then, the evolution paths are updated as follows:
𝑝(𝑡+1)
𝜎
= (1 −𝑐𝜎)𝑝(𝑡)
𝜎
+
√︁
𝑐𝜎(2 −𝑐𝜎)𝜇𝑤𝑑𝑧,
(3)
𝑝(𝑡+1)
𝑐
= (1 −𝑐𝑐)𝑝(𝑡)
𝑐
+ ℎ(𝑡+1)
𝜎
√︁
𝑐𝑐(2 −𝑐𝑐)𝜇𝑤𝑑𝑦,
(4)
where 𝜇𝑤= 1/Í𝜇
𝑖=1 𝑤2
𝑖, 𝑐𝜎, and 𝑐𝑐are the cumulation factors, and
ℎ(𝑡+1)
𝜎
is the Heaviside function, which is defined as follows [9]:
ℎ(𝑡+1)
𝜎
=


1
if
∥𝑝(𝑡+1)
𝜎
∥2
1−(1−𝑐𝜎)2(𝑡+1) <

2 +
4
𝑑+1

𝑑,
0
otherwise.
(5)
Step 3. Updating of Distribution Parameters
The distribution parameters are updated as follows [9]:
𝑚(𝑡+1) = 𝑚(𝑡) + 𝑐𝑚𝜎(𝑡)𝑑𝑦,
(6)
𝜎(𝑡+1) = 𝜎(𝑡) exp
 
min
 
1, 𝑐𝜎
𝑑𝜎
 
∥𝑝(𝑡+1)
𝜎
∥
E[∥N (0, 𝐼)∥] −1
!!!
,
(7)
𝐶(𝑡+1) =

1 + (1 −ℎ(𝑡+1)
𝜎
)𝑐1𝑐𝑐(2 −𝑐𝑐)

𝐶(𝑡)
+ 𝑐1

𝑝(𝑡+1)
𝑐

𝑝(𝑡+1)
𝑐
⊤
−𝐶(𝑡)

|                                {z                                }
rank-one update
+𝑐𝜇
𝜇
∑︁
𝑖=1
𝑤𝑖
h
𝑦𝑖:𝜆𝑦⊤
𝑖:𝜆−𝐶(𝑡)i
|                            {z                            }
rank-𝜇update
,
(8)
where E[∥N (0, 𝐼)∥] ≈
√
𝑑

1 −1
4𝑑+
1
21𝑑2

is the expected Euclidean
norm of the sample of a standard normal distribution; 𝑐𝑚is the
learning rate for 𝑚, usually set to 1; 𝑐1 and 𝑐𝜇are the learning
rates for the rank-one and -𝜇updates of 𝐶, respectively; and 𝑑𝜎is
a damping factor for the 𝜎adaptation.
3
LEARNING RATE ADAPTATION
MECHANISM
We consider the updating of the distribution parameters 𝜃𝑚= 𝑚
and 𝜃Σ = vec(Σ), where vec is the vectorization operator and Σ =
𝜎2𝐶in the case of the standard CMA-ES. Let Δ(𝑡)
𝑚= 𝑚(𝑡+1) −𝑚(𝑡)
and Δ(𝑡)
Σ
= vec(Σ(𝑡+1) −Σ(𝑡)) be the original updates of 𝑚and
Σ, respectively. We introduce the learning rate factors 𝜂(𝑡)
𝑚
and
𝜂(𝑡)
Σ . The modified updates are performed in form 𝜃(𝑡+1)
𝑚
= 𝜃(𝑡)
𝑚+
𝜂(𝑡)
𝑚Δ(𝑡)
𝑚and 𝜃(𝑡+1)
Σ
= 𝜃(𝑡)
Σ
+𝜂(𝑡)
Σ Δ(𝑡)
Σ . We then adapt 𝜂(𝑡)
𝑚and 𝜂(𝑡)
Σ
separately.


---

CMA-ES with Learning Rate Adaptation: Can CMA-ES with Default Population Size Solve Multimodal and Noisy Problems?
GECCO ’23, July 15–19, 2023, Lisbon, Portugal
3.1
Main Concept
We adapt the learning rate factor 𝜂for a component 𝜃(either 𝜃𝑚=
𝑚or 𝜃Σ = vec(Σ)) of the distribution parameters based on the SNR
of the update:
SNR :=
∥E[Δ]∥2
𝐹
Tr(𝐹Cov[Δ]) =
∥E[Δ]∥2
𝐹
E[∥Δ∥2
𝐹] −∥E[Δ]∥2
𝐹
,
(9)
where 𝐹is the Fisher information matrix of the 𝜃for which 𝜂is to be
updated, and ∥Δ∥𝐹= (ΔT𝐹Δ)1/2 is the norm under 𝐹. The choice of
Fisher metric gives invariance property against parameterization of
the probability distribution. We attempt to adapt𝜂so that SNR = 𝛼𝜂,
where 𝛼> 0 is a hyperparameter determining the target SNR.
The rationale behind this concept is as follows. Let us assume that
𝜂is sufficiently small that the distribution parameters do not change
significantly over 𝑛iterations. That is, we assume 𝜃(𝑡+𝑘) ≈𝜃(𝑡)
for 𝑘= 1, . . . ,𝑛. Then, {Δ(𝑡+𝑘)}𝑛−1
𝑘=0 are roughly considered to be
independently and identically distributed. Hence, 𝑛steps of the
update read as
𝜃(𝑡+𝑛) = 𝜃(𝑡) + 𝜂
𝑛−1
∑︁
𝑘=0
Δ(𝑡+𝑘),
(10a)
≈𝜃(𝑡) + D

𝑛𝜂E[Δ],𝑛𝜂2 Cov[Δ]

,
(10b)
where D(𝐴, 𝐵) is the distribution with expectation𝐴and (co)variance
𝐵. That is, by setting small 𝜂and considering the results of 𝑛= 1/𝜂
updates, we obtain an update that is more concentrated around the
expected behavior than that expected for one update with 𝜂= 1.
The expected change of 𝜃in 𝑛= 1/𝜂iterations measured by the
squared Fisher norm, which approximates the Kullback-Leibler di-
vergence between 𝜃(𝑡) and 𝜃(𝑡+𝑛), is ∥E[Δ]∥2
𝐹+ 𝜂Tr(𝐹Cov[Δ]),
where the former and latter terms come from the signal and noise,
respectively. The SNR over 𝑛iterations is
∥E[Δ]∥2
𝐹
𝜂Tr(𝐹Cov[Δ]) = 1
𝜂SNR.
Therefore, maintaining SNR = 𝛼𝜂implies maintaining the SNR as
𝛼over 𝑛= 1/𝜂iterations, independently of 𝜂.
3.2
Signal-to-Noise Ratio Estimation
We estimate ∥E[Δ]∥2 and E[∥Δ∥2] for each component (𝑚and Σ)
with moving averages. We let E (0) = 0 and V (0) = 0, and update
them as
E (𝑡+1) = (1 −𝛽)E (𝑡) + 𝛽˜Δ(𝑡),
(11a)
V (𝑡+1) = (1 −𝛽)V (𝑡) + 𝛽∥˜Δ(𝑡) ∥2
2,
(11b)
respectively, where 𝛽is a hyperparameter, ˜Δ(𝑡) is the update at itera-
tion𝑡in the local coordinate at which the 𝐹at𝜃(𝑡) becomes the iden-
tity, and ∥·∥2 is the ℓ2-norm. We then regard 2−𝛽
2−2𝛽∥E∥2
2 −
𝛽
2−2𝛽V
and V as the estimates of ∥E[Δ]∥2
2 and E[∥Δ∥2
2], respectively (See
supplementary for the derivation).
The rationale behind our estimators is as follows. Let us suppose
that 𝜂𝑚and 𝜂Σ are sufficiently small for us to assume that the
parameters 𝑚and Σ do not significantly change over 𝑛iterations.
Then, the ˜Δ(𝑡+𝑖) (𝑖= 0, ..,𝑛−1) are considered to be located on
the same local coordinate and to be independently and identically
distributed. Then, ignoring the (1 −𝛽)𝑛terms, we have
E (𝑡+𝑛) ∼D

E[ ˜Δ],
𝛽
2 −𝛽Cov[ ˜Δ]

.
(12)
(See the supplementary material for the derivation.) Therefore,
we have E[∥E∥2
2] ≈∥E[ ˜Δ]∥2
2 +
𝛽
2−𝛽Tr(Cov[ ˜Δ]). Similarly, it is
apparent that E[V] ≈E[∥˜Δ∥2
2] = ∥E[ ˜Δ]∥2
2 + Tr(Cov[ ˜Δ]).
The SNR is then estimated as
SNR :=
∥E[ ˜Δ]∥2
Tr(Cov[ ˜Δ])
=
∥E[ ˜Δ]∥2
E[∥˜Δ∥2] −∥E[ ˜Δ]∥2 ,
(13a)
≈
∥E∥2
2 −
𝛽
2−𝛽V
V −∥E∥2
2
=: d
SNR.
(13b)
3.3
Learning Rate Factor Adaptation
We attempt to adapt 𝜂so that d
SNR = 𝛼𝜂, where 𝛼> 0 is the
hyperparameter. This adaptation is expressed as
𝜂←𝜂exp
 
min(𝛾𝜂, 𝛽)Π[−1,1]
 
d
SNR
𝛼𝜂−1
!!
,
(14)
where Π[−1,1] is the projection onto [−1, 1] and 𝛾is a hyperpa-
rameter. If d
SNR > 𝛼𝜂, 𝜂is increased, and vice versa. Because of
these feedback mechanisms, d
SNR/(𝛼𝜂) is expected to remain in
the vicinity of 1. In the above expression, the projection Π[−1,1]
is introduced to prevent a significant change of 𝜂in one iteration.
The damping factor min(𝛾𝜂, 𝛽) is introduced for the following rea-
sons. First, the factor 𝛽is introduced to allow for the effect of the
change of the previous 𝜂to appear in d
SNR. Second, the factor 𝛾𝜂is
introduced to prevent 𝜂from changing to a greater extent than the
factor of exp(𝛾) or exp(−𝛾) in 1/𝜂iterations. Following updating
of 𝜂by Eq. (14), we set the upper bound to 1 using 𝜂←min(𝜂, 1),
to prevent unstable behavior. Allowing 𝜂to take values exceeding
1 would accelerate the optimization; however, this aspect is not
considered in the present study, as the aim is to safely solve difficult
problems.
3.4
Local Coordinate-System Definition
We define the local coordinate system such that the Fisher infor-
mation matrices, 𝐹𝑚and 𝐹Σ, corresponding to each component of
the distribution parameters, 𝑚and Σ, respectively, are the identity
matrices. It is well-known that 𝐹𝑚= Σ−1 and 𝐹Σ = 2−1Σ−1 ⊗Σ−1.
Their square roots are √𝐹𝑚=
√
Σ−1 and √𝐹Σ = 2−1
2 √
Σ−1 ⊗
√
Σ−1.
Therefore, we define
˜Δ𝑚=
√
Σ
−1Δ𝑚,
(15a)
˜ΔΣ = 2−1
2 vec(
√
Σ
−1 vec−1(ΔΣ)
√
Σ
−1).
(15b)
3.5
Covariance Matrix Decomposition
Following computation of the updated covariance matrix Σ(𝑡+1) =
Σ(𝑡) + 𝜂(𝑡)
Σ
vec−1(Δ(𝑡)
Σ ), we must split the matrix into components
𝜎and 𝐶. For this purpose, we adopt the following, simple strategy:
𝜎(𝑡+1) = det(Σ(𝑡+1))
1
2𝑑,
(16a)
𝐶(𝑡+1) = (𝜎(𝑡+1))−2Σ(𝑡+1).
(16b)


---

GECCO ’23, July 15–19, 2023, Lisbon, Portugal
Masahiro Nomura, Youhei Akimoto, and Isao Ono
3.6
Step-Size Correction
When the learning rate for the 𝑚update, i.e., 𝜂𝑚, is updated, the
appropriate 𝜎changes. Through a quality gain analysis in which the
expected improvement of the 𝑓value in one step was analyzed, a
previous study [1] demonstrated that the optimal 𝜎is proportional
to 1/𝜂𝑚for infinite-dimensional convex quadratic functions. To
maintain the optimal 𝜎while 𝜂𝑚varies, we correct 𝜎after each 𝜂𝑚
update as follows:
𝜎(𝑡+1) ←𝜂(𝑡)
𝑚
𝜂(𝑡+1)
𝑚
𝜎(𝑡+1).
(17)
3.7
Overall Procedure
Algorithm 1 shows the overall LRA-CMA-ES procedure. In line
2 of Algorithm 1, CMA(·) receives the old parameters 𝑚(𝑡), 𝜎(𝑡),
and 𝐶(𝑡) and outputs new parameters 𝑚(𝑡+1), 𝜎(𝑡+1), and 𝐶(𝑡+1)
by running Steps 1–3 described in Sec. 2. Note that the inter-
nal parameters, such as the evolution paths 𝑝𝜎and 𝑝𝑐, are up-
dated and stored in CMA(·). They are now omitted for simplic-
ity. The subscript ·{𝑚,Σ} (e.g., as in 𝜂{𝑚,Σ}) indicates that there
are parameters for 𝑚and Σ, respectively. For example, E (𝑡+1)
{𝑚,Σ} ←
(1 −𝛽{𝑚,Σ})E (𝑡)
{𝑚,Σ} + 𝛽{𝑚,Σ} ˜Δ(𝑡)
{𝑚,Σ} is an abbreviation for the fol-
lowing two update equations: E (𝑡+1)
𝑚
←(1 −𝛽𝑚)E (𝑡)
𝑚+ 𝛽𝑚˜Δ(𝑡)
𝑚
and E (𝑡+1)
Σ
←(1 −𝛽Σ)E (𝑡)
Σ
+ 𝛽Σ ˜Δ(𝑡)
Σ .
4
EXPERIMENTS
In this study, we performed various experiments to investigate the
following research questions (RQs):
RQ1. Does the 𝜂adaptation in the LRA-CMA-ES behave appropri-
ately in accordance with the problem structure?
RQ2. Can the LRA-CMA-ES solve multimodal and noisy problems
even though a default 𝜆is used? How does its efficiency
compare to the CMA-ES with fixed 𝜂?
RQ3. How does the performance change when the LRA-CMA-ES
hyperparameters are changed?
This section is organized as follows: the experiment setups are
described in Sec.4.1; in Sec.4.2, the 𝜂adaptation in the LRA-CMA-
ES for noiseless and noisy problems (RQ1) is demonstrated; in
Sec. 4.3, we compare the LRA-CMA-ES with the CMA-ES with fixed
𝜂values (RQ2); finally, in Sec. 4.4, our investigation of the effect
of the LRA-CMA-ES hyperparameters (RQ3) is reported. Our code
is available at https://github.com/nomuramasahir0/cma-learning-
rate-adaptation.
4.1
Experiment Setups
The benchmark problem definitions and initial distributions are
listed in Table 1. In each case (except for the Rosenbrock function),
the known global optimal solution is located at 𝑥= 0. For the
Rosenbrock function, the global optimal solution is 𝑥= 1. Note
that, although the Rosenbrock function has local minima, in our
setting, it could be regarded as an almost unimodal problem. Similar
to [11], we imposed additional bounds for the Ackley function. In
the noisy problems, we considered the additive Gaussian noise
𝜖∼N (0, 𝜎2𝑛) with variance 𝜎2𝑛.
Algorithm 1 LRA-CMA-ES
Input: 𝑚(0) ∈R𝑑, 𝜎(0) ∈R>0, 𝜆∈N, 𝛼, 𝛽{𝑚,Σ},𝛾∈R
Set: 𝑡= 0,𝐶(0) = 𝐼,𝜂(0)
{𝑚,Σ} = 1, E (0) = 0, V (0) = 0
1: while stopping criterion not met do
2:
𝑚(𝑡+1), 𝜎(𝑡+1),𝐶(𝑡+1) ←CMA(𝑚(𝑡), 𝜎(𝑡),𝐶(𝑡))
3:
// calculate parameter one-step differences
4:
Δ(𝑡)
𝑚←𝑚(𝑡+1) −𝑚(𝑡)
5:
Σ(𝑡+1) ←

𝜎(𝑡+1)2
𝐶(𝑡+1)
6:
Δ(𝑡)
Σ
←vec

Σ(𝑡+1) −Σ(𝑡)
7:
// local coordinate
8:
˜Δ(𝑡)
𝑚←
√
Σ(𝑡) −1Δ(𝑡)
𝑚
9:
˜Δ(𝑡)
Σ
←2−1/2vec
√
Σ(𝑡) −1vec−1 
Δ(𝑡)
Σ
 √
Σ(𝑡) −1
10:
// update evolution paths and estimate SNR
11:
E (𝑡+1)
{𝑚,Σ} ←(1 −𝛽{𝑚,Σ})E (𝑡)
{𝑚,Σ} + 𝛽{𝑚,Σ} ˜Δ(𝑡)
{𝑚,Σ}
12:
V (𝑡+1)
{𝑚,Σ} ←(1 −𝛽{𝑚,Σ})V (𝑡)
{𝑚,Σ} + 𝛽{𝑚,Σ} ∥˜Δ(𝑡)
{𝑚,Σ} ∥2
2
13:
d
SNR{𝑚,Σ} ←
∥E (𝑡+1)
{𝑚,Σ} ∥2
2−
𝛽{𝑚,Σ}
2−𝛽{𝑚,Σ} V (𝑡+1)
{𝑚,Σ}
V (𝑡+1)
{𝑚,Σ}−∥E (𝑡+1)
{𝑚,Σ} ∥2
2
14:
// update learning rates
15:
𝜂(𝑡+1)
{𝑚,Σ} ←𝜂(𝑡)
{𝑚,Σ}
· exp

min(𝛾𝜂(𝑡)
{𝑚,Σ}, 𝛽{𝑚,Σ})Π[−1,1]
 d
SNR{𝑚,Σ}
𝛼𝜂{𝑚,Σ} −1

16:
𝜂(𝑡+1)
{𝑚,Σ} ←min(𝜂(𝑡+1)
{𝑚,Σ}, 1)
17:
// update parameters with adaptive learning rates
18:
𝑚(𝑡+1) ←𝑚(𝑡) + 𝜂(𝑡+1)
𝑚
Δ(𝑡)
𝑚
19:
Σ(𝑡+1) ←Σ(𝑡) + 𝜂(𝑡+1)
Σ
vec−1(Δ(𝑡)
Σ )
20:
// decompose Σ to 𝜎and 𝐶
21:
𝜎(𝑡+1) ←det(Σ(𝑡+1))
1
2𝑑, 𝐶(𝑡+1) ←(𝜎(𝑡+1))−2Σ(𝑡+1)
22:
// 𝜎correction
23:
𝜎(𝑡+1) ←𝜎(𝑡+1) (𝜂(𝑡)
𝑚/𝜂(𝑡+1)
𝑚
)
24:
𝑡←𝑡+ 1
25: end while
In all experiments, we used the default 𝜆= 4+⌊3 ln𝑑⌋. As regards
the LRA-CMA-ES hyperparameters, we set 𝛼= 1.4, 𝛽𝑚= 0.1,
𝛽Σ = 0.03, and 𝛾= 0.1 based on preliminary experiments. As
noted above, Sec. 4.4 reports our analysis of the sensitivity of these
hyperparameters. The other internal parameters of the CMA-ES
were set to the values recommended in [9].
4.2
Learning Rate Behavior
Figure 1 shows typical LRA-CMA-ES behavior on noiseless prob-
lems. It is apparent that 𝜂Σ retained relatively high values for the
Sphere function. However, 𝜂Σ decreased significantly for the El-
lipsoid and Rosenbrock functions. We believe that this behavior
is undesirable, because the default 𝜂already works well on these
unimodal problems. We can increase 𝜂by changing the hyperpa-
rameters of the proposed 𝜂adaptation; however, this change may
be detrimental as regards applications to multimodal problems.
It is apparent that 𝜂𝑚was slightly smaller on multimodal prob-
lems than on unimodal problems. For the Rastrigin function in


---

CMA-ES with Learning Rate Adaptation: Can CMA-ES with Default Population Size Solve Multimodal and Noisy Problems?
GECCO ’23, July 15–19, 2023, Lisbon, Portugal
Table 1: Definitions of benchmark problems and initial distributions used in experiments.
Definitions
Initial Distributions
𝑓Sphere(𝑥) = Í𝑑
𝑖=1 𝑥2
𝑖
𝑚(0) = [3, . . . , 3], 𝜎(0) = 2
𝑓Ellipsoid(𝑥) = Í𝑑
𝑖=1(1000
𝑖−1
𝑑−1 𝑥𝑖)2
𝑚(0) = [3, . . . , 3], 𝜎(0) = 2
𝑓Rosenbrock(𝑥) = Í𝑑−1
𝑖=1 (100(𝑥𝑖+1 −𝑥2
𝑖)2 + (𝑥𝑖−1)2)
𝑚(0) = [0, . . . , 0], 𝜎(0) = 0.1
𝑓Ackley(𝑥) = 20 −20 · exp(−0.2
√︃
1
𝑑
Í𝑑
𝑖=1 𝑥2
𝑖) + 𝑒−exp( 1
𝑑
Í𝑑
𝑖=1 cos(2𝜋𝑥𝑖))
𝑚(0) = [15.5, . . . , 15.5], 𝜎(0) = 14.5
𝑓Schaffer(𝑥) = Í𝑑−1
𝑖=1 (𝑥2
𝑖+ 𝑥2
𝑖+1)0.25 · [sin2(50 · (𝑥2
𝑖+ 𝑥2
𝑖+1)0.1) + 1]
𝑚(0) = [55, . . . , 55], 𝜎(0) = 45
𝑓Rastrigin(𝑥) = 10𝑑+ Í𝑑
𝑖=1(𝑥2
𝑖−10 cos(2𝜋𝑥𝑖))
𝑚(0) = [3, . . . , 3], 𝜎(0) = 2
𝑓Bohachevsky(𝑥) = Í𝑑−1
𝑖=1 (𝑥2
𝑖+ 2𝑥2
𝑖+1 −0.3 cos(3𝜋𝑥𝑖) −0.4 cos(4𝜋𝑥𝑖+1) + 0.7)
𝑚(0) = [8, . . . , 8], 𝜎(0) = 7
𝑓Griewank(𝑥) =
1
4000
Í𝑑
𝑖=1 𝑥2
𝑖−Π𝑑
𝑖=1 cos(𝑥𝑖/
√
𝑖) + 1
𝑚(0) = [305, . . . , 305], 𝜎(0) = 295
10−6
10−2
102
106
f(m)
Sphere
10−3
10−2
10−1
100
ηm
10−2
10−1
100
ηΣ
−3
0
3
m
10−6
10−3
100
σ (step-size)
0
2000
10−6
10−3
100
√eig
Ellipsoid
0
10000
Rosenbrock
0
20000
Ackley
0
7000
Schaﬀer
0
20000
Rastrigin
0
200000
Bohachevsky
0
4000
Griewank
0
5000
Function Evaluations
Figure 1: Typical LRA-CMA-ES behavior on 10-dimensional (10-D) noiseless problems. The coordinates of 𝑚and the square
roots of the eigenvalues of 𝜎2𝐶(denoted by
√︁
eig) are shown in different colors.
particular, 𝜂𝑚and 𝜂Σ clearly decreased at the beginning of the opti-
mization; this reflects the difficulty of optimization for multimodal
problems. Subsequently, 𝜂increased, as the optimization became as
easy as that for a unimodal problem. This behavior demonstrates
that the LRA-CMA-ES can adapt 𝜂according to the difficulty of the
search situation.
Figure 2 shows typical 𝜂adaptation behavior on noisy problems.
The noise had an essentially negligible effect in the early stage and,
thus, the 𝜂behavior on the noisy problems was similar to that on
the noiseless problems. However, as the optimization proceeded
and the function value approached the same scale as the noise
value, the noise began to have an critical effect. In response, 𝜂
decreased. Through this adaptation, the SNR remained constant.
Notably, similar behavior was obtained for the Noisy Rastrigin
function, which featured both noise and multimodality.
4.3
Learning Rate Adaptation Effect
Figures 3 and 4 show the performance of the LRA-CMA-ES and that
of the CMA-ES with a fixed learning rate (𝜂𝑚,𝜂Σ ∈{100, 10−1, 10−2})
on the noiseless problems. Note that the CMA-ES with 𝜂𝑚= 1.0
and 𝜂Σ = 1.0 was the CMA-ES with the default 𝜂(i.e., the original
CMA-ES). Each trial was considered a success if 𝑓(𝑚) reached the


---

GECCO ’23, July 15–19, 2023, Lisbon, Portugal
Masahiro Nomura, Youhei Akimoto, and Isao Ono
10−2
102
106
f(m)
Noisy Sphere
10−3
10−2
10−1
100
ηm
10−3
10−2
10−1
100
ηΣ
−3
0
3
m
10−6
10−3
100
σ (step-size)
101
103
105
10−6
10−3
100
√eig
Noisy Ellipsoid
101
103
105
Noisy Rastrigin
101
104
Function Evaluations
Figure 2: Typical LRA-CMA-ES behavior on 10-D noisy prob-
lems. The noise variance 𝜎2𝑛was set to 1.
target value 10−8 before 107 function evaluations, or before a nu-
merical error occurred as a result of excessively small 𝜎. In addition
to the success rate, we also employed the SP1 [4], i.e., the average
number of evaluations among successful trials until the target value
was reached divided by the success rate. We performed 30 trials for
each setting.
To compare the performance of these strategies on the selected
noisy problems, we employed the empirical cumulative density
function (ECDF) used in COCO, which is a platform for comparing
continuous optimizers in a black-box setting [10]. Using 𝑁target tar-
get values, we recorded the number of evaluations until the (noise-
less) 𝑓(𝑚) reached each target value for the first time, with the max-
imum function evaluation set to 108. We collected data by running
𝑁trial independent trials, and obtained a total of 𝑁target·𝑁trial targets
for each problem. We set the target values to 106−9(𝑖−1)/(𝑁target−1)
for 𝑖= 1, . . . , 𝑁target, with 𝑁target = 30. By running 𝑁trial = 20 trials,
we had 600 targets for each problem. Figure 5 shows the percentage
of target values achieved for each number of evaluations.
4.3.1
Noiseless Problems. We compared the success rates of the
LRA-CMA-ES and the CMA-ES with fixed 𝜂values, as shown in
Figure 3. For the multimodal problems, the CMA-ES with high 𝜂
often failed to reach the optimum. However, the CMA-ES with small
𝜂had a high success rate, demonstrating the clear performance
dependence on 𝜂. In contrast, the LRA-CMA-ES had a relatively
good success rate even though no 𝜂tuning was required. It is
noteworthy that the LRA-CMA-ES succeeded in all trials on the
Rastrigin function, even though the default sample size (e.g., 𝜆= 15
for 𝑑= 40) was used and 𝜂was not tuned in advance.
The LRA-CMA-ES performance degraded on the Schaffer func-
tion with 𝑑= 40. From the results indicating that the CMA-ES
with an appropriately tuned, small 𝜂achieved a relatively high suc-
cess rate, the LRA-CMA-ES result may have been obtained because
𝜂was not appropriately adapted in that case. We leave a further
investigation for future work.
Figure 4 shows the SP1 results for the LRA-CMA-ES and the
CMA-ES with fixed 𝜂values. The CMA-ES with the default 𝜂
(𝜂𝑚= 1.0,𝜂Σ = 1.0) outperformed the other methods on the uni-
modal problems; however, this performance degraded significantly
on the multimodal problems as a result of optimization failure.
In contrast, the CMA-ES with small 𝜂sometimes exhibited good
performance on such multimodal problems, but did not exhibit effi-
ciency when applied to the unimodal and relatively easy multimodal
problems. Therefore, for the CMA-ES with fixed 𝜂, a clear trade-off
in efficiency exists depending on the 𝜂setting. In contrast, the LRA-
CMA-ES exhibited stable and relatively good performance when
applied to unimodal and multimodal problems. Again, no tuning of
𝜂was performed, which is extremely expensive in practice. There
is scope for improvement of the LRA-CMA-ES performance on
unimodal problems; however, the current sub-par performance can
be somewhat mitigated by changing the hyperparameters. Again,
we discuss the impact of the hyperparameters in Sec. 4.4.
4.3.2
Noisy Problems. Figure 5 shows the ECDF results for the
LRA-CMA-ES and for the CMA-ES with fixed 𝜂values. We con-
sidered two noise strengths: weak and strong, i.e., 𝜎2𝑛= 1 and 106,
respectively.
For the weak noise settings, the CMA-ES with small 𝜂reached
all target values. In contrast, the CMA-ES with large 𝜂failed to
approach the global optimum and yielded a sub-optimal solution.
The LRA-CMA-ES achieved similar performance to the CMA-ES
with small 𝜂without tuning of 𝜂. For the strong noise settings, even
the CMA-ES with small 𝜂stopped improving the 𝑓value before
the global optimum was reached. In contrast, the LRA-CMA-ES
continued to improve the 𝑓value. Notably, the results for the Noisy
Rastrigin function suggest that the LRA-CMA-ES can simultane-
ously handle both noise and multimodality.
4.4
Effects of Hyperparameters
Figure 6 shows the success rate and SP1 values with respect to
𝛼on the 30-dimensional (30-D) noiseless Sphere, Schaffer, and
Rastrigin functions. For the Sphere function, it is apparent that
smaller SP1 could be achieved for a smaller 𝛼value. However,
excessively small 𝛼yielded optimization failures for the multimodal
problems. The current setting of 𝛼= 1.4 seems reasonable, but
further investigation is necessary.
Figure 7 shows the success rate and SP1 values with respect to
𝛽Σ. Clearly, excessively large 𝛽Σ caused optimization failures for


---

CMA-ES with Learning Rate Adaptation: Can CMA-ES with Default Population Size Solve Multimodal and Noisy Problems?
GECCO ’23, July 15–19, 2023, Lisbon, Portugal
10
20
30
40
0.0
0.5
1.0
Sphere
10
20
30
40
0.0
0.5
1.0
Ellipsoid
10
20
30
40
0.0
0.5
1.0
Rosenbrock
10
20
30
40
0.0
0.5
1.0
Ackley
10
20
30
40
0.0
0.5
1.0
Schaﬀer
10
20
30
40
0.0
0.5
1.0
Rastrigin
10
20
30
40
0.0
0.5
1.0
Bohachevsky
10
20
30
40
0.0
0.5
1.0
Griewank
Dimension
Success Rate
LRA
ηm = 0.01, ηΣ = 0.01
ηm = 0.01, ηΣ = 0.1
ηm = 0.01, ηΣ = 1.0
ηm = 0.1, ηΣ = 0.01
ηm = 0.1, ηΣ = 0.1
ηm = 0.1, ηΣ = 1.0
ηm = 1.0, ηΣ = 0.01
ηm = 1.0, ηΣ = 0.1
ηm = 1.0, ηΣ = 1.0
Figure 3: Success rate versus dimension (noiseless problems).
10
20
30
40
104
105
Sphere
10
20
30
40
104
105
106
Ellipsoid
10
20
30
40
104
105
106
Rosenbrock
10
20
30
40
104
105
106
Ackley
10
20
30
40
105
106
Schaﬀer
10
20
30
40
105
106
107
Rastrigin
10
20
30
40
104
105
106
Bohachevsky
10
20
30
40
104
105
106
Griewank
Dimension
SP1
LRA
ηm = 0.01, ηΣ = 0.01
ηm = 0.01, ηΣ = 0.1
ηm = 0.01, ηΣ = 1.0
ηm = 0.1, ηΣ = 0.01
ηm = 0.1, ηΣ = 0.1
ηm = 0.1, ηΣ = 1.0
ηm = 1.0, ηΣ = 0.01
ηm = 1.0, ηΣ = 0.1
ηm = 1.0, ηΣ = 1.0
Figure 4: SP1 versus dimension (noiseless problems).
the multimodal problems. However, setting an excessively small 𝛽Σ
yielded slow convergence for the Rastrigin function. An additional
result (𝛽Σ ∈{0.01, 0.02, ..., 0.05}) is presented in the supplementary
material.
We also conducted similar experiments on the hyperparameters
𝛽𝑚and 𝛾, to confirm their effects. These hyperparameters appear
to have had a mild impact on the overall performance compared to
𝛼and 𝛽Σ. (These results are also presented in the supplementary
material.)
5
CONCLUSION
In this study, we developed a new learning rate adaptation mecha-
nism with the aim of solving multimodal and noisy problems via
the CMA-ES with a default population size. The basic concept of the
resulting algorithm, LRA-CMA-ES, is to adapt the learning rate so
that the SNR can be kept constant. Experiments involving noiseless
multimodal problems revealed that the proposed LRA-CMA-ES can
adapt the learning rate appropriately depending on the search situ-
ation, and that it works well without tuning of the learning rate. In
noisy experiments, the LRA-CMA-ES continued to yield improved
solution quality. This performance was observed even for strong
noise settings, which yielded problems that the CMA-ES with a
fixed learning rate failed to solve. In conclusion, the LRA-CMA-ES
with default population size facilitates solution of multimodal and
noisy problems to some extent, without the need for tuning of the
learning rate.
However, we acknowledge limitations of the proposed LRA-
CMA-ES, which will direct our future work. First, we observed that
the LRA-CMA-ES experienced many failures for the 40-D Schaffer
function, although the CMA-ES with an appropriately small learn-
ing rate succeeded with high probability. We believe that detailed


---

GECCO ’23, July 15–19, 2023, Lisbon, Portugal
Masahiro Nomura, Youhei Akimoto, and Isao Ono
101
102
103
104
105
106
107
108
0.0
0.2
0.4
0.6
0.8
1.0
Noisy Sphere (σ2
n = 1)
101
102
103
104
105
106
107
108
0.0
0.2
0.4
0.6
0.8
1.0
Noisy Ellipsoid (σ2
n = 1)
101
102
103
104
105
106
107
108
0.0
0.2
0.4
0.6
0.8
1.0
Noisy Rastrigin (σ2
n = 1)
101
102
103
104
105
106
107
108
0.0
0.2
0.4
0.6
0.8
1.0
Noisy Sphere (σ2
n = 106)
101
102
103
104
105
106
107
108
0.0
0.2
0.4
0.6
0.8
1.0
Noisy Ellipsoid (σ2
n = 106)
101
102
103
104
105
106
107
108
0.0
0.2
0.4
0.6
0.8
Noisy Rastrigin (σ2
n = 106)
Function Evaluations
prob. of reached targets
LRA
ηm = 0.01, ηΣ = 0.01
ηm = 0.01, ηΣ = 0.1
ηm = 0.01, ηΣ = 1.0
ηm = 0.1, ηΣ = 0.01
ηm = 0.1, ηΣ = 0.1
ηm = 0.1, ηΣ = 1.0
ηm = 1.0, ηΣ = 0.01
ηm = 1.0, ηΣ = 0.1
ηm = 1.0, ηΣ = 1.0
Figure 5: Empirical cumulative density function on 10-D noisy problems, with 𝜎2𝑛set to 1 or 106.
0.2
0.6
1.0
1.4
1.8
2.2
2.6
3.0
3.4
3.8
4.2
0.0
0.5
1.0
Sphere
0.2
0.6
1.0
1.4
1.8
2.2
2.6
3.0
3.4
3.8
4.2
0.0
0.5
1.0
Schaﬀer
0.2
0.6
1.0
1.4
1.8
2.2
2.6
3.0
3.4
3.8
4.2
0.0
0.5
1.0
Rastrigin
0.2
0.6
1.0
1.4
1.8
2.2
2.6
3.0
3.4
3.8
4.2
104
105
0.2
0.6
1.0
1.4
1.8
2.2
2.6
3.0
3.4
3.8
4.2
105
106
0.2
0.6
1.0
1.4
1.8
2.2
2.6
3.0
3.4
3.8
4.2
105
106
SP1
Success Rate
Figure 6: Success rate and SP1 versus hyperparameter 𝛼on 30-D noiseless problems (30 trials).
0.01
0.05
0.09
0.13
0.17
0.21
0.25
0.0
0.5
1.0
Sphere
0.01
0.05
0.09
0.13
0.17
0.21
0.25
0.0
0.5
1.0
Schaﬀer
0.01
0.05
0.09
0.13
0.17
0.21
0.25
0.0
0.5
1.0
Rastrigin
0.01
0.05
0.09
0.13
0.17
0.21
0.25
104
105
0.01
0.05
0.09
0.13
0.17
0.21
0.25
105
106
0.01
0.05
0.09
0.13
0.17
0.21
0.25
105
106
SP1
Success Rate
Figure 7: Success rate and SP1 versus hyperparameter 𝛽Σ on 30-D noiseless problems (30 trials).
analysis of the behavior of the SNR adaptation mechanism is im-
portant to clarify the reasons for this failure. On a related note, our
understanding of the appropriate hyperparameter setting in the
proposed learning rate adaptation mechanism remains limited. Our
experiments revealed that the hyperparameter setting affects the
trade-off between stability and convergence speed. Through exper-
iment, we identified the hyperparameters that perform relatively
well on noiseless and noisy problems; however, development of bet-
ter configuration methods is important. For example, the constant
value O(1) is used for the cumulation factors 𝛽𝑚and 𝛽Σ, but it may
be more reasonable to have these factors depend on the parameter
degrees of freedom, i.e., 𝛽𝑚= O(1/𝑑) and 𝛽Σ = O(1/𝑑2). A deeper
understanding of the effects of the hyperparameters including 𝛼
is critical to increasing the reliability of the proposed LRA-CMA-
ES. Finally, a performance comparison of learning rate adaptation
against population size adaptation is another interesting direction
for future research.
ACKNOWLEDGMENTS
This study was partially supported by JSPS KAKENHI, grant num-
ber 19H04179.


---

CMA-ES with Learning Rate Adaptation: Can CMA-ES with Default Population Size Solve Multimodal and Noisy Problems?
GECCO ’23, July 15–19, 2023, Lisbon, Portugal
REFERENCES
[1] Youhei Akimoto, Anne Auger, and Nikolaus Hansen. 2020. Quality gain analysis
of the weighted recombination evolution strategy on general convex quadratic
functions. Theoretical Computer Science 832 (2020), 42–67. https://doi.org/10.
1016/j.tcs.2018.05.015 Theory of Evolutionary Computation.
[2] Youhei Akimoto and Nikolaus Hansen. 2020. Diagonal Acceleration for Covari-
ance Matrix Adaptation Evolution Strategies. Evol. Comput. 28, 3 (2020), 405–435.
https://doi.org/10.1162/evco_a_00260
[3] Youhei Akimoto, Yuichi Nagata, Isao Ono, and Shigenobu Kobayashi. 2010. Bidi-
rectional relation between CMA evolution strategies and natural evolution strate-
gies. In International conference on parallel problem solving from nature. Springer,
154–163.
[4] Anne Auger and Nikolaus Hansen. 2005. A restart CMA evolution strategy with
increasing population size. In 2005 IEEE congress on evolutionary computation,
Vol. 2. IEEE, 1769–1776.
[5] H.-G. Beyer. 1998. Mutate Large, But Inherit Small! On the Analysis of Rescaled
Mutations in (˜1, ˜𝜆)-ES with Noisy Fitness Data. In Parallel Problem Solving from
Nature, 5, A. E. Eiben, T. Bäck, M. Schoenauer, and H.-P. Schwefel (Eds.). Springer,
Heidelberg, 109–118.
[6] H.-G. Beyer. 2000. Evolutionary Algorithms in Noisy Environments: Theoretical
Issues and Guidelines for Practice. Computer Methods in Applied Mechanics and
Engineering 186, 2–4 (2000), 239–267.
[7] Armand Gissler, Anne Auger, and Nikolaus Hansen. 2022. Learning Rate Adapta-
tion by Line Search in Evolution Strategies with Recombination. In Proceedings
of the Genetic and Evolutionary Computation Conference (Boston, Massachusetts)
(GECCO ’22). Association for Computing Machinery, New York, NY, USA, 630–638.
https://doi.org/10.1145/3512290.3528760
[8] Nikolaus Hansen. 2016. The CMA evolution strategy: A tutorial. arXiv preprint
arXiv:1604.00772 (2016).
[9] Nikolaus Hansen and Anne Auger. 2014. Principled design of continuous sto-
chastic search: From theory to practice. In Theory and principled methods for the
design of metaheuristics. Springer, 145–180.
[10] Nikolaus Hansen, Anne Auger, Raymond Ros, Olaf Mersmann, Tea Tušar, and
Dimo Brockhoff. 2021. COCO: A platform for comparing continuous optimizers
in a black-box setting. Optimization Methods and Software 36, 1 (2021), 114–144.
[11] Nikolaus Hansen and Stefan Kern. 2004. Evaluating the CMA evolution strategy
on multimodal test functions. In International conference on parallel problem
solving from nature. Springer, 282–291.
[12] Nikolaus Hansen and Andreas Ostermeier. 2001. Completely derandomized
self-adaptation in evolution strategies. Evolutionary computation 9, 2 (2001),
159–195.
[13] Michael Hellwig and Hans-Georg Beyer. 2016. Evolution Under Strong Noise:
A Self-Adaptive Evolution Strategy Can Reach the Lower Performance Bound
- The pcCMSA-ES. In Parallel Problem Solving from Nature – PPSN XIV, Julia
Handl, Emma Hart, Peter R. Lewis, Manuel López-Ibáñez, Gabriela Ochoa, and
Ben Paechter (Eds.). Springer International Publishing, Cham, 26–36.
[14] Oswin Krause. 2019. Large-Scale Noise-Resilient Evolution-Strategies. In Pro-
ceedings of the Genetic and Evolutionary Computation Conference (Prague, Czech
Republic) (GECCO ’19). Association for Computing Machinery, New York, NY,
USA, 682–690. https://doi.org/10.1145/3321707.3321724
[15] Ilya Loshchilov, Marc Schoenauer, Michele Sebag, and Nikolaus Hansen. 2014.
Maximum likelihood-based online adaptation of hyper-parameters in CMA-ES.
In International Conference on Parallel Problem Solving from Nature. Springer,
70–79.
[16] Hidekazu Miyazawa and Youhei Akimoto. 2017. Effect of the Mean Vector Learn-
ing Rate in CMA-ES. In Proceedings of the Genetic and Evolutionary Computation
Conference (Berlin, Germany) (GECCO ’17). Association for Computing Machin-
ery, New York, NY, USA, 721–728. https://doi.org/10.1145/3071178.3071203
[17] Duc Manh Nguyen and Nikolaus Hansen. 2017. Benchmarking CMAES-APOP
on the BBOB Noiseless Testbed. In Proceedings of the Genetic and Evolutionary
Computation Conference Companion (Berlin, Germany) (GECCO ’17). Association
for Computing Machinery, New York, NY, USA, 1756–1763. https://doi.org/10.
1145/3067695.3084207
[18] Kouhei Nishida and Youhei Akimoto. 2016. Population Size Adaptation for the
CMA-ES Based on the Estimation Accuracy of the Natural Gradient. In Proceedings
of the Genetic and Evolutionary Computation Conference 2016 (Denver, Colorado,
USA) (GECCO ’16). Association for Computing Machinery, New York, NY, USA,
237–244. https://doi.org/10.1145/2908812.2908864
[19] Kouhei Nishida and Youhei Akimoto. 2018. PSA-CMA-ES: CMA-ES with Popula-
tion Size Adaptation. In Proceedings of the Genetic and Evolutionary Computation
Conference (Kyoto, Japan) (GECCO ’18). Association for Computing Machinery,
New York, NY, USA, 865–872. https://doi.org/10.1145/3205455.3205467
[20] Masahiro Nomura and Isao Ono. 2022. Towards a Principled Learning Rate
Adaptation for Natural Evolution Strategies. In Applications of Evolutionary Com-
putation, Juan Luis Jiménez Laredo, J. Ignacio Hidalgo, and Kehinde Oluwatoyin
Babaagba (Eds.). Springer International Publishing, Cham, 721–737.
[21] Yann Ollivier, Ludovic Arnold, Anne Auger, and Nikolaus Hansen. 2017.
Information-geometric optimization algorithms: A unifying picture via invari-
ance principles. Journal of Machine Learning Research 18, 18 (2017), 1–65.
[22] I. Rechenberg. 1994.
Evolutionsstrategie ’94.
Frommann-Holzboog Verlag,
Stuttgart.
A
DERIVATION FOR SECTION 3.2
A.1
Derivation of Eq. (12)
This section presents the detailed derivation of Eq. (12). By ignoring
(1 −𝛽)𝑛, E (𝑡+𝑛) can be approximately calculated as follows:
E (𝑡+𝑛) = (1 −𝛽) E (𝑡+𝑛−1) + 𝛽˜Δ(𝑡+𝑛−1)
= (1 −𝛽)
n
(1 −𝛽) E (𝑡+𝑛−2) + 𝛽˜Δ(𝑡+𝑛−2) o
+ 𝛽˜Δ(𝑡+𝑛−1)
= ...
= (1 −𝛽)𝑛E (𝑡) +
𝑛−1
∑︁
𝑖=0
(1 −𝛽)𝑖𝛽˜Δ(𝑡+𝑛−1−𝑖)
≈
𝑛−1
∑︁
𝑖=0
(1 −𝛽)𝑖𝛽˜Δ(𝑡+𝑛−1−𝑖) .
Here, we assume the ˜Δ(·) are uncorrelated with each other; this
corresponds to the scenario where 𝜂is sufficiently small. In this
case, we can ignore the dependence of𝑡, i.e., E[ ˜Δ(𝑡+𝑛−1−𝑖)] =: E[ ˜Δ].
Thus,
E[E (𝑡+𝑛) ] =
𝑛−1
∑︁
𝑖=0
(1 −𝛽)𝑖𝛽E[ ˜Δ].
Here,
𝑛−1
∑︁
𝑖=0
(1 −𝛽)𝑖= 1 · {1 −(1 −𝛽)𝑛}
1 −(1 −𝛽)
= 1 −(1 −𝛽)𝑛
𝛽
.
Then, by ignoring (1 −𝛽)𝑛, we can approximate E[E (𝑡+𝑛)] as
follows:
E[E (𝑡+𝑛) ] = [1 −(1 −𝛽)𝑛]E[ ˜Δ] ≈E[ ˜Δ].
Next, we consider the covariance Cov[E (𝑡+𝑛)]:
Cov[E (𝑡+𝑛) ] = E[E (𝑡+𝑛) (E (𝑡+𝑛) )⊤] −E[[E (𝑡+𝑛) ]([E (𝑡+𝑛) ])⊤.
First, we find the exact expression of E (𝑡+𝑛) (E (𝑡+𝑛))⊤:
E (𝑡+𝑛) (E (𝑡+𝑛) )⊤= 𝛽2
𝑛−1
∑︁
𝑖=0
(1 −𝛽)2𝑖˜Δ(𝑡+𝑛−1−𝑖) ( ˜Δ(𝑡+𝑛−1−𝑖) )⊤
+ 2𝛽2
𝑛−1
∑︁
𝑖,𝑗=0:𝑖≠𝑗
(1 −𝛽)𝑖(1 −𝛽) 𝑗˜Δ(𝑡+𝑛−1−𝑖) ( ˜Δ(𝑡+𝑛−1−𝑖) )⊤.
Note that, for𝑖, 𝑗∈{0, · · ·𝑛−1}(𝑖≠𝑗), E[ ˜Δ(𝑡+𝑛−1−𝑖) ( ˜Δ(𝑡+𝑛−1−𝑗))⊤]
= E[ ˜Δ](E[ ˜Δ])⊤, as we assume that they are uncorrelated. For
𝑖∈{0, · · ·𝑛−1}, E[ ˜Δ(𝑡+𝑛−1−𝑖) ( ˜Δ(𝑡+𝑛−1−𝑖))⊤] = E[ ˜Δ](E[ ˜Δ])⊤+
Cov[ ˜Δ]. Thus,
E[E (𝑡+𝑛) (E (𝑡+𝑛) )⊤]
= 𝛽2
𝑛−1
∑︁
𝑖=0
(1 −𝛽)2𝑖
E[ ˜Δ](E[ ˜Δ])⊤+ Cov[ ˜Δ]

+ 2𝛽2
𝑛−1
∑︁
𝑖,𝑗=0:𝑖≠𝑗
(1 −𝛽)𝑖(1 −𝛽) 𝑗E[ ˜Δ](E[ ˜Δ])⊤,
= E[E (𝑡+𝑛) ](E[E (𝑡+𝑛) ])⊤+ 𝛽2
𝑛−1
∑︁
𝑖=0
(1 −𝛽)2𝑖Cov[ ˜Δ].


---

GECCO ’23, July 15–19, 2023, Lisbon, Portugal
Masahiro Nomura, Youhei Akimoto, and Isao Ono
Therefore,
Cov[E (𝑡+𝑛) ] = E[E (𝑡+𝑛) (E (𝑡+𝑛) )⊤] −E[[E (𝑡+𝑛) ]([E (𝑡+𝑛) ])⊤
= 𝛽2
𝑛−1
∑︁
𝑖=0
(1 −𝛽)2𝑖Cov[ ˜Δ].
Here,
𝑛−1
∑︁
𝑖=0
(1 −𝛽)2𝑖= 1 −(1 −𝛽)2𝑛
1 −(1 −𝛽)2 = 1 −(1 −𝛽)2𝑛
𝛽(2 −𝛽)
.
Thus, by ignoring (1 −𝛽)2𝑛, we can approximate Cov[E (𝑡+𝑛)] as
follows:
Cov[E (𝑡+𝑛) ] = [1 −(1 −𝛽)2𝑛]
𝛽
2 −𝛽Cov[ ˜Δ],
≈
𝛽
2 −𝛽Cov[ ˜Δ].
Therefore, E (𝑡+𝑛) approximately follows the distribution
E (𝑡+𝑛) ∼D

E[ ˜Δ],
𝛽
2 −𝛽Cov[ ˜Δ]

.
This completes the derivation of Eq. (12).
A.2
Derivation of Estimates for ∥E[ ˜Δ]∥2
2
We organize the relation between E and ˜Δ by the following equa-
tion:
E[∥E∥2
2] = E[E]⊤𝐼E[E] + Tr(Cov[E])
≈∥E[ ˜Δ]∥2
2 + Tr

𝛽
2 −𝛽Cov[ ˜Δ]

= ∥E[ ˜Δ]∥2
2 +
𝛽
2 −𝛽Tr(Cov[ ˜Δ]).
Now we apply the same arguments to V and obtain
E[V] = [1 −(1 −𝛽)𝑡+1]E[∥˜Δ∥2
2]
≈E[∥˜Δ∥2
2] = ∥E[ ˜Δ]∥2
2 + Tr(Cov[ ˜Δ]).
By reorganizing these arguments, we obtain
∥E[ ˜Δ]∥2
2 ≈2 −𝛽
2 −2𝛽E[∥E∥2
2] −
𝛽
2 −2𝛽E[V].
This gives the rationale of the estimates 2−𝛽
2−2𝛽∥E∥2
2 −
𝛽
2−2𝛽V for
∥E[ ˜Δ]∥2
2.
B
ADDITIONAL EXPERIMENT RESULTS
Figure 8 shows the success rate and SP1 results with respect to
𝛽Σ ∈{0.01, 0.02, ..., 0.05} on the 30-D noiseless Sphere, Schaffer, and
Rastrigin functions. Clearly, the performance was not significantly
affected by 𝛽Σ values within this range. However, similar to the
case shown in Figure 7, an excessively small 𝛽Σ setting decelerated
the convergence for the Rastrigin function.
Figures 9 and 10 show the success rate and SP1 values with
respect to 𝛽𝑚and 𝛾, respectively. The results show that the perfor-
mance was relatively stable against these hyperparameters.


---

CMA-ES with Learning Rate Adaptation: Can CMA-ES with Default Population Size Solve Multimodal and Noisy Problems?
GECCO ’23, July 15–19, 2023, Lisbon, Portugal
0.01
0.02
0.03
0.04
0.05
0.0
0.5
1.0
Sphere
0.01
0.02
0.03
0.04
0.05
0.0
0.5
1.0
Schaﬀer
0.01
0.02
0.03
0.04
0.05
0.0
0.5
1.0
Rastrigin
0.01
0.02
0.03
0.04
0.05
104
105
0.01
0.02
0.03
0.04
0.05
105
106
0.01
0.02
0.03
0.04
0.05
105
106
SP1
Success Rate
βΣ vs. Success Rate and SP1 (d = 30, 30 trials)
Figure 8: Success rate and SP1 versus hyperparameter 𝛽Σ ∈{0.01, 0.02, ..., 0.05} on 30-D noiseless problems.
0.05
0.10
0.15
0.20
0.25
0.0
0.5
1.0
Sphere
0.05
0.10
0.15
0.20
0.25
0.0
0.5
1.0
Schaﬀer
0.05
0.10
0.15
0.20
0.25
0.0
0.5
1.0
Rastrigin
0.05
0.10
0.15
0.20
0.25
104
105
0.05
0.10
0.15
0.20
0.25
105
106
0.05
0.10
0.15
0.20
0.25
105
106
SP1
Success Rate
βm vs. Success Rate and SP1 (d = 30, 30 trials)
Figure 9: Success rate and SP1 versus hyperparameter 𝛽𝑚on 30-D noiseless problems.
0.05
0.10
0.15
0.20
0.25
0.0
0.5
1.0
Sphere
0.05
0.10
0.15
0.20
0.25
0.0
0.5
1.0
Schaﬀer
0.05
0.10
0.15
0.20
0.25
0.0
0.5
1.0
Rastrigin
0.05
0.10
0.15
0.20
0.25
104
105
0.05
0.10
0.15
0.20
0.25
105
106
0.05
0.10
0.15
0.20
0.25
105
106
SP1
Success Rate
γ vs. Success Rate and SP1 (d = 30, 30 trials)
Figure 10: Success rate and SP1 versus hyperparameter 𝛾on 30-D noiseless problems.
