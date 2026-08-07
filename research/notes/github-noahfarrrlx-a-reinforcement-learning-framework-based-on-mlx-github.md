---
title: 'GitHub - noahfarr/rlx: A reinforcement learning framework based on MLX. ·
  GitHub'
id: github-noahfarrrlx-a-reinforcement-learning-framework-based-on-mlx-github
tags:
- kaggriculture-agent-training-techniques-ab3404
created: '2026-08-06T17:58:27.526028Z'
updated: '2026-08-06T19:43:03.846412Z'
source: https://github.com/noahfarr/rlx
source_domain: github.com
fetched_at: '2026-08-06T17:58:27.468039Z'
fetch_provider: crawl4ai
status: review
type: note
tier: ground_truth
content_type: code
deprecated: false
summary: 'RLX (noahfarr/rlx, 260 stars): MLX-native RL framework for Apple Silicon
  - envs, buffers and learner all on-device end-to-end (Metal), claims >1M env steps/s
  on Apple silicon, CleanRL-style PPO/A2C/SAC/DQN/TD3/REINFORCE; caveat: environments
  must be MLX-native (Kaggriculture sim would need a rewrite to benefit).'
utility_score: 14.0
---

[Skip to content](https://github.com/noahfarr/rlx#start-of-content)
You signed in with another tab or window. [Reload](https://github.com/noahfarr/rlx) to refresh your session. You signed out in another tab or window. [Reload](https://github.com/noahfarr/rlx) to refresh your session. You switched accounts on another tab or window. [Reload](https://github.com/noahfarr/rlx) to refresh your session. Dismiss alert
/ Public
  * [ Notifications ](https://github.com/login?return_to=%2Fnoahfarr%2Frlx) You must be signed in to change notification settings
  * [ Fork 19 ](https://github.com/login?return_to=%2Fnoahfarr%2Frlx)
  * [ Star  260 ](https://github.com/login?return_to=%2Fnoahfarr%2Frlx)


[**2** Branches](https://github.com/noahfarr/rlx/branches)
Go to file
Open more actions menu
## Folders and files  
| Name  | Name  | Last commit message  | Last commit date  |  
| --- | --- | --- | --- |  
| 
## Latest commit
[Update SAC/TD3 to use mlx envs](https://github.com/noahfarr/rlx/commit/b67e0c0e127341a1e79a42c5cd4929c0806c8e40) Jul 1, 2026 [b67e0c0](https://github.com/noahfarr/rlx/commit/b67e0c0e127341a1e79a42c5cd4929c0806c8e40) · Jul 1, 2026
## History
[59 Commits](https://github.com/noahfarr/rlx/commits/main/)Open commit details 59 Commits  |  
| [.github/workflows](https://github.com/noahfarr/rlx/tree/main/.github/workflows "This path skips through empty directories")  | [.github/workflows](https://github.com/noahfarr/rlx/tree/main/.github/workflows "This path skips through empty directories")  | [docs/build: rewrite README, add publish workflow, bump to 1.0.0](https://github.com/noahfarr/rlx/commit/5551ccb1b50d61b2c47cfd2752eb7433a1edd70f "docs/build: rewrite README, add publish workflow, bump to 1.0.0

Rewrite README for the new package layout and examples-based CLI; add a
PyPI publish GitHub Action \(uv build + trusted publishing on release\);
bump version to 1.0.0.")  | Jun 30, 2026  |  
|   |   | [Update SAC/TD3 to use mlx envs](https://github.com/noahfarr/rlx/commit/b67e0c0e127341a1e79a42c5cd4929c0806c8e40 "Update SAC/TD3 to use mlx envs")  | Jul 1, 2026  |  
| [Update SAC/TD3 to use mlx envs](https://github.com/noahfarr/rlx/commit/b67e0c0e127341a1e79a42c5cd4929c0806c8e40 "Update SAC/TD3 to use mlx envs")  | Jul 1, 2026  |  
|   |   |   | Dec 1, 2025  |  
|   |   |   | Oct 8, 2025  |  
|   |   |   | Jan 23, 2024  |  
|   |   |   | Jul 1, 2026  |  
|   |   | [docs/build: mark 1.0.0 production-ready and document all environments](https://github.com/noahfarr/rlx/commit/aea177525c6b4dd6c77d0451ad10a5cf2140bee3 "docs/build: mark 1.0.0 production-ready and document all environments

Set the package status classifier to Production/Stable to match the
1.0.0 version, and expand the README with an Environments table covering
the classic-control and MinAtar suites, their import paths and action
spaces, and the EnvPool adapter.")  | Jun 30, 2026  |  
|   |   |   | Jan 30, 2024  |  
|   |   | [build: bump mlx to >=0.29.4 to fix memory-safety advisories](https://github.com/noahfarr/rlx/commit/ce6a46eb02b9a96b8973664ff8acf63187319fcc "build: bump mlx to >=0.29.4 to fix memory-safety advisories

Raise the mlx floor past the load\(\)/load_gguf\(\) heap-overflow and
wild-pointer-dereference fixes \(GHSA-w6vg-jg77-2qg6, GHSA-j842-xgm4-wf88\);
re-lock resolves mlx 0.29.2 -> 0.31.1.")  | Jun 30, 2026  |  
| View all files |  
## Repository files navigation
# 🦾 RLX
**Reinforcement learning that runs end-to-end on[MLX](https://github.com/ml-explore/mlx), Apple's array framework.**
Single-file, CleanRL-style algorithms and vectorized environments that live entirely on device: over a million environment steps per second on Apple silicon.
## Why RLX
  * **On-device, end-to-end.** Environments, buffers, and the learner all run on the GPU, with no host round-trips between steps.
  * **Fused updates.** Every update step is wrapped in `mx.compile`, fusing the training graph for maximum throughput.
  * **Fast.** The bundled MLX-native environments reach well over a million environment steps per second on Apple silicon.
  * **Readable.** Each algorithm is a single, self-contained, CleanRL-style file you can read top to bottom.
  * **Portable.** The correct MLX backend (Metal on Apple silicon, CUDA on Linux) is selected automatically.


## Algorithms  
| Algorithm  | File  | Action space  |  
| --- | --- | --- |  
| DQN  | `rlx/algorithms/dqn.py`  | discrete  |  
| REINFORCE  | `rlx/algorithms/reinforce.py`  | discrete  |  
| A2C  | `rlx/algorithms/a2c.py`  | discrete  |  
| PPO  | `rlx/algorithms/ppo.py`  | discrete & continuous  |  
| SAC  | `rlx/algorithms/sac.py`  | continuous  |  
| TD3  | `rlx/algorithms/td3.py`  | continuous  |  
## Environments
Every environment is MLX-native and vectorized, so resets, steps, and the learner all run on device. Classic-control environments import from `rlx.environments`; the MinAtar suite lives under `rlx.environments.minatar`. The MinAtar ports are branchless and validated against the reference [`minatar`](https://github.com/kenjyoung/MinAtar) package.  
| Environment  | Import  | Action space  |  
| --- | --- | --- |  
| CartPole  | `rlx.environments.CartPole`  | discrete  |  
| MountainCar  | `rlx.environments.MountainCar`  | discrete  |  
| Acrobot  | `rlx.environments.Acrobot`  | discrete  |  
| Pendulum  | `rlx.environments.Pendulum`  | continuous  |  
| MinAtar Breakout  | `rlx.environments.minatar.Breakout`  | discrete  |  
| MinAtar Freeway  | `rlx.environments.minatar.Freeway`  | discrete  |  
| MinAtar SpaceInvaders  | `rlx.environments.minatar.SpaceInvaders`  | discrete  |  
| MinAtar Asterix  | `rlx.environments.minatar.Asterix`  | discrete  |  
| MinAtar Seaquest  | `rlx.environments.minatar.Seaquest`  | discrete  |  
Need something outside these suites? The `EnvPool` adapter wraps a pre-vectorized [EnvPool](https://github.com/sail-sg/envpool) environment behind the same `Environment` interface.
## Quickstart
**Requirements:** Python 3.11+, [uv](https://github.com/astral-sh/uv), and macOS on Apple silicon (Metal) or Linux (CUDA).

```
git clone https://github.com/noahfarr/rlx.git
cd rlx
uv sync
```

Each algorithm ships with a runnable example wired to a [tyro](https://github.com/brentyi/tyro) CLI:

```
uv run examples/ppo_cartpole.py
uv run examples/sac_pendulum.py

# Scale the vectorized rollout right from the CLI
uv run examples/ppo_cartpole.py --ppo.num-envs 8192 --ppo.num-steps 16
```

Experiment-level flags (`--seed`, `--total-timesteps`, `--learning-rate`, `--track`) live on the example. Algorithm hyperparameters are nested under the algorithm name, e.g. `--ppo.gamma` or `--sac.tau`. Append `--help` to any example to see every option.
## Use it as a library

```
from rlx.algorithms import PPO, PPOConfig
from rlx.environments import CartPole
from rlx.environments.minatar import Breakout
```

The top-level `rlx` package also re-exports the core algorithms and their configs (`from rlx import PPO, PPOConfig`).
## Project layout  
| Path  | What's inside  |  
| --- | --- |  
| `rlx/algorithms/`  | Algorithm implementations (DQN, REINFORCE, A2C, PPO, SAC, TD3) and their configs  |  
| `rlx/environments/`  | MLX-native environments (`classic_control/` and `minatar/`) plus the `Environment` interface and `EnvPool` adapter  |  
| `rlx/buffers/`  |  `RolloutBuffer` (on-policy) and `ReplayBuffer` (off-policy)  |  
| `rlx/utils/`  | Action distributions, the `Logger`, and shared helpers (GAE, returns, `soft_update`)  |  
| `examples/`  | One runnable training script per algorithm  |  
## Contributing
Contributions are welcome! Fork the repo, create a branch, commit your changes, and open a pull request.
## License
Released under the MIT License. See [LICENSE](https://github.com/noahfarr/rlx/blob/main/LICENSE) for the full text.
## Acknowledgments
Thanks to the [MLX](https://github.com/ml-explore/mlx) team for the framework and to [CleanRL](https://github.com/vwxyzjn/cleanrl) for the reference implementations this project draws on.
## About
A reinforcement learning framework based on MLX.
### Resources
### Stars
**260** stars
### Watchers
**6** watching
### Forks
[ forks](https://github.com/noahfarr/rlx/forks)
## 
## 
  * [**noahfarr** Noah Farr](https://github.com/noahfarr)
  * [**claude** Claude](https://github.com/claude)
  * [**ivanfioravanti** Ivan Fioravanti](https://github.com/ivanfioravanti)
  * [**gokulp01** Gokul](https://github.com/gokulp01)


## Languages
  * [Python100%](https://github.com/noahfarr/rlx/search?l=python)


You can’t perform that action at this time. 
