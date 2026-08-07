---
title: GitHub - digitalspecialists/hungrygeese · GitHub
id: github-digitalspecialistshungrygeese-github
tags:
- kaggriculture-agent-training-techniques-ab3404
- hungry-geese
created: '2026-08-06T16:46:06.892683Z'
updated: '2026-08-06T19:43:03.890090Z'
source: https://github.com/digitalspecialists/hungrygeese
source_domain: github.com
fetched_at: '2026-08-06T16:46:06.892198Z'
fetch_provider: builtin
status: evergreen
type: note
tier: ground_truth
content_type: code
deprecated: false
summary: 'Team ''THE GOOSE IS LOOSE'' Hungry Geese (Kaggle 2021) solution repo, finished
  7th of 879 teams at submission close (hoped for top-11 gold after 2-week playoff).
  This is a concrete public example of the hybrid learned-evaluation-plus-search design
  pattern the research query asks about: their single-file competition agent combines
  (1) a reinforcement-learning neural net trained with a customized fork of the HandyRL
  framework, (2) a lookahead search module ''similar in nature to the Stockfish chess
  engine'', (3) a floodfill algorithm to compute influence-area/territory desirability
  of candidate moves, and (4) bespoke hand-coded heuristics and rules used as guard
  rails and meta-logic layered on top of the learned+search components. This four-way
  hybrid (learned value/policy + explicit search + classical flood-fill space-control
  heuristic + hand-written safety rules) directly evidences that top competitive Kaggle
  simulation agents in this genre do not rely on a single technique but stack heuristics,
  search, and learning. The README references a separate lengthy ''solution description''
  (likely a Kaggle forum writeup) not yet fetched, which should contain the actual
  compute/training-time numbers.'
utility_score: 13.0
---

GitHub - digitalspecialists/hungrygeese · GitHub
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
digitalspecialists
/
hungrygeese
Public
Notifications
You must be signed in to change notification settings
Fork
1
Star
2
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
2 Commits
2 Commits
weights
weights
README.md
README.md
kaggle_public_agent.py
kaggle_public_agent.py
View all files
Repository files navigation
README.md
Hungry Geese
was a competitive simulation challenge run by Kaggle in 2021. It is a 4 player survival game where teams create agents (‘geese’) to compete against other teams' agents. It resembled the evergreen snake game, where your snake or goose had to stay alive on a small board amongst others.
This is the solution from our team "THE GOOSE IS LOOSE". In a field of 879 teams, we were placed 7th on the day of submission close. A two week play off period will reveal our true position somewhere in the top 20 but we hope for a top 11 gold medal. You can read our lengthy
solution description
.
Our solution is a single file agent as submitted to kaggle and includes
A Reinforcement Learning NN trained with a customised
HandyRL
framework.
A lookahead (LA) setup similar in nature to the
Stockfish
chess engine
A
Floodfill
algorithm to determine influence areas and desirability of moves.
Bespoke heuristics / rules as guard rails and meta logic.
Our team was
Rob Gardiner
https://www.kaggle.com/robga
https://github.com/digitalspecialists
Taaha Khan
https://www.kaggle.com/taahakhan
https://github.com/taaha-khan
Anton
https://www.kaggle.com/superant
https://github.com/Gerenuk
Corey Levison
https://www.kaggle.com/returnofsputnik
https://github.com/Quetzalcohuatl
Kha Vo
https://www.kaggle.com/khahuras
https://github.com/voanhkha
About
No description, website, or topics provided.
Resources
Readme
Activity
Stars
2
stars
Watchers
1
watching
Forks
1
fork
Report repository
Releases
Packages
Contributors
Languages
You can’t perform that action at this time.