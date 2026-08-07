---
title: '[2512.19726] Tiny, On-Device Decision Makers with the MiniConv Library'
id: 251219726-tiny-on-device-decision-makers-with-the-miniconv-library
tags:
- kaggriculture-agent-training-techniques-ab3404
created: '2026-08-06T17:12:17.860762Z'
updated: '2026-08-06T17:18:14.457238Z'
source: https://arxiv.org/abs/2512.19726
source_domain: arxiv.org
fetched_at: '2026-08-06T17:12:17.860495Z'
fetch_provider: builtin
status: deprecated
type: note
tier: institutional
content_type: paper
deprecated: true
summary: Abstract-only; superseded by full-text 'tiny-on-device-decision-makers-with-the-miniconv-library'
doi: arXiv:2512.19726
utility_score: 14.0
citation_count: 1
venue: arXiv.org
is_retracted: false
---

[2512.19726] Tiny, On-Device Decision Makers with the MiniConv Library
Skip to main content
arXiv is now an independent nonprofit!
Learn more
×
Search arXiv
Press Enter to search ·
Advanced search
Computer Science > Machine Learning
arXiv:2512.19726
(cs)
[Submitted on 17 Dec 2025]
Title:
Tiny, On-Device Decision Makers with the MiniConv Library
Authors:
Carlos Purves
View a PDF of the paper titled Tiny, On-Device Decision Makers with the MiniConv Library, by Carlos Purves
View PDF
HTML (experimental)
Abstract:
Reinforcement learning (RL) has achieved strong results, but deploying visual policies on resource-constrained edge devices remains challenging due to computational cost and communication latency. Many deployments therefore offload policy inference to a remote server, incurring network round trips and requiring transmission of high-dimensional observations. We introduce a split-policy architecture in which a small on-device encoder, implemented as OpenGL fragment-shader passes for broad embedded GPU support, transforms each observation into a compact feature tensor that is transmitted to a remote policy head. In RL, this communication overhead manifests as closed-loop decision latency rather than only per-request inference latency. The proposed approach reduces transmitted data, lowers decision latency in bandwidth-limited settings, and reduces server-side compute per request, whilst achieving broadly comparable learning performance by final return (mean over the final 100 episodes) in single-run benchmarks, with modest trade-offs in mean return. We evaluate across an NVIDIA Jetson Nano, a Raspberry Pi 4B, and a Raspberry Pi Zero 2 W, reporting learning results, on-device execution behaviour under sustained load, and end-to-end decision latency and scalability measurements under bandwidth shaping. Code for training, deployment, and measurement is released as open source.
Comments:
14 Pages, 5 Figures
Subjects:
Machine Learning (cs.LG)
; Artificial Intelligence (cs.AI)
Cite as:
arXiv:2512.19726
[cs.LG]
(or
arXiv:2512.19726v1
[cs.LG]
for this version)
https://doi.org/10.48550/arXiv.2512.19726
Focus to learn more
arXiv-issued DOI via DataCite
Submission history
From: Carlos Purves [
view email
]
[v1]
Wed, 17 Dec 2025 00:53:30 UTC (418 KB)
Full-text links:
Access Paper:
View a PDF of the paper titled Tiny, On-Device Decision Makers with the MiniConv Library, by Carlos Purves
View PDF
HTML (experimental)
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
2025-12
Change to browse by:
cs
cs.AI
References & Citations
NASA ADS
Google Scholar
Semantic Scholar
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