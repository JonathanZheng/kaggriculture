---
title: 'GitHub - digitalspecialists/halite4: Full code for our team''s top ten result
  in Kaggle''s Halite4 simulation challenge. · GitHub'
id: github-digitalspecialistshalite4-full-code-for-our-teams-top-ten-result-in-kaggl
tags:
- kaggriculture-agent-training-techniques-ab3404
- heuristic-wins
- compute-footnote
- imitation-learning
created: '2026-08-06T17:57:39.285020Z'
updated: '2026-08-06T19:43:03.838936Z'
source: https://github.com/digitalspecialists/halite4
source_domain: github.com
fetched_at: '2026-08-06T17:57:39.201940Z'
fetch_provider: crawl4ai
status: review
type: note
tier: ground_truth
content_type: code
deprecated: false
summary: '8th place of 1,143 teams in Halite IV (Kaggle 2020). KEY G2 DATUM: ''No
  ML bot had finished in the top ten of the three forerunner Halite competitions.
  In Halite 4, ML bots finished 5th and 8th.'' Their 8th-place entry = imitation-learning
  bot (semantic segmentation of game boards predicting next actions, trained on 11GB
  of games -> 120GB dataset, 5-20h on a strong consumer GPU) plus a manual heuristic
  bot that alone would have scored ~14th. So ML (imitation) beat their own heuristic
  by ~6 places, but the top 4 were non-ML (0Zeta 4th = rule-based). Documentation:
  Kaggle discussion 183312 (login-walled).'
utility_score: 15.0
---

[Skip to content](https://github.com/digitalspecialists/halite4#start-of-content)
You signed in with another tab or window. [Reload](https://github.com/digitalspecialists/halite4) to refresh your session. You signed out in another tab or window. [Reload](https://github.com/digitalspecialists/halite4) to refresh your session. You switched accounts on another tab or window. [Reload](https://github.com/digitalspecialists/halite4) to refresh your session. Dismiss alert
/ Public
  * [ Notifications ](https://github.com/login?return_to=%2Fdigitalspecialists%2Fhalite4) You must be signed in to change notification settings
  * [ Fork 1 ](https://github.com/login?return_to=%2Fdigitalspecialists%2Fhalite4)
  * [ Star  8 ](https://github.com/login?return_to=%2Fdigitalspecialists%2Fhalite4)


[**2** Branches](https://github.com/digitalspecialists/halite4/branches)[](https://github.com/digitalspecialists/halite4/tags)
Go to file
Open more actions menu
## Folders and files  
| Name  | Name  | Last commit message  | Last commit date  |  
| --- | --- | --- | --- |  
| 
## Latest commit
Sep 24, 2020 [2739eb9](https://github.com/digitalspecialists/halite4/commit/2739eb9c2a135716b92c66d3e3c90ded746c5135) · Sep 24, 2020
## History
[8 Commits](https://github.com/digitalspecialists/halite4/commits/master/)Open commit details 8 Commits  |  
|   |   |   | Sep 18, 2020  |  
|   |   | [Add code and write-up for rule-based bot](https://github.com/digitalspecialists/halite4/commit/22612d45d87a3d348ffcf821a22d44978e4edcc6 "Add code and write-up for rule-based bot")  | Sep 20, 2020  |  
|   |   |   | Sep 18, 2020  |  
|   |   |   | Sep 24, 2020  |  
| [halite_dataset_final.ipynb](https://github.com/digitalspecialists/halite4/blob/master/halite_dataset_final.ipynb "halite_dataset_final.ipynb")  | [halite_dataset_final.ipynb](https://github.com/digitalspecialists/halite4/blob/master/halite_dataset_final.ipynb "halite_dataset_final.ipynb")  |   | Sep 18, 2020  |  
| [halite_train_final.ipynb](https://github.com/digitalspecialists/halite4/blob/master/halite_train_final.ipynb "halite_train_final.ipynb")  | [halite_train_final.ipynb](https://github.com/digitalspecialists/halite4/blob/master/halite_train_final.ipynb "halite_train_final.ipynb")  |   | Sep 18, 2020  |  
|   |   |   | Sep 18, 2020  |  
| View all files |  
## Repository files navigation
[Halite 4](https://www.kaggle.com/c/halite/) was a competitive simulation challenge run by Kaggle in 2020. It is a 4 player resource management game where teams create agents to compete against other teams' agents.
This is the solution from team "KhaVo Dan Gilles Robga Tung". In a field of 1143 teams, we placed 8th and scored a Gold Medal. You can read our [solution description](https://www.kaggle.com/c/halite/discussion/183312). No ML bot had finished in the top ten of the three forerunner Halite competitions. In Halite 4, ML bots finished 5th and 8th.
Our solution includes code for:
  * A notebook to create a numpy dataset from episode.json's
  * A notebook to train a model based on the numpy dataset
  * Pretrained pytorch weights for the ML agent's model, if you don't want to train
  * A Machine Language driven imitation agent
  * A manual algorithm/heuristic bot


The ML solution uses semantic segmentation of game boards to predict best next actions for a fleet of competing ships, based on imitating thousands of previous competitor games.
If you want to train a model, first download [11GB of games](https://www.kaggle.com/robga/halitegames/). Processing the games with the dataset notebook will create a 120GB dataset suitable for training. Training can take anywhere from 5-20 hours on a strong consumer GPU.
Our team also included a manual algorithm/heuristic bot. In our stable of agents, this added diversity to prevent lower ranked agents reaching our ML bot. This manual bot would have scored position 14 on its own at time of writing.
Our team was
  * Kha Vo <https://www.kaggle.com/khahuras> <https://github.com/voanhkha>
  * Dan Grunberg <https://www.kaggle.com/solverworld>
  * Gilles Vandewiele <https://www.kaggle.com/group16>
  * Rob Gardiner <https://www.kaggle.com/robga> <https://github.com/digitalspecialists>
  * Tung M Phung <https://www.kaggle.com/tungmphung> <https://github.com/Mothaiba>


See you in Halite 5?
## About
Full code for our team's top ten result in Kaggle's Halite4 simulation challenge.
### Resources
### Stars
**8** stars
### Watchers
**3** watching
### Forks
[ fork](https://github.com/digitalspecialists/halite4/forks)
## 
  *   * [**Mothaiba** Phung Minh Tung](https://github.com/Mothaiba)
  * [**digitalspecialists** robga](https://github.com/digitalspecialists)


## Languages
  * [Python66.4%](https://github.com/digitalspecialists/halite4/search?l=python)
  * [Jupyter Notebook33.6%](https://github.com/digitalspecialists/halite4/search?l=jupyter-notebook)


You can’t perform that action at this time. 
