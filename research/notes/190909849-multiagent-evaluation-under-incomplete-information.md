---
title: '[1909.09849] Multiagent Evaluation under Incomplete Information'
id: 190909849-multiagent-evaluation-under-incomplete-information
tags:
- kaggriculture-agent-training-techniques-ab3404
- evaluation
- multiagent-evaluation
created: '2026-08-06T16:48:29.874267Z'
updated: '2026-08-06T17:08:09.938977Z'
source: https://arxiv.org/abs/1909.09849
source_domain: arxiv.org
fetched_at: '2026-08-06T16:48:29.874030Z'
fetch_provider: builtin
status: deprecated
type: note
tier: institutional
content_type: paper
deprecated: false
summary: '[1909.09849] Multiagent Evaluation under Incomplete Information'
doi: arXiv:1909.09849
utility_score: 16.0
citation_count: 35
venue: Neural Information Processing Systems
is_retracted: false
---

[1909.09849] Multiagent Evaluation under Incomplete Information
Skip to main content
arXiv is now an independent nonprofit!
Learn more
×
Search arXiv
Press Enter to search ·
Advanced search
Computer Science > Multiagent Systems
arXiv:1909.09849
(cs)
[Submitted on 21 Sep 2019 (
v1
), last revised 10 Jan 2020 (this version, v4)]
Title:
Multiagent Evaluation under Incomplete Information
Authors:
Mark Rowland
,
Shayegan Omidshafiei
,
Karl Tuyls
,
Julien Perolat
,
Michal Valko
,
Georgios Piliouras
,
Remi Munos
View a PDF of the paper titled Multiagent Evaluation under Incomplete Information, by Mark Rowland and 6 other authors
View PDF
Abstract:
This paper investigates the evaluation of learned multiagent strategies in the incomplete information setting, which plays a critical role in ranking and training of agents. Traditionally, researchers have relied on Elo ratings for this purpose, with recent works also using methods based on Nash equilibria. Unfortunately, Elo is unable to handle intransitive agent interactions, and other techniques are restricted to zero-sum, two-player settings or are limited by the fact that the Nash equilibrium is intractable to compute. Recently, a ranking method called {\alpha}-Rank, relying on a new graph-based game-theoretic solution concept, was shown to tractably apply to general games. However, evaluations based on Elo or {\alpha}-Rank typically assume noise-free game outcomes, despite the data often being collected from noisy simulations, making this assumption unrealistic in practice. This paper investigates multiagent evaluation in the incomplete information regime, involving general-sum many-player games with noisy outcomes. We derive sample complexity guarantees required to confidently rank agents in this setting. We propose adaptive algorithms for accurate ranking, provide correctness and sample complexity guarantees, then introduce a means of connecting uncertainties in noisy match outcomes to uncertainties in rankings. We evaluate the performance of these approaches in several domains, including Bernoulli games, a soccer meta-game, and Kuhn poker.
Subjects:
Multiagent Systems (cs.MA)
; Artificial Intelligence (cs.AI); Machine Learning (cs.LG)
Cite as:
arXiv:1909.09849
[cs.MA]
(or
arXiv:1909.09849v4
[cs.MA]
for this version)
https://doi.org/10.48550/arXiv.1909.09849
Focus to learn more
arXiv-issued DOI via DataCite
Submission history
From: Shayegan Omidshafiei [
view email
]
[v1]
Sat, 21 Sep 2019 16:05:31 UTC (568 KB)
[v2]
Wed, 30 Oct 2019 16:21:02 UTC (825 KB)
[v3]
Thu, 21 Nov 2019 10:05:19 UTC (825 KB)
[v4]
Fri, 10 Jan 2020 09:59:37 UTC (472 KB)
Full-text links:
Access Paper:
View a PDF of the paper titled Multiagent Evaluation under Incomplete Information, by Mark Rowland and 6 other authors
View PDF
TeX Source
view license
Current browse context:
cs.MA
< prev
|
next >
new
|
recent
|
2019-09
Change to browse by:
cs
cs.AI
cs.LG
References & Citations
NASA ADS
Google Scholar
Semantic Scholar
DBLP
- CS Bibliography
listing
|
bibtex
Mark Rowland
Shayegan Omidshafiei
Karl Tuyls
Julien Pérolat
Michal Valko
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