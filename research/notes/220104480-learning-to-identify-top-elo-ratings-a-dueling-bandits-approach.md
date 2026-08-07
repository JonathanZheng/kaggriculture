---
title: '[2201.04480] Learning to Identify Top Elo Ratings: A Dueling Bandits Approach'
id: 220104480-learning-to-identify-top-elo-ratings-a-dueling-bandits-approach
tags:
- kaggriculture-agent-training-techniques-ab3404
- evaluation
- dueling-bandits
created: '2026-08-06T16:49:52.932723Z'
updated: '2026-08-06T17:08:09.949899Z'
source: https://arxiv.org/abs/2201.04480
source_domain: arxiv.org
fetched_at: '2026-08-06T16:49:52.932485Z'
fetch_provider: builtin
status: deprecated
type: note
tier: institutional
content_type: paper
deprecated: false
summary: '[2201.04480] Learning to Identify Top Elo Ratings: A Dueling Bandits Approach'
doi: arXiv:2201.04480
utility_score: 15.0
---

[2201.04480] Learning to Identify Top Elo Ratings: A Dueling Bandits Approach
Skip to main content
Search arXiv
Press Enter to search ·
Advanced search
Computer Science > Machine Learning
arXiv:2201.04480
(cs)
[Submitted on 12 Jan 2022 (
v1
), last revised 20 Jan 2022 (this version, v2)]
Title:
Learning to Identify Top Elo Ratings: A Dueling Bandits Approach
Authors:
Xue Yan
,
Yali Du
,
Binxin Ru
,
Jun Wang
,
Haifeng Zhang
,
Xu Chen
View a PDF of the paper titled Learning to Identify Top Elo Ratings: A Dueling Bandits Approach, by Xue Yan and 5 other authors
View PDF
Abstract:
The Elo rating system is widely adopted to evaluate the skills of (chess) game and sports players. Recently it has been also integrated into machine learning algorithms in evaluating the performance of computerised AI agents. However, an accurate estimation of the Elo rating (for the top players) often requires many rounds of competitions, which can be expensive to carry out. In this paper, to improve the sample efficiency of the Elo evaluation (for top players), we propose an efficient online match scheduling algorithm. Specifically, we identify and match the top players through a dueling bandits framework and tailor the bandit algorithm to the gradient-based update of Elo. We show that it reduces the per-step memory and time complexity to constant, compared to the traditional likelihood maximization approaches requiring $O(t)$ time. Our algorithm has a regret guarantee of $\tilde{O}(\sqrt{T})$, sublinear in the number of competition rounds and has been extended to the multidimensional Elo ratings for handling intransitive games. We empirically demonstrate that our method achieves superior convergence speed and time efficiency on a variety of gaming tasks.
Subjects:
Machine Learning (cs.LG)
; Multiagent Systems (cs.MA)
Cite as:
arXiv:2201.04480
[cs.LG]
(or
arXiv:2201.04480v2
[cs.LG]
for this version)
https://doi.org/10.48550/arXiv.2201.04480
Focus to learn more
arXiv-issued DOI via DataCite
Submission history
From: Xue Yan [
view email
]
[v1]
Wed, 12 Jan 2022 13:57:29 UTC (33,428 KB)
[v2]
Thu, 20 Jan 2022 02:43:21 UTC (27,608 KB)
Full-text links:
Access Paper:
View a PDF of the paper titled Learning to Identify Top Elo Ratings: A Dueling Bandits Approach, by Xue Yan and 5 other authors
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
2022-01
Change to browse by:
cs
cs.MA
References & Citations
NASA ADS
Google Scholar
Semantic Scholar
DBLP
- CS Bibliography
listing
|
bibtex
Yali Du
Jun Wang
Haifeng Zhang
Xu Chen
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