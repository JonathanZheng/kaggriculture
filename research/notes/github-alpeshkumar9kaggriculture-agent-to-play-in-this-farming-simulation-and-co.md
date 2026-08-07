---
title: 'GitHub - alpeshkumar9/kaggriculture: Agent to play in this farming simulation
  and compete with others to maximize your income · GitHub'
id: github-alpeshkumar9kaggriculture-agent-to-play-in-this-farming-simulation-and-co
tags:
- kaggriculture-agent-training-techniques-ab3404
- rl-vs-heuristics-field-snapshot
created: '2026-08-06T17:39:13.085111Z'
updated: '2026-08-06T19:43:03.829977Z'
source: https://github.com/alpeshkumar9/kaggriculture
source_domain: github.com
fetched_at: '2026-08-06T17:39:13.029263Z'
fetch_provider: crawl4ai
status: review
type: note
tier: ground_truth
content_type: code
deprecated: false
summary: You signed in with another tab or window. Reload to refresh your session.
  You signed out in another tab or window. Re...
---

[Skip to content](https://github.com/alpeshkumar9/kaggriculture#start-of-content)
You signed in with another tab or window. [Reload](https://github.com/alpeshkumar9/kaggriculture) to refresh your session. You signed out in another tab or window. [Reload](https://github.com/alpeshkumar9/kaggriculture) to refresh your session. You switched accounts on another tab or window. [Reload](https://github.com/alpeshkumar9/kaggriculture) to refresh your session. Dismiss alert
/ Public
  * [ Notifications ](https://github.com/login?return_to=%2Falpeshkumar9%2Fkaggriculture) You must be signed in to change notification settings
  * [ Fork 0 ](https://github.com/login?return_to=%2Falpeshkumar9%2Fkaggriculture)
  * [ Star  0 ](https://github.com/login?return_to=%2Falpeshkumar9%2Fkaggriculture)


[**1** Branch](https://github.com/alpeshkumar9/kaggriculture/branches)[](https://github.com/alpeshkumar9/kaggriculture/tags)
Go to file
Open more actions menu
## Folders and files  
| Name  | Name  | Last commit message  | Last commit date  |  
| --- | --- | --- | --- |  
| 
## Latest commit
Aug 6, 2026 [59eeadb](https://github.com/alpeshkumar9/kaggriculture/commit/59eeadb43a25e2ca06506c21020d035d59865029) · Aug 6, 2026
## History
[43 Commits](https://github.com/alpeshkumar9/kaggriculture/commits/main/)Open commit details 43 Commits  |  
| [.agents/rules](https://github.com/alpeshkumar9/kaggriculture/tree/main/.agents/rules "This path skips through empty directories")  | [.agents/rules](https://github.com/alpeshkumar9/kaggriculture/tree/main/.agents/rules "This path skips through empty directories")  | [Add AI agent guidelines and competition spec](https://github.com/alpeshkumar9/kaggriculture/commit/ede779ad361618258652984ddb209be1eafc5331 "Add AI agent guidelines and competition spec

Add three new documentation files to onboard AI agents and developers:

- `.agents/rules/reading_docs.md`: Quick reference requiring agents to read documentation before making changes
- `AGENTS.md`: Comprehensive guidelines for AI coding assistants working on Kaggriculture, with mandatory reads and operational rules
- `overview.md`: Complete Kaggriculture competition specification including rules, mechanics, object types, market pricing, turn processing, and submission instructions

These files establish clear expectations for AI-assisted development and provide the full domain specification needed to understand the simulation competition.")  | Aug 4, 2026  |  
|   | Aug 6, 2026  |  
|   |   |   | Aug 6, 2026  |  
|   |   |   | Aug 6, 2026  |  
| [Add adversarial strategy with opponent telemetry](https://github.com/alpeshkumar9/kaggriculture/commit/205593b887557cd1a0050b7dc262663750064882 "Add adversarial strategy with opponent telemetry

Implement competitive market strategies that leverage opponent farm visibility:

- Extract opponent tile data to identify crop distribution and maturity timelines
- Add town shop demand tracking to prioritize high-value crops
- Implement get_adversarial_crop_choice\(\) to avoid opponent crop gluts while targeting town-demanded items
- Add should_undercut_market\(\) to liquidate inventory before opponent matures similar crops
- Update market and seed buying logic to use new opponent-aware functions

This enables the bot to compete defensively by avoiding market crashes from opponent oversupply and offensively by capturing price surges from town demand.")  | Aug 4, 2026  |  
|   |   | [added opponents based on game logs](https://github.com/alpeshkumar9/kaggriculture/commit/4f92286b56ba6b253324a2a34ef4a4534823c769 "added opponents based on game logs")  | Aug 5, 2026  |  
|   |   | [added opponents based on game logs](https://github.com/alpeshkumar9/kaggriculture/commit/4f92286b56ba6b253324a2a34ef4a4534823c769 "added opponents based on game logs")  | Aug 5, 2026  |  
|   |   | [W10: adversarial opponent for G0 acceptance](https://github.com/alpeshkumar9/kaggriculture/commit/859019c4d9f8fec169297de9ea56af9e74af2f0f "W10: adversarial opponent for G0 acceptance

Cycle 4 outcome: the goal gate shifts from G1 \(self-play median bank ≥$160k\) to G0 \(win rate ≥60% vs an adversarial opponent\), because the ladder ranks on win/loss only.

New W10 deliverable: `opponent_dumper.py`, a frozen test fixture that is `agent.py` with `SELL_PRICE_MULTIPLIERS` set to 0.0 and sell batches raised to shed capacity. It farms normally but dumps inventory immediately, reproducing the opponent behaviour that costs us melon and milk revenue in shared markets. Measured over 30 paired seeds: the dumper beats us 58–2 \(median bank $83,366 vs $70,254\), matching the ladder loss rate and confirming the fixture is faithful.

`run_official_tournament.py` gains an `--adversary` tier \(paired, sides swapped\). G1 is demoted to a printed tracker—three independent changes have raised self-play bank while head-to-head stayed at 50%, 52%, and 23%, proving self-play \(a mirror match\) cannot separate real improvement from symmetric lifts. G2 now has a hard floor at 50% \(no regression below the artifact being replaced\). G3 measures robustness \(no seed loses by >20% margin to the adversary\).

`implementation_plan.md` reorganized: Cycle 3 callout explains why G1 was retired, and W11 \(adaptive reserve price\) is now the G0 attempt, targeting melon/premium realised prices against the dumper instead of production volume.")  | Aug 5, 2026  |  
|   |   |   | Aug 6, 2026  |  
|   |   | [Add AI agent guidelines and competition spec](https://github.com/alpeshkumar9/kaggriculture/commit/ede779ad361618258652984ddb209be1eafc5331 "Add AI agent guidelines and competition spec

Add three new documentation files to onboard AI agents and developers:

- `.agents/rules/reading_docs.md`: Quick reference requiring agents to read documentation before making changes
- `AGENTS.md`: Comprehensive guidelines for AI coding assistants working on Kaggriculture, with mandatory reads and operational rules
- `overview.md`: Complete Kaggriculture competition specification including rules, mechanics, object types, market pricing, turn processing, and submission instructions

These files establish clear expectations for AI-assisted development and provide the full domain specification needed to understand the simulation competition.")  | Aug 4, 2026  |  
|   |   |   | Aug 6, 2026  |  
| View all files |  
## About
Agent to play in this farming simulation and compete with others to maximize your income
### Stars
**0** stars
### Watchers
**0** watching
### Forks
[ forks](https://github.com/alpeshkumar9/kaggriculture/forks)
## 
No releases published
## 
  * [**alpeshkumar9** Alpesh Kumar](https://github.com/alpeshkumar9)
  * [**bhoomipatel05it** Bhoomi Patel](https://github.com/bhoomipatel05it)
  * 

## Languages
  * [Python73.6%](https://github.com/alpeshkumar9/kaggriculture/search?l=python)
  * [JavaScript25%](https://github.com/alpeshkumar9/kaggriculture/search?l=javascript)
  * [CSS1.3%](https://github.com/alpeshkumar9/kaggriculture/search?l=css)
  * [HTML0.1%](https://github.com/alpeshkumar9/kaggriculture/search?l=html)


You can’t perform that action at this time. 
