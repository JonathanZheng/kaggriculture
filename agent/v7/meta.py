"""The converged top-field meta plan, transcribed 2026-08-15.

Across 30 freshly pulled 1.32.7 top-team replays, kawashigi (rank 1),
jasonstillchasin, Aqib Raza, researchstudio.site and ~15 more run the same
skeleton: a fixed hire schedule, the same two land-buy days, 10 cows + 4
sheep, wheat early then strawberries then wheat for feed, drip feed-buying,
and drip selling milk / strawberry / wool / fertilizer / surplus wheat.

This module encodes that plan as TARGETS for the planner and market modules,
not as a tape: every target is re-checked against live state (money, tiles,
structures, feed) each turn.
"""

# Hires per day. Byte-identical across the converged field (5 on day 0, none
# on day 1, then climbing to 11-12 hands by day 9, held until the end).
HIRE_SCHEDULE = [5, 0, 4, 5, 5, 4, 4, 8, 11, 12, 11, 12, 10, 11, 8, 12, 9,
                 12, 12, 12, 12, 12, 12, 12, 11, 11, 11, 11, 10, 8]
HIRE_PER_TURN = 6          # leave order slots free for buys and sells
HIRE_HOURS = 3
HIRE_CASH_FLOOR = 400

# Herd targets, in buy order.
TARGET_COWS = 10
TARGET_SHEEP = 4

# The two land purchases (costs 1000 and 2000).
LAND_DAYS = (6, 10)
LAND_CASH_BUFFER = 1500

# Sell cadence: from which day each item is drip-sold for cash.
SELL_FERT_FROM_DAY = 1     # collected from animals; no town demand
SELL_WOOL_FROM_DAY = 7
SELL_MILK_FROM_DAY = 9
SELL_STRAW_FROM_DAY = 16
FERT_STOCK_TARGET = 20     # kept back for fertilizing

# Wheat is feed first: sell only surplus above the herd's reserve.
WHEAT_RESERVE_FACTOR = 1.25
FEED_BUY_BELOW_FRACTION = 0.5   # buy wheat when shed < half the reserve
FEED_BUY_MAX_PER_DAY = 10

# Crop mix: wheat early (feed + opener), strawberries from day 8 to the
# target tile count, wheat fills the rest for the herd.
STRAWBERRY_FROM_DAY = 6
TARGET_STRAWBERRY_TILES = 32

SEED_STOCK_TARGET = 6
