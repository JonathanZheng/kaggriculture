---
title: 'GitHub - shmyak-ai/lux-ai: The 19th place solution for the Kaggle competition
  Lux AI · GitHub'
id: github-shmyak-ailux-ai-the-19th-place-solution-for-the-kaggle-competition-lux-ai
tags:
- kaggriculture-agent-training-techniques
- imitation-learning
- self-play-rl
- lux-ai-s1-mismatch
- thin-source
- kaggriculture-agent-training-techniques-ab3404
created: '2026-08-06T16:45:18.974252Z'
updated: '2026-08-06T19:43:03.871798Z'
source: https://github.com/shmyak-ai/lux-ai
source_domain: github.com
fetched_at: '2026-08-06T16:45:18.973732Z'
fetch_provider: builtin
status: evergreen
type: note
tier: ground_truth
content_type: code
deprecated: false
summary: '19th-of-1178 solution for the Kaggle ''Lux AI'' competition — this is Season
  1 (2021, no season number in title, matches the 2021 competition naming convention),
  not S2/S3, flagging the mismatch to the batch''s S2/S3 focus. README states the
  repo mixes two technique families: (1) ''Imitation agents'' trained via supervised
  learning on match records downloaded through the Kaggle API to mimic top human/bot
  players, and (2) ''Self-taught agents'' trained via reinforcement learning on self-play
  matches. No architecture, compute budget, or throughput details are given in the
  README itself — thin source, but corroborates that a top-2% Lux S1 finish combined
  imitation learning with self-play RL rather than either alone.'
utility_score: 12.0
---

GitHub - shmyak-ai/lux-ai: The 19th place solution for the Kaggle competition Lux AI · GitHub
Skip to content
You signed in with another tab or window.
Reload
to refresh your session.
You signed out in another tab or window.
Reload
to refresh your session.
You switched accounts on another tab or window.
Reload
to refresh your session.
Dismiss alert
Uh oh!
There was an error while loading.
Please reload this page
.
shmyak-ai
/
lux-ai
Public
Notifications
You must be signed in to change notification settings
Fork
0
Star
0
main
Branches
Tags
Go to file
Code
Open more actions menu
Folders and files
Name
Name
Last commit message
Last commit date
Latest commit
History
172 Commits
172 Commits
lux_ai
lux_ai
.gitignore
.gitignore
LICENSE
LICENSE
README.md
README.md
main.py
main.py
match_downloader.ipynb
match_downloader.ipynb
resave.py
resave.py
run.sh
run.sh
run_configuration.py
run_configuration.py
setup.py
setup.py
View all files
Repository files navigation
Lux-ai
The repository provides machine learning based solutions for the
Lux AI Kaggle challenge
(
19th place of 1178: team shmyak
):
Imitation agents use match records downlodaded through the Kaggle API to mimic the best players (supervised learning);
Self-taught agents use reinforcement learning on self play matches.
The Lux AI Challenge is a competition where competitors design agents to tackle a multi-variable optimization, resource gathering, and allocation problem in a 1v1 scenario against other competitors.
In addition to optimization, successful agents must be capable of analyzing their opponents and developing appropriate policies to get the upper hand.
About
The 19th place solution for the Kaggle competition Lux AI
Resources
Readme
Apache-2.0 license
Activity
Custom properties
Stars
0
stars
Watchers
1
watching
Forks
0
forks
Report repository
Releases
Packages
Contributors
Languages
You can’t perform that action at this time.