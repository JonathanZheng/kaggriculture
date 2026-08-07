---
title: '[1911.04947] Accelerating Training in Pommerman with Imitation and Reinforcement
  Learning'
id: 191104947-accelerating-training-in-pommerman-with-imitation-and-reinforcement-le
tags:
- deep-rl-critique
- imitation-learning
- ppo
- curriculum-learning
- action-masking
- reward-shaping
- partial-observability
- kaggriculture-agent-training-techniques-ab3404
created: '2026-08-06T16:47:39.232405Z'
updated: '2026-08-06T17:19:56.230779Z'
source: https://arxiv.org/abs/1911.04947
source_domain: arxiv.org
fetched_at: '2026-08-06T16:47:39.232148Z'
fetch_provider: builtin
status: deprecated
type: note
tier: institutional
content_type: paper
deprecated: true
summary: Abstract-only arXiv abs page; full text fetched in wave 2 (see full-text
  note)
doi: arXiv:1911.04947
utility_score: 14.0
---

[1911.04947] Accelerating Training in Pommerman with Imitation and Reinforcement Learning
Skip to main content
Search arXiv
Press Enter to search ·
Advanced search
Computer Science > Machine Learning
arXiv:1911.04947
(cs)
[Submitted on 12 Nov 2019 (
v1
), last revised 13 Nov 2019 (this version, v2)]
Title:
Accelerating Training in Pommerman with Imitation and Reinforcement Learning
Authors:
Hardik Meisheri
,
Omkar Shelke
,
Richa Verma
,
Harshad Khadilkar
View a PDF of the paper titled Accelerating Training in Pommerman with Imitation and Reinforcement Learning, by Hardik Meisheri and 3 other authors
View PDF
Abstract:
The Pommerman simulation was recently developed to mimic the classic Japanese game Bomberman, and focuses on competitive gameplay in a multi-agent setting. We focus on the 2$\times$2 team version of Pommerman, developed for a competition at NeurIPS 2018. Our methodology involves training an agent initially through imitation learning on a noisy expert policy, followed by a proximal-policy optimization (PPO) reinforcement learning algorithm. The basic PPO approach is modified for stable transition from the imitation learning phase through reward shaping, action filters based on heuristics, and curriculum learning. The proposed methodology is able to beat heuristic and pure reinforcement learning baselines with a combined 100,000 training games, significantly faster than other non-tree-search methods in literature. We present results against multiple agents provided by the developers of the simulation, including some that we have enhanced. We include a sensitivity analysis over different parameters, and highlight undesirable effects of some strategies that initially appear promising. Since Pommerman is a complex multi-agent competitive environment, the strategies developed here provide insights into several real-world problems with characteristics such as partial observability, decentralized execution (without communication), and very sparse and delayed rewards.
Comments:
Presented at Deep Reinforcement Learning workshop, NeurIPS-2019
Subjects:
Machine Learning (cs.LG)
; Machine Learning (stat.ML)
Cite as:
arXiv:1911.04947
[cs.LG]
(or
arXiv:1911.04947v2
[cs.LG]
for this version)
https://doi.org/10.48550/arXiv.1911.04947
Focus to learn more
arXiv-issued DOI via DataCite
Submission history
From: Hardik Meisheri [
view email
]
[v1]
Tue, 12 Nov 2019 15:50:18 UTC (2,894 KB)
[v2]
Wed, 13 Nov 2019 05:53:58 UTC (2,894 KB)
Full-text links:
Access Paper:
View a PDF of the paper titled Accelerating Training in Pommerman with Imitation and Reinforcement Learning, by Hardik Meisheri and 3 other authors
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
2019-11
Change to browse by:
cs
stat
stat.ML
References & Citations
NASA ADS
Google Scholar
Semantic Scholar
DBLP
- CS Bibliography
listing
|
bibtex
Hardik Meisheri
Richa Verma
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