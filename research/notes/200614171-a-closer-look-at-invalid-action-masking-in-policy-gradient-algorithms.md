---
title: '[2006.14171] A Closer Look at Invalid Action Masking in Policy Gradient Algorithms'
id: 200614171-a-closer-look-at-invalid-action-masking-in-policy-gradient-algorithms
tags:
- kaggriculture-agent-training-techniques-ab3404
created: '2026-08-06T16:46:38.965346Z'
updated: '2026-08-06T17:08:09.929764Z'
source: https://arxiv.org/abs/2006.14171
source_domain: arxiv.org
fetched_at: '2026-08-06T16:46:38.965116Z'
fetch_provider: builtin
status: deprecated
type: note
tier: institutional
content_type: paper
deprecated: false
summary: '[2006.14171] A Closer Look at Invalid Action Masking in Policy Gradient
  Algorithms'
doi: arXiv:2006.14171
utility_score: 18.0
---

[2006.14171] A Closer Look at Invalid Action Masking in Policy Gradient Algorithms
Skip to main content
arXiv is now an independent nonprofit!
Learn more
×
Search arXiv
Press Enter to search ·
Advanced search
Computer Science > Machine Learning
arXiv:2006.14171
(cs)
[Submitted on 25 Jun 2020 (
v1
), last revised 31 May 2022 (this version, v3)]
Title:
A Closer Look at Invalid Action Masking in Policy Gradient Algorithms
Authors:
Shengyi Huang
,
Santiago Ontañón
View a PDF of the paper titled A Closer Look at Invalid Action Masking in Policy Gradient Algorithms, by Shengyi Huang and 1 other authors
View PDF
Abstract:
In recent years, Deep Reinforcement Learning (DRL) algorithms have achieved state-of-the-art performance in many challenging strategy games. Because these games have complicated rules, an action sampled from the full discrete action distribution predicted by the learned policy is likely to be invalid according to the game rules (e.g., walking into a wall). The usual approach to deal with this problem in policy gradient algorithms is to "mask out" invalid actions and just sample from the set of valid actions. The implications of this process, however, remain under-investigated. In this paper, we 1) show theoretical justification for such a practice, 2) empirically demonstrate its importance as the space of invalid actions grows, and 3) provide further insights by evaluating different action masking regimes, such as removing masking after an agent has been trained using masking. The source code can be found at
this https URL
Comments:
Accepted into the proceedings of International FLAIRS Conference Proceedings, Vol. 35 (2022)
Subjects:
Machine Learning (cs.LG)
; Artificial Intelligence (cs.AI); Machine Learning (stat.ML)
Cite as:
arXiv:2006.14171
[cs.LG]
(or
arXiv:2006.14171v3
[cs.LG]
for this version)
https://doi.org/10.48550/arXiv.2006.14171
Focus to learn more
arXiv-issued DOI via DataCite
Journal reference:
FLAIRS. Vol. 35 (2022)
Related DOI
:
https://doi.org/10.32473/flairs.v35i.130584
Focus to learn more
DOI(s) linking to related resources
Submission history
From: Shengyi Huang [
view email
]
[v1]
Thu, 25 Jun 2020 04:47:09 UTC (4,391 KB)
[v2]
Fri, 26 Jun 2020 19:15:38 UTC (4,392 KB)
[v3]
Tue, 31 May 2022 01:58:03 UTC (1,379 KB)
Full-text links:
Access Paper:
View a PDF of the paper titled A Closer Look at Invalid Action Masking in Policy Gradient Algorithms, by Shengyi Huang and 1 other authors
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
2020-06
Change to browse by:
cs
cs.AI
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
Santiago Ontañón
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