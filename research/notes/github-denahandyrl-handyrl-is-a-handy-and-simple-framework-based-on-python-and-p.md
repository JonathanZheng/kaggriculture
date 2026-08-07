---
title: 'GitHub - DeNA/HandyRL: HandyRL is a handy and simple framework based on Python
  and PyTorch for distributed reinforcement learning that is applicable to your own
  environments. · GitHub'
id: github-denahandyrl-handyrl-is-a-handy-and-simple-framework-based-on-python-and-p
tags:
- kaggriculture-agent-training-techniques-ab3404
- deep-rl
created: '2026-08-06T16:45:41.002860Z'
updated: '2026-08-06T19:43:03.873487Z'
source: https://github.com/DeNA/HandyRL
source_domain: github.com
fetched_at: '2026-08-06T16:45:41.002320Z'
fetch_provider: builtin
status: evergreen
type: note
tier: ground_truth
content_type: code
deprecated: false
summary: 'HandyRL (DeNA) is an open-source distributed RL framework in Python/PyTorch
  explicitly built for competitive multi-agent games, and is the framework behind
  the 1st-place Hungry Geese (Kaggle) solution and 5th-place Google Research Football
  solution. Architecture: a learner-worker split modeled on IMPALA, with the learner
  updating the model/controlling workers and workers asynchronously generating self-play
  episodes and evaluating trained models. Core algorithm is on-policy-friendly but
  implements off-policy-corrected policy gradient with selectable value/policy targets
  ranging from traditional Monte Carlo and TD(lambda) to V-trace and UPGO (the Update
  Policy by Greedy Optimization / ''Upgoing PolicyGradient'' target used in AlphaStar).
  No hardware or wall-clock training numbers are given on this landing page itself
  -- the repo README only states the framework supports ''large scale training'' with
  ''controllable high parallelism'' and points to a separate ''Large Scale Training''
  doc; the actual Hungry Geese compute budget must be found in the competition-specific
  writeup, not this repo page.'
utility_score: 17.0
---

*Suggested by [[github-fkanekokaggle_lux_ai-lux-ai-challenge-at-kaggle-github]] — base RL framework the off-policy V-trace/UPGO solution was built on*

GitHub - DeNA/HandyRL: HandyRL is a handy and simple framework based on Python and PyTorch for distributed reinforcement learning that is applicable to your own environments. · GitHub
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
DeNA
/
HandyRL
Public
Notifications
You must be signed in to change notification settings
Fork
45
Star
308
master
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
813 Commits
813 Commits
.github/
workflows
.github/
workflows
docs
docs
handyrl
handyrl
scripts
scripts
tests
tests
.gitignore
.gitignore
LICENSE
LICENSE
README.md
README.md
config.yaml
config.yaml
main.py
main.py
requirements.txt
requirements.txt
View all files
Repository files navigation
Quick to Start, Easy to Win
Prepare your own environment
Let’s start large-scale distributed reinforcement learning
Get your strong AI agent!
HandyRL is a handy and simple framework based on Python and PyTorch for distributed reinforcement learning that is applicable to your own environments. HandyRL focuses on a practicable algorithm and implementation to create a strong and winning AI in competitive games. For large scale training, HandyRL provides a controllable high parallelism power according to your environment.
More About HandyRL
Installation
Getting Started
Train AI Model for Tic-Tac-Toe
Documentation
Config Parameters
Large Scale Training
Train with Customized Environment
API
Use Cases
HandyRL is updated at the beginning of every month except for important updates. We appreciate all contributions. Please let us know if you find a bug or have a suggestion by creating an issue and a PR.
More About HandyRL
HandyRL mainly provides
a policy gradient algorithm with off-policy correction
.
From the perspective of stability and performance, the off-policy version policy gradient works fine in practice. So it’s a good first choice to create a baseline AI model.
You can use some off-policy variants of update methods (targets of policy and value) from traditional ones (monte carlo, TD(λ)) to novel ones (V-Trace, UPGO).
These items can be changed in
config.yaml
.
As a training architecture, HandyRL adopts
a learner-worker style architecture
like IMPALA.
The learner is a brain of training which updates a model and controls the workers.
The workers have two roles. They asynchronously generate episodes (trajectories) and evaluate trained models.
In episode generation, self-play is conducted as default.
Installation
Install dependencies
HandyRL supports Python3.7+. At first, copy or fork HandyRL repository to your environment. If you want to use this script in your private project, just copy the files to your project directory and modify it there.
git clone https://github.com/DeNA/HandyRL.git
cd HandyRL
Then, install additional libraries (e.g. numpy, pytorch). Or run it in a virtual environment or container (e.g. Docker).
pip3 install -r requirements.txt
To use games of kaggle environments (e.g. Hungry Geese) you can install also additional dependencies.
pip3 install -r handyrl/envs/kaggle/requirements.txt
Getting Started
Train AI Model for Tic-Tac-Toe
This section shows the training a model for
Tic-Tac-Toe
. Tic-Tac-Toe is a very simple game. You can play by googling "Tic-Tac-Toe".
Step 1: Set up configuration
Set
config.yaml
for your training configuration. When you run a training with Tic-Tac-Toe and batch size 64, set like the following:
env_args
:
env
:
'
TicTacToe
'
train_args
:
...
batch_size
:
64
...
NOTE:
Here is the list of games implemented in HandyRL
. All parameters are shown in
Config Parameters
.
Step 2: Train!
After creating the configuration, you can start training by running the following command. The trained models are saved in
models
folder every
update_episodes
described in
config.yaml
.
python main.py --train
Step 3: Evaluate
After training, you can evaluate the model against any models. The below code evaluate the model of epoch 1 for 100 games with 4 processes.
python main.py --eval models/1.pth 100 4
NOTE: Default opponent AI is random agent implemented in
evaluation.py
. You can change the agent with any of your agents.
Documentation
Config Parameters
shows a list of parameters of
config.yaml
.
Large Scale Training
is a procedure for large scale training remotely.
Train with Customized Environment
explains an interface of environment to create your own game.
API
shows entry-point APIs of
main.py
Use Cases
The 1st place solution in Hungry Geese (Kaggle)
The 5th place solution in Google Research Football with Manchester City F.C. (Kaggle)
About
HandyRL is a handy and simple framework based on Python and PyTorch for distributed reinforcement learning that is applicable to your own environments.
Topics
deep-learning
distributed-training
games
machine-learning
policy-gradient
pytorch
reinforcement-learning
Resources
Readme
License
Activity
Custom properties
Stars
308
stars
Watchers
10
watching
Forks
45
forks
Report repository
Used by
Contributors
Languages
You can’t perform that action at this time.