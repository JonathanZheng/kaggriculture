---
title: 'GitHub - KASSII/Kaggle_LuxAI-s3: Kaggle LuxAI-S3 Solution Public Repository
  · GitHub'
id: github-kassiikaggle_luxai-s3-kaggle-luxai-s3-solution-public-repository-github
tags:
- kaggriculture-agent-training-techniques-ab3404
created: '2026-08-06T17:59:03.807315Z'
updated: '2026-08-06T19:43:03.856109Z'
source: https://github.com/KASSII/Kaggle_LuxAI-s3
source_domain: github.com
fetched_at: '2026-08-06T17:59:03.752199Z'
fetch_provider: crawl4ai
status: review
type: note
tier: ground_truth
content_type: code
deprecated: false
summary: 'NeurIPS 2024 Lux AI S3 4th-place public solution (KASSII): downloads episode
  data and trains an imitation-learning model to produce the submission; Python-only,
  no RL training reported - gray-literature evidence that IL from curated replays
  is a viable top-4 recipe under Kaggle CPU-only 1s-turn constraints.'
utility_score: 14.0
---

[Skip to content](https://github.com/KASSII/Kaggle_LuxAI-s3#start-of-content)
You signed in with another tab or window. [Reload](https://github.com/KASSII/Kaggle_LuxAI-s3) to refresh your session. You signed out in another tab or window. [Reload](https://github.com/KASSII/Kaggle_LuxAI-s3) to refresh your session. You switched accounts on another tab or window. [Reload](https://github.com/KASSII/Kaggle_LuxAI-s3) to refresh your session. Dismiss alert
/ **[Kaggle_LuxAI-s3](https://github.com/KASSII/Kaggle_LuxAI-s3) ** Public
  * [ Notifications ](https://github.com/login?return_to=%2FKASSII%2FKaggle_LuxAI-s3) You must be signed in to change notification settings
  * [ Fork 0 ](https://github.com/login?return_to=%2FKASSII%2FKaggle_LuxAI-s3)
  * [ Star  6 ](https://github.com/login?return_to=%2FKASSII%2FKaggle_LuxAI-s3)


[**1** Branch](https://github.com/KASSII/Kaggle_LuxAI-s3/branches)[](https://github.com/KASSII/Kaggle_LuxAI-s3/tags)
Go to file
Open more actions menu
## Folders and files  
| Name  | Name  | Last commit message  | Last commit date  |  
| --- | --- | --- | --- |  
| 
## Latest commit
Mar 25, 2025 [891fab8](https://github.com/KASSII/Kaggle_LuxAI-s3/commit/891fab8dfb7e4e8ba7fe820bd894e57dd514c52e) · Mar 25, 2025
## History
[4 Commits](https://github.com/KASSII/Kaggle_LuxAI-s3/commits/main/)Open commit details 4 Commits  |  
|   |   |   | Mar 18, 2025  |  
|   |   |   | Mar 20, 2025  |  
|   | Mar 20, 2025  |  
|   |   |   | Mar 20, 2025  |  
|   |   |   | Mar 18, 2025  |  
|   |   |   | Mar 20, 2025  |  
|   |   |   | Mar 18, 2025  |  
|   |   |   | Mar 25, 2025  |  
|   |   |   | Mar 20, 2025  |  
|   |   |   | Mar 20, 2025  |  
|   |   |   | Mar 20, 2025  |  
| View all files |  
## Repository files navigation
# NeurIPS 2024 - Lux AI Season3 4th Place Solution
This repository contains all scripts, including the training code for the 4th place solution in the kaggle NeurIPS 2024 - Lux AI Season 3 competition. For a detailed explanation of the solution, please refer to [this discussion](https://www.kaggle.com/competitions/lux-ai-season-3/discussion/569928).
## Setup
### Download episode data
Please refer to this [Notebook](https://www.kaggle.com/code/kuto0633/lux-ai-s3-download-episodes-from-meta-kaggle) to download the following Submission ID episode data.
  * 42704976
  * 42705163
  * 43152191
  * 43155694
  * 43212163
  * 43212846
  * 43276830


Place the downloaded episode data as follows `datas/scraping/{submission_id}/json/{episode_id}.json`
### Build python environment
Install uv and run the following command.

```
$ uv sync

```

The following command executes the entire process, including data preparation, IL model training, and submission creation:

```
$ bash run_all.sh

```

## About
Kaggle LuxAI-S3 Solution Public Repository
### Resources
### Stars
**6** stars
### Watchers
**1** watching
### Forks
[ forks](https://github.com/KASSII/Kaggle_LuxAI-s3/forks)
## 
No releases published
## 
  * 

## Languages
  * [Python96.6%](https://github.com/KASSII/Kaggle_LuxAI-s3/search?l=python)
  * [Shell3.4%](https://github.com/KASSII/Kaggle_LuxAI-s3/search?l=shell)


You can’t perform that action at this time. 
