---
title: 'GitHub - Lux-AI-Challenge/Lux-Design-S3: Repository for the Lux AI Challenge,
  season 3 @NeurIPS 24. Hosted on @kaggle · GitHub'
id: github-lux-ai-challengelux-design-s3-repository-for-the-lux-ai-challenge-season
tags:
- kaggriculture-agent-training-techniques
- environment-throughput
- lux-ai-s3
- jax-vectorization
- disanalogy
- kaggriculture-agent-training-techniques-ab3404
created: '2026-08-06T16:45:15.535452Z'
updated: '2026-08-06T19:43:03.867217Z'
source: https://github.com/Lux-AI-Challenge/Lux-Design-S3
source_domain: github.com
fetched_at: '2026-08-06T16:45:15.534899Z'
fetch_provider: builtin
status: evergreen
type: note
tier: ground_truth
content_type: code
deprecated: false
summary: 'Official Lux AI Season 3 (NeurIPS 2024) environment repo. States explicitly:
  ''Jax will already provide some decent CPU based parallelization for batch running
  the environment. A GPU or TPU however can increase the environment throughput much
  more however,'' and ships a benchmark script invoked as ''python .../benchmark_env.py
  -n 16384 -t 5'' — i.e. designed to batch-run 16,384 parallel environment instances
  for throughput testing. This is the CRITICAL DISANALOGY the batch was asked to surface:
  Lux S3''s entire training pipeline assumes a JAX-vectorized environment capable
  of tens of thousands of parallel steps, which is categorically unavailable to a
  pure single-threaded Python simulator like Kaggriculture''s. S3 introduces partial
  observability and a best-of-5 meta-learning match structure, both closer to Kaggriculture''s
  hidden-shed/hidden-seeds structure, but the RL results built on this repo do not
  transfer without the JAX throughput.'
utility_score: 13.0
---

GitHub - Lux-AI-Challenge/Lux-Design-S3: Repository for the Lux AI Challenge, season 3 @NeurIPS 24. Hosted on @kaggle · GitHub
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
Lux-AI-Challenge
/
Lux-Design-S3
Public
Notifications
You must be signed in to change notification settings
Fork
73
Star
342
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
200 Commits
200 Commits
docs
docs
kits
kits
lux-eye
lux-eye
src
src
.gitignore
.gitignore
CODE_OF_CONDUCT.md
CODE_OF_CONDUCT.md
CONTRIBUTING.md
CONTRIBUTING.md
LICENSE
LICENSE
README.md
README.md
View all files
Repository files navigation
Lux-Design S3
Welcome to the Lux AI Challenge Season 3, an official NeurIPS 2024 competition!
The Lux AI Challenge is a competition where competitors design agents to tackle a multi-variable optimization, resource gathering, and allocation problem in a 1v1 scenario against other competitors. In addition to optimization, successful agents must be capable of analyzing their opponents and developing appropriate policies to get the upper hand.
Unique to this season is the introduction of partial observability and meta-learning style competition. A game against an opponent is won when the team wins a best of 5 match series where each match uses the same randomized map and game parameters.
The full game rules/specs can be found
here
.
Getting Started
We recommend using a python package manager like conda/mamba to install the dependencies.
mamba create -n
"
lux-s3
"
"
python==3.11
"
git clone https://github.com/Lux-AI-Challenge/Lux-Design-S3/
pip install -e Lux-Design-S3/src
To verify your installation, you can run a match between two random agents:
luxai-s3 --help
luxai-s3 path/to/bot/main.py path/to/bot/main.py --output replay.json
Then upload the replay.json to the online visualizer here:
https://s3vis.lux-ai.org/
(a link on the lux-ai.org website will be up soon)
GPU Acceleration
Jax will already provide some decent CPU based parallelization for batch running the environment. A GPU or TPU however can increase the environment throughput much more however.
To install jax with GPU/TPU support, you can follow the instructions
here
.
To benchmark your throughput speeds, you can run
pip install pynvml psutil
python Lux-Design-S3/src/tests/benchmark_env.py -n 16384 -t 5 # 16384 envs, 5 trials each test
Starter Kits
Each supported programming language/solution type has its own starter kit.
The kits folder in this repository holds all of the available starter kits you can use to start competing and building an AI agent. The readme shows you how to get started with your language of choice and run a match. We strongly recommend reading through the documentation for your language of choice in the links below
Python
JS
Core Contributors
We like to extend thanks to the following users for their contributions to the Lux AI Season 3 competition:
@jmerle
(Visualizer)
About
Repository for the Lux AI Challenge, season 3
@NeurIPS
24. Hosted on
@Kaggle
www.kaggle.com/c/lux-ai-season-3
Topics
ai
competition
programming
Resources
Readme
Apache-2.0 license
Code of conduct
Code of conduct
Contributing
Contributing
Activity
Custom properties
Stars
342
stars
Watchers
10
watching
Forks
73
forks
Report repository
Releases
Packages
Used by
Contributors
Languages
You can’t perform that action at this time.