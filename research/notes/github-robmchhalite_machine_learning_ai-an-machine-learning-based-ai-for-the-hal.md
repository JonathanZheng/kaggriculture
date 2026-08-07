---
title: 'GitHub - RobMcH/Halite_Machine_Learning_AI: An machine learning based AI for
  the Halite III competition. · GitHub'
id: github-robmchhalite_machine_learning_ai-an-machine-learning-based-ai-for-the-hal
tags:
- kaggriculture-agent-training-techniques-ab3404
- halite
- thin-source
created: '2026-08-06T16:46:15.925852Z'
updated: '2026-08-06T19:43:03.897421Z'
source: https://github.com/RobMcH/Halite_Machine_Learning_AI
source_domain: github.com
fetched_at: '2026-08-06T16:46:15.925355Z'
fetch_provider: builtin
status: evergreen
type: note
tier: ground_truth
content_type: code
deprecated: false
summary: 'Thin GitHub repo: a Keras/TensorFlow bugfix of Two Sigma''s official broken
  ''ML starter bot'' for Halite III, plus bundled replay data from top competitors.
  No results, rankings, or methodology beyond stating the original starter kit code
  ''is broken in several ways and not working (at all).'' Useful only as a pointer
  to the existence and fragility of official ML starter-kit tooling, not as evidence
  of technique performance.'
utility_score: 11.0
---

GitHub - RobMcH/Halite_Machine_Learning_AI: An machine learning based AI for the Halite III competition. · GitHub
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
RobMcH
/
Halite_Machine_Learning_AI
Public
Notifications
You must be signed in to change notification settings
Fork
2
Star
4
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
4 Commits
4 Commits
docs
docs
hlt
hlt
train
train
ML_Bot.py
ML_Bot.py
README.md
README.md
halite.exe
halite.exe
parse.py
parse.py
run_game.bat
run_game.bat
run_game.sh
run_game.sh
View all files
Repository files navigation
Machine Learning Bot for the Halite III AI competition
This repository contains a machine learning bot for the Halite III AI competition
Halite.io
based on the
ML starter bot
. It is based on Keras and TensorFlow. The repository also contains training data consisting of replays of the best bots that participated in the competition.
Running and Training the Bot
The bot is run locally by executing the scripts run_game.bat (Windows) and run_game.sh (MacOS, Linux). For training the bot just run 'python3 ML_Bot.py', it will use all data contained in the '/train' folder.
Differences to the ML Starter Bot
The code for the ML starter bot on GitHub is broken in several ways and not working (at all). If you want to develop your own machine learning bot, you can this repository as a basis since I already fixed all the issues.
About
An machine learning based AI for the Halite III competition.
Topics
ai
artificial-intelligence
artificial-neural-networks
game-ai
halite3
halite3-competition
Resources
Readme
Activity
Stars
4
stars
Watchers
1
watching
Forks
2
forks
Report repository
Releases
Packages
Contributors
Languages
You can’t perform that action at this time.