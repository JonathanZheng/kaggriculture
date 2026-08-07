---
title: 'GitHub - sidhantagar/ConnectX: This is a project extending the solution to
  the kaggle-connectx problem statement. Here I have made the frontend UI for the
  same and added some new features. · GitHub'
id: github-sidhantagarconnectx-this-is-a-project-extending-the-solution-to-the-kaggl
tags:
- kaggriculture-agent-training-techniques-ab3404
- connectx
created: '2026-08-06T17:58:40.633422Z'
updated: '2026-08-06T19:43:03.850139Z'
source: https://github.com/sidhantagar/ConnectX
source_domain: github.com
fetched_at: '2026-08-06T17:58:40.557719Z'
fetch_provider: crawl4ai
status: review
type: note
tier: ground_truth
content_type: code
deprecated: false
summary: 'ConnectX (Kaggle playground, 2020-2021): reinforcement-learning project
  extending the Kaggle ConnectX competition solution; variable board sizes 0-20, adjustable
  win conditions; combines RL with DP/minimax+alpha-beta optimization per the darkmatter2222
  analysis ranking it #1 among public ConnectX repos. Evidence that even the top public
  ConnectX approaches were RL+search hybrids rather than pure RL; no MCTS-dominant
  repos found.'
utility_score: 15.0
---

[Skip to content](https://github.com/sidhantagar/ConnectX#start-of-content)
You signed in with another tab or window. [Reload](https://github.com/sidhantagar/ConnectX) to refresh your session. You signed out in another tab or window. [Reload](https://github.com/sidhantagar/ConnectX) to refresh your session. You switched accounts on another tab or window. [Reload](https://github.com/sidhantagar/ConnectX) to refresh your session. Dismiss alert
/ Public
  * [ Notifications ](https://github.com/login?return_to=%2Fsidhantagar%2FConnectX) You must be signed in to change notification settings
  * [ Fork 3 ](https://github.com/login?return_to=%2Fsidhantagar%2FConnectX)
  * [ Star  10 ](https://github.com/login?return_to=%2Fsidhantagar%2FConnectX)


[**1** Branch](https://github.com/sidhantagar/ConnectX/branches)[](https://github.com/sidhantagar/ConnectX/tags)
Go to file
Open more actions menu
## Folders and files  
| Name  | Name  | Last commit message  | Last commit date  |  
| --- | --- | --- | --- |  
| 
## Latest commit
Mar 9, 2021 [c8ea200](https://github.com/sidhantagar/ConnectX/commit/c8ea200903ede152800f0c2efbe41a8a2b746641) · Mar 9, 2021
## History
[32 Commits](https://github.com/sidhantagar/ConnectX/commits/master/)Open commit details 32 Commits  |  
|   |   |   | Mar 8, 2021  |  
|   |   | [Added screenshots of the game](https://github.com/sidhantagar/ConnectX/commit/24bb3fe251218a08939f06c1855bad9495b1a050 "Added screenshots of the game

Added screen shots to be rendered in readme")  | Mar 8, 2021  |  
|   |   |   | Aug 31, 2020  |  
|   |   |   | Aug 26, 2020  |  
|   |   | [Added background to the Interface.](https://github.com/sidhantagar/ConnectX/commit/4b5619af7f6ee33b003b6106b1284dbc2cd15c1a "Added background to the Interface.")  | Aug 30, 2020  |  
|   |   | [Added Screenshots to Readme](https://github.com/sidhantagar/ConnectX/commit/c8ea200903ede152800f0c2efbe41a8a2b746641 "Added Screenshots to Readme")  | Mar 9, 2021  |  
|   |   |   | Sep 3, 2020  |  
|   |   |   | Aug 31, 2020  |  
|   |   |   | Aug 26, 2020  |  
|   |   |   | Aug 27, 2020  |  
|   |   |   | Aug 22, 2020  |  
|   |   | [Added background to the Interface.](https://github.com/sidhantagar/ConnectX/commit/4b5619af7f6ee33b003b6106b1284dbc2cd15c1a "Added background to the Interface.")  | Aug 30, 2020  |  
|   |   |   | Aug 29, 2020  |  
|   |   |   | Aug 31, 2020  |  
|   |   |   | Aug 26, 2020  |  
| View all files |  
## Repository files navigation
# ConnectX
This project in reinforcement learning has been inspired from the game of connect4 and is an extension to the Kaggle project of [ConnectX](https://github.com/sidhantagar/Kaggle-ConnectX). The game of connect4 consists of a 2D grid of 6 rows and 7 columns. In the game each of the two players take turns dropping a piece of their color in a column of their choice. The objective of the game is to connect 4 in a row horizontally vertically or diagonally. The game ends if either player achieves the objective or the board is full such that the player cannot make a move.
In the project the dimensions of the game board can be varied from 0-20 along each dimension thus creating more diverse and varied strategy profiles.Also we can change the target of the game from connecting 4 in a row to n (between 3-10.) This makes it impossible to use a predetermied stratedy such as one that exists for the conventional 6x7 board size in the connect 4 game. Thus I decided to use a heuristic
The game has 3 different modes of Player vs Player, Player vs AI and AI vs AI.
## About the AI agent:
  * The algorithm used in the agent is Minimax.
  * The Minimax tree is further deepend using Dynamic Programming as the agent uses a 2 step lookahead.
  * Useless branches of pruned using alpha-beta pruning in order to save precious computation time.
  * For a complete description of the agent, check out my [jupyter notebook](https://github.com/sidhantagar/Kaggle-ConnectX/blob/master/Simple%20Minimax%20Agent/Agent-Explanation.ipynb) where I have uploaded a detailed explanation of the same. Or you can also fork the [notebook on Kaggle](https://www.kaggle.com/sidagar/getting-1000-score-using-only-minimax) if you want to play aroung with the code for yourself.


## About the UI interface:
  * The UI interface has been developed in pygame.


## How to run the game:
  1. Install python(Preferably python3) on your PC.
  2. Use pip to install numpy pandas and pygame libraries.
  3. Download and extract all the files in this repository.
  4. Run Main_Menu.py


P.S: Running the game for the first time may take pygame considerably more time to load the interface.  
| Main Menu   | Editing Menu   | Game Modes   |  
| --- | --- | --- |  
| Sample Game play   | Game End   |  
| --- | --- |  
## About
This is a project extending the solution to the kaggle-connectx problem statement. Here I have made the frontend UI for the same and added some new features.
### Topics
[alpha-beta-pruning](https://github.com/topics/alpha-beta-pruning)[connectx](https://github.com/topics/connectx)[dynamic-programming](https://github.com/topics/dynamic-programming)[minimax](https://github.com/topics/minimax)[pygame](https://github.com/topics/pygame)[reinforcement-learning](https://github.com/topics/reinforcement-learning)
### Resources
### Stars
**10** stars
### Watchers
**0** watching
### Forks
[ forks](https://github.com/sidhantagar/ConnectX/forks)
## 
No releases published
## 
  * [**sidhantagar** Sidhant Agarwal](https://github.com/sidhantagar)
  * [**vishu6361** vishwajeet kumar](https://github.com/vishu6361)


## Languages
  * [Python100%](https://github.com/sidhantagar/ConnectX/search?l=python)


You can’t perform that action at this time. 
