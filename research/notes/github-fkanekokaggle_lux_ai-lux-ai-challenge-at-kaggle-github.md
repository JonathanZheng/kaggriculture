---
title: 'GitHub - Fkaneko/kaggle_lux_ai: lux ai challenge at kaggle · GitHub'
id: github-fkanekokaggle_lux_ai-lux-ai-challenge-at-kaggle-github
tags:
- kaggriculture-agent-training-techniques
- deep-rl
- off-policy-rl
- vtrace-upgo
- autoregressive-action-space
- imitation-learning
- lux-ai-s1-mismatch
- kaggriculture-agent-training-techniques-ab3404
created: '2026-08-06T16:45:17.726126Z'
updated: '2026-08-06T19:43:03.870274Z'
source: https://github.com/Fkaneko/kaggle_lux_ai
source_domain: github.com
fetched_at: '2026-08-06T16:45:17.725458Z'
fetch_provider: builtin
status: evergreen
type: note
tier: ground_truth
content_type: code
deprecated: false
summary: 'Off-policy deep RL solution (V-trace / UPGO, via the HandyRL framework)
  for the Lux AI competition — this is Season 1 (2021, glmcdona''s Python gym port),
  not Season 2/3 as the batch expected; flagging the mismatch. Architecture: CNN encoder
  (image-captioning style) + LSTM decoder producing an autoregressive per-unit multi-agent
  policy, extending HandyRL''s single-agent tensors (episodes, steps, players, actions)
  to (episodes, steps, players, units, actions) with a fixed unit-ordering scheme
  (start from min-y unit, then nearest-neighbor chaining) to make the autoregressive
  decode well-defined. Compute: single machine, single NVIDIA GPU (''NVIDIA GPUx1''),
  NOT a GPU cluster. Reported learning curve over 800 training epochs (~500,000 self-play
  episodes): win rate vs. an imitation-learning baseline (~1350 rating) climbed from
  0.058 at epoch 100 to 0.750 at epoch 800, with tile-difference improving from -28.4
  to +15.1; training-from-random-weights RL alone reached only ~1200 rating, below
  the ~1350 imitation-learning baseline it was benchmarked against. UPGO converged
  faster than V-trace in the author''s tests. Author explicitly says the run wasn''t
  fully converged when the competition ended.'
utility_score: 12.0
---

GitHub - Fkaneko/kaggle_lux_ai: lux ai challenge at kaggle · GitHub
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
Fkaneko
/
kaggle_lux_ai
Public
Notifications
You must be signed in to change notification settings
Fork
1
Star
1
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
17 Commits
17 Commits
HandyRL
HandyRL
LuxPythonEnvGym
LuxPythonEnvGym
image
image
src
src
.gitignore
.gitignore
LICENSE
LICENSE
NOTICE
NOTICE
README.md
README.md
handyrl_lux_env.py
handyrl_lux_env.py
handyrl_main.py
handyrl_main.py
install.sh
install.sh
pyproject.toml
pyproject.toml
setup.cfg
setup.cfg
test_agents.py
test_agents.py
View all files
Repository files navigation
lux ai competition
Off policy reinforcement learning approach for Lux ai competition Kaggle
For the details of the competition, please check this page ->
Lux ai
Overview
I tried a off policy reinforcement learning, V-trace/UPGO.
Training from random weight, the score of my agent is ~1200, but
I think adding more training or other simple modification would improve the score.
Because remaining 1 or half day left when I confirmed the clear convergence of my rl algorithm...
model: based on
image caption
, task, encoder and lstm decoder architecture.
multi agent action space: using auto regressive policy,
arxiv
Extending handyrl : Extending
handyrl
to multi agent policy from single agent policy.
Specifically all tensors are replaced like this, (episodes, steps, players, actions) -> (episodes, steps, players, units, actions) and loss is modified for auto regressive style.
Decoder input:
making unique unit order: beginning from min y unit and then find the nearest neighbor unit repeatedly.
(x, y, cargo_space, fuel) for each unit. This 4 dim is converted into 32 dim through a linear layer.
unlike image cation model, we know the exact place of each unit that's why I directly use the unit position"s feature of the encoder, instead of the pooled feature.
UPGO is much faster for convergence than V-trace.
Reward: use intermediate reward, borrow from glmcdona's implementation and reduce unit part by 1/2 or 1/4.
kaggle notebook:
here
, you can check my agent of 1035 epoch(500,000 episodes).
This is my first reinforcement learning project and there might be some misunderstandings. Please be free to ask me if you find something weird.
How to run
This is a code for a kaggle competition and some part is not so clean right now.
I will fix such a part little by little.
environment
Ubuntu 18.04
Python with Anaconda/Mamba
NVIDIA GPUx1
Code&Package Installation
#
clone project
$PROJECT
=kaggle_lux_ai
$CONDA_NAME
=lux_ai
git clone https://github.com/Fkaneko/
$PROJECT
#
install project
cd
$PROJECT
conda create -n
$CONDA_NAME
python=3.7
conda activate
$CONDA_NAME
yes
|
bash install.sh
Training
Simply run followings
python
handyrl_main
.
py
-
t
# for reinforcement learning from random weight
Please check the
src/config/handyrl_config.yaml
for the default training configuration.
Also need to check the original
handyrl documentation
.
Testing
You can check your agent on a kaggle env like
this one
.
After training you will find the checkpoint under
./models
.
Learning Result
evaluate every 100 epochs
match 50 episodes with
imitation learning baseline model
(score ~1350) without internal unit move resolution.
100, 300 and 800 epoch models are visualized
here
epoch
win rate
tile diff
100
0.058
-28.4
200
0.212
-13.0
300
0.442
-0.0
400
0.615
10.4
500
0.731
15.4
600
0.673
9.7
700
0.712
14.1
800
0.750
15.1
License
Dependent repositories
There are forked repositories inside this repository. Please also check
NOTICE
LuxPythonEnvGym: MIT,
https://github.com/glmcdona/LuxPythonEnvGym
HandyRL:MIT,
https://github.com/DeNA/HandyRL
Code
MIT
About
lux ai challenge at kaggle
Topics
deep-learning
game-ai
kaggle
kaggle-competition
multi-agent-reinforcement-learning
reinforcement-learning
Resources
Readme
MIT license
Activity
Stars
1
star
Watchers
1
watching
Forks
1
fork
Report repository
Contributors
Languages
You can’t perform that action at this time.