---
title: 'GitHub - gnr8trAI-stack/kaggriculture: kaggle agriculture hackathon agent
  ecosystem · GitHub'
id: github-gnr8trai-stackkaggriculture-kaggle-agriculture-hackathon-agent-ecosystem
tags:
- kaggriculture-agent-training-techniques-ab3404
- kaggriculture-field-snapshot
created: '2026-08-06T17:59:12.835486Z'
updated: '2026-08-06T19:43:03.858869Z'
source: https://github.com/gnr8trAI-stack/kaggriculture
source_domain: github.com
fetched_at: '2026-08-06T17:59:12.752529Z'
fetch_provider: crawl4ai
status: review
type: note
tier: ground_truth
content_type: code
deprecated: false
summary: 'Kaggriculture agent repo (updated 2026-08-06): ''schema-safe adaptive heuristic
  agent'', deterministic seeded evaluation gating, stdlib-only standalone submission
  (dist/submission.py), no network/LLM in turn loop. Explicitly an experimental baseline
  not yet leaderboard-validated. Confirms heuristic-first posture of the current public
  field; states competition constraints verbatim (720 turns=24/day for 30 days, 1s
  timeout, 10 market orders, private shed/inventory/seed state).'
utility_score: 15.0
---

[Skip to content](https://github.com/gnr8trAI-stack/kaggriculture#start-of-content)
You signed in with another tab or window. [Reload](https://github.com/gnr8trAI-stack/kaggriculture) to refresh your session. You signed out in another tab or window. [Reload](https://github.com/gnr8trAI-stack/kaggriculture) to refresh your session. You switched accounts on another tab or window. [Reload](https://github.com/gnr8trAI-stack/kaggriculture) to refresh your session. Dismiss alert
/ Public
  * [ Notifications ](https://github.com/login?return_to=%2Fgnr8trAI-stack%2Fkaggriculture) You must be signed in to change notification settings
  * [ Fork 0 ](https://github.com/login?return_to=%2Fgnr8trAI-stack%2Fkaggriculture)
  * [ Star  1 ](https://github.com/login?return_to=%2Fgnr8trAI-stack%2Fkaggriculture)


[**13** Branches](https://github.com/gnr8trAI-stack/kaggriculture/branches)[](https://github.com/gnr8trAI-stack/kaggriculture/tags)
Go to file
Open more actions menu
## Folders and files  
| Name  | Name  | Last commit message  | Last commit date  |  
| --- | --- | --- | --- |  
| 
## Latest commit
Open commit detailssuccess Aug 4, 2026 [841baae](https://github.com/gnr8trAI-stack/kaggriculture/commit/841baae0cf26fe06a26cead9cf1910a1046e0ddd) · Aug 4, 2026
## History
[19 Commits](https://github.com/gnr8trAI-stack/kaggriculture/commits/main/)Open commit details 19 Commits  |  
| [.github/workflows](https://github.com/gnr8trAI-stack/kaggriculture/tree/main/.github/workflows "This path skips through empty directories")  | [.github/workflows](https://github.com/gnr8trAI-stack/kaggriculture/tree/main/.github/workflows "This path skips through empty directories")  | [Run tests against Kaggle environment dependency](https://github.com/gnr8trAI-stack/kaggriculture/commit/cb20988343023f5d0e9db0c23d4d6daf41b14450 "Run tests against Kaggle environment dependency")  | Aug 4, 2026  |  
|   |   |  [Freeze Agent V2 benchmark baseline (](https://github.com/gnr8trAI-stack/kaggriculture/commit/841baae0cf26fe06a26cead9cf1910a1046e0ddd "Freeze Agent V2 benchmark baseline \(#5\)

* Freeze Agent V2 reference policy

* Benchmark candidates against frozen Agent V2")[#5](https://github.com/gnr8trAI-stack/kaggriculture/pull/5)[)](https://github.com/gnr8trAI-stack/kaggriculture/commit/841baae0cf26fe06a26cead9cf1910a1046e0ddd "Freeze Agent V2 benchmark baseline \(#5\)

* Freeze Agent V2 reference policy

* Benchmark candidates against frozen Agent V2")  | Aug 4, 2026  |  
| [Document architecture and limitations](https://github.com/gnr8trAI-stack/kaggriculture/commit/96aae53ab5b9664c092d7a3d065945f7f4ea5b9b "Document architecture and limitations")  | Aug 4, 2026  |  
|   |   |  [Freeze Agent V2 benchmark baseline (](https://github.com/gnr8trAI-stack/kaggriculture/commit/841baae0cf26fe06a26cead9cf1910a1046e0ddd "Freeze Agent V2 benchmark baseline \(#5\)

* Freeze Agent V2 reference policy

* Benchmark candidates against frozen Agent V2")[#5](https://github.com/gnr8trAI-stack/kaggriculture/pull/5)[)](https://github.com/gnr8trAI-stack/kaggriculture/commit/841baae0cf26fe06a26cead9cf1910a1046e0ddd "Freeze Agent V2 benchmark baseline \(#5\)

* Freeze Agent V2 reference policy

* Benchmark candidates against frozen Agent V2")  | Aug 4, 2026  |  
|   |   |  [Add deterministic benchmark harness (](https://github.com/gnr8trAI-stack/kaggriculture/commit/50ba285cfce3aacb34afcb730ca84d46644d946f "Add deterministic benchmark harness \(#4\)

* Add deterministic benchmark harness

* Test benchmark summary calculations")[#4](https://github.com/gnr8trAI-stack/kaggriculture/pull/4)[)](https://github.com/gnr8trAI-stack/kaggriculture/commit/50ba285cfce3aacb34afcb730ca84d46644d946f "Add deterministic benchmark harness \(#4\)

* Add deterministic benchmark harness

* Test benchmark summary calculations")  | Aug 4, 2026  |  
|   |   | [Document initial agent lab](https://github.com/gnr8trAI-stack/kaggriculture/commit/786177042901f03d6a82319b3e7424df006e841c "Document initial agent lab")  | Aug 4, 2026  |  
|   |   |   | Aug 4, 2026  |  
|   |   | [Add development dependencies](https://github.com/gnr8trAI-stack/kaggriculture/commit/75894f2e0a45ddf2750daceb671ee38658aa8717 "Add development dependencies")  | Aug 4, 2026  |  
| View all files |  
## Repository files navigation
# Kaggriculture AI Agent Lab
Research and engineering workspace for the Kaggle **Kaggriculture** competition.
## Current status
This repository contains the first testable foundation:
  * schema-safe adaptive heuristic agent
  * deterministic local match runner
  * standalone submission builder
  * contract tests
  * architecture, strategy, rules and testing documentation
  * CI validation


The current policy is an **experimental baseline** , not yet a leaderboard-validated final agent. Strategy changes must be promoted only after deterministic seeded evaluation.
## Environment constraints
  * Two competing agents
  * 720 default turns: 24 turns/day for 30 days
  * One-second action timeout
  * Up to ten market orders per turn
  * Final reward is terminal cash
  * Public farm/market/town state; private shed/inventory/seed state
  * Dynamic prices driven by market inventory and town demand


## Setup

```
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
pytest
```

## Run local matches

```
python scripts/run_matches.py --games 20
```

## Build submission

```
python scripts/build_submission.py
```

The generated standalone file is written to `dist/submission.py`.
## Principles
  1. No network or LLM calls inside the turn loop.
  2. Standard-library-only final submission unless Kaggle availability is verified.
  3. Service existing assets before expansion.
  4. Treat unsold terminal inventory as a failure.
  5. Require seeded benchmark evidence for policy changes.
  6. Recheck live competition rules before final submission.


## About
kaggle agriculture hackathon agent ecosystem 
### Resources
### Stars
**1** star
### Watchers
**0** watching
### Forks
[ forks](https://github.com/gnr8trAI-stack/kaggriculture/forks)
## 
No releases published
## 
  * 

## Languages
  * [Python100%](https://github.com/gnr8trAI-stack/kaggriculture/search?l=python)


You can’t perform that action at this time. 
