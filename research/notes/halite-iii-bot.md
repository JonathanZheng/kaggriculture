---
title: Halite III Bot
id: halite-iii-bot
tags:
- kaggriculture-agent-training-techniques-ab3404
- halite
- heuristic-policy
- vectorization
created: '2026-08-06T16:46:01.059343Z'
updated: '2026-08-06T19:49:39.724357Z'
source: https://projects.johnqian.com/halite
source_domain: projects.johnqian.com
fetched_at: '2026-08-06T16:46:01.059063Z'
fetch_provider: builtin
status: evergreen
type: note
tier: practitioner
content_type: article
deprecated: false
summary: 'Personal writeup by a Halite III competitor who ranked #29 of ~4000 (#3
  among US university students) using a purely heuristic, no-ML bot. Instead of hard-coded
  states like ''collecting'' vs ''returning'', the bot computed a per-tile ''quality''
  score for every ship each turn (factoring in the ship''s current halite_amount and
  distance-weighted decay -- importance inversely proportional to squared distance)
  and greedily moved to the highest-quality adjacent tile. Explicitly states the bot
  had to use numpy for the weighted dot-product computation because the game''s 2-second-per-turn
  compute budget was ''too little time to do this much multiplication in pure Python''
  -- a direct precedent for needing vectorized numpy under Kaggriculture''s tighter
  1-second budget.'
utility_score: 15.0
---

Halite III Bot
Halite III Bot
play_arrow
Demo
code
Code
Two Sigma annually runs a very fun AI programming competition called
Halite
. I competed in the third edition and ranked
#29
of ~4000 players, putting me at #3 among US university students.
From the
official website
:
Halite III is a resource management game in which players build and command ships that explore the ocean and collect halite. Ships use halite as an energy source, and the player with the most stored halite at the end of the game is the winner.
Players begin play with a shipyard, and can use collected halite to build new ships. To efficiently collect halite, players must devise a strategy based on building ships and dropoff points. Ships can explore the ocean, collect halite, and store it in the shipyard or in dropoff points. Players interact by seeking inspiring competition, or by colliding ships to send both to the bottom of the sea.
Unlike most other bots, my bot didn't have hard states like "collecting halite" and "returning to base". Instead, I used a heuristic to estimate the quality of a location on the map for each ship given the ship's halite_amount and greedily moved to the highest quality adjacent location every turn. Many factors went into the heuristic, one being that when halite_amount is high, it's more attractive to be closer to home and away from enemies.
My main trick was simply processing a lot of data. When considering how good a location is for mining, every tile of halite on the map matters, but closer halite matters more. More precisely, the importance of a tile is inversely proportional to the square of its distance to the location in consideration. With this in mind, my heuristic made extensive use of this matrix and the dot product:
dropoff_weight_matrix = np.array([
    [0   , 0.1 , 0.2 , 0.3 , 0.43, 0.48, 0.53, 0.48, 0.43, 0.3 , 0.2 , 0.1 , 0   ],
    [0.1 , 0.2 , 0.3 , 0.43, 0.48, 0.53, 0.59, 0.53, 0.48, 0.43, 0.3 , 0.2 , 0.1 ],
    [0.2 , 0.3 , 0.43, 0.48, 0.53, 0.59, 0.63, 0.59, 0.53, 0.48, 0.43, 0.3 , 0.2 ],
    [0.3 , 0.43, 0.48, 0.53, 0.59, 0.63, 0.73, 0.63, 0.59, 0.53, 0.48, 0.43, 0.3 ],
    [0.43, 0.48, 0.53, 0.59, 0.63, 0.73, 0.81, 0.73, 0.63, 0.59, 0.53, 0.48, 0.43],
    [0.48, 0.53, 0.59, 0.63, 0.73, 0.81, 0.9 , 0.81, 0.73, 0.63, 0.59, 0.53, 0.48],
    [0.53, 0.59, 0.63, 0.73, 0.81, 0.9 , 1   , 0.9 , 0.81, 0.73, 0.63, 0.59, 0.53],
    [0.48, 0.53, 0.59, 0.63, 0.73, 0.81, 0.9 , 0.81, 0.73, 0.63, 0.59, 0.53, 0.48],
    [0.43, 0.48, 0.53, 0.59, 0.63, 0.73, 0.81, 0.73, 0.63, 0.59, 0.53, 0.48, 0.43],
    [0.3 , 0.43, 0.48, 0.53, 0.59, 0.63, 0.73, 0.63, 0.59, 0.53, 0.48, 0.43, 0.3 ],
    [0.2 , 0.3 , 0.43, 0.48, 0.53, 0.59, 0.63, 0.59, 0.53, 0.48, 0.43, 0.3 , 0.2 ],
    [0.1 , 0.2 , 0.3 , 0.43, 0.48, 0.53, 0.59, 0.53, 0.48, 0.43, 0.3 , 0.2 , 0.1 ],
    [0   , 0.1 , 0.2 , 0.3 , 0.43, 0.48, 0.53, 0.48, 0.43, 0.3 , 0.2 , 0.1 , 0   ]
])
I had to use
numpy
to compute dot products because we were restricted to 2 second of compute time per turn, which was too little time to do this much multiplication in pure Python.