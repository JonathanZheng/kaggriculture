# Agent methodology: how the v15-v19 agents were built

Date: 2026-09-30. This documents the working method used to improve the
Kaggriculture agent across versions - the loop, the tooling, the
measurement discipline, and the failure catalog.

## The loop (one version per iteration)

1. **Baseline the current best** on a fixed local battery.
2. **Find the strongest public core** (meta scrape) and measure it
   against ours.
3. **Decode its payload** and read what changed vs the previous core.
4. **Instrument the gap** (per-unit money ledger, per-step dumps) to
   find where money actually moves.
5. **Propose overlays** that are quantity-conserving and state-gated.
6. **Screen cheaply**: small parallel batteries, always with a
   control run, against the strongest available copy.
7. **Validate** the winner on the full battery (both regimes, both
   seats, pass smoke).
8. **Package, submit, commit, watch the ladder**; decay = meta moved,
   go to step 2.

## Meta scraping (step 2)

```bash
kaggle kernels list -s "kaggriculture" --sort-by dateRun --page-size 25
kaggle competitions leaderboard -c kaggriculture --show
kaggle competitions submissions -c kaggriculture   # our own scores
```

- Read markdown claims, but trust only local head-to-head games.
- Prefer recent + high-vote + concrete-claim notebooks.
- Pull candidates to /tmp and compare code cell sizes; a huge single
  cell usually means an embedded agent payload.

### Decoding public payloads

Observed encodings (all stdlib):

- `zlib.decompress(base64.b85decode(PAYLOAD))` (v49 trackp)
- `gzip.decompress(base64.b64decode(AGENT_B64))` (2965)
- b85-encoded tar.gz with `main.py` + LICENSE + NOTICE (demand notebook)
- `FILES = {'main.py': <b85+zlib>}` dicts (TOP2)

Always verify against the notebook's own `EXPECTED_*` hashes.

### The ecosystem is a copy culture - hash before you test

On 2026-09-30, three "different" top notebooks were the same agent:

- "TOP 2 Master Engine V4" and "The 2965 Master Hybrid Engine" were
  **byte-identical** (1,196,118 bytes, sha `63dde9e4...`).
- "Demand-Preserving Turn Sale Timing" had a different sha but played
  **identical games** (0-10 exact ties vs TOP2).

Hash-compare payloads first; it saves whole batteries.

## Local measurement (step 4)

### The engine is the ground truth

- kaggle-environments pinned to the competition's version (1.32.7).
- The game is fully deterministic given the seed. Mirrors of the same
  code tie exactly; any nonzero margin is a real behavioral difference.
- Local config knobs matter: the server runs the "rebalance" regime
  (`townCenterSellInterval=12`); the local default is 24 ("legacy").
  Validate in both.

### Money ledger via monkeypatch

Rewards are 0 until the final step, so per-step cash must be measured
inside the engine:

```python
import kaggle_environments.envs.kaggriculture.kaggriculture as KK
# wrap KK._process_market to build id(farm) -> seat map each step,
# then wrap KK._commit_unit / KK._do_hire / KK._do_buy_land to log
# (step, seat, op, item, price, money_delta) per unit.
```

Audit: `ledger_net + starting_money(3000) == final_bank` exactly. This
ledger produced the v17 gap analysis (wheat churn, hires, milk timing)
and the market mechanics findings.

### Engine mechanics worth knowing (read the source)

- Market = per-unit lockstep: both players' current-unit quotes are
  computed from the same pre-commit inventory, then both commit; quotes
  are frozen within a round. First slot within a turn gets the best
  quote; later slots see earlier commits.
- `maxMarketOrdersPerTurn` = 10. Orders past the cap are **silently
  dropped** - this caused the E1a death spiral (routine sells vanished,
  shed overflowed, farm stalled).
- Town consumption: shops every 4 steps (`townShopSellInterval`),
  town center every 12 (server) or 24 (legacy) steps; prices refresh
  after the market each step.
- Shed capacity 100; overflow at end-of-day drop is discarded.
- Price model per product is public and exactly reproducible:
  base/T/func/target per product, I0=10000 (see docs/2026-09-10 and
  the v49 notebook's transcribed PARAMS; verified against the engine).

### Cross-game comparisons are invalid

Same seed != same game across different matchups: the RNG stream
depends on agents' actions (shop draws diverge when the opponent's
behavior differs). Only **within-game** comparisons are trustworthy.
A "solo vs mirror" price comparison was destroyed by this - the two
games had completely different town shop sequences.

## Overlay design principles (step 5)

1. **Quantity-conserving**: never create or drop sell volume. If a sell
   is pulled earlier, cancel the original on its due step (ledger).
2. **State-gated, not static**: gate on observable state (consumption
   cycle phase, price momentum, open shops) rather than a fixed shift.
   Static shifts win bigger on average but lose games; adaptive gates
   won every seat/seed/regime in the v17 screen (20-0 vs 16-4).
3. **Respect the limits**: 10 market slots, shed cap 100, no fills
   without stock in shed.
4. **Strict-improvement acceptance** when simulating (E182 style):
   deviate only when a model proves no delivery/sale is lost.
5. **Screen against the strongest copy** (usually a mirror of the
   current best core), with a control run (feature off) that must
   produce exact ties.

## Validation discipline (steps 6-7)

- Standard battery: 10 fixed seeds x 2 seats = 20 games per opponent.
- Screens: 5 seeds x 2 seats, several candidates in parallel via
  `multiprocessing.Pool(5)`; one battery per process, 3-4 at a time.
- Poll results every ~1 minute; re-sleep if still running.
- Controls: a feature-off run must tie exactly (or match the known
  seat-asymmetry pattern); otherwise the harness or the graft is buggy.
- Pass smoke: both seats DONE, bank near the known solo ceiling.
- Run the server regime (`townCenterSellInterval=12`) for finalists.
- Keep match counts minimal; batch independent batteries in parallel.

## Version history (what each iteration did)

| ver | core | change | local result |
|---|---|---|---|
| v15 | kaitofukami v43 + flood | adaptive wheat flood (gated) | beat v43/HF but flood self-damaged |
| v16 | yhay81 Shop0909 + E182 (public) | submit the rescue build | 0-20 vs v15 (+19.3k); LB 2601.7 |
| v17 | Shop0909 + E182 | adaptive milk-sell advance (cycle-gated, 3-step, conserved) | 20-0 vs v16 (+487); LB 2705.8 |
| v18 | debmalya v49 mined-route core | + dynamic price-impact SELL ranking | 20-0 vs v16/v17 (+2.5-2.9k); vs v49 20-18 (+253) |
| v19 | Sept-30 meta composite (TOP2/2965) | adopt core; ranking grafted but off (measured -34) | 19-1 vs v18 (+9.0k), 18-2 vs v17 (+8.5k) |

## Failure catalog (what did not work, and why)

- **Wheat flooding**: churning wheat crashed milk/veg prices for
  ourselves; the adaptive detector's gated variant still lost ~19k/game
  to a tape economy (-38k on flood seeds).
- **E1a blind cycle shift**: moving sells off step%4==0 pushed orders
  past the 10-slot cap; dropped orders -> shed overflow -> 619 bank.
  Lesson: any market-order surgery must respect the slot cap and never
  drop volume.
- **Static tape mutations**: milk -2 steps won +456 mean but lost 4
  games in the full battery; adaptive gating fixed exactly this.
- **Plan-forcing on Shop0909**: the public shop-pair -> plan map is
  near-optimal; forcing any other plan lost 2.4k-23k. The two
  "profitable" seeds were seed-luck, not generalizable.
- **Gating v49's front-run**: -1,006; its ungated 1-step pull is tuned.
- **Ranking on the meta core**: -34 (control = exact ties); the
  composite's own market layers already order slots. Graft measured,
  rejected, kept env-gated.
- **Endgame planner start tweaks**: starting E182 at 700 instead of
  712 lost 5/game; its window is tuned.
- **Comparing across games**: invalid (see above).

## Operational hygiene

- Storage: delete redownloadable data (`kaggriculture-data/` 22G,
  `replay/` 8G); keep scratch in /tmp; symlink `actions.json` in dev
  dirs; delete mutation/candidate dirs after screens; never commit
  `submission.tar.gz`.
- Git: version branches (`v17`, `v18`, ...), conventional commits
  (`feat:`, `fix:`, `docs:`, `test:`, `chore:`); commit the agent
  source + docs + opponents, not artifacts.
- Submission packaging: single `main.py` when self-contained; else
  deterministic USTAR+gzip tar with root `main.py` + settings/data.
- **Kaggle loader gotcha**: the server executes the LAST callable in
  the submitted file's namespace (`get_last_callable`), not
  `module.agent`. A helper defined after the agent = the agent that
  runs (this broke the first v15 submission: every step errored and
  fell back to PASS). Always verify
  `get_last_callable(open('main.py').read()).__name__` before shipping.

## Repo tooling map

- `agent/sweep_v17.py` - the standard battery (candidate vs
  v16/v15/v43/HF/v49/v17; `--opps`, `--rebalance`).
- `agent/sweep_ad.py` - the older v15 battery (v14/v43/HF).
- `agent/opponents/notebooks/*` - tracked opponent cores, with dates.
- `docs/2026-09-06-*` ... `docs/2026-09-30-*` - per-version gap
  analyses and result tables.
- `/tmp/h2h.py` (session tool, regenerable) - generic parallel
  head-to-head runner with per-game error capture.
