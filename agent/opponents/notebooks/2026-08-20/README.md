# Decoded agents from top public notebooks (pulled 2026-08-20)

Sources: `kaggle kernels list --competition kaggriculture --sort-by scoreDescending`
(order used on the Kaggle site), pulled and decoded 2026-08-20. The kernels API does
not expose numeric scores; ranking = API score order + votes + author team ladder score.

## Files

| file | notebook | byte-identity |
|---|---|---|
| `boatlee_v20_main.py` | boatlee/v20-adaptive-r1-multi-route-agent (41 votes) | **= tetsutani = flexonafft** (sha1 `5c2063b5…`) |
| `tetsutani_main.py` | tetsutani/adaptive-farming-strategy (124 votes; rank-1 team tetsuya) | same bytes as boatlee_v20 |
| `flexonafft_mr__main.py` | flexonafft/kaggriculture-multi-route (77 votes) | same bytes as boatlee_v20 |
| `kaito_v25__main.py` | kaitofukami/15-16-strict-future-v25-meta-reset (101 votes) | |
| `kaito_v27__main.py` | kaitofukami/25-27-strict-future-v27-midgame-meta-reset (166 votes) | 20,813 B (matches notebook claim) |
| `lugovoy_v16_agent.py` (../) | boatlee/v16-rc5 8C4S premium lead (187 votes, #1 by score) | byte-identical to our existing `../lugovoy_v16_agent.py` |
| `prvsiyan_soil__main.py` | prvsiyan/soil V16 modal route + weed repair (79 votes) | |
| `prvsiyan_moon__main.py` | prvsiyan/moon C166 adaptive router (76 votes) | = andrew teacher |
| `andrew_bt__teacher_agent.py` | andrewsokolovsky/breaking-the-tie (65 votes) | same bytes as prvsiyan_moon (used as BC teacher) |
| `steven_x544__main.py` | stevenleehans/x544 (12 votes) | x540 tape + `_trim_late_seed_buys` |
| `pilkwang_policy_main.py` | pilkwang/structured-economic-policy (95 votes) | full responsive policy, 2015 lines |
| `indar__main.py` | indarkarhana/read-the-market-choose-the-farm (68 votes) | **byte-identical to our `../e279_moe_agent.py`** (also = salemali7/+3000) |

## Key facts (analysis: docs/2026-08-20-meta-shift-v10-loss-analysis.md)

- boatlee_v20/tetsutani/flexonafft ship ONE agent: our v17/E279 codebase + **5 route
  tapes + 5 legacy tapes + `_kawa_route_label` shop-draw router + legacy-layout
  anti-mirror counter**. Its 10C4S/8C6S/6C8S-3Q tapes sell the new-meta
  FERTILIZER:2932 signature that beats v10 on the ladder.
- The multi-route agent beats v10 0-6 locally (probe: `agent/h2h_v11_probe.py`).
- indarkarhana and salemali7 publish our own E279 base verbatim.

Tapes exported to `agent/tapes/v20/` by `agent/export_v20_tapes.py`.
