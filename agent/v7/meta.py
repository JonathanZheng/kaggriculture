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

# Herd targets, in buy order. Measured from the #1 player's own 1.32.7 game
# (kawashigi ep 93263506): 6 cows + 8 sheep. Wool holds ~170-225 all season
# (the field does not flood it) while milk collapses to the floor by day 16,
# so the sheep-heavy herd is the stronger 1.32.7 play.
TARGET_COWS = 6
TARGET_SHEEP = 8

# The two land purchases (costs 1000 and 2000).
LAND_DAYS = (6, 10)
LAND_CASH_BUFFER = 1500

# Sell cadence: from which day each item is drip-sold for cash.
SELL_FERT_FROM_DAY = 1     # collected from animals; no town demand
SELL_WOOL_FROM_DAY = 7
SELL_MILK_FROM_DAY = 9
SELL_STRAW_FROM_DAY = 16
SELL_MELON_FROM_DAY = 10   # melon only ever sells in its day-10-12 window
FERT_STOCK_TARGET = 30     # kept back for fertilizing

# Wheat is feed first: sell only surplus above the herd's reserve.
WHEAT_RESERVE_FACTOR = 1.25
FEED_BUY_BELOW_FRACTION = 0.5   # buy wheat when shed < half the reserve
FEED_BUY_MAX_PER_DAY = 12

# Crop mix, measured from the #1 player's 1.32.7 game (ep 93263506): 12 melons
# day 0 (harvest + dump day 10-12 before the price crash), wheat on every free
# tile all season (111 plantings), strawberries from day 8 to ~40 tiles, a few
# carrots planted late (day ~22+) to catch the hinge's rising price.
MELON_TILES = 12
STRAWBERRY_FROM_DAY = 6
TARGET_STRAWBERRY_TILES = 40
CARROT_FROM_DAY = 22
TARGET_CARROT_TILES = 8

SEED_STOCK_TARGET = 6
