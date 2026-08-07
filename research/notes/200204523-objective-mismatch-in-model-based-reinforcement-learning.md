---
title: '[2002.04523] Objective Mismatch in Model-based Reinforcement Learning'
id: 200204523-objective-mismatch-in-model-based-reinforcement-learning
tags:
- kaggriculture-agent-training-techniques-ab3404
created: '2026-08-06T17:12:20.600702Z'
updated: '2026-08-06T17:18:14.050187Z'
source: https://arxiv.org/abs/2002.04523
source_domain: arxiv.org
fetched_at: '2026-08-06T17:12:20.600484Z'
fetch_provider: builtin
status: deprecated
type: note
tier: institutional
content_type: paper
deprecated: true
summary: Abstract-only; superseded by full-text 'pdf-document-5'
doi: arXiv:2002.04523
utility_score: 14.0
citation_count: 126
venue: Conference on Learning for Dynamics & Control
is_retracted: false
---

[2002.04523] Objective Mismatch in Model-based Reinforcement Learning
Skip to main content
Search arXiv
Press Enter to search ·
Advanced search
Computer Science > Machine Learning
arXiv:2002.04523
(cs)
[Submitted on 11 Feb 2020 (
v1
), last revised 19 Apr 2021 (this version, v3)]
Title:
Objective Mismatch in Model-based Reinforcement Learning
Authors:
Nathan Lambert
,
Brandon Amos
,
Omry Yadan
,
Roberto Calandra
View a PDF of the paper titled Objective Mismatch in Model-based Reinforcement Learning, by Nathan Lambert and 3 other authors
View PDF
Abstract:
Model-based reinforcement learning (MBRL) has been shown to be a powerful framework for data-efficiently learning control of continuous tasks. Recent work in MBRL has mostly focused on using more advanced function approximators and planning schemes, with little development of the general framework. In this paper, we identify a fundamental issue of the standard MBRL framework -- what we call the objective mismatch issue. Objective mismatch arises when one objective is optimized in the hope that a second, often uncorrelated, metric will also be optimized. In the context of MBRL, we characterize the objective mismatch between training the forward dynamics model w.r.t.~the likelihood of the one-step ahead prediction, and the overall goal of improving performance on a downstream control task. For example, this issue can emerge with the realization that dynamics models effective for a specific task do not necessarily need to be globally accurate, and vice versa globally accurate models might not be sufficiently accurate locally to obtain good control performance on a specific task. In our experiments, we study this objective mismatch issue and demonstrate that the likelihood of one-step ahead predictions is not always correlated with control performance. This observation highlights a critical limitation in the MBRL framework which will require further research to be fully understood and addressed. We propose an initial method to mitigate the mismatch issue by re-weighting dynamics model training. Building on it, we conclude with a discussion about other potential directions of research for addressing this issue.
Comments:
9 pages, 2 pages references, 5 pages appendices
Subjects:
Machine Learning (cs.LG)
; Robotics (cs.RO); Machine Learning (stat.ML)
Cite as:
arXiv:2002.04523
[cs.LG]
(or
arXiv:2002.04523v3
[cs.LG]
for this version)
https://doi.org/10.48550/arXiv.2002.04523
Focus to learn more
arXiv-issued DOI via DataCite
Journal reference:
Proceedings of the 2nd Conference on Learning for Dynamics and Control, PMLR 120:761-770, 2020
Submission history
From: Nathan Lambert [
view email
]
[v1]
Tue, 11 Feb 2020 16:26:07 UTC (6,819 KB)
[v2]
Thu, 7 May 2020 22:21:48 UTC (12,449 KB)
[v3]
Mon, 19 Apr 2021 03:02:59 UTC (10,800 KB)
Full-text links:
Access Paper:
View a PDF of the paper titled Objective Mismatch in Model-based Reinforcement Learning, by Nathan Lambert and 3 other authors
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
2020-02
Change to browse by:
cs
cs.RO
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
Nathan O. Lambert
Brandon Amos
Omry Yadan
Roberto Calandra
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