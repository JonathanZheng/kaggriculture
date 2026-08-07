---
title: '[1911.08265] Mastering Atari, Go, Chess and Shogi by Planning with a Learned
  Model'
id: 191108265-mastering-atari-go-chess-and-shogi-by-planning-with-a-learned-model
tags:
- kaggriculture-agent-training-techniques-ab3404
- muzero
created: '2026-08-06T16:46:27.101574Z'
updated: '2026-08-06T17:08:09.925586Z'
source: https://arxiv.org/abs/1911.08265
source_domain: arxiv.org
fetched_at: '2026-08-06T16:46:27.101355Z'
fetch_provider: builtin
status: deprecated
type: note
tier: institutional
content_type: paper
deprecated: false
summary: '[1911.08265] Mastering Atari, Go, Chess and Shogi by Planning with a Learned
  Model'
doi: arXiv:1911.08265
utility_score: 15.0
---

[1911.08265] Mastering Atari, Go, Chess and Shogi by Planning with a Learned Model
Skip to main content
arXiv is now an independent nonprofit!
Learn more
×
Search arXiv
Press Enter to search ·
Advanced search
Computer Science > Machine Learning
arXiv:1911.08265
(cs)
[Submitted on 19 Nov 2019 (
v1
), last revised 21 Feb 2020 (this version, v2)]
Title:
Mastering Atari, Go, Chess and Shogi by Planning with a Learned Model
Authors:
Julian Schrittwieser
,
Ioannis Antonoglou
,
Thomas Hubert
,
Karen Simonyan
,
Laurent Sifre
,
Simon Schmitt
,
Arthur Guez
,
Edward Lockhart
,
Demis Hassabis
,
Thore Graepel
,
Timothy Lillicrap
,
David Silver
View a PDF of the paper titled Mastering Atari, Go, Chess and Shogi by Planning with a Learned Model, by Julian Schrittwieser and 11 other authors
View PDF
Abstract:
Constructing agents with planning capabilities has long been one of the main challenges in the pursuit of artificial intelligence. Tree-based planning methods have enjoyed huge success in challenging domains, such as chess and Go, where a perfect simulator is available. However, in real-world problems the dynamics governing the environment are often complex and unknown. In this work we present the MuZero algorithm which, by combining a tree-based search with a learned model, achieves superhuman performance in a range of challenging and visually complex domains, without any knowledge of their underlying dynamics. MuZero learns a model that, when applied iteratively, predicts the quantities most directly relevant to planning: the reward, the action-selection policy, and the value function. When evaluated on 57 different Atari games - the canonical video game environment for testing AI techniques, in which model-based planning approaches have historically struggled - our new algorithm achieved a new state of the art. When evaluated on Go, chess and shogi, without any knowledge of the game rules, MuZero matched the superhuman performance of the AlphaZero algorithm that was supplied with the game rules.
Subjects:
Machine Learning (cs.LG)
; Machine Learning (stat.ML)
Cite as:
arXiv:1911.08265
[cs.LG]
(or
arXiv:1911.08265v2
[cs.LG]
for this version)
https://doi.org/10.48550/arXiv.1911.08265
Focus to learn more
arXiv-issued DOI via DataCite
Related DOI
:
https://doi.org/10.1038/s41586-020-03051-4
Focus to learn more
DOI(s) linking to related resources
Submission history
From: Julian Schrittwieser [
view email
]
[v1]
Tue, 19 Nov 2019 13:58:52 UTC (3,106 KB)
[v2]
Fri, 21 Feb 2020 18:05:30 UTC (2,973 KB)
Full-text links:
Access Paper:
View a PDF of the paper titled Mastering Atari, Go, Chess and Shogi by Planning with a Learned Model, by Julian Schrittwieser and 11 other authors
View PDF
TeX Source
view license
Ancillary-file links:
Ancillary files
(
details
)
:
atari_evaluations.json
atari_repeatability.json
atari_results.json
atari_scaling.json
atari_trainX_evalX.json
board_game_elos.json
go_policy_improvement.json
go_scaling.json
pseudocode.py
qlearning_pacman_ablations.json
(5 additional files not shown)
You must enabled JavaScript to view entire file list.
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
1 blog link
(
what is this?
)
DBLP
- CS Bibliography
listing
|
bibtex
Julian Schrittwieser
Ioannis Antonoglou
Thomas Hubert
Karen Simonyan
Laurent Sifre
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