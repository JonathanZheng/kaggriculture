---
title: '[1709.06560] Deep Reinforcement Learning that Matters'
id: 170906560-deep-reinforcement-learning-that-matters
tags:
- deep-rl-critique
- rl-variance
- evaluation-protocol
- reproducibility
- kaggriculture-agent-training-techniques-ab3404
created: '2026-08-06T16:46:06.861480Z'
updated: '2026-08-06T19:43:03.887977Z'
source: https://arxiv.org/abs/1709.06560
source_domain: arxiv.org
fetched_at: '2026-08-06T16:46:06.861245Z'
fetch_provider: builtin
status: evergreen
type: note
tier: institutional
content_type: paper
deprecated: false
summary: 'Henderson et al. (AAAI 2018) empirically quantify how much deep RL policy-gradient
  results vary due to random seeds, network architecture, reward scaling, codebase,
  and environment choice, using TRPO, PPO, DDPG, and ACKTR on MuJoCo continuous-control
  tasks (Hopper-v1, HalfCheetah-v1, Walker2d-v1, Swimmer-v1). Core finding for evaluation
  protocol design: splitting 10 identical-hyperparameter runs (only random seed varied)
  into two groups of 5 and averaging produced learning curves for TRPO on HalfCheetah-v1
  that were statistically distinguishable by a 2-sample t-test across the full training
  distribution (t = -9.0916, p = 0.0016) -- i.e., seed noise alone can fabricate an
  apparent treatment effect if only ~5 seeds are averaged, which is common practice
  in the literature. Bootstrapped 95% CIs on final returns (Table 3, 10k bootstrap
  iterations) show enormous algorithm x environment interaction and wide intervals:
  e.g., DDPG on HalfCheetah-v1 = 5037 (3664, 6574) while DDPG on Swimmer-v1 = 31 (21,
  46); no algorithm dominates across all four environments. A worked significance
  example: ACKTR appears to beat DDPG on Walker2d-v1 by 44.47% but the difference
  is not significant (t=1.03, p=0.334; KS=0.40, p=0.697; bootstrapped % difference
  CI -80.62% to 111.72%). Architectural choices alone can flip result signs: PPO on
  HalfCheetah-v1 scored -155±188 with a (400,300)-unit policy network vs +306±261
  with (100,50,25) units; the (400,300) network also produced KL-divergence updates
  33.52x larger on average than (64,64). Reward rescaling below sigma=0.01 caused
  DDPG to fail to learn entirely on HalfCheetah-v1. The paper also documents "reward
  hacking" local optima that inflate returns without achieving the intended behavior:
  DDPG on Hopper-v1 learns to simply survive to the max trajectory length via a survival
  bonus rather than hop, and TRPO on Swimmer-v1 curls up and flails to reach return
  ~130 rather than swimming. Different codebases implementing the same nominal algorithm
  (rllab vs OpenAI Baselines TRPO/DDPG) produce substantially different learning curves
  under identical hyperparameters. Recommendations: report all hyperparameters and
  codebase details, run many seeds (no fixed N given but the paper models trial-count
  selection via bootstrap power analysis), and apply significance testing (2-sample
  t-test, Kolmogorov-Smirnov, bootstrap percent-difference CIs) rather than reporting
  single-run or small-N (<5) averages as if conclusive.'
doi: arXiv:1709.06560
utility_score: 17.0
citation_count: 2435
venue: AAAI Conference on Artificial Intelligence
is_retracted: false
---

[1709.06560] Deep Reinforcement Learning that Matters
Skip to main content
arXiv is now an independent nonprofit!
Learn more
×
Search arXiv
Press Enter to search ·
Advanced search
Computer Science > Machine Learning
arXiv:1709.06560
(cs)
[Submitted on 19 Sep 2017 (
v1
), last revised 30 Jan 2019 (this version, v3)]
Title:
Deep Reinforcement Learning that Matters
Authors:
Peter Henderson
,
Riashat Islam
,
Philip Bachman
,
Joelle Pineau
,
Doina Precup
,
David Meger
View a PDF of the paper titled Deep Reinforcement Learning that Matters, by Peter Henderson and 5 other authors
View PDF
Abstract:
In recent years, significant progress has been made in solving challenging problems across various domains using deep reinforcement learning (RL). Reproducing existing work and accurately judging the improvements offered by novel methods is vital to sustaining this progress. Unfortunately, reproducing results for state-of-the-art deep RL methods is seldom straightforward. In particular, non-determinism in standard benchmark environments, combined with variance intrinsic to the methods, can make reported results tough to interpret. Without significance metrics and tighter standardization of experimental reporting, it is difficult to determine whether improvements over the prior state-of-the-art are meaningful. In this paper, we investigate challenges posed by reproducibility, proper experimental techniques, and reporting procedures. We illustrate the variability in reported metrics and results when comparing against common baselines and suggest guidelines to make future results in deep RL more reproducible. We aim to spur discussion about how to ensure continued progress in the field by minimizing wasted effort stemming from results that are non-reproducible and easily misinterpreted.
Comments:
Accepted to the Thirthy-Second AAAI Conference On Artificial Intelligence (AAAI), 2018
Subjects:
Machine Learning (cs.LG)
; Machine Learning (stat.ML)
Cite as:
arXiv:1709.06560
[cs.LG]
(or
arXiv:1709.06560v3
[cs.LG]
for this version)
https://doi.org/10.48550/arXiv.1709.06560
Focus to learn more
arXiv-issued DOI via DataCite
Submission history
From: Peter Henderson [
view email
]
[v1]
Tue, 19 Sep 2017 06:09:47 UTC (8,039 KB)
[v2]
Fri, 24 Nov 2017 19:51:33 UTC (8,360 KB)
[v3]
Wed, 30 Jan 2019 04:21:41 UTC (8,360 KB)
Full-text links:
Access Paper:
View a PDF of the paper titled Deep Reinforcement Learning that Matters, by Peter Henderson and 5 other authors
View PDF
TeX Source
view license
Current browse context:
cs.LG
< prev
|
next >
new
|
recent
|
2017-09
Change to browse by:
cs
stat
stat.ML
References & Citations
NASA ADS
Google Scholar
Semantic Scholar
4 blog links
(
what is this?
)
DBLP
- CS Bibliography
listing
|
bibtex
Peter Henderson
Riashat Islam
Philip Bachman
Joelle Pineau
Doina Precup
…
export BibTeX citation
Loading...
BibTeX formatted citation
×
loading...
Data provided by:
Bookmark
Bibliographic Tools
Bibliographic and Citation Tools
Bibliographic Explorer Toggle
Bibliographic Explorer
(
What is the Explorer?
)
Connected Papers Toggle
Connected Papers
(
What is Connected Papers?
)
Litmaps Toggle
Litmaps
(
What is Litmaps?
)
scite.ai Toggle
scite Smart Citations
(
What are Smart Citations?
)
Code, Data, Media
Code, Data and Media Associated with this Article
alphaXiv Toggle
alphaXiv
(
What is alphaXiv?
)
Links to Code Toggle
CatalyzeX Code Finder for Papers
(
What is CatalyzeX?
)
DagsHub Toggle
DagsHub
(
What is DagsHub?
)
GotitPub Toggle
Gotit.pub
(
What is GotitPub?
)
Huggingface Toggle
Hugging Face
(
What is Huggingface?
)
ScienceCast Toggle
ScienceCast
(
What is ScienceCast?
)
Demos
Demos
Replicate Toggle
Replicate
(
What is Replicate?
)
Spaces Toggle
Hugging Face Spaces
(
What is Spaces?
)
Spaces Toggle
TXYZ.AI
(
What is TXYZ.AI?
)
Related Papers
Recommenders and Search Tools
Link to Influence Flower
Influence Flower
(
What are Influence Flowers?
)
Core recommender toggle
CORE Recommender
(
What is CORE?
)
IArxiv recommender toggle
IArxiv Recommender
(
What is IArxiv?
)
Author
Venue
Institution
Topic
About arXivLabs
arXivLabs: experimental projects with community collaborators
arXivLabs is a framework that allows collaborators to develop and share new arXiv features directly on our website.
Both individuals and organizations that work with arXivLabs have embraced and accepted our values of openness, community, excellence, and user data privacy. arXiv is committed to these values and only works with partners that adhere to them.
Have an idea for a project that will add value for arXiv's community?
Learn more about arXivLabs
.
Which authors of this paper are endorsers?
|
Disable MathJax
(
What is MathJax?
)