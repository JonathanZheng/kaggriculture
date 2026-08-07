---
title: '[2501.14925] Profiling Apple Silicon Performance for ML Training'
id: 250114925-profiling-apple-silicon-performance-for-ml-training
tags:
- kaggriculture-agent-training-techniques-ab3404
created: '2026-08-06T17:11:58.462755Z'
updated: '2026-08-06T17:18:07.995763Z'
source: https://arxiv.org/abs/2501.14925
source_domain: arxiv.org
fetched_at: '2026-08-06T17:11:58.462522Z'
fetch_provider: builtin
status: deprecated
type: note
tier: institutional
content_type: paper
deprecated: true
summary: Abstract-only arXiv landing page; superseded by full-text PDF note 'profiling-apple-silicon-performance-for-ml-training'
doi: arXiv:2501.14925
utility_score: 14.0
---

[2501.14925] Profiling Apple Silicon Performance for ML Training
Skip to main content
arXiv is now an independent nonprofit!
Learn more
×
Search arXiv
Press Enter to search ·
Advanced search
Computer Science > Performance
arXiv:2501.14925
(cs)
[Submitted on 24 Jan 2025 (
v1
), last revised 28 Jan 2025 (this version, v2)]
Title:
Profiling Apple Silicon Performance for ML Training
Authors:
Dahua Feng
,
Zhiming Xu
,
Rongxiang Wang
,
Felix Xiaozhu Lin
View a PDF of the paper titled Profiling Apple Silicon Performance for ML Training, by Dahua Feng and 3 other authors
View PDF
HTML (experimental)
Abstract:
Apple Silicon has attracted much attention for its performance and role in machine learning (ML) training. Unlike NVIDIA GPUs, which have traditionally dominated ML training, Apple Silicon has a significant difference in memory architecture. It uses Unified Memory, which integrates CPU and GPU memory instead of separate CPU memory and GPU VRAM. However, it is difficult to tell whether Unified Memory means more performance benefits.
This paper investigates the performance differences by training several large language model (LLM) workloads end-to-end under different memory scenarios. The results show a significant performance gap between Apple Silicon and NVIDIA GPUs. This paper attributes this gap to system-level factors such as page faults, power consumption, and kernel launch time. In addition, the performance difference of basic linear algebra subprograms (BLAS) on the NVIDIA GPUs and Apple Silicon chips is analyzed to further explain the observed gap.
Subjects:
Performance (cs.PF)
Cite as:
arXiv:2501.14925
[cs.PF]
(or
arXiv:2501.14925v2
[cs.PF]
for this version)
https://doi.org/10.48550/arXiv.2501.14925
Focus to learn more
arXiv-issued DOI via DataCite
Submission history
From: Dahua Feng [
view email
]
[v1]
Fri, 24 Jan 2025 21:31:11 UTC (17,821 KB)
[v2]
Tue, 28 Jan 2025 17:52:16 UTC (17,824 KB)
Full-text links:
Access Paper:
View a PDF of the paper titled Profiling Apple Silicon Performance for ML Training, by Dahua Feng and 3 other authors
View PDF
HTML (experimental)
TeX Source
view license
Current browse context:
cs.PF
< prev
|
next >
new
|
recent
|
2025-01
Change to browse by:
cs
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