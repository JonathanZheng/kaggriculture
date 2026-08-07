---
title: 'GitHub - takedarts/hungry-geese: The 5th place solution of Hungry Geese Competition
  in Kaggle. · GitHub'
id: github-takedartshungry-geese-the-5th-place-solution-of-hungry-geese-competition
tags:
- kaggriculture-agent-training-techniques-ab3404
- compute-footnote
- ppo
created: '2026-08-06T17:56:51.744160Z'
updated: '2026-08-06T19:43:03.836465Z'
source: https://github.com/takedarts/hungry-geese
source_domain: github.com
fetched_at: '2026-08-06T17:56:51.654304Z'
fetch_provider: crawl4ai
status: review
type: note
tier: ground_truth
content_type: code
deprecated: false
summary: '5th place Hungry Geese (Kaggle 2021). PPO-family solution in PyTorch: CNN
  models, self-play game-record generation, knowledge-distillation training step (train.py
  + distill.py). Compute footnote and full method in Kaggle discussion 263702 (login-walled,
  escalated to browser lane). Evidence the canonical learned wins in HG were PPO+self-play;
  complements HandyRL note (1st place used HandyRL off-policy PG).'
utility_score: 15.0
---

[Skip to content](https://github.com/takedarts/hungry-geese#start-of-content)
You signed in with another tab or window. [Reload](https://github.com/takedarts/hungry-geese) to refresh your session. You signed out in another tab or window. [Reload](https://github.com/takedarts/hungry-geese) to refresh your session. You switched accounts on another tab or window. [Reload](https://github.com/takedarts/hungry-geese) to refresh your session. Dismiss alert
/ Public
  * [ Notifications ](https://github.com/login?return_to=%2Ftakedarts%2Fhungry-geese) You must be signed in to change notification settings
  * [ Fork 0 ](https://github.com/login?return_to=%2Ftakedarts%2Fhungry-geese)
  * [ Star  3 ](https://github.com/login?return_to=%2Ftakedarts%2Fhungry-geese)


[**1** Branch](https://github.com/takedarts/hungry-geese/branches)[](https://github.com/takedarts/hungry-geese/tags)
Go to file
Open more actions menu
## Folders and files  
| Name  | Name  | Last commit message  | Last commit date  |  
| --- | --- | --- | --- |  
| 
## Latest commit
Atsushi TAKEDA [add link to kaggle discussion](https://github.com/takedarts/hungry-geese/commit/705ec793da816553811330ce1a101e05a58a5492) Aug 10, 2021 [705ec79](https://github.com/takedarts/hungry-geese/commit/705ec793da816553811330ce1a101e05a58a5492) · Aug 10, 2021
## History
[28 Commits](https://github.com/takedarts/hungry-geese/commits/main/)Open commit details 28 Commits  |  
|   | Aug 3, 2021  |  
|   | Aug 10, 2021  |  
|   | Aug 9, 2021  |  
|   |   | [add .DS_Store to ignore list](https://github.com/takedarts/hungry-geese/commit/e2b8de1bf99edcde4828790d04dc49ee7d368e95 "add .DS_Store to ignore list")  | Aug 10, 2021  |  
|   |   |   | Aug 10, 2021  |  
|   |   | [add link to kaggle discussion](https://github.com/takedarts/hungry-geese/commit/705ec793da816553811330ce1a101e05a58a5492 "add link to kaggle discussion")  | Aug 10, 2021  |  
| View all files |  
## Repository files navigation
# The 5th place solution of Hungry Geese Competition in Kaggle.
This is an implementation of the 5th place solution of Hungry Geese Competition in Kaggle. The details of the solution is described in [Kaggle Discussion](https://www.kaggle.com/c/hungry-geese/discussion/263702).
Main program codes are in following files:
  * `src/agent.py`: program code of goose agents
  * `src/model.py`: program code of CNN models


## Requirements
This implementation uses following libraries:
  * Pytorch: <https://pytorch.org/>
  * Kaggle Environments: <https://github.com/Kaggle/kaggle-environments>


## How to use
### Generate game records
Following command generates game records and saves it in the data directory.

```
python src/generate.py [--workers <num of threads>]

```

### Train a model
Following command trains a new model and saves it in the data directory.

```
python src/train.py [--workers <num of threads>]

```

### Train a distilled model
Following command trains a distilled model and saves it in the data directory.

```
python src/distill.py [--workers <num of threads>]

```

### Choose the strongest model
Following command evaluates the latest models and saves the strongest model at `data/99999_model.pkl`.

```
python src/evaluate.py [--workers <num of threads>]

```

### Make a submission file
Following command makes a submission file at `data/submission.py`.

```
python src/make.py <model file (*.pkl)>

```

## About
The 5th place solution of Hungry Geese Competition in Kaggle.
### Resources
### Stars
**3** stars
### Watchers
**1** watching
### Forks
[ forks](https://github.com/takedarts/hungry-geese/forks)
## 
No releases published
## 
  * [**takedarts** Atsushi TAKEDA](https://github.com/takedarts)


## Languages
  * [Python100%](https://github.com/takedarts/hungry-geese/search?l=python)


You can’t perform that action at this time. 
