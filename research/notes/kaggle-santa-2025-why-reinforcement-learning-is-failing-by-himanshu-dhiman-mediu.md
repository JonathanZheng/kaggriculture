---
title: 'Kaggle Santa 2025: Why “Reinforcement Learning” is Failing | by Himanshu Dhiman
  | Medium'
id: kaggle-santa-2025-why-reinforcement-learning-is-failing-by-himanshu-dhiman-mediu
tags:
- kaggriculture-agent-training-techniques-ab3404
created: '2026-08-06T17:24:24.391036Z'
updated: '2026-08-06T19:43:03.820551Z'
source: https://hmnshudhmn24.medium.com/kaggle-santa-2025-why-reinforcement-learning-is-failing-087f3f04fa97
source_domain: hmnshudhmn24.medium.com
fetched_at: '2026-08-06T17:24:24.337253Z'
fetch_provider: crawl4ai
status: review
type: note
tier: commentary
content_type: blog
deprecated: false
summary: Just another human trying to make sense of code and life.
---

[Sitemap](https://hmnshudhmn24.medium.com/sitemap/sitemap.xml)
[Open in app](https://play.google.com/store/apps/details?id=com.medium.reader&referrer=utm_source%3DmobileNavBar&source=---top_nav_layout_nav-----------------------------------------)
Sign up
Get app
Sign up
## Himanshu Dhiman
Just another human trying to make sense of code and life.
Follow writer
# Kaggle Santa 2025: Why “Reinforcement Learning” is Failing
Follow
3 min read Dec 21, 2025
Share
Press enter or click to view image in full size
Every December, Kaggle drops a “Santa” competition that ruins the holidays for thousands of data scientists. We expect a fun puzzle. We get a nightmare of Combinatorial Optimization.
This year’s edition, **“Santa 2025: The Christmas Tree Packing Challenge,”** is no exception. The goal? Pack $N$ irregular “Tree Polygons” into the smallest possible square bounding box for $N=1$ to $200$.
If you checked the leaderboard today (Dec 21), you noticed a trend: **Reinforcement Learning (RL) is getting crushed.**
Despite the massive hype around “Reasoning Models” and PPO agents this year, the top 100 teams aren’t using neural networks. They are using 1980s physics simulations. Here is why the “Old School” is winning, and how the pros are using LLMs to cheat the system.
## The Problem: Why RL Hates “Packing”
On paper, this looks like a game. _Place a tree, check for overlap, repeat._ Perfect for a DQN agent, right?
Wrong. The geometry kills the gradient.
  1. **Continuous Precision:** The leaderboard metric cares about floating-point precision to the 6th decimal. RL agents (which output discrete actions or probability distributions) struggle to make the “micro-adjustments” needed to squeeze a tree into a 0.001mm gap.
  2. **The “Collision” Cliff:** In packing, a move is either valid (reward = 1) or it overlaps by a pixel (reward = -100). This sparse, binary feedback loop makes it nearly impossible for an agent to “learn” a gradient. It doesn’t know _how_ to fix the overlap, just that it failed.


## The Solution: Simulated Annealing (on Steroids)
The “Secret Sauce” currently dominating the leaderboard is **Simulated Annealing (SA)** combined with **Lattice Generation**.
## Get Himanshu Dhiman’s stories in your inbox
Join Medium for free to get updates from this writer.
Subscribe
Subscribe
Remember me for faster sign in
Instead of training a model to _predict_ the position, teams are writing physics engines that _shake_ the box.
  * **High Temperature:** Randomly spin and throw trees into the box (Explorer Phase).
  * **Low Temperature:** Jiggle the trees by microscopic amounts to resolve collisions (Exploiter Phase).


The best solutions right now use a “Hybrid” strategy:
  * **N < 58:** Use Simulated Annealing to find unstructured, chaotic packings.
  * **N > 58:** Switch to “Crystalline Packing” (regular geometric lattices) which is mathematically superior for large numbers.


## The Twist: How LLMs are Actually Helping
If RL is dead, where is the AI?
Top competitors aren’t using LLMs to _solve_ the puzzle; they are using LLMs to **write the solver**.
Python is too slow for 10 billion annealing steps. The meta this year is to prompt Gemini 3 or Claude to:
“Rewrite this Python overlap-check function in Rust/C++ with AVX2 vectorization.”
We are seeing “Hybrid” workflows where the **Human** defines the heuristics, the **LLM** writes the highly optimized C++ kernels, and **Simulated Annealing** does the heavy lifting.
## The Starter Code: A Simple Annealer
If you want to jump in before the January deadline, don’t start with PyTorch. Start here.
Here is a conceptual snippet for a “Perturbation” mover — the heart of any good annealing solution.

```
import numpy as npimport mathdef anneal(layout, max_temps=10000):    # layout: Array of [x, y, rotation] for N trees    current_score = calculate_area(layout)    temperature = 1.0    cooling_rate = 0.9995        for i in range(max_temps):        # 1. Propose a Move (The "Shake")        # We only move ONE tree slightly to save compute        idx = np.random.randint(0, len(layout))        original_pos = layout[idx].copy()                # Perturb: Move x/y by small amount, rotate slightly        layout[idx][0] += np.random.normal(0, temperature)         layout[idx][1] += np.random.normal(0, temperature)        layout[idx][2] += np.random.normal(0, temperature * 10) # Rotate                # 2. Check Constraints (The "Wall")        if check_overlap(layout):            # Revert immediately if invalid            layout[idx] = original_pos            continue                    # 3. Acceptance Criteria (Metropolis-Hastings)        new_score = calculate_area(layout)        delta = new_score - current_score                # If better, accept. If worse, accept with prob based on Temp.        if delta < 0 or math.exp(-delta / temperature) > np.random.rand():            current_score = new_score        else:            layout[idx] = original_pos # Revert                    # Cool down        temperature *= cooling_rate            return layout, current_score# Pro Tip: Ask an LLM to convert 'check_overlap' to Cython for 100x speed.
```

The competition ends **January 30, 2026**. You have 40 days. Put down the Neural Network and pick up a physics textbook.
_(_**_Discussion:_**_Are you using a Lattice approach or pure Annealing for N=200? Let’s discuss strategy in the comments!)_
Follow
## [Written by Himanshu Dhiman](https://hmnshudhmn24.medium.com/?source=post_page---post_author_info--087f3f04fa97---------------------------------------)
Just another human trying to make sense of code and life.
Follow
