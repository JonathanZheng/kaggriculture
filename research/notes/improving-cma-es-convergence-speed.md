---
title: Improving CMA-ES convergence speed,
id: improving-cma-es-convergence-speed
tags:
- kaggriculture-agent-training-techniques-ab3404
created: '2026-08-06T17:59:04.763147Z'
updated: '2026-08-06T19:43:03.857456Z'
source: https://arxiv.org/pdf/2601.09594
source_domain: arxiv.org
fetched_at: '2026-08-06T17:59:04.762862Z'
fetch_provider: crawl4ai
status: review
type: note
tier: institutional
content_type: paper
deprecated: false
summary: 'EVCO 2026 / arXiv 2601.09594: Adaptive Sampling CMA-ES (AS-CMA) vs CMA-ES
  vs Bayesian optimization on noisy 10-dim robot cost landscapes: AS-CMA converges
  24-65% faster and 29-76% cheaper than best static-time CMA-ES, and beats BO in complex
  landscapes; cites Arnold-Beyer explicit/implicit averaging; notes BO believed superior
  at ~20 or fewer dims. Direct CMA-ES-vs-BO noisy benchmark; supports keeping CMA-ES
  family but adding adaptive sampling/reevaluation.'
raw_file: raw/improving-cma-es-convergence-speed.pdf
doi: arXiv:2601.09594
utility_score: 15.0
---

Improving CMA-ES convergence speed,
efficiency, and reliability in noisy robot
optimization problems
Russell M. Martin
rumartin@stanford.edu
Department of Mechanical Engineering, Stanford University, Stanford, 94305, USA
Steven H. Collins
stevecollins@stanford.edu
Department of Mechanical Engineering, Stanford University, Stanford, 94305, USA
Abstract
Experimental robot optimization often requires evaluating each candidate policy for
seconds to minutes. The chosen evaluation time influences optimization because of a
speed-accuracy tradeoff: shorter evaluations enable faster iteration, but are also more
subject to noise. Here, we introduce a supplement to the CMA-ES optimization algo-
rithm, named Adaptive Sampling CMA-ES (AS-CMA), which assigns sampling time
to candidates based on predicted sorting difficulty, aiming to achieve consistent preci-
sion. We compared AS-CMA to CMA-ES and Bayesian optimization using a range of
static sampling times in four simulated cost landscapes. AS-CMA converged on 98% of
all runs without adjustment to its tunable parameter, and converged 24-65% faster and
with 29-76% lower total cost than each landscape’s best CMA-ES static sampling time.
As compared to Bayesian optimization, AS-CMA converged more efficiently and reli-
ably in complex landscapes, while in simpler landscapes, AS-CMA was less efficient
but equally reliable. We deployed AS-CMA in an exoskeleton optimization experiment
and found the optimizer’s behavior was consistent with expectations. These results in-
dicate that AS-CMA can improve optimization efficiency in the presence of noise while
minimally affecting optimization setup complexity and tuning requirements.
Keywords
Covariance matrix adaptation evolution strategy (CMA-ES), exoskeleton optimization,
noisy optimization, evolution strategies, efficient optimization
1
Introduction
For robotic systems that operate in complex and variable contexts, such as autonomous
vehicles, dexterous manipulators, and collaborative robots, exclusively optimizing de-
sign parameters and control strategies in simulated environments can be insufficient
because these simulations often do not fully capture the intricacies of the real world
(Kang et al., 2019; Zhu et al., 2020; Zhang et al., 2019; Luo et al., 2024; Peng et al., 2025).
Alternatively, experimental optimization can be conducted directly with the physical
robotic systems in their real environments. This confers the advantage of removing the
need for the experimenter to parameterize details about the simulated environment,
which can save time and, by testing in the real world instead of using a model, can
lead to higher-quality optimization results. Experimental optimization techniques are
also advantageous because they can enable continuous online improvement when in-
tegrated into a robot that has already been deployed (Zhu et al., 2020; Slade et al., 2022).
©202X by the Massachusetts Institute of Technology
Evolutionary Computation x(x): xxx-xxx
This is the authors’ final accepted manuscript (post-peer-review, pre-publication). It has been accepted for publication
in Evolutionary Computation on January 12, 2026.
arXiv:2601.09594v1  [cs.NE]  14 Jan 2026


---

R. M. Martin and S. H. Collins
One example domain of where real-world robot optimization has been advanta-
geous is in optimization of exoskeletons that assist walking. Here, simulated optimiza-
tion is inadequate because the human-robot interaction is difficult to model accurately:
human response to robotic assistance is very difficult to predict (Handford and Srini-
vasan, 2018), people can respond differently to the same assistance (Grimmer et al.,
2019), and users’ proficiency varies with time (Poggensee and Collins, 2021). Strategies
for experimentally optimizing exoskeleton assistance range from hand-tuning, which
delivers moderate benefits (Ding et al., 2016; Malcolm et al., 2013), to the deployment
of algorithmic strategies known as human-in-the-loop optimization, which have pro-
duced significantly greater benefits in recent years (Ding et al., 2016; Slade et al., 2022;
Zhang et al., 2017). Human-in-the-loop optimization typically involves the selection
of exoskeleton timing and torque parameters while using human biomechanical mea-
surements such as energy cost, muscle activity, or kinematics as the objective function.
Although human-in-the-loop optimization has primarily been deployed in biomecha-
tronic research, it is expected to have similar applicability to the optimization of indus-
trial, medical, and transportation-related human-robot systems (Slade et al., 2024).
A challenge when conducting experimental optimization is the presence of noise
in the signal(s) of interest, which makes optimization time-consuming and less precise
(Arnold and Beyer, 2006, 2001). A simple yet useful model of noise is as follows: for
a given candidate xi, the influence of noise ϵ on measured cost fmeas(xi) relative to
the true cost ftrue(xi) is fmeas(xi) = ftrue(xi) + ϵ, where ϵ ∼N(0, σ). The effect of
noise can be reduced by sampling every condition many times and taking the mean
or median, or by running the optimization many times. However, these strategies can
be prohibitively time consuming in experimental optimization, where each measure-
ment can take minutes and optimization runs need to converge on the first attempt.
Instead, a realistic sampling time must be allocated to each candidate before or during
optimization. This problem has been recognized and explored in simulated optimiza-
tion, where methods like Optimal Computing Budget Allocation aim to allocate sam-
ples to alternatives with the highest expected value of information (Xiao and Lee, 2014;
Bartz-Beielstein et al., 2007). When allocating sample time, each condition can be time-
consuming and accurate, or fast and inaccurate; over an optimization run the former
strategy takes longer to converge but arrives at a better optimum, while the latter con-
verges faster but with poorer optimum quality (Aizawa and Wah, 1994). In real-world
experimental optimization, the balance between speed and accuracy is often made sim-
ply by choosing a single, moderate sample time and assessing every condition with the
same precision (Ding et al., 2018; Zhang et al., 2017). In this paper, when referring to the
amount of sampling budget allocated to a candidate, we use the phrase “sample time,”
which could mean either a continuous amount of time or a discrete amount of samples
taken of the same candidate. For the example case of exoskeleton optimization, sample
time refers to the amount of minutes that a single assistance condition would be tested
for as the participant approaches steady state. Sample time could also be referred to as
a discrete number of samples (e.g. a 30 second condition could also be measured as 10
breath samples at 3 seconds per breath); we use sample time in this paper to align with
common practice in biomechanics research, where treadmill walking trials are defined
by time.
Covariance matrix adaptation evolution strategy (CMA-ES) (Hansen et al., 2003)
is a stochastic evolutionary algorithm that seeks to minimize the black-box objective
function f : x ∈Rn →R. CMA-ES operates by sampling a generation of candidates
based on a covariance matrix, evaluating each candidate’s fitness (i.e. cost), selecting
2
Evolutionary Computation
Volume x, Number x


---

Improving CMA-ES in the presence of noise
the top performers, updating the covariance matrix accordingly, and then repeating the
process. CMA-ES is well suited for experimental robot optimization because it does
not require derivative information, and is robust in cost functions with noise, noncon-
vexity, parameter interaction, and multi-modality (Hansen, 2016; Groves and Branke,
2018; Kochenderfer, 2019). CMA-ES has applications in experimental robot optimiza-
tion, notably in exoskeleton assistance optimization. The use of CMA-ES in human-
in-the-loop optimization of ankle exoskeleton assistance improved the field’s largest
reduction of energy cost of walking from 14% to 24% (Zhang et al., 2017); subsequent
exoskeleton studies using CMA-ES have demonstrated the algorithm’s efficacy in high-
dimensional spaces (Franks et al., 2021), in multi-objective optimization (Lakmazaheri
et al., 2024), and outside the laboratory (Slade et al., 2022). Examples of experimen-
tal CMA-ES beyond exoskeleton optimization include optimization of robotic grasping
(Hu et al., 2019), robot movement control and path planning (Hill et al., 2020; Shafii
et al., 2015; Sharifzadeh et al., 2021), combustion feedback control (Hansen et al., 2008),
and obstacle detection (Bergener et al., 2001).
An alternative to CMA-ES is Bayesian optimization, which is a sample-efficient op-
timization method for expensive or noisy black-box functions. It builds a probabilistic
surrogate model of the cost landscape using kriging, continuously refines its predic-
tions and uncertainty estimates as new samples are made. These samples are chosen
using an acquisition function, which balances exploration of uncertain regions with
exploitation of areas likely to yield better performance (Forrester et al., 2008; Kochen-
derfer, 2019). Bayesian optimization has also demonstrated success in human-in-the-
loop exoskeleton optimization (Ding et al., 2018), and is believed to have an advantage
over CMA-ES in lower-dimensionality search spaces with approximately 20 or fewer
parameters (Kutulakos and Slade, 2024). However, the effects of sampling noise, local
minima frequency, and parameter interactions on the relative performance of these two
optimization algorithms are unclear.
Special variants of evolutionary algorithms have been proposed for use in envi-
ronments with high noise (Rakshit et al., 2017):
Explicit and implicit averaging (Di Pietro et al., 2004; Arnold and Beyer, 2003) use re-
sampling to achieve a predetermined threshold of precision. While explicit averaging
samples the same candidate multiple times and implicit averaging samples more candi-
dates per generation, both seek to reduce the amplitude of noise affecting the optimizer.
However, this approach can lead to redundant sampling, which is time-consuming and
can reduce efficiency.
Model fitting (Branke et al., 2001) and spatial averaging (Sano and Kita, 2002) both
seek to smooth the cost landscape over the parameter space using prior measurements.
These methods work by using previously sampled points to create a local model or
to create pseudo-samples to inform the cost of the candidate of interest. While these
strategies are beneficial because they enable the leveraging of prior knowledge, they
may perform poorly in sparsely sampled regions of the cost landscape.
Parameter adapting variants of CMA-ES (Nomura and Shibata, 2024; Nishida and
Akimoto, 2018) have recently been proposed; these algorithms modify the learning rate
or population size based on an estimate of the confidence in the update of the CMA-ES
distribution parameters. While these techniques demonstrate promising utility, they
do not address the challenge of determining how much sampling should be allocated
to each candidate.
Lastly, dynamic resampling techniques (Groves and Branke, 2018; Heidrich-Meisner
and Igel, 2009; Hansen et al., 2008; Schmidt et al., 2006) create an online estimate of
Evolutionary Computation
Volume x, Number x
3


---

R. M. Martin and S. H. Collins
confidence in the current candidates’ fitness rank order by sampling all candidates in
a generation, then allocating more samples to selected candidates. A strength of such
approaches is that the amount of sampling per candidate can be adjusted based on
previously-measured fitness values for the candidates of that generation. While this
within-generation sampling allocation is beneficial, these approaches do not specify
a method for adapting the per-generation sampling budget, instead opting to fix this
value before optimization begins. However, this may be limiting in scenarios where
it could be advantageous to sample one generation more than another, for example, if
that generation is in a more shallow part of the cost landscape where candidates will
have more similar costs. Additionally, sampling candidates multiple times to discern
the amount of additional samples (if any) that are required may lead to unnecessary
sampling. Lastly, these sampling strategies may result in “doubling back,” where can-
didates that have been previously evaluated are evaluated again. This could be unde-
sirable in situations where switching between candidates should be minimized. For
example, in dexterous robotic manipulation tasks, evaluating a new control strategy
may require physical reconfiguration of the workspace, reinitialization of sensor base-
lines, or regrasping of objects—each of which incurs substantial overhead (Luo et al.,
2024). This makes frequent switching between candidates inefficient and disruptive to
experimental throughput. In exoskeleton assistance optimization, it takes minutes for
a human’s cardiorespiratory system to reach steady-state every time exoskeleton assis-
tance changes (Selinger and Donelan, 2014). This means that each additional change in
assistance requires additional experiment time, as the participant needs time to come
to steady state again. While algorithms that aim to more efficiently allocate samples to
a generation of candidates by avoiding doubling back have been developed for parti-
cle swarm optimization (Bartz-Beielstein et al., 2007) and simulated annealing (Schutte
et al., 2024), work towards such aims with CMA-ES is limited.
Building on these approaches, our research goal was to develop a modification to
CMA-ES, called Adaptive Sampling CMA-ES (AS-CMA), to make experimental opti-
mization in the presence of noise faster, more efficient, and more reliable. AS-CMA
includes the following key features in support of these goals: First, AS-CMA enables
the use of basic prior knowledge about the sampling method and cost landscape that
could be acquired without doing an optimization run. This includes knowledge of
how the number of samples of a candidate affects that candidate’s noise level. Second,
AS-CMA does not re-measure candidates that have already been measured. Third, AS-
CMA does not rely on candidates that were sampled in much earlier iterations, which
maintains the advantage of CMA-ES being mostly agnostic to samples before the cur-
rent generation. This property is valuable when optimizing in time-varying contexts,
such as human-robot systems, where the human’s cost landscape may evolve as they
progress from novice to expert (Poggensee and Collins, 2021). Finally, AS-CMA allows
sampling time to vary across generations, enabling greater precision when it is needed,
and faster iteration when it is not.
The remainder of this paper is structured as follows: in Section 2, we describe
CMA-ES, our proposed AS-CMA method, and an alternative approach using Bayesian
optimization, then define our simulated optimization framework and outcome metrics.
Section 2 concludes by detailing a laboratory experiment where AS-CMA is used to
optimize ankle exoskeleton assistance with the objective of minimizing the energy cost
of walking. In Section 3, we assess how adaptive sampling affects the sorting stage
of CMA-ES, and evaluate the simulated optimization outcomes from CMA-ES, AS-
CMA, and Bayesian optimization by comparing the algorithms’ convergence speed,
4
Evolutionary Computation
Volume x, Number x


---

Improving CMA-ES in the presence of noise
efficiency, and reliability. We also give results from the laboratory exoskeleton exper-
iment by showing the movement of selected parameters and resultant costs over the
course of the experiment. Section 4 contextualizes our results by summarizing the ben-
efits and potential limitations of adaptive sampling, as well as considering the potential
implications of these findings on future real-world optimization applications. Finally,
Section 5 concludes the paper by summarizing our findings, suggesting future work,
and sharing a link to our open-source code repository.
2
Methods
2.1
CMA-ES
CMA-ES (Hansen, 2016) is a black-box evolutionary optimization algorithm that oper-
ates by iteratively selecting candidate points from a multivariate normal distribution,
evaluating them, and then updating that distribution based on the best-performing
candidates. Here, we separate the algorithm into four steps.
Candidate creation step. First, λ candidates are sampled from N (m, σ2C), where
mean m ∈Rn defines the center of the distribution, covariance matrix C ∈Rn×n
defines the shape of the distribution, and step size σ sets the spread of the distribution
from which candidates are drawn. Each candidate xi is found in generation g as:
xi ∼mg + σgN (0, Cg)
for i = 1, . . . , λ
(1)
λ is typically set to 4 + ⌊3 ln(n)⌋, where n is the dimensionality of the optimization
problem (Hansen, 2016).
Evaluation step. Each candidate xi is evaluated, which determines the fitness yi
of that candidate. An evaluation may involve a single sample or multiple samples that
are synthesized into a single value by averaging or fitting a model.
Selection step. After determining yi for every candidate, candidates are sorted
based on fitness, producing a sorted array xi:λ, where the subscript i:λ corresponds to
the i-th best candidate.
Update step. The multivariate normal distribution state variables m, σ, and C
are updated based on xi:λ. m is updated from ∆m from a weighted sum of the top µ
candidates:
∆m =
µ
X
i=1
wi(xi:λ −mg)
(2)
mg+1 = mg + ∆m
(3)
where µ is often set to ⌊λ/2⌋and weights w1 ≥w2 ≥· · · ≥wµ ≥0 sum to 1 (Hansen,
2016). This update shifts the mean towards high-performing candidates from the most
recent generation.
Updating step size σ involves first updating the conjugate evolution path pσ as
pσ,g+1 = (1 −cσ)pσ,g
+
q
cσ(2 −cσ)µeff(Cg)−1
2 mg+1 −mg
σg
(4)
where c−1
σ
≈n/3 and µeff = (Pµ
i=1 w2
i )−1. Then the step size σ is updated as
σg+1 = σg exp
 cσ
dσ
 ∥pσ,g+1∥
E∥N(0, I)∥−1

(5)
Evolutionary Computation
Volume x, Number x
5


---

R. M. Martin and S. H. Collins
t
r
u
e
 
c
o
s
t
measured cost, 
static samples
measured cost, 
adaptive samples
parameter value
excessive
precision
desired precision
inadequate 
precision
tlong
tlong
tshort
long sample times
because  δ23 is small
short sample time
because  δ13 is large
δ13
δ23
x1
x2 x3
1
2
3
tmed
tmed
tmed
Figure 1: Overview of sample allocation problem posed by noisy optimization and the
proposed solution in adaptive sampling. If all candidates are measured for a medium
amount of time (probability distribution for these measurements shown in green), ex-
cessive or inadequate sorting precision may result. If measurement time instead were
based on the difference between the candidate and its nearest-costing neighbor δ, an
appropriate amount of sample time (probability distribution for these measurements
shown in blue) could be allocated.
where dσ ≈1 is the damping parameter. This update, known as cumulative step length
adaptation, increases σ if ∆m points in a similar direction in multiple consecutive up-
dates, and decreases σ if ∆m is anti-correlated in consecutive updates.
Updating the covariance matrix begins with calculation of the evolution path pc as
pc,g+1 = (1 −cc)pc,g
+ hσ
q
cc(2 −cc)µeff
mg+1 −mg
σg
(6)
where c−1
c
≈n/4 and hσ is 1 if ||pσ|| ≲1.5√n, or otherwise 0. Then, C is updated as
Cg+1 = (1 + c1∆(hσ) −c1 −cµ)Cg + c1pcp⊺
c
+ cµ
µ
X
i=1
wi
xi:λ −mg
σg
xi:λ −mg
σg
⊺
(7)
where c1 ≈2/n2, cµ ≈µeff/n2, and ∆(hσ) = (1 −hσ)cc(2 −cc) ≤1. In essence, the
covariance matrix update results in the covariance matrix elongating in the approxi-
mate direction of the landscape’s gradient and contracting in directions orthogonal to
the gradient.
2.2
Adaptive Sampling Overview
AS-CMA is a systematic method for allocating sample time ti to candidates i = 1 . . . λ
chosen in the candidate creation step. The way sample time is allocated affects opti-
mization efficiency: more samples of a candidate improves its cost estimation accuracy,
but excessive sampling may waste time that would be better spent evaluating new can-
didates. If insufficient time is spent sampling the candidate, then its fitness is likely to
be over- or under-estimated, which may adversely affect optimization (Figure 1).
AS-CMA leverages the fact that the selection stage of CMA-ES uses the rank or-
dering of candidates, not the actual measured values, meaning the amount of noise a
candidate can tolerate is related to how distinct its fitness is. If a candidate’s i’s cost
difference to its most similar cost neighbor, δ(i)
nearest, is large, that candidate can tolerate
6
Evolutionary Computation
Volume x, Number x


---

Improving CMA-ES in the presence of noise
more noise and thus needs fewer samples. Conversely, if two candidates in a gen-
eration have similar fitness, they will need to be evaluated with a greater number of
samples to ensure proper sorting accuracy in the selection step (Figure 1). By allocat-
ing sample time based on δ(i)
nearest, AS-CMA seeks to achieve consistent signal-to-noise
ratio, where signal is δ(i)
nearest and noise is related to sample time. In practice, δ(i)
nearest is
not known before candidates are evaluated, so a proxy, ˆδ(i)
nearest, is needed. AS-CMA
estimates ˆδ(i)
nearest using the distance d(i)
nearest between candidate i and its nearest neighbor
(Figure 2), reasoning that candidates that are closer together will be more difficult to
sort. This distance is scaled by an estimate of the local slope, kavg, to get ˆδ(i)
nearest. This
scaling accounts for the fact that closely grouped candidates on a steep region of the
landscape will be easier to sort than if they were in a shallow region.
Knowing ˆδ(i)
nearest, we next determine how much noise that candidate can tolerate.
We denote this noise ϵi = E(ti), where ϵi is the magnitude of the standard deviation
of the error distribution (with a mean centered at 0) when sampling the candidate for
time ti with noise model E(t). We model noise as being a percentage of the true cost,
i.e. percent error, for consistency across different cost landscapes. The noise when
measuring candidate i affects the measured cost difference between the candidate and
its nearest neighbor. The noise in this inter-candidate difference is denoted σ(i)
nearest and
is proportional to ϵi. Together, ˆδ(i)
nearest and σ(i)
nearest parameterize the “estimated detected
difference” distribution, with a mean ˆδ(i)
nearest and standard deviation σ(i)
nearest. In this
distribution, the area above zero is equal to the likelihood of correctly sorting candidate
i and its nearest neighbor. Finally, we can choose ti to ensure that the signal-to-noise
ratio, β = ˆδ(i)
nearest/σ(i)
nearest, is large enough to achieve precise sorting, while also small
enough to prevent wasted samples.
We expected that AS-CMA would generally increase sampling time over an opti-
mization run because, as the optimizer approached a point of minima, neighbor dis-
tance d(i)
nearest and steepness kavg would decrease.
We hypothesized that this effect
would improve optimization by allowing for rapid evaluation of diverse candidates
early in optimization and precise evaluation of more promising and similar candidates
selected later in optimization. Furthermore, sample time selection can also change to
match the landscape’s local characteristics without requiring any metaparameter ad-
justments. For example, if the optimizer moved from a shallow to a steep region of
the cost landscape, d(i)
nearest and kavg would increase, decreasing sample time so that the
optimizer can quickly move down the gradient.
2.3
Adaptive Sampling Implementation
Inputs and Initialization. Following CMA-ES initialization, AS-CMA requires initial-
ization of three additional state variables, dmax, kavg, and yavg, which are used for
sample time calculations in every generation and updated as new measurements are
made. These variables are initialized for the first CMA-ES generation using four val-
ues: the maximum and minimum allowable candidate values in the search space xmax
and xmin (which are already defined in CMA-ES initialization), and user-input esti-
mates of the maximum and minimum costs that could be measured in the search space
ˆymax and ˆymin. A high level of accuracy in estimating ˆymax and ˆymin is not necessary
for the success of AS-CMA, as the updates done to the state variables after the first
generation will use measured values instead of ˆymax and ˆymin, which will allow for the
algorithm to adapt to the shape of the local region of search.
Evolutionary Computation
Volume x, Number x
7


---

R. M. Martin and S. H. Collins
desired precision
Generation
of candidates
 [x1, ..., xλ]
Sample 
times
[t1, ..., tλ]
di,n
Nearest neighbor distance 
as a proxy for cost diﬀerence
di,n
parameter value
true
cost
target
noise
noise
δi,n ?
xi
xn
?
?
(t)
Estimate target noise level 
that achieves desired precision
neighbor diﬀerence
Select sample time using 
target noise level
sample time
εi
di,n
εi
εi = f(di,n, kavg, yavg, β)
nearest
neighbor
candidate i
εi
ti
AS-CMA
for i in {1, ..., λ}, do:
Local landscape model [kavg yavg], precision β
Sample time-noise model 
(t)
Figure 2: Summary of how AS-CMA determines sample time. For each candidate i,
the estimated cost difference to its nearest neighbor δ(i)
nearest is unknown prior to sam-
pling, so AS-CMA uses the nearest neighboring parameter’s distance d(i)
nearest instead
(Algorithm 1, line 9). Using d(i)
nearest, the target noise level ϵi is found by using an ap-
proximation of the local cost landscape (kavg and yavg) such that the sorting precision
of the candidate and its nearest neighbor should achieve the desired precision β. (Al-
gorithm 1, line 10). Using ϵi, sample time ti can be found by inverting noise model E(t)
(Algorithm 1, line 11).
The maximum possible candidate separation, dmax, is held constant throughout
optimization, and is found as the 2-norm distance between xmax and xmin:
dmax = ∥xmax −xmin∥2
(8)
The average cost of the local region of search, yavg, is initialized by averaging ˆymax
and ˆymin as
yavg = ˆymax + ˆymin
2
(9)
The distance-difference relationship of the local region of search, kavg, will be used to
give an approximation of how different two candidates’ costs are given their distance
apart. kavg is initialized before the first generation using ˆymax and ˆymin, assuming that
the distance between the largest and smallest possible values in the cost landscape is
separated by half of the maximum possible distance:
kavg = ˆymax −ˆymin
0.5 · dmax
(10)
In addition to ˆymax and ˆymin, two more inputs are required before AS-CMA can
begin. These are β, which is the desired signal-to-noise ratio when sorting candidates,
and E(t), which is the function mapping sample time to the magnitude of the standard
deviation of the expected error distribution with sample time t. The use of β = 1.3
is recommended, as it gives empirically strong performance across a range of differ-
ent cost landscapes with varying dimensionality. If β were increased, AS-CMA would
favor longer sample times, which would allow for a higher-quality solution by the
conclusion of optimization at the cost of taking more time to converge. The opposite
outcome would occur if β were made smaller. E(t) could be a continuous function,
such as a decreasing exponential function or a piecewise function interpolated from
experimental data.
8
Evolutionary Computation
Volume x, Number x


---

Improving CMA-ES in the presence of noise
Assignment of sample time. The primary function of AS-CMA is to select an
appropriate amount of sampling time for each candidate in a generation. This occurs
after the candidate creation step and before the evaluation step. After λ candidates are
chosen as in Eq. 1, the normalized distance from candidate i to its nearest neighbor
d(i)
nearestis calculated as
d(i)
nearest =
min
1≤j≤λ,j̸=i
[∥xi −xj∥2]
dmax

(11)
Knowing d(i)
nearest, the estimated cost difference between candidate i and its nearest
neighbor, ˆδ(i)
nearest, is found as
ˆδ(i)
nearest = kavg · d(i)
nearest
(12)
Using this estimate of ˆδ(i)
nearest, the amount of acceptable noise can be calculated to
achieve the desired signal-to-noise ratio. To estimate the magnitude of measurement
noise, we temporarily assume that candidate i and its nearest neighbor’s costs are equal
to the average cost of the local region of search yavg, and that these two measurements
are subject to the same amount of noise, ϵi (in units of percent). Then, the standard
deviation of the measured costs for the candidate and its nearest neighbor, σi and σn,
are calculated as
σi = σn = yavg · ϵi
(13)
σi and σn are directly related to the standard deviation of the measured difference
between candidates σ(i)
nearest as (Branke and Schmidt, 2003):
σ(i)
nearest =
q
σ2
i + σ2n
(14)
Combining equations 13 and 14 gives the standard deviation of the measured dif-
ference between the candidates σ(i)
nearest as a function of each candidate’s measurement
noise:
σ(i)
nearest =
√
2 · yavg · ϵi
(15)
In essence, σ(i)
nearest is the noise involved in the sorting task between the candidate
and its nearest neighbor. For a candidate with a larger estimated cost difference be-
tween itself and its nearest neighbor, ˆδ(i)
nearest, a larger value of σ(i)
nearest is acceptable. Con-
versely, a candidate with a very similar cost to its neighbor, i.e. a small ˆδ(i)
nearest, will
require greater precision in its measurement, meaning a smaller σ(i)
nearest is needed.
The desired signal-to-noise ratio metaparameter is found as β = ˆδ(i)
nearest/σ(i)
nearest.
Substituting for σ(i)
nearest using equation 15 and for ˆδ(i)
nearest using equation 12, then solving
for ϵi gives:
ϵi = kavg · d(i)
nearest
√
2 · β · yavg
(16)
Equation 16 summarizes the decision made by AS-CMA. That is, by using knowl-
edge of the local cost landscape (kavg and yavg), AS-CMA identifies the maximum
amount of noise ϵi that can be tolerated while still allowing correct sorting of a neighbor
of distance d(i)
nearest with precision parameterized by β.
Evolutionary Computation
Volume x, Number x
9


---

R. M. Martin and S. H. Collins
Algorithm 1 Adaptive Sampling CMA-ES
1: input AS-CMA Parameters: ˆymax, ˆymin, β, E(t)
2: initialize: dmax, yavg kavg per eq. 8-10
3: while not terminated do
4:
▷CMA-ES: Candidate creation
◁
5:
for i in {1, . . . , λ} do
6:
xi ∼mg + σgN (0, Cg)
7:
▷AS-CMA: Determine sample time
◁
8:
for i in {1, . . . , λ} do
9:
d(i)
nearest = min1≤j≤λ,j̸=i

[∥xi−xj∥2]
dmax

10:
ϵi ←kavg·d(i)
nearest
√
2·β·yavg
11:
ti ←arg min
t
|E(t) −ϵi|
12:
▷CMA-ES: Evaluation, selection, update
◁
13:
for i in {1, . . . , λ} do
14:
yi ←fmeas(xi, ti)
15:
xi:λ ←sort(x, y)
16:
Update m, σ, C per eq. 2-7
17:
▷AS-CMA: Update
◁
18:
yavg ←1
λ
Pλ
i=1 yi
19:
dy = [(yi −yj)]1≤i,j≤λ
20:
dx = [∥xi −xj∥2]1≤i,j≤λ
21:
kavg = arg min
k
∥dy −kdx∥2
2
After finding ϵi, the sample time ti can be found by inverting the model mapping
measurement time to measurement noise E(t) = ϵ. This sample time calculation pro-
cess is repeated for all candidates i = 1, . . . , λ in the generation. Then, candidates x1:λ
are evaluated for time t1:λ to identify costs y1:λ. Then the CMA-ES selection and update
steps occur.
Update of local cost landscape estimation. After the CMA-ES update step, AS-
CMA state variables yavg and kavg are updated to inform cost difference estimation in
the next generation. Updating yavg is trivial:
yavg = 1
λ
λ
X
i=1
yi
(17)
Updating kavg requires fitting a distance-difference linear model to data from the cur-
rent generation.
First, vectors made up of the pairwise candidate cost differences
dy = [(yi −yj)]1≤i,j≤λ and parameter distances dx = [∥xi −xj∥2]1≤i,j≤λ are calculated.
Then, the cost difference-parameter distance relationship between each candidate and
each of its neighbors is fit using least squares as
kavg = arg min
k
∥dy −kdx∥2
2
(18)
After yavg and kavg have been updated, the next generation can begin with the candi-
date creation step.
10
Evolutionary Computation
Volume x, Number x


---

Improving CMA-ES in the presence of noise
AS-CMA maintains the same order of computational complexity as CMA-ES. The
main additional cost arises from calculating pairwise candidate distances within each
generation, which scales as O(λ2). Updates to kavg and yavg involve simple vector op-
erations and a least-squares fit, which scale linearly with λ and the problem dimension
n. A summary of AS-CMA in the context of CMA-ES is given in Algorithm 1.
2.4
Evaluation in Simulation
We compared CMA-ES with various static sample times to AS-CMA in four cost land-
scapes with features that are relevant to a range of optimization problems. The number
and types of landscapes and the variety of noise levels were chosen to align with simi-
lar studies of evolutionary algorithms for noisy optimization (Groves and Branke, 2018;
Kutulakos and Slade, 2024; Hansen et al., 2008). The tested landscapes were:
1. A 4-dimensional empirical approximation of the metabolic cost landscape of an-
kle exoskeleton assistance (Zhang et al., 2017), chosen to allow qualitative com-
parisons to be made between simulated and experimental data. We refer to this
landscape as Ankle.
2. 4-dimensional generalized Rosenbrock function (Rosenbrock, 1960), chosen to as-
sess performance in scenarios with interaction between variables.
3. 4-dimensional Levy function (Laguna and Marti, 2005), chosen to evaluate the ef-
fect of many local minima.
4. 20-dimensional Sphere function (Dixon, 1978), chosen to test how algorithmic per-
formance scales with problem dimension (e.g. a 22-dimensional exoskeleton opti-
mization problem given in Franks et al. (2021)).
Full equations for these functions are given in Table 1, where n = 4 for Rosenbrock,
Levy, and Ankle; n = 20 for Sphere. We selected n = 4 for three of these functions be-
cause this problem dimensionality represents a threshold beyond which simpler meth-
ods (e.g. grid or random search) are less effective for experimental optimization, and
optimization algorithms become increasingly necessary.
While the Rosenbrock, Levy, and Sphere functions typically have a minimum of 0
(Rosenbrock, 1960; Dixon, 1978; Laguna and Marti, 2005), we added 100, 10, and 0.67
to these functions so that multiplicative noise would continue to have an effect even as
the optimizer approached the minima. 0.67 was chosen for the Sphere function so that
its minimum would be of similar magnitude to the Ankles minimum; 100 and 10 were
selected for Rosenbrock and Levy to give optimization runs a realistic chance to reach
the fine convergence threshold in the presence of the noise we applied. In fAnkle, x1,
x2,x3, and x4 represent the exoskeleton peak torque, peak time, rise time, and fall time,
respectively, which are described by Zhang et al. (2017).
During optimization, noise was added based on the selected measurement time
ti (Figure 3), representing how during actual experiments, the noise from a mea-
surement is dependent on the time allocated to that measurement. For a given can-
didate, the true fitness was first calculated (Table 1), then noise was introduced as
ynoisy = ytrue·(1+noise), where noise is a random sample from N(0, ϵi), and ϵi = E(ti).
We use multiplicative noise to be consistent with real metabolic data from exoskele-
ton optimization, where the amount of noise present in energy cost measurements in-
creases with increasing energy cost. We used an error model E(t) calculated from data
collected in a previous study (Zhang et al., 2017), which consisted of 88 total trials. For
Evolutionary Computation
Volume x, Number x
11


---

R. M. Martin and S. H. Collins
sample time t
sample 
noise ε
parameters 
[x1 ... xN]
CMA-ES
random noise based on
time-noise relationship
true 
cost
noisy 
cost
new parameters
cost landscape
x1
x2
sample time
AS-CMA
Figure 3: Representation of numerical simulation framework. Given a set of candidate
parameters, the simulation first determines the true cost (using a ground-truth cost
landscape) and the desired sample time (using AS-CMA, which is shown, or a fixed
sample time, not shown). Then, noise is introduced to the true cost based on the chosen
sample time, producing the noisy cost. This noisy cost is returned to CMA-ES, which
then generates new candidates to assess, and AS-CMA, for updating of kavg and yavg.
this model, percent error for a given sample time was calculated by comparing the es-
timated metabolic cost for that sample time versus the cost estimated using the entire 6
minute trial. We chose minimum and maximum allowable sample times for simulated
optimization of 0.5 and 5.5 minutes, which corresponded to error standard deviations
of 34.2% and 0.4%. The minimum sampling time was based on the requirement that
human users of exoskeleton assistance require approximately 30 seconds to adapt to
assistance; the maximum sampling time was selected based on the time that is consid-
ered sufficient to allow a human to come to steady state Slade et al. (2022). Finally, an
additional 3% of baseline noise was added to the noise magnitude to reflect that even a
full 6 minute trial is likely not perfectly accurate relative to an even longer trial, where
other biomechanical changes such as gait strategy and neuromuscular adaptation could
stabilize.
For each test function, N = 100 optimization runs were completed for each static
sampling time and AS-CMA. Throughout optimization, the amount of simulated ex-
periment time was tracked based on the time allocated to each sample, which allowed
for optimization outcomes to be framed in terms of real-world experiment time. For
all runs, we used the typical CMA-ES framework and parameter values described by
Hansen (2016) and deployed in the cmaes library (Nomura and Shibata, 2024), with
the exception that the current generation’s mean parameter value was inserted as the
final candidate of each generation, reflecting established practice in human-in-the-loop
optimization (Zhang et al., 2017; Slade et al., 2022). Initialization for each optimiza-
tion run was chosen from a random uniform distribution over the space for all cost
Table 1: Ground-truth test functions used for simulated optimization.
Function
Bounds
fRosenbrock(x) = 100 + Pn−1
i=1
h
100
 xi+1 −x2
i
2 + (1 −xi)2i
xi ∈[−5.12, 5.12] for i = 1, . . . , n
f20DSphere(x) = 0.67 + Pn
i=1 x2
i
xi ∈[0, 1] for i = 1, . . . , n
fLevy(x) = sin2(πw1) + Pn−1
i=1 (wi −1)2 
1 + 10 sin2(πwi + 1)

+(wn −1)2 
1 + sin2(2πwn)

+ 10, where wi = 1 + xi−1
4
for i = 1, . . . , n
xi ∈[−10, 10] for i = 1, . . . , n
fAnkle(x) = 1 + 0.95 (e−x1 −1) + (x2 −1)2 + 0.1(x3 −0.2)2 + x2
4
x1 ∈[0, 1], x2 ∈[0.1, 0.55],
x3 ∈[0.1, 0.4], x4 ∈[0.05, 0.2]
12
Evolutionary Computation
Volume x, Number x


---

Improving CMA-ES in the presence of noise
landscapes except Ankle, which was started at the same, moderate-cost initial value
to reflect real-world exoskeleton optimization methodology (Poggensee and Collins,
2021). Initialization was kept consistent between run numbers (i.e. the nth run of each
sampling strategy started at the same point). All parameter values were scaled to be
between 0 and 1 and the initial step size was set to σ = 0.3 as recommended by Hansen
(2016). In AS-CMA runs, we set ˆymin to 0.6 for the 20D Sphere and Ankle test cases, and
to 0 for Rosenbrock and Levy. For ˆymax, we used 1.3 for 20D Sphere and Ankle, 1000
for Rosenbrock, and 250 for Levy. These values were chosen to be in the appropriate
range but intentionally imprecise relative to the ground-truth cost functions, reflect-
ing how an experimenter might provide imperfect AS-CMA settings before running
optimization.
2.5
Comparison with KL-KG CMA-ES
To evaluate AS-CMA’s performance versus dynamic resampling techniques, we con-
ducted optimization using the method proposed in Groves and Branke (2018), which
we will refer to as Kullback Leibler Knowledge Gradient (KL-KG) CMA-ES. This
method uses the KG method to minimize the KL divergence between successive CMA-
ES sampling distributions, thereby prioritizing candidate evaluations expected to yield
the greatest information gain about the optimal region. KL-KG CMA-ES begins by
sampling each candidate n0 times to estimate initial fitness values and compute the
CMA-ES distribution (m, Σ) at the start of each generation. It then allocates additional
samples to selected candidates until the generation’s total sampling budget Ntotal is
exhausted (the total sampling budget is referred to as N in the original manuscript,
but we will use Ntotal here for clarity). These candidates are selected based on their
expected contribution to improving the CMA-ES distribution: for each candidate ai,
KL-KG estimates the probability Pi that an additional sample will change the current
elite set Iµ
t based on the candidate’s current estimated fitness Si and the noise model
σ. This noise model must be defined before the start of optimization (which is also a
requirement for AS-CMA). The algorithm then computes the corresponding hypothet-
ical update to the CMA-ES parameters (mi, Σi). The value of sampling each candidate
is then quantified as Vi = Pi DKL
 N(mi, Σi) ∥N(m, Σ)

, where DKL(·∥·) denotes the
KL divergence between the updated and current CMA-ES distributions. The candidate
with the highest Vi is sampled next.
For our tests, we conducted N = 100 optimization runs for each of the four land-
scapes. As in the CMA-ES tests, these 100 runs were performed for each static duration
to provide KL-KG CMA-ES with the best opportunity to demonstrate its strongest per-
formance. We implemented the optimization and candidate selection procedures de-
scribed in Groves and Branke (2018) and empirically tuned the initial number of sam-
ples per candidate n0 and the total sampling budget per generation Ntotal, resulting in
n0 = 1 and Ntotal = 20.
2.6
Comparison with Bayesian Optimization
Static sampling Bayesian optimization was tested to identify comparative strengths and
weaknesses between it and AS-CMA during noisy optimization. N = 100 Bayesian
optimization runs were completed for each static sample time for the Ankle and 20D
Sphere landscapes, and N = 50 runs were completed for the Rosenbrock and Levy
landscapes due to computing cluster time limitations during the surrogate model fit-
ting step. Bayesian optimization (Nogueira, 2014) settings were chosen to align with
those found most successful by Kutulakos and Slade (2024) to enable comparison with
Evolutionary Computation
Volume x, Number x
13


---

R. M. Martin and S. H. Collins
this work. The Gaussian process, which is used to model the cost landscape with
mean µ(x) and uncertainty σ(x) as successive candidates are assessed, was modeled
using a Matern kernel and a noise model assuming constant-variance (homoscedastic)
noise across the cost landscape. Unlike in the AS-CMA and KL-KG CMA-ES tests, the
Bayesian optimizer did not utilize the known multiplicative noise model, which may
have put the Bayesian optimizer at a disadvantage when comparing the algorithms’
performance. The acquisition function, which selects the points in the landscape to
evaluate, sought to minimize the lower confidence bound, i.e. arg max
x
(µ(x) −κσ(x))
(Srinivas et al., 2009). The exploration constant κ, which defines the optimizer’s choice
to explore novel regions of the cost landscape versus continuing sampling in promising
regions, was kept at the optimizer package’s value of 2.6 (Nogueira, 2014), which corre-
sponds approximately to the 99% confidence interval of a standard normal distribution.
κ was decayed as κ ←0.93 · κ after every sample to create a gradual shift from explo-
ration to exploitation as optimization progressed. The true cost of the best posterior
mean derived from noisy optimization was used to compute Bayesian optimization-
estimated optimum at each optimization timestep.
2.7
Analysis
To evaluate how sampling strategies influence the accuracy of the CMA-ES sorting step,
we used Spearman’s rank correlation coefficient (Spearman’s ρ) (Spearman, 1904). This
measure was chosen because it quantifies the strength and direction of the relationship
between two ranked variables, thereby reflecting how closely noisy estimated costs’
ordering align with the ground truth ordering. A ρ value of 1 corresponds to perfect
ordering, while 0 indicates no relationship between the noisy and true orders. Values
of ρ closer to 1 are preferred, as a correctly ranked set of candidates should guide the
optimizer toward a minimum. However, a ρ of exactly 1 is not essential, as CMA-
ES’s population-based iterations allow it to tolerate some noise, and achieving perfect
ranking accuracy would likely require prolonged measurements for each candidate.
Spearman’s ρ was calculated for the λ candidates in each generation, then averaged
across all 100 runs at each time point for each sampling strategy.
To assess convergence during the optimization run, we first defined the true min-
imum y∗as y∗= ftrue(x∗), where x∗is the value of the parameters that minimize the
ground truth cost landscape ftrue. At each generation g in an optimization run, the true
cost of the estimated optimum is defined as ˆy∗= ftrue(ˆx∗), where ˆx∗is the CMA-ES
mean value parameter value mg. We considered both “coarse” and “fine” convergence
thresholds, which is the point where the ˆy∗achieved and stayed within 20% and 5% of
the true minimum y∗for the remainder of the run. The 20% threshold was chosen to re-
flect a minimum viable outcome in human-in-the-loop exoskeleton optimization, based
on the observation that generic assistance often achieves approximately 80% of the ben-
efit of optimized assistance (Poggensee and Collins, 2021), suggesting that surpassing
this level indicates a meaningful improvement. The 5% threshold was selected as a
threshold representing practical convergence, where further optimization may yield
diminishing returns, particularly given that this value is comparable to the noise floor
of metabolic cost measurements (Zhang et al., 2017).
For each optimization run, we evaluated the two convergence thresholds using
three metrics:
1. Time to convergence: The time for ˆy∗to get to and stay within the coarse or fine
threshold of the true minimum value. This metric represents the need to minimize
14
Evolutionary Computation
Volume x, Number x


---

Improving CMA-ES in the presence of noise
the time burden of optimization. In this paper, time refers to simulated experiment
time, not compute time.
2. Cumulative cost to convergence: The total cost of all tested conditions required to
reach convergence. This metric represents the need to minimize the total cost bur-
den of optimization. This metric was motivated by exoskeleton optimization - dur-
ing optimization, we would like to minimize the total amount of metabolic energy
the participant spends on walking across all conditions. Cumulative cost to con-
vergence would allow us to discriminate between two optimization strategies that
achieve a threshold at the same time, but have different energetic expenditures
across the course of optimization.
3. Convergence reliability: The percentage of runs that achieve convergence. This met-
ric illustrates the tradeoff between rapid convergence and reliable convergence.
This metric represents the need to minimize the rerun burden, or the likelihood that
an optimization run will not find a quality solution on its first run and will need to
be run again.
For runs that did not converge, we assigned a time to convergence equal to the end
time of optimization, and a cumulative cost to convergence equal to the sum of the true
costs of all conditions tested. We chose not to enforce any additional penalties on these
metrics for non-converging runs because non-convergence would be made evident by
the convergence reliability metric.
To compare static and adaptive sampling approaches, a determination of the single
best static sampling time for CMA-ES and Bayesian optimization for each cost land-
scape was necessary. The best static sampling time was determined by quantifying
each static run’s performance in each of the six metrics, normalizing those performance
values to each of the six performance scores assigned to AS-CMA, and then summing
across the six scores. Any static sampling time that did not achieve fine convergence in
at least 90% of runs was excluded from consideration for best static time. Comparison
between convergence time and convergence cost was made using a two-tailed unpaired
t-test; all tests used a significance level of p = 0.05.
2.8
Laboratory Pilot Exoskeleton Optimization
To qualitatively validate the results found in the simulated optimization tests, we con-
ducted an exoskeleton optimization experiment with N = 1 participant (male, 26
years, 172 cm, 62 kg) using a bilateral tethered ankle exoskeleton (Poggensee and
Collins, 2021), with metabolic cost as an objective function (CPET, COSMED). Opti-
mization was conducted following the human-in-the-loop CMA-ES optimization pro-
tocol (Poggensee and Collins, 2021; Zhang et al., 2017), with one modification: instead
of using a fixed 2 minute sample time, measurement time for each condition was cho-
sen using AS-CMA from the range of 0.5 to 5.5 minutes. After optimization, the energy
cost of every mean candidate was evaluated for 3 minutes twice in a double reversal
(ABCCBA) format, and normalized to the energy cost of walking with the exoskeleton
applying zero torque. The progression of the mean parameter values and the cost of
the mean were used to assess if optimization would approach the expected optimum
identified from previous ankle exoskeleton experiments. We expected the optimizer to
identify that high peak torque at a late peak time was optimal, and that optimal assis-
tance would achieve approximately a 39% reduction in energy cost of walking relative
to walking with the exoskeleton turned off (Poggensee and Collins, 2021). All experi-
mental protocols were approved by Stanford University IRB (IRB-48749).
Evolutionary Computation
Volume x, Number x
15


---

R. M. Martin and S. H. Collins
Figure 4: Average (±1 standard deviation) selected condition time by AS-CMA.
3
Results
3.1
AS-CMA selection of sample time
AS-CMA selected short sample times at the start of optimization runs and generally
increased the condition sample time as the run progressed (Figure 4). This trend was
likely a consequence of the optimizer approaching shallower parts of the cost land-
scape, where candidates were more similar and therefore more difficult to sort. The
chosen sample times varied with cost landscape, demonstrating how AS-CMA adapts
to different optimization problems.
3.2
Sorting accuracy
Over the course of optimization, sorting accuracy generally decreased for all sampling
strategies as the optimizer moved towards shallower regions of the cost landscape (Fig-
ure 5). AS-CMA had favorable accuracy throughout optimization, starting with ρ be-
tween 0.87 and 0.93, and maintaining this accuracy throughout the optimization run
(Ankle and 20D Sphere) or losing accuracy at the end of optimization (Rosenbrock and
Levy). For all test landscapes, average sorting accuracy stayed high further into the op-
timization run than any of the static durations, indicating the selected sample times for
candidates were long enough to achieve appropriate sorting in the CMA-ES selection
step. Sorting accuracy remained high throughout the optimization for the Ankle and
20D Sphere functions, while in Rosenbrock and Levy functions exhibited a decline near
the end of the run. This falloff is likely due to the optimizer reaching very shallow parts
of the cost landscape, where candidates’ cost differences were very small relative to the
noise. We expect that, had optimization been continued for long enough, AS-CMA
would have reached this accuracy falloff point in all of the cost landscapes as it honed
in on a minimum point. At that point, even the small amount of error introduced by
the longest allowable sample time would make sorting these similar-costing candidates
increasingly difficult, resulting in decreased sorting accuracy. For static time sampling,
ρ correlated with sample time: the longer the sampling time, the greater the starting
accuracy, and the longer this accuracy was sustained. AS-CMA had the highest ρ for
all four landscapes when averaged across all runs and all time points. The point where
accuracy began to decline was later for AS-CMA than for all static times, this falloff is
likely due to the selected sample time approached the maximum allowable sampling
time. The favorable sorting accuracy of AS-CMA in all stages of optimization suggests
the algorithm’s gradual increase in selected sampling times (Figure 4) contributed to
16
Evolutionary Computation
Volume x, Number x


---

Improving CMA-ES in the presence of noise
Figure 5: Generation sorting accuracy (Spearman’s ρ) over optimization runs. Triangles
denote the average across all optimization time points for that landscape.
the sustained high level of sorting accuracy, ultimately making the optimizer more ef-
ficient.
3.3
Cost of estimated optimum over time
For all sample times, the true cost of the CMA-ES-estimated optimum asymptotically
decreased over time (Figure 6); the rate of this decrease and the value of the asymptote
varied with sample time. For short static sample times, cost generally decreased rapidly
at the start of optimization, but approached an asymptote that was distant from the
true minimum. For longer static sample times, the rate of cost decrease was slower,
but functions approached a minimum value that was closer to the global minimum.
AS-CMA combined these traits: it quickly reduced cost at the start of optimization
(although not as fast as the shortest sample times), yet, at the end of optimization had
still found the lowest-costing estimated optimum for all four cost landscapes.
3.4
Convergence reliability
Across 100 runs in each of the four cost landscapes, AS-CMA achieved coarse conver-
gence in all 400 runs, and fine convergence in 393 runs. For static sample times, longer
times more reliably reached fine convergence, while the shortest sample times often
did not achieve fine convergence (Figure 7, first row). Nearly all sample times reliably
attained coarse convergence (Figure 6). While average cost trajectories for shorter sam-
pling durations may appear to cross the fine convergence threshold earlier (Figure 6),
Evolutionary Computation
Volume x, Number x
17


---

R. M. Martin and S. H. Collins
Figure 6: True cost of estimated optimum of CMA-ES runs using either static (colored)
or adaptive (black) sampling. Lines represent the average over N = 100 runs for each
sampling strategy. The higher and lower dashed lines indicate the coarse and fine con-
vergence thresholds. Vertical axes are normalized to the cost of the point where opti-
mization was initialized.
many individual runs fail to remain below the threshold due to high variability in the
CMA-ES mean, which results in fewer short-duration runs satisfying the convergence
criterion (Figure 7, first row), and therefore larger costs and times to convergence (Fig-
ure 7, second and third rows). In contrast, longer sampling times produce more stable
cost estimates, allowing a higher proportion of runs to meet and maintain fine conver-
gence.
3.5
Static sample time performance
The overall performance of static CMA-ES sample times formed a Pareto frontier,
where shorter sample times achieved coarse objectives, but displayed poor consistency
in achieving fine objectives, while long sample times reached both thresholds more
slowly (Figure 6). The shortest sample times often did not have 90% of runs achieve
the fine convergence threshold, meaning those sample times were not considered for
best static sample time. Moderate-length sample times returned favorable results in
both coarse and fine objectives, although notably, the time of the best static sample
time varied depending on the cost landscape. The best CMA-ES sample time for Ankle,
Rosenbrock, Levy, and 20D Sphere was 4, 3, 2, and 3.5 minutes, respectively. Percent-
age comparisons between these best static sampling methods and AS-CMA across the
18
Evolutionary Computation
Volume x, Number x


---

Improving CMA-ES in the presence of noise
Figure 7: Performance metrics for various static CMA-ES and AS-CMA optimization
runs. Row 1: Convergence rate. Static sampling strategies that did not achieve fine
convergence on 90% or more runs (gray dashed line) are indicated in the next two rows
with white fill colors. Row 2: Convergence time. Row 3: Convergence costs. Values in
the second and third rows are normalized to AS-CMA, where smaller values indicate
better performance. Whiskers for the second and third rows represent one standard
deviation.
different convergence metrics are given in the Appendix.
3.6
Time to convergence
For all tested cost landscapes, AS-CMA was able to achieve coarse and fine convergence
more quickly than all static sampling times (Figure 7, second row). As compared to
this best static sample time for the four landscapes, AS-CMA was 24 to 65% faster at
achieving fine convergence (p < 0.05 for Ankle, Rosenbrock, and 20D Sphere, p =
0.14 for Levy) and 32 to 67% faster at achieving coarse convergence (p < 0.05 for all
landscapes). AS-CMA seemed to perform much better than CMA-ES in the Ankle and
Rosenbrock landscapes, and closer to, but still better than, the best static sampling time
in Levy and 20D Sphere. The standard deviation of the time to convergence for AS-
CMA was also notably smaller than that of static times, suggesting a more consistent
overall performance by the adaptive sampling approach.
Evolutionary Computation
Volume x, Number x
19


---

R. M. Martin and S. H. Collins
CMA-ES
Figure 8: True cost of estimated optimum over Bayesian optimization comparison ex-
periment (N = 100 runs for all except Rosenbrock and Levy static Bayesian optimiza-
tion runs, which were N = 50). The best CMA-ES static sample time (gray line) was 4,
3, 2, and 3.5 minutes for Ankle, Rosenbrock, Levy, and 20D Sphere, respectively. The
higher and lower dashed lines indicate the coarse and fine convergence thresholds.
The vertical axes are normalized to the cost of the AS-CMA and CMA-ES optimization
starting points, which were the same across sampling strategies.
3.7
Cumulative cost to convergence
Short sample times had favorable costs to coarse convergence, but poor costs to fine
convergence, while longer times had higher relative costs to coarse convergence and
lower costs to fine convergence. When the sampling strategy converged quickly, it
also did so with lower cumulative cost, and vice versa (Figure 7, third row). This is
explained by the plot of mean cost over time (Figure 6), which indicates that the shape
of the cost over time is approximately an exponential decay shape across all sampling
strategies. As compared to the best static sampling time on each landscape, AS-CMA
converged to the fine threshold 29 to 76% faster, and to the coarse threshold 36 to 76%
faster (p < 0.05 for all landscapes and thresholds).
3.8
Comparison to KL-KG CMA-ES
Static sampling KL-KG CMA-ES was similarly affected by sample time as CMA-ES:
shorter measurement times resulted in fast convergence to poor-quality solutions,
while longer measurement times caused slower convergence to higher-quality solu-
20
Evolutionary Computation
Volume x, Number x


---

Improving CMA-ES in the presence of noise
CMA-ES
Figure 9: Performance metrics for various static sampling times Bayesian optimization
(colors), the best landscape-specific CMA-ES static sampling time (gray), and AS-CMA
optimization (black) runs. From left to right, the best static sampling times for CMA-
ES are 4, 3, 2, and 3.5 minutes. Row 1: Convergence reliability. The gray dashed line
represents the threshold fine convergence rate of 90%; sampling strategies that did not
achieve this are filled with white in the second and third rows. Row 2: Convergence
time. Row 3: Convergence costs. Values in the second and third rows are normalized to
AS-CMA, where smaller values indicate better performance. Whiskers for the second
and third rows represent one standard deviation.
tions (Figure A2). The KL-KG approach to sampling did deliver improvements over
CMA-ES, although not in all landscapes. Specifically, KL-KG was clearly superior to
CMA-ES in the 20D Sphere landscape, where many of its sampling strategies converged
faster and more reliably than the single best static CMA-ES sampling strategy (Figure
A3). In the other landscapes, the benefit of KL-KG sampling over typical CMA-ES was
less apparent, delivering marginal or no benefits to convergence rate, time, and cost.
Versus AS-CMA, these strengths and weaknesses of KL-KG sampling were similarly
demonstrated. In the 20D sphere landscape, the best KL-KG static duration (3 mins)
achieved fine convergence in 100% of runs, accomplishing this in 13% less time and
with 25% less cumulative cost than AS-CMA (p < 0.05 for both comparisons). In the
Ankle, Rosenbrock, and Levy landscape, the best KL-KG static duration (5, 3.5, and
3 mins) all achieved fine convergence in 91% or more of runs, but realized this con-
Evolutionary Computation
Volume x, Number x
21


---

R. M. Martin and S. H. Collins
Optimization time (mins)
Optimization time (mins)
Condition number
Figure 10: Results from laboratory exoskeleton assistance optimization with AS-CMA.
Dots represent a single condition. White-filled circles indicate the CMA-ES mean value
at each generation and are connected with a line to indicate trends in optimization.
vergence in 471%, 564%, and 294% more time, and with 357%, 394%, and 197% more
cumulative cost than AS-CMA (p < 0.05 for all comparisons).
3.9
Comparison to Bayesian Optimization
In Bayesian optimization, static sampling times produced the same trend as CMA-ES,
with short measurements causing fast but poor-quality convergence and longer mea-
surements slowing convergence while improving solution quality (Figure 8). Versus
CMA-ES and AS-CMA, Bayesian optimization performed more favorably in simpler
landscapes without parameter interaction or local minima, but worse in more complex
landscapes that included either of those features (Figure 9). In favorable landscapes
(Ankle and 20D Sphere) the best Bayesian optimization static sample times of 2.25 and 5
mins attained fine convergence in 99% of all runs. Bayesian optimization achieved fine
convergence in 71 and 50% less time and with 66 and 50% less cumulative cost than AS-
CMA (p < 0.05 for all four comparisons). In the complex landscapes (Rosenbrock and
Levy) Bayesian optimization had poor fine convergence reliability, achieving the 90%
convergence reliability threshold in only one sample time (2.5 mins) in the Rosenbrock
landscape and in no sample times in the Levy landscape. Because of this, all sample
times were considered for best static sample time in the Levy landscape. The best static
times for Rosenbrock and Levy were 2.5 mins for both landscapes, which achieved fine
convergence in 90 and 42% of runs, and in 501 and 498% more time and with 703 and
1522% more cumulative cost than AS-CMA (p < 0.05 for all four comparisons).
3.10
Laboratory Pilot Exoskeleton Optimization Results
Results from the experimental ankle exoskeleton optimization run with AS-CMA in-
dicate that the algorithm efficiently identified optimal assistance parameters to bring
about the expected improvement in energy economy (Figure 10). The optimizer rapidly
identified the correct direction of the minimum after one generation, evidenced by the
rapid early drop in mean cost. Then, the optimizer continued to hone in on the true
minimum, ending optimization with a mean energy cost reduction of 42%, close to the
expected energy cost reduction of 39%. The optimizer correctly identified that a late
peak time was most beneficial early in optimization, and later in optimization, cor-
rectly recognized that a large peak torque was also optimal. As expected, rise time did
not demonstrate a strong trend, and fall time was decreased as peak time increased to
ensure torque was not applied during swing. AS-CMA selected sample times covering
nearly the entire allowable sample time range.
22
Evolutionary Computation
Volume x, Number x


---

Improving CMA-ES in the presence of noise
4
Discussion
4.1
Effect of adaptive sampling in CMA-ES
For efficient optimization in the presence of noise, our findings indicate it is better to
vary the measurement time of each candidate instead of conducting every fitness eval-
uation for the same amount of time. We hypothesized that, by using simple estimates
of candidate-to-candidate cost disparity, AS-CMA would identify how long each can-
didate should be measured, which would help to avoid under- or over-sampling candi-
dates. If such an outcome were achieved, we expected that AS-CMA would offer more
reliable, faster, and more efficient optimization. Our results support these hypotheses:
across the four tested cost landscapes, AS-CMA progressively increased sampling time
over optimization (Figure 4) in order to maintain a sufficiently high accuracy level (Fig-
ure 5), which translated into improved optimization reliability, speed, and efficiency as
compared to a broad range of static sampling CMA-ES strategies (Figure 7). These
results suggest that, when candidate evaluations are noisy and conducting these evalu-
ations takes significant time, researchers should avoid static time sampling and instead
should vary the measurement time over the course of optimization. This could be ac-
complished with AS-CMA, which offers a straightforward sampling strategy with rel-
atively low requirements for prior knowledge or tuning, and demonstrated promising
performance across the landscapes and noise levels considered in this study.
The favorable performance of AS-CMA in our test scenarios highlights the poten-
tial benefits of replacing static sampling with adaptive sampling in optimization tasks
where CMA-ES is commonly used. As compared to static sampling CMA-ES, AS-CMA
demonstrated equal convergence reliability, while achieving both coarse and fine con-
vergence in less time and with less overall cost. Our finding that varied-time sampling
is superior to static sampling aligns with prior work in noisy multiobjective optimiza-
tion with evolutionary algorithms (Siegmund et al., 2013, 2015), which allocated sample
time proportional to the percentage of time completion of the optimization run. Our
results indicating that short static sampling runs converge quickly to poor solutions,
while longer static sampling runs converge to more quality solutions in more time also
align with prior work in noisy optimization (Aizawa and Wah, 1994). Taken together,
these findings suggest that adaptive sampling could improve optimizer performance
in a range of optimization tasks.
4.2
AS-CMA versus Bayesian optimization and KL-KG CMA-ES
Compared to static sampling in Bayesian optimization, we conclude that AS-CMA is a
more conservative approach, as it generalizes to a broader range of optimization sce-
narios but is outperformed in cost landscapes best suited to Bayesian optimization.
We attribute this performance difference as being related to the complexity of the un-
derlying cost landscape functions. The Ankle and 20D Sphere landscapes, which are
unimodal and separable, were likely easier for Bayesian optimization’s surrogate mod-
els to fit in comparison to the more complex Levy and Rosenbrock functions. In those
complex landscapes, Bayesian optimization’s surrogate model may have struggled to
capture complex parameter interactions, and due to its greedy sampling strategy, may
have become stuck in local minima. In general, we expect Bayesian optimization in
simple landscapes (e.g. low dimensionality, few local minima, or minimal parameter
interaction) will result in reliable, quick, and efficient optimization in the presence of
noise, whereas AS-CMA, though equally reliable, will be slower and less efficient. Con-
versely, in more complex optimization landscapes, our findings suggest that AS-CMA
Evolutionary Computation
Volume x, Number x
23


---

R. M. Martin and S. H. Collins
will optimize reliability and efficiency, while Bayesian optimization may struggle to
converge at all. These conclusions about the relative benefits of CMA-ES and Bayesian
optimization align with other simulated human-in-the-loop optimization findings (Ku-
tulakos and Slade, 2024), which concluded that the comparative performance of CMA-
ES improves with increasing landscape complexity. Given these differences, AS-CMA
may be a better choice in real-world robot optimization scenarios, where complexities
such as parameter interaction, local minima, and high dimensional spaces can be com-
mon. Furthermore, the penalty for failing to converge in real-world optimization may
be higher, given that reliability in these systems is often an important criterion (Wright
et al., 2020).
Contrary to our expectations, KL-KG CMA-ES offered lesser performance in most
cases over AS-CMA and CMA-ES, possibly due to differences in the effect of measure-
ment noise between our study and that of Groves and Branke (2018). In that study,
noise was both larger in magnitude and modeled as additive, whereas our tests used
multiplicative noise of comparatively lower amplitude, chosen to represent the char-
acteristics of human metabolic cost measurement for our exoskeleton optimization ap-
plication. Furthermore, prior work using KL-KG sampling employed relatively high
sampling budgets (Ntotal = 200, n0 = 20), but we found that such large budgets were
detrimental in our cost landscapes, so we decreased them to Ntotal = 20 and n0 = 1.
These findings suggest that the benefit of KL-KG resampling is strongly affected by the
noise regime and total available sampling budget, consistent with previous observa-
tions (Groves and Branke, 2018). Another contributing factor to the less favorable per-
formance of KL-KG is that it used a per-generation sampling budget of Ntotal, whereas
the other CMA variants we tested used smaller sampling budgets of λ. In Groves and
Branke (2018), comparison between KL-KG and other CMA-ES methods were made
all with the same per-generation budget of Ntotal. At least for the noise levels seen in
our study, it may be that the drawbacks for doing repeated samples of one generation
of candidates Ntotal times is too great relative to the value of selecting and evaluating
a new generation of candidates instead. Given that KL-KG CMA-ES showed reduced
effectiveness in most settings, its sensitivity to the selected per-generation sampling
budget Ntotal, and recognizing that KL-KG sampling requires ”doubling back” by sam-
pling candidates that have already been evaluated, AS-CMA is likely a more practical
choice for noisy experimental optimization problems with noise characteristics similar
to what we presented here.
4.3
Implications for real-world optimization
Aside from its demonstrated improvements in convergence reliability, speed, and effi-
ciency, another important advantage of AS-CMA is that it removes a free optimization
parameter, sample time, meaning that AS-CMA may be useful in optimization prob-
lems whose cost landscapes are poorly understood. Although AS-CMA outperformed
CMA-ES in the four cost landscapes tested here, there may exist other landscapes where
CMA-ES with an optimally-chosen static time would outperform AS-CMA. Even in this
case, AS-CMA may still be the overall more time-efficient strategy because it removes
the requirement of identifying the optimal static time, which would require many op-
timization runs with various static sample times. These duration-testing runs could
also be avoided simply by guessing at a sample time, but this would risk choosing a
time that is too short (worsening convergence reliability) or too long (worsening con-
vergence time).
Implementation of AS-CMA should be similar in complexity to CMA-ES. The ap-
24
Evolutionary Computation
Volume x, Number x


---

Improving CMA-ES in the presence of noise
proach of the original CMA-ES algorithm is unchanged; the addition of adaptive sam-
pling requires estimates of the expected first-generation maximum and minimum costs
ˆymax and ˆymin and a model of the measurement noise as a function of measurement
time E(t). Estimating ˆymax and ˆymin is straightforward, or could even be guessed with-
out experimentation, as imprecision in these parameters does not strongly affect opti-
mization since they are only used for the first generation (Appendix). The noise model
E(t) could be identified with sufficient precision by conducting several generations of
CMA-ES optimization with sample time equal to the maximum desired condition time
tmax. E(t) can then be found for each sample window size ti by estimating each condi-
tion’s cost from its time-series data from 0 to ti, then identifying this estimate’s error by
comparing to the cost found with a window of size tmax. The errors for each time win-
dow ϵi can then be found by taking the standard deviation of all the errors at each time
window. While correctly defining E(t) is more important than ˆymax and ˆymin, a poorly-
characterized E(t) is likely to still have a smaller effect on optimization outcomes than
selecting a suboptimal static sampling time (Appendix). Although AS-CMA also in-
cludes one metaparameter, the desired signal-to-noise ratio β, we find β = 1.3 is a
strong choice, and therefore suggest future AS-CMA users fix β to this value to sim-
plify optimization setup.
AS-CMA is well-suited to noisy optimization challenges where initiating and car-
rying out an evaluation carries a high startup cost, whether due to human adapta-
tion, system reconfiguration, or environmental stabilization. These startup costs make
frequent switching between candidates inefficient and place a strong incentive on ex-
tracting maximum value from each sample, while also ensuring that evaluation times
are short enough as to not introduce unnecessary delay. Such conditions are common
in experimental domains including dexterous robotic manipulation, where task setup
and feedback calibration delay each sample (Luo et al., 2024); mobile robot naviga-
tion through unstructured terrain, where replanning and state reset impose significant
overhead (Peng et al., 2025); and prosthetic or orthotic device fitting, where users re-
quire adaptation time and effort to each new setting (Senatore et al., 2023). Even in
interactive machine learning systems that rely on human-in-the-loop responses, initi-
ating new queries or training iterations can involve contextualization costs that favor
smarter sample allocation (Mosqueira-Rey et al., 2023). In each of these domains—as
in our motivating case of exoskeleton optimization—AS-CMA’s ability to allocate sam-
pling time based on predicted accuracy requirement, without repeated evaluations,
makes it a practical and generalizable approach for improving optimization efficiency
4.4
Limitations
Situations where AS-CMA should not be used include when measurement noise is not
dependent on measurement time (i.e. E(t) does not exist). If E(t) does not exist, such
as if there is a strong relationship between noise and variables other than measurement
time (e.g. optimization parameters), AS-CMA would not be useful. This is because AS-
CMA focuses on allocating sampling time to candidates to manage the effect of noise;
if candidates’ measurements are unaffected by sampling time, the minimum sampling
time should be used to enable rapid iteration. Similarly, AS-CMA would not be ben-
eficial in cases where the relationship between measurement time and measurement
noise is unknown. AS-CMA is also not recommended is contexts where CMA-ES is
not well suited, such as when gradient information is available, in low-complexity cost
landscapes, or in categorical optimization.
When using AS-CMA, it is important to ensure a sufficiently accurate measure-
Evolutionary Computation
Volume x, Number x
25


---

R. M. Martin and S. H. Collins
ment noise-measurement time model E(t) is used. One type of modeling inaccuracy
can occur if the experimentally-derived E(t) does not perfectly match the true E(t),
however, such inaccuracy has a small effect on optimization outcomes (Appendix).
The second, and more pernicious, potential issue in the formation of the noise model
is model specification error. This could occur when E is dependent on t, but is also
influenced by other variables, such as the ordering of candidate evaluation. To identify
if there are factors other than time that strongly affect E, we recommend characterizing
E(t) over a range of different conditions, and checking if the error-time relationship is
consistent across conditions.
A limitation of this work is the lack of a large-scale experimental study where
AS-CMA is compared to static sample time CMA-ES with human subjects. This was
because of the high variance that is typical of stochastic optimization in the presence of
noise: even though the effect size between AS-CMA and CMA-ES is large, the variance
of outcome metrics such as time to convergence are also large, meaning that many
trials are necessary to make statistically significant comparisons between static and
adaptive sampling. A power analysis (Appendix) of our simulated results from the
simulated Ankles landscape indicated that we would need N = 71 human subject op-
timization runs to compare AS-CMA to the best-performing static sampling CMA-ES,
which was not possible due to time and resource constraints. However, the results from
the N = 100 simulated optimization runs from each static and adaptive sampling strat-
egy demonstrate the anticipated real-world performance of the sampling strategies in
the different scenarios represented by the four cost landscapes.
5
Conclusion & Future Work
In this paper, we proposed AS-CMA, which offers a systematic approach for choos-
ing measurement time during optimization in the presence of noise.
Along six
axes of performance, AS-CMA scored as well as or better than all static sampling
CMA-ES strategies across four cost landscapes.
Compared to Bayesian optimiza-
tion with the optimal static sampling time, AS-CMA was outperformed on the sim-
pler cost landscapes, but excelled on more complex landscapes, indicating that AS-
CMA may be the more versatile option.
As compared to CMA-ES using KL-KG
sampling with the optimally-chosen static sampling time, AS-CMA was slightly out-
performed in one cost landscape, but demonstrated much better performance in the
three other test landscapes. These results, combined with the benefit that AS-CMA
removes the requirement of selecting a measurement time, indicate that AS-CMA
could be a useful tool in experimental optimization problems where noise is present.
We have made this project’s code, AS-CMA demonstration code, and Python and
Matlab AS-CMA packages in an ask-and-tell style interface available in an online
repository for other investigators to use in future research in noisy optimization at
https://github.com/RussellMMartin/AS-CMA-ES.
Future work should explore how measurement error can be estimated during con-
dition evaluation, which may facilitate intelligent early stopping within each condition,
instead of the current strategy of pre-allocating each condition sample time before its
evaluation. Integrating AS-CMA with a premature stopping strategy (Branke et al.,
2016) could enable earlier identification of sufficing solutions, which could further re-
duce optimization time. Future work should also investigate incorporating a known
noise model into the Gaussian Process used for Bayesian optimization, which could im-
prove surrogate fidelity and uncertainty estimation. Additionally, given the utility of
adaptive sampling for CMA-ES, it would be worthwhile to identify if a similar adaptive
26
Evolutionary Computation
Volume x, Number x


---

Improving CMA-ES in the presence of noise
sampling approach could augment Bayesian optimization. Such an approach could uti-
lize an acquisition function that incorporates expected future noise (e.g. Picheny et al.
(2013)), while varying the sampling time (and thereby noise) as a function of optimiza-
tion time, local gradient, or model uncertainty.
Acknowledgments
This work was supported by the National Science Foundation Graduate Research Fel-
lowship Program (Grant number DGE-1656518). We would like to thank the Stanford
Research Computing Center for providing resources that contributed to these results.
References
Aizawa, A. N. and Wah, B. W. (1994). Scheduling of genetic algorithms in a noisy environment.
Evolutionary Computation, 2(2):97–122.
Arnold, D. V. and Beyer, H.-G. (2001). Local performance of the (µ/µI, λ)-es in a noisy environ-
ment. In Martin, W. N. and Spears, W. M., editors, Foundations of Genetic Algorithms 6, pages
127–141. Morgan Kaufmann, San Francisco.
Arnold, D. V. and Beyer, H.-G. (2003). A comparison of evolution strategies with other direct
search methods in the presence of noise. Computational Optimization and Applications, 24:135–
159.
Arnold, D. V. and Beyer, H.-G. (2006). A general noise model and its effects on evolution strategy
performance. IEEE Transactions on Evolutionary Computation, 10(4):380–391.
Bartz-Beielstein, T., Blum, D., and Branke, J. (2007). Particle Swarm Optimization and Sequential
Sampling in Noisy Environments, pages 261–273. Springer US, Boston, MA.
Bergener, T., Bruckhoff, C., and Igel, C. (2001). Parameter optimization for visual obstacle detec-
tion using a derandomized evolution strategy. In Imaging and Vision Systems: Theory, Assess-
ment and Applications, volume 9 of Advances in Computation: Theory and Practice, pages 265–279.
NOVA Science Books, Huntington, NY, USA.
Branke, J., Asafuddoula, M., Bhattacharjee, K. S., and Ray, T. (2016). Efficient use of partially
converged simulations in evolutionary optimization. IEEE Transactions on Evolutionary Com-
putation, 21(1):52–64.
Branke, J. and Schmidt, C. (2003). Selection in the presence of noise. In Proceedings of the Genetic
and Evolutionary Computation Conference (GECCO), pages 766–777. Springer.
Branke, J., Schmidt, C., and Schmeck, H. (2001). Efficient fitness estimation in noisy environ-
ments. In Proceedings of the Genetic and Evolutionary Computation Conference (GECCO), pages
243–250, San Francisco, CA, USA. Morgan Kaufmann Publishers Inc.
Di Pietro, A., While, L., and Barone, L. (2004). Applying evolutionary algorithms to problems
with noisy, time-consuming fitness functions. In IEEE Congress on Evolutionary Computation
(CEC), pages 1254–1261.
Ding, Y., Kim, M., Kuindersma, S., and Walsh, C. J. (2018). Human-in-the-loop optimization of
hip assistance with a soft exosuit during walking. Science Robotics, 3(15):eaar5438.
Ding, Y., Panizzolo, F. A., Siviy, C., Malcolm, P., Galiana, I., Holt, K. G., and Walsh, C. J. (2016).
Effect of timing of hip extension assistance during loaded walking with a soft exosuit. Journal
of NeuroEngineering and Rehabilitation, 13(1):87.
Dixon, L. C. W. (1978). The global optimization problem: an introduction. Towards Global Optimi-
ation 2, pages 1–15.
Forrester, A., Sobester, A., and Keane, A. (2008). Engineering design via surrogate modelling: a
practical guide. John Wiley & Sons.
Evolutionary Computation
Volume x, Number x
27


---

R. M. Martin and S. H. Collins
Franks, P. W., Bryan, G. M., Martin, R. M., Reyes, R., Lakmazaheri, A. C., and Collins, S. H.
(2021). Comparing optimized exoskeleton assistance of the hip, knee, and ankle in single and
multi-joint configurations. Wearable Technologies, 2.
Grimmer, M., Quinlivan, B. T., Lee, S., Malcolm, P., Rossi, D. M., Siviy, C., and Walsh, C. J. (2019).
Comparison of the human-exosuit interaction using ankle moment and ankle positive power
inspired walking assistance. Journal of Biomechanics, 83:76–84.
Groves, M. and Branke, J. (2018). Sequential sampling for noisy optimisation with CMA-ES. In
Proceedings of the Genetic and Evolutionary Computation Conference (GECCO), pages 1023–1030,
New York, NY, USA. Association for Computing Machinery.
Handford, M. L. and Srinivasan, M. (2018).
Energy-optimal human walking with feedback-
controlled robotic prostheses: a computational study. IEEE Transactions on Neural Systems and
Rehabilitation Engineering, 26(9):1773–1782.
Hansen, N. (2016). The CMA evolution strategy: a tutorial. arXiv preprint arXiv:1604.00772.
Hansen, N., M¨uller, S. D., and Koumoutsakos, P. (2003). Reducing the time complexity of the
derandomized evolution strategy with covariance matrix adaptation (CMA-ES). Evolutionary
Computation, 11(1):1–18.
Hansen, N., Niederberger, A. S. P., Guzzella, L., and Koumoutsakos, P. (2008). A method for
handling uncertainty in evolutionary optimization with an application to feedback control of
combustion. IEEE Transactions on Evolutionary Computation, 13(1):180–197.
Heidrich-Meisner, V. and Igel, C. (2009). Hoeffding and bernstein races for selecting policies in
evolutionary direct policy search. In Proceedings of the 26th Annual International Conference on
Machine Learning, pages 401–408.
Hill, A., Laneurit, J., Lenain, R., and Lucet, E. (2020). Online gain setting method for path tracking
using CMA-ES: application to off-road mobile robot control. In IEEE/RSJ International Confer-
ence on Intelligent Robots and Systems (IROS), pages 7697–7702.
Hu, Y., Wu, X., Geng, P., and Li, Z. (2019). Evolution strategies learning with variable impedance
control for grasping under uncertainty. IEEE Transactions on Industrial Electronics, 66(10):7788–
7799.
Kang, K., Belkhale, S., Kahn, G., Abbeel, P., and Levine, S. (2019). Generalization through simu-
lation: Integrating simulated and real data into deep reinforcement learning for vision-based
autonomous flight. In IEEE International Conference on Robotics and Automation (ICRA), pages
6008–6014.
Kochenderfer, M. (2019). Algorithms for optimization. The MIT Press Cambridge.
Kutulakos, Z. B. and Slade, P. (2024). Simulating human-in-the-loop optimization of exoskeleton
assistance to compare optimization algorithm performance. bioRxiv, pages 2024–04.
Laguna, M. and Marti, R. (2005). Experimental testing of advanced scatter search designs for
global optimization of multimodal functions. Journal of Global Optimization, 33:235–255.
Lakmazaheri, A. C., Song, S., Vuong, B. B., Biskner, B., Kado, D. M., and Collins, S. H. (2024).
Optimizing exoskeleton assistance to improve walking speed and energy economy for older
adults. Journal of NeuroEngineering and Rehabilitation, 21(1):1.
Luo, J., Xu, C., Wu, J., and Levine, S. (2024). Precise and dexterous robotic manipulation via
human-in-the-loop reinforcement learning. arXiv preprint arXiv:2410.21845.
Malcolm, P., Derave, W., Galle, S., and Clercq, D. D. (2013). A simple exoskeleton that assists
plantarflexion can reduce the metabolic cost of human walking. PLoS One, 8(2):e56137.
28
Evolutionary Computation
Volume x, Number x


---

Improving CMA-ES in the presence of noise
Mosqueira-Rey, E., Hern´andez-Pereira, E., Alonso-R´ıos, D., Bobes-Bascar´an, J., and Fern´andez-
Leal, ´A. (2023). Human-in-the-loop machine learning: a state of the art. Artificial Intelligence
Review, 56(4):3005–3054.
Nishida, K. and Akimoto, Y. (2018). Psa-cma-es: Cma-es with population size adaptation. In
Proceedings of the Genetic and Evolutionary Computation Conference (GECCO), pages 865–872.
Nogueira, F. (2014). Bayesian optimization: open source constrained global optimization tool for
python.
Nomura, M. and Shibata, M. (2024). cmaes: a simple yet practical python library for CMA-ES.
arXiv.
Peng, Z., Liu, Z., and Zhou, B. (2025).
Data-efficient learning from human interventions for
mobile robots. arXiv preprint arXiv:2503.04969.
Picheny, V., Ginsbourger, D., Richet, Y., and Caplin, G. (2013). Quantile-based optimization of
noisy computer experiments with tunable precision. Technometrics, 55(1):2–13.
Poggensee, K. L. and Collins, S. H. (2021). How adaptation, training, and customization con-
tribute to benefits from exoskeleton assistance. Science Robotics, 6(58):eabf1078.
Rakshit, P., Konar, A., and Das, S. (2017). Noisy evolutionary optimization algorithms: a com-
prehensive survey. Swarm and Evolutionary Computation, 33:18–45.
Rosenbrock, H. (1960). An automatic method for finding the greatest or least value of a function.
The Computer Journal, 3(3):175–184.
Sano, Y. and Kita, H. (2002). Optimization of noisy fitness functions by means of genetic al-
gorithms using history of search with test of estimation.
In IEEE Congress on Evolutionary
Computation (CEC), volume 1, pages 360–365 vol.1.
Schmidt, C., Branke, J., and Chick, S. E. (2006). Integrating techniques from statistical ranking
into evolutionary algorithms. In Applications of Evolutionary Computing, Budapest, Hungary,
April 10-12, 2006. Proceedings, pages 752–763. Springer.
Schutte, N., Postek, K., and Yorke-Smith, N. (2024).
Improving metaheuristic efficiency for
stochastic optimization by sequential predictive sampling.
In CPAIOR, pages 158–175.
Springer.
Selinger, J. C. and Donelan, J. M. (2014). Estimating instantaneous energetic cost during non-
steady-state gait. Journal of Applied Physiology, 117(11):1406–1415.
Senatore, S. C., Takahashi, K. Z., and Malcolm, P. (2023). Using human-in-the-loop optimization
for guiding manual prosthesis adjustments: a proof-of-concept study. Frontiers in Robotics and
AI, 10:1183170.
Shafii, N., Lau, N., and Reis, L. P. (2015). Learning to walk fast: optimized hip height movement
for simulated and real humanoid robots. Journal of Intelligent & Robotic Systems, 80(3-4):555–
571.
Sharifzadeh, M., Jiang, Y., Lafmejani, A. S., Nichols, K., and Aukes, D. (2021). Maneuverable gait
selection for a novel fish-inspired robot using a CMA-ES-assisted workflow. Bioinspiration &
Biomimetics, 16(5):056017.
Siegmund, F., Ng, A. H., and Deb, K. (2013). A comparative study of dynamic resampling strate-
gies for guided evolutionary multi-objective optimization. In IEEE Congress on Evolutionary
Computation (CEC), pages 1826–1835.
Siegmund, F., Ng, A. H., and Deb, K. (2015). Hybrid dynamic resampling for guided evolu-
tionary multi-objective optimization. In International Conference on Evolutionary Multi-Criterion
Optimization, pages 366–380. Springer.
Evolutionary Computation
Volume x, Number x
29


---

R. M. Martin and S. H. Collins
Slade, P., Atkeson, C., Donelan, J. M., Houdijk, H., Ingraham, K. A., Kim, M., Kong, K.,
Poggensee, K. L., Riener, R., Steinert, M., Zhang, J., and Collins, S. H. (2024). On human-
in-the-loop optimization of human-robot interaction. Nature, 633(8031):779–788.
Slade, P., Kochenderfer, M. J., Delp, S. L., and Collins, S. H. (2022). Personalizing exoskeleton
assistance while walking in the real world. Nature, 610(7931):277–282.
Spearman, C. (1904). The proof and measurement of association between two things. American
Journal of Psychology, 15(1):72–101.
Srinivas, N., Krause, A., Kakade, S. M., and Seeger, M. (2009). Gaussian process optimization in
the bandit setting: No regret and experimental design. arXiv preprint arXiv:0912.3995.
Wang, X. and Ji, X. (2020). Sample size estimation in clinical research: from randomized con-
trolled trials to observational studies. Chest, 158(1):S12–S20.
Wright, J. L., Chen, J. Y. C., and Lakhmani, S. G. (2020). Agent transparency and reliability in
human-robot interaction: the influence on user confidence and perceived reliability.
IEEE
Transactions on Human-Machine Systems, 50(3):254–263.
Xiao, H. and Lee, L. H. (2014). Simulation optimization using genetic algorithms with optimal
computing budget allocation. Simulation, 90(10):1146–1157.
Zhang, J., Fiers, P., Witte, K. A., Jackson, R. W., Poggensee, K. L., Atkeson, C. G., and Collins, S. H.
(2017). Human-in-the-loop optimization of exoskeleton assistance during walking. Science,
356(6344):1280–1284.
Zhang, J., Tai, L., Yun, P., Xiong, Y., Liu, M., Boedecker, J., and Burgard, W. (2019). Vr-goggles for
robots: real-to-sim domain adaptation for visual control. IEEE Robotics and Automation Letters,
4(2):1148–1155.
Zhu, H., Yu, J., Gupta, A., Shah, D., Hartikainen, K., Singh, A., Kumar, V., and Levine, S. (2020).
The ingredients of real-world robotic reinforcement learning. arXiv preprint arXiv:2004.12570.
30
Evolutionary Computation
Volume x, Number x


---

Appendix
Improving CMA-ES convergence speed, efficiency, and reliability in noisy robot optimization problems
Martin and Collins, 2026
Importance of accurate ˆy and E(t)
To test the importance of accurate estimates of AS-CMA landscape-related parameters (ˆymax,
ˆymin, and E(t)), we conducted 5 tests on the Ankle landscape, introducing a different amount of
error on each test. Error was applied as parameter ←parameter × (1 + error), where error for
that test was one of [0, ±0.1, ±0.25], and parameter was either [ˆymax, ˆymin] or E(t). Each test had
N = 100 runs. Results (Figure A1) showed that all levels of error introduced to ˆymax and ˆymin
had a negligible effect on the trajectory of the optimizer’s mean until very fine levels of conver-
gence. For error in E(t), under-estimations of E(t) moderately affected fine convergence, while
over-estimations moderately affect coarse convergence. However, the overall effect of misesti-
mating either ˆy or E(t) was small compared to the effect of picking a suboptimal static sampling
time.
Figure A1: Results from introducing small and large errors to ˆymax and ˆymin (left), or
to E(t) (right). Percentages in the legend indicate the magnitude of error introduced.
Three static sample times CMA-ES results (gray) are also shown for reference; 2.25 min
sample time was identified as the best static sample time for this cost landscape.


---

Comparison of AS-CMA to KL-KG CMA-ES
CMA-ES
Figure A2: True cost of estimated optimum over KL-KG CMA-ES comparison experi-
ment (each line represents average of N = 100 runs). The best CMA-ES static sample
time (gray line) was 4, 3, 2, and 3.5 minutes for Ankle, Rosenbrock, Levy, and 20D
Sphere, respectively. The higher and lower dashed lines indicate the coarse and fine
convergence thresholds. The vertical axes are normalized to the cost of the AS-CMA
and CMA-ES optimization starting points, which were the same across sampling strate-
gies.


---

CMA-ES
Figure A3: Performance metrics for various static sampling times using KL-KG CMA-
ES (colors), the best landscape-specific CMA-ES static sampling time (gray), and AS-
CMA optimization (black) runs. From left to right, the best static sampling times for
CMA-ES are 4, 3, 2, and 3.5 minutes. Row 1: Convergence reliability. The gray dashed
line represents the threshold fine convergence rate of 90%; sampling strategies that did
not achieve this are filled with white in the second and third rows. Row 2: Convergence
time. Row 3: Convergence costs. Values in the second and third rows are normalized to
AS-CMA, where smaller values indicate better performance. Whiskers for the second
and third rows represent one standard deviation.


---

Percent change from Bayesian Optimization/CMA-ES to AS-CMA
Tables A1 and A2 give quantiative comparisons between CMA-ES/Bayesian Optimization and
AS-CMA. The best CMA-ES static sample time for Ankle, Rosenbrock, Levy, and 20D Sphere are
4, 3, 2, and 3.5 minutes, respectively. The best static times for Bayesian optimization are 2.25, 2.5,
2.5, and 5 minutes.
Table A1: Percentage change in convergence rate, time, and cost across fine and coarse
thresholds when changing from CMA-ES to AS-CMA. All values represent percent
change in performance of AS-CMA relative to the best static sampling time CMA-ES.
Improved performance by AS-CMA is indicated by a positive value in the Convergence
Rate columns and a negative value in the Convergence Time and Cost columns.
Landscape
Conv. Rate
Conv. Time
Conv. Cost
Fine
Coarse
Fine
Coarse
Fine
Coarse
4D Ankle
1%
0%
-51%
-48%
-51%
-50%
4D Rosenbrock
4%
0%
-65%
-67%
-76%
-76%
4D Levy
-2%
0%
-24%
-32%
-37%
-46%
20D Sphere
1%
0%
-29%
-35%
-29%
-36%
Table A2: Percentage change in convergence rate, time, and cost across fine and coarse
thresholds when changing from Bayesian optimization to AS-CMA. All values repre-
sent percent change in performance of AS-CMA relative to the best static sampling time
Bayesian optimization. Improved performance by AS-CMA is indicated by a positive
value in the Convergence Rate columns and a negative value in the Convergence Time
and Cost columns.
Landscape
Rate
Time
Cost
Fine
Coarse
Fine
Coarse
Fine
Coarse
4D Ankle
1%
0%
245%
194%
190%
162%
4D Rosenbrock
10%
0%
-83%
-84%
-88%
-87%
4D Levy
124%
0%
-83%
-68%
-94%
-83%
20D Sphere
0%
0%
61%
-16%
24%
-24%
Table A3: Percentage change in convergence rate, time, and cost across fine and coarse
thresholds when changing from KL-KG CMA-ES to AS-CMA. All values represent per-
cent change in performance of AS-CMA relative to the best static sampling time KL-KG
CMA-ES optimization. Improved performance by AS-CMA is indicated by a positive
value in the Convergence Rate columns and a negative value in the Convergence Time
and Cost columns.
Landscape
Rate
Time
Cost
Fine
Coarse
Fine
Coarse
Fine
Coarse
4D Ankle
3%
0%
-82%
-84%
-78%
-83%
4D Rosenbrock
9%
2%
-85%
-90%
-80%
-80%
4D Levy
1%
-1%
-75%
-86%
-66%
-79%
20D Sphere
0%
0%
15%
-9%
33 %
4%


---

Power analysis for potential large-scale human subject experiments
Our simulated ankle exoskeleton optimization indicate that the best static sample time CMA-ES
(2.25 minutes) and AS-CMA require 233±226 and 115±107 minutes (mean ± standard deviation)
of optimization to achieve fine convergence, respectively. With a significance level of α = 0.05
and 80% power (β = 0.2), we would require a sample size of at least N = 71 participants to
detect this difference in a gait study (Wang and Ji, 2020).
