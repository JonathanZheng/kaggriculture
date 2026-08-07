---
title: 'GitHub - farm-gym/farm-gym: Farming Environment Gym factory for Reinforcement
  Learning · GitHub'
id: github-farm-gymfarm-gym-farming-environment-gym-factory-for-reinforcement-learni
tags:
- kaggriculture-agent-training-techniques-ab3404
created: '2026-08-06T17:58:59.825164Z'
updated: '2026-08-06T19:43:03.855051Z'
source: https://github.com/farm-gym/farm-gym
source_domain: github.com
fetched_at: '2026-08-06T17:58:59.729316Z'
fetch_provider: crawl4ai
status: review
type: note
tier: ground_truth
content_type: code
deprecated: false
summary: 'FarmGym GitHub repo (Inria, Lavrut/Gautron et al.): Farm-gym modular RL
  platform for stochastic agronomic games; farm-sim with stochastic weather/market
  dynamics; paper itself is on HAL behind Anubis wall (escalated #20). Repo listing
  confirms platform exists, active until Aug 2025.'
utility_score: 15.0
---

[Skip to content](https://github.com/farm-gym/farm-gym#start-of-content)
You signed in with another tab or window. [Reload](https://github.com/farm-gym/farm-gym) to refresh your session. You signed out in another tab or window. [Reload](https://github.com/farm-gym/farm-gym) to refresh your session. You switched accounts on another tab or window. [Reload](https://github.com/farm-gym/farm-gym) to refresh your session. Dismiss alert
###  Uh oh! 
There was an error while loading. [Please reload this page](https://github.com/farm-gym/farm-gym).
/ Public
  * [ Notifications ](https://github.com/login?return_to=%2Ffarm-gym%2Ffarm-gym) You must be signed in to change notification settings
  * [ Fork 7 ](https://github.com/login?return_to=%2Ffarm-gym%2Ffarm-gym)
  * [ Star  24 ](https://github.com/login?return_to=%2Ffarm-gym%2Ffarm-gym)


[**1** Branch](https://github.com/farm-gym/farm-gym/branches)[](https://github.com/farm-gym/farm-gym/tags)
Go to file
Open more actions menu
## Folders and files  
| Name  | Name  | Last commit message  | Last commit date  |  
| --- | --- | --- | --- |  
| 
## Latest commit
failure Aug 22, 2025 [cde92be](https://github.com/farm-gym/farm-gym/commit/cde92be6668603b8f5fd66d9a32930869cb74624) · Aug 22, 2025
## History
[223 Commits](https://github.com/farm-gym/farm-gym/commits/main/)Open commit details 223 Commits  |  
| [.github/workflows](https://github.com/farm-gym/farm-gym/tree/main/.github/workflows "This path skips through empty directories")  | [.github/workflows](https://github.com/farm-gym/farm-gym/tree/main/.github/workflows "This path skips through empty directories")  |   | Oct 28, 2023  |  
|   |   |   | Nov 3, 2022  |  
|   | Aug 22, 2025  |  
|   |   |   | Mar 20, 2024  |  
|   |   |   | Aug 22, 2025  |  
|   |   |   | Aug 22, 2025  |  
|   | Aug 22, 2025  |  
|   |   |   | Dec 6, 2023  |  
|   |   |   | Nov 16, 2022  |  
|   |   |   | Nov 14, 2022  |  
|   |   |   | Nov 3, 2022  |  
|   |   | [add yaml of test to Manifest](https://github.com/farm-gym/farm-gym/commit/db679a644d9d88f0fbbb6ea1828014d739f7a550 "add yaml of test to Manifest")  | Feb 15, 2023  |  
|   |   |   | Aug 22, 2025  |  
|   |   | Dec 6, 2023  |  
|   |   | [Update pytest path for CI](https://github.com/farm-gym/farm-gym/commit/8e071cc7b80ac1b89cee1674151f85592933b964 "Update pytest path for CI")  | Jul 6, 2023  |  
|   |   | [Added tensorflow and tensorboard to requirements](https://github.com/farm-gym/farm-gym/commit/dfbdf2f8517fa93cb7bf2e20464cfaba4bccf250 "Added tensorflow and tensorboard to requirements")  | Jul 11, 2023  |  
|   |   |   | Nov 3, 2022  |  
|   |   |   | Dec 6, 2023  |  
| View all files |  
## Repository files navigation
# FarmGym
FarmGym is a Farming Environment Gym factory intended to model sequential decision-making on farms seen as dynamical system with many entities interacting. FarmGym offers the possibility to build ad-hoc games by specifying a farm with different entities, different rules and scores. This enables to consider from very simple to highly complicated environments. The following [user-guide](https://github.com/farm-gym/farm-gym/blob/main/FarmGym.pdf) contains detailed presentation of FarmGym.
## About this project
#### Authors
Odalric-Ambrym Maillard (v2) and Thomas Carta (v1)
**Principal contact** :
  * first name: odalric-ambrym
  * last name: maillard
  * institute: inria
  * country: france
  * email: first name . last name @ institute . fr


#### Acknowledgements
This work has been supported by the French Ministry of Higher Education and Research, Hauts-de-France region, Inria within the team-project Scool and the MEL. The authors acknowledge the funding of the I-Site ULNE regarding project R-PILOTE-19-004-APPRENF, and the project A-EX SR4SG of Inria. We also thank the French Agricultural Research Centre for International Development (CIRAD) for insightful discussions. We thank the contribution of Thomas Carta, who started working on an earlier version (v1) of this project during his internship at Scool in summer 2020. We thank Romain Gautron (CIRAD/CGIAR) and Timothée Mathieu (Inria) for valuable inputs.
### Citing FarmGym
If you use `FarmGym` in your publications, please cite us following this Bibtex entry:

```
@inproceedings{maillard2023farm,
  title={Farm-gym: A modular reinforcement learning platform for stochastic agronomic games},
  author={Maillard, Odalric-Ambrym and Mathieu, Timoth{\'e}e and Basu, Debabrota},
  booktitle={Artificial Intelligence for Agriculture and Food Systems (AIAFS)},
  year={2023}
}
```

#### Contributing
Any new issue is welcomed! If you want to actively contribute, you can check issues with the **wishlist** tag.
## Getting started
The following [user-guide](https://github.com/farm-gym/farm-gym/blob/main/FarmGym.pdf) contains detailed presentation of FarmGym.
### Illustrative notebooks
As a first illustration of farm-gym, one can look at the following colab notebooks: the first is an "Interactive farm" the second is a notebook in which we train a basic PPO agent on the same farm . The first notebook allow a user to be the agent, by inputing manually the actions to play on a 1x1 farm containing beans with pests and weeds. The second notebook is a very basic implementation of PPO on the same farm. These notebooks were made using [rlberry-farms](https://github.com/farm-gym/rlberry-farms) which is a collection of two very simple farms on which one can try some classical RL algorithms with [rlberry](https://github.com/rlberry-py/rlberry) library. Finally, you can find a complete **Tutorial** notebook here: 
### Packages
It is recommended to use gym version >= 0.25.2, due to better support of dictionaries to define Spaces.
### Entities
Minimal entities to define a farm are the Weather, the Soil and the Plant. Additional entities can be added, such as Birds, Pests, Weeds, or Facilities (e.g. Scarescrow, Hedge) and Fertilizers. Each entity offers a list of actions made available to the learner.
### Rules
The rules typically specify the initial and stopping conditions of the game, the subset of actions allowed for the considered game, or the number of actions allowed each day.
### Score
The score may incorporate several features such as yield, biodiversity, resource usage, and specifies the cost of each action.
### Games
Specifying various entities, rules and scores enables to generate various games. FarmGym comes with a bunch of predefined games that can be seen as illustrative examples to build user-defined games.
### Minimal environment

```
import gym
from farmgym.v2.games.farms_1x1.clay_corn.farm import env

farm = env()

is_done = False
while not is_done:
    obs, reward, is_done, info = farm.step(farm.action_space.sample())
```

Note however that a FarmGym environment implements AO-MDP (Actively-observed Markov Decision Processes), and not just PO-MDP. This can be recasted into a two-stage PD-MDP, alternating between observation steps and intervention steps. Using the gym PO-MDP approach, the action space combines all observation-actions and intervention-actions, so that asking random actions may generate observation-actions at intervention steps or intervention-actions at observation steps.
Alternatively, one may want to separate between observation and intervention times, and asks random observation-action or random interention-action at the appropriate time. We provide such an example below, here using the farmgym_step function instead of step.

```
import gym
from farmgym.v2.games.farms_1x1.clay_corn.farm import env

farm = env()

is_done = False
while not is_done:
    observation_schedule = []
    observation_schedule.append(farm.random_allowed_observation())
    obs1, _, _, info = farm.farmgym_step(observation_schedule)
    obs_cost = info['observation cost']

    intervention_schedule = []
    intervention_schedule.append(farm.random_allowed_intervention())
    obs2, reward, is_done, info = farm.farmgym_step(intervention_schedule)
    int_cost= info["intervention cost"]
```

The difference between step and farmgym_step is the format of the action given as input. Any gym action can be converted into its corresponding farm_gym format using farm.gymaction_to_farmgymaction.
### Logging
To know what happened in the farm at time of death, use the debug log-level

```
import logging
logging.basicConfig()
logging.getLogger().setLevel(logging.DEBUG)
```

### Rendering
The basic rendering option is to print a farm, which output a text representation of the farm with all entities and available actions. When rendering is called with farm.render(), the environment produces an image representing the farm at the current day. Once a game is done, it is possible to assemble all these images into a movie, calling the method generate_video. It is also possible to generate a gif using the method generatee_gif. Further, we store all these figures and the movie in a sub-folder for convenience.

```
import gym
from farmgym.v2.games.farms_1x1.clay_corn.farm import env
from farmgym.v2.farm import generate_video

import os
import time
time_tag = time.time()
os.mkdir("run-" + str(time_tag))
os.chdir("run-" + str(time_tag))

farm = env()

is_done = False
while not is_done:
    farm.render()
    obs, reward, is_done, info = farm.step(farm.action_space.sample())
generate_video(image_folder='.', video_name='farm.avi')
```

### Monitoring
A FarmGym environment typically comes with many states. It is possible for the developer to monitor such variables. It is possible to do usingthe method farm.add_monitoring(var), where var is the list of considered variables.
### Complete gym example
We detail another way to try an environment below. The method register_all scans for all environments defined in farmgym and register them to gym. It outputs the list of names of each environment. Then, the method run from farmgym.v2.games.rungame runs a complete game, collects rewards and costs, gather all rendered images if asked, and output all this in a sub-folder. It also tests is the environment is compatible with gym.

```
import gym
from farmgym.v2.games.register_all import register_all
from farmgym.v2.games.rungame import run_randomactions

env_list=register_all()

env = gym.make(env_list[2],100)
farm = env.unwrapped
run_randomactions(farm,max_steps=100,render=True, monitoring=False)
```

You can find further examples in the tests folder.
## Plants
You can grow several plants.
Beans
Corns
Tomatoes
## Examples
### Basic farm
This is an example of a 1x1 field with a Weather, Soil and Plant entity. The Plant is Corn and Soil is Clay. Here the learner succesfully harvest, although perhaps a little early.
A basic farm
### More complex farm
Below is an example of a more complex 3x4 farm, with Weather, Soil, Plant and Fertilizer entities. The Plant is a Corn and soil is clay.
A more complex farm
Below is another example of a more complex 3x4 farm, with Weather, Soil, Plant, Weeds but also Herbicides entities. The Plant is a Tomato and soil is sand. Note that here, the learner has waited too long and the tomatoes have rotten before being harvested.
A more complex farm
Another example when the plant is Beans and the soil is clay. Here the learner has harvested at the correct time.
A more complex farm
### Difficult farm game
Finally, below is a harder game, showing a 3x4 farm with Weather, Soil, Plant, Fertilizer, but also Birds, Pests, Weeds, Pollinators entities. There are also Facility entity, which enables to put a scarecrow and Cide entity. Here the random agent fails due to combination of all these effects.
A difficult game
## About
Farming Environment Gym factory for Reinforcement Learning
[farm-gym.readthedocs.io/en/latest/](https://farm-gym.readthedocs.io/en/latest/)
### Topics
[farming](https://github.com/topics/farming)[reinforcement-learning](https://github.com/topics/reinforcement-learning)
### Resources
[BSD-3-Clause license](https://github.com/farm-gym/farm-gym#BSD-3-Clause-1-ov-file)
### Stars
**24** stars
### Watchers
**3** watching
### Forks
[ forks](https://github.com/farm-gym/farm-gym/forks)
## 
No releases published
## 
  * [**brahimdriss** Brahim](https://github.com/brahimdriss)
  *   * [**Odalric-Ambrym** Odalric-Ambrym Maillard](https://github.com/Odalric-Ambrym)


## Languages
  * [Python100%](https://github.com/farm-gym/farm-gym/search?l=python)


You can’t perform that action at this time. 
