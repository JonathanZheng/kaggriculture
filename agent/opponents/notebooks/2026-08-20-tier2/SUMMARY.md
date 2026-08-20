# Tier-2 public notebooks decoded (pulled + decoded 2026-08-20)

Next tier of public kaggriculture notebooks beyond `../2026-08-20/`. All agents decoded
to single-file Python in this dir (`<owner_slug>__<name>.py`). Decode paths:
`agent/decode_notebooks.py` handled 5; the rest were b64/b85/gzip tuples that the generic
script missed (extracted with tokenize/AST — see `agent/tier2_fingerprint.py` for the
fingerprint tool used below).

Fingerprints below are tape-level totals of `SELL qty` for
`FERTILIZER / WHEAT / MILK / STRAWBERRY / WOOL / MELON` (order in the known families).
Reference families: E279 `1906/1138/320/254/150/120` · new-3Q `2932/856/279/274/120/72` ·
kawashigi-C6S8 `1735/1465/189/255/271/120` · C8S4-elzandi `300/479/320/300/154/126` ·
C9S4-farmville `235/455/241/286/132/114`.

Files (12): 11 notebooks → 12 `.py` (raykk ships both `main.py` and a `my_agent.py` template).

---

## kunaldesale2408/kaggriculture-2026-v1 → `kunaldesale2408_kaggriculture-2026-v1__main.py`
- **Decoded**: `_PACKED_SOURCE = "".join((...))` b85+zlib, 148200 B. sha1 `5c2063b5…`.
- **Mechanics**: multi-route boatlee v20 agent: 5 route tapes + 5 LEGACY tapes +
  `_kawa_route_label` shop-draw router + legacy-layout anti-mirror fallback + weed repair +
  `_preempt_shift`/`_repay_shift` (clone preemption) + `_rank_sell_slots` (price-impact SELL
  ordering) + `_v17_r5_counter`/`_v17_md_counter` + room/feed guards + terminal liquidation.
- **Fingerprint**: default route 8C6S_3Q = **new-3Q `2932/856/279/274/120/72`** exactly
  (10C4S/6C8S same; yarn routes 2701/1196/189/271/266/72 and 2024/1641/189/216/270/120).
- **Duplicate**: **byte-identical to `../2026-08-20/boatlee_v20_main.py`** (sha1 match; that
  file is also = tetsutani/adaptive-farming-strategy = flexonafft).
- **Claims**: none (pure packaging cell; asserts source sha256).
- **Verdict**: fork — re-publish of boatlee v20 verbatim.

## kunaldesale2408/kaggriculture-ttv1 → `kunaldesale2408_kaggriculture-ttv1__main.py`
- **Decoded**: `AGENT_B64` b64→gzip, 61980 B. sha1 `e3044291…`.
- **Mechanics**: single-route + E279 wrapper (clone preemption, weed repair, sell-slot
  ranking, E279 LOW/HIGH route switch).
- **Fingerprint**: `_ACTIONS` `1906/1138/279/252/120/120` ≈ **E279 family** (MILK 279 vs 320,
  WOOL 120 vs 150 — tape-level); `_E279_HIGH_ACTIONS` `1735/1465/189/221/271/120` ≈
  **kawashigi-C6S8**.
- **Duplicate**: **byte-identical to our `../e279_moe_agent.py`** and `../2026-08-20/indar__main.py`
  (sha1 `e3044291…`; same as salemali7).
- **Claims**: none.
- **Verdict**: fork — our own E279 base published verbatim.

## reyhanksatria/best-market-agent-high-strategy → `reyhanksatria_best-market-agent-high-strategy__main.py`
- **Decoded**: `AGENT_B64` b64→gzip, 61980 B. sha1 `e3044291…`.
- **Mechanics**: identical to ttv1.
- **Fingerprint**: same as ttv1 (E279 `1906/1138/279/252/120/120`).
- **Duplicate**: **byte-identical to ttv1 and E279/indar** (same sha1).
- **Claims**: none.
- **Verdict**: fork — E279 verbatim (3rd independent re-publish of the same file).

## web3cainiao/kaggriculture-v21-tactical-memory → `web3cainiao_kaggriculture-v21-tactical-memory__main.py`
- **Decoded**: `_AGENT_B85_PARTS` list → b85+zlib, 30603 B. sha1 `60fcdc39…` (matches the
  notebook's own "30,603 bytes" claim).
- **Mechanics**: attributed reproduction of **Kaito v21**: one fit-only medoid route tape +
  `_HAZARD` (490 market-memory entries) + clone-gated preemption
  (`_PREEMPT_LEAD=1`, `_PREEMPT_THRESHOLD=0.55`, `_PREEMPT_FRACTION=0.5`, `_PREEMPT_MAX_BATCH=30`,
  `_PREEMPT_COOLDOWN=8`, `_PREEMPT_START=24`, `_PREEMPT_STOP=680`, `_PREEMPT_MAX_CLONE_DISTANCE=2`)
  + weed repair. SELL ordering is NOT reordered (notebook explicitly rejected the neural/ML
  SELL-reorder option).
- **Fingerprint**: `_ACTIONS` **`237/190/229/267/164/132`** — new family (matches llccqq_top5 mod2).
- **Duplicate**: not byte-identical to anything we have (we only had kaito v25/v27; v21 is older).
  Same tape as llccqq_top5's mod2 → the ensemble wraps this agent.
- **Claims**: 144/150 current-Top-30 replay outer (vs 75/150 for public v20, 138/150 for safe
  route); balanced outer 56/59; 6/6 post-freeze; live heads-up: v20 **39-1-0** (+7617), Moon
  **39-1-0**, Adaptive Replay **38-2-0**, Soil **38-2-0**; v21-v21 14-14-12. 41/41 on Dennis
  Gioche medoid.
- **Verdict**: NEW (for our set) — kaito v21 "tactical-memory" agent with conservative preemption.

## llccqq624/kaggriculture-top-5-meta-ensemble → `llccqq624_kaggriculture-top-5-meta-ensemble__main.py`
- **Decoded**: `MAIN_SOURCE = '…'` escaped string, 470758 B. sha1 `5c6b0ad9…`.
- **Mechanics**: **meta-ensemble of 5 full agents** (`_BLOBS` → 5 modules, each with its own
  `agent`); runtime picks the first module whose action validates (`_valid`), plus a
  **SELL-vote reordering layer**: counts SELL votes across the 5 peers, ranks own SELL slots by
  consensus priority. Modules are heterogeneous: tape+prototype router (mod0), trace-replay
  (mod1), hazard-memory (mod2 = v21 tape), multi-weed subin trace (mod3), terminal-cashout
  trace with `_SELL_TIE_PRIORITY`/`_NON_SELL_PRIORITY` (mod4).
- **Fingerprint** (per module tape): mod0 `168/820/237/313/164/144`; mod1 TRACE
  `445/1108/697/612/372/224`; mod2 `237/190/229/267/164/132` (**= web3cainiao v21 tape**);
  mod3 TRACE(720) `445/1131/717/653/404/236`; mod4 MARKET_TRACE `441/1088/694/652/373/224`.
  mod1/3/4 are a high-economy family (MILK≈700, STRAWBERRY≈650, WOOL≈380) — no match to any
  known family.
- **Duplicate**: no. (mod2 component is the v21 agent; ensemble container is new.)
- **Claims**: none in notebook.
- **Verdict**: NEW technique — top-5 agent ensemble with SELL-order voting.

## llccqq624/kaggriculture-dual-market-relay → `llccqq624_kaggriculture-dual-market-relay__main.py`
- **Decoded**: tar.gz BLOB via decode script, 36371 B. sha1 `0545f2e1…`.
- **Mechanics**: **Queue-Aware Two-Tier Market Relay** — a fork of boatlee v16-rc2's core
  (`_mr_*` = renamed `_v16_*`): single `_LEGACY_ACTIONS`/`_REBALANCE_ACTIONS` tape + weed
  repair + `_rank_sell_slots` + `_relay_market_relay` (guarded debt-accounted FERTILIZER relay:
  3 turns for near mirrors, **4 turns only for very-close mirrors**) + `_premium_preempt`
  (STRAWBERRY/MELON/MILK).
- **Fingerprint**: tape **C9S4-farmville `235/455/241/286/132/114`** exactly (byte-identical
  `_LEGACY_ACTIONS`/`_REBALANCE_ACTIONS` to boatlee_v16-rc2).
- **Duplicate**: direct fork of `boatlee_v16-rc2…main.py` (same tapes, renamed core, added
  two-tier relay + premium preemption).
- **Claims**: none.
- **Verdict**: fork of boatlee_v16rc2 — technique delta is the queue-aware two-tier relay.

## llccqq624/kaggriculture-weedproof-clone-market → `llccqq624_kaggriculture-weedproof-clone-market__main.py`
- **Decoded**: tar.gz BLOB, 39185 B. sha1 `0d5cc0d7…`.
- **Mechanics**: **distilled trajectory** ("THUNDER THUNDER episode 91364946 player 0") with a
  c17/c27-style controller: `_TRACE` (720-step real-game trace) + `_clone_profile`/
  `_signature_distance` + `_front_run` (sell one step ahead of the clone's planned tape when
  close) + `_plan_sells`/`_reserve_price`/`_opponent_scale`/`_race_factor`/`_sell_priority`
  adaptive pricing + `_terminal_liquidation` + weed repair.
- **Fingerprint**: `_TRACE` sells `239/440/225/276/138/114` — C9S4-farmville-adjacent but a
  real-game trace (slightly adjusted vs the 235/455/241/286/132/114 tape).
- **Duplicate**: no (no 719-tape structure; trace-based).
- **Claims**: none in notebook.
- **Verdict**: NEW-ish — trace distillation + clone front-running controller ("weedproof clone
  market").

## boatlee/v16-rc2-high-score-near-mirror-market-relay → `boatlee_v16-rc2-high-score-near-mirror-market-relay__main.py`
- **Decoded**: `%%writefile main.py` cell, 29901 B. sha1 `1f96c9f2…`.
- **Mechanics**: **the original Market Relay**: high-output `_v16_*` core (yarn route, swap-cow,
  livestock convert, wool gate/controller) + `_rc2_market_relay` — a guarded, debt-accounted
  **3-turn FERTILIZER relay sold ahead to near-mirror farms** (public-signature + route-distance
  gate) + weed repair + `_rank_sell_slots` + `_regime`.
- **Fingerprint**: tape **C9S4-farmville `235/455/241/286/132/114`** exactly.
- **Duplicate**: no (ancestor of llccqq_dual).
- **Claims**: paired 24-game panels (12 seeds × both seats): Kaito V27 **20-0-4** (paired
  1/11/0 → 12/0/0, +239 margin), Rayk C71 **18-0-6** (+25), Kaito V25 **24-0-0**, Rayk C68
  **24-0-0**, HealthStone proxy **24-0-0**; protects small-margin close wins (+26–27 coins on
  the close seeds).
- **Verdict**: NEW technique — FERTILIZER market relay vs near mirrors (llccqq_dual's parent).

## prvsiyan/kaggle-frontier-lab-strategy-improvement → `prvsiyan_kaggle-frontier-lab-strategy-improvement__main.py`
- **Decoded**: `AGENT_SOURCE = '…'` escaped string, 406712 B. sha1 `d6106ec5…`.
- **Mechanics**: analysis-heavy notebook + **"duelrouter"**: 14 compressed tapes (720-step,
  both seats of 7 public Syouya/zero-waste duels) + `STATE_FEATURES` (720) + feature-based
  `_pick` router (`LOCK_TURNS=8`, `PREFERRED_INDEX=13`); docstring proves an observation-only
  deterministic agent cannot reproduce both hidden policies (ambiguity example step 26).
- **Fingerprint**: all 14 routes identical **`273/855/235/309/190/123`** — zero-waste/syouya
  signature, **no match to any known family**.
- **Duplicate**: no.
- **Claims**: "duelrouter:all:8" **168 games, 128 wins, 4 ties (130.0)** vs strong controls on
  three disjoint seed blocks; local cross-play, not an LB score.
- **Verdict**: NEW technique — visible-state all-router distilled from the live top-two duel.

## tetsutani/read-the-town-build-the-farm-kaggriculture → `tetsutani_read-the-town-build-the-farm-kaggriculture__main.py`
- **Decoded**: embedded `TOP_AGENT_FILES['main.py']` string, 151132 B. sha1 `6b5eb27c…`.
- **Mechanics**: **boatlee_v20-family variant**: same version string
  `BL-Kawashigi-Adaptive-R1-V19Core-L3F50-P100B12-LayoutFallback` and **byte-identical tapes**
  (checked 8C6S/10C4S/LEGACY-8C6S), same wrapper layers, plus `_early_state`/
  `_early_repay_shift`/`_early_preempt_shift` (WOOL added to `_PREMIUM` → early premium
  preemption) and feed-guard/room-evac/room-guard. Notebook is a demand/production analysis
  with a full live 720-turn replay validation.
- **Fingerprint**: default 8C6S_3Q **new-3Q `2932/856/279/274/120/72`** (same tape set as
  boatlee_v20).
- **Duplicate**: fork/variant of `boatlee_v20_main.py` (same tapes + version; +72 lines of
  early-preempt/guards).
- **Claims**: none numeric (educational; proves exact bytes survive a full season).
- **Verdict**: fork of boatlee_v20 family — delta is early WOOL premium preemption + safety guards.

## raykkretzschmar/kaggriculture-rank-your-agent → `raykkretzschmar_kaggriculture-rank-your-agent__main.py` (+ `…my_agent.py` template)
- **Decoded**: decode script (tar.gz), main.py 154027 B sha1 `70ece2e9…`; my_agent.py 1538 B.
- **Mechanics**: an **evaluation toolkit** notebook (engine-version pinning, 10 reference
  agents in tiers, Bradley-Terry ladder) that packages **`k320_adaptive_rank1`** =
  **boatlee_v20 byte-identical base + 172 appended lines** (version
  `K320-adaptive-rank1-no-late-seed`): `_k320_trim_unfinishable_seeds`/`_k320_plant_count`/
  `_k320_reset` (drop seed buys that can't reach first yield before day 30; `_ONE_SHOT_FIRST_YIELD_DAY`
  logic, same idea as steven x544's `_trim_late_seed_buys`). `my_agent.py` is a mediocre wheat-loop
  template.
- **Fingerprint**: identical tape set to boatlee_v20; default **new-3Q `2932/856/279/274/120/72`**.
- **Duplicate**: fork of boatlee_v20 (0 lines removed, +172-line K320 wrapper appended).
- **Claims**: K320 **106-2-0 over 540 games** (both seats) and ranked first on the ladder;
  **beat its V20 parent 10-2**; E288/V17 each 12-0.
- **Verdict**: fork of boatlee_v20 + K320 late-seed-trim wrapper; the notebook itself is an eval/ranking harness.

---

## Cross-cutting notes
- **Copying economy confirmed again**: 3 of 11 notebooks are verbatim re-publishes of two agents
  we already hold (E279: ttv1, reyhanksatria; boatlee_v20: kaggriculture-2026-v1), and 3 more are
  direct forks with additive wrappers (raykk ← boatlee_v20+K320; tetsutani_rtt ← boatlee_v20+early
  preempt; llccqq_dual ← boatlee_v16rc2+two-tier relay).
- **Genuinely new content** for our corpus: web3cainiao (kaito v21 tactical memory), llccqq_top5
  (5-agent ensemble + SELL voting), llccqq_weed (distilled trace + clone front-running),
  prvsiyan_frontier (14-route syouya/zero-waste all-router), boatlee_v16rc2 (FERT market relay).
- New fingerprints to remember: v21 tape `237/190/229/267/164/132`; syouya/zero-waste
  `273/855/235/309/190/123`; high-economy trace family `~445/1100/700/650/375/225`.
- `agent/tier2_fingerprint.py` was added to the repo to reproduce the fingerprint table.
