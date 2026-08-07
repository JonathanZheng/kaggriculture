---
title: Simulated Annealing for Santa’s Stolen Sleigh (1st place writeup, Kaggle Santa
  2015)
id: pdf-document-6
tags:
- kaggriculture-agent-training-techniques-ab3404
created: '2026-08-06T17:18:45.760924Z'
updated: '2026-08-06T19:43:03.819697Z'
source: https://storage.googleapis.com/kaggle-forum-message-attachments/104099/3536/WW_writeup.pdf
source_domain: storage.googleapis.com
fetched_at: '2026-08-06T17:18:45.760591Z'
fetch_provider: builtin
status: review
type: note
tier: institutional
content_type: paper
deprecated: false
summary: Simulated Annealing for Santa’s Stolen Sleigh
raw_file: raw/pdf-document-6.pdf
utility_score: 14.0
---

Simulated Annealing for Santa’s Stolen Sleigh
Qi Liu, Mirsad Buljubašić
January 9, 2016
Abstract
Herein we describe our solution to solving Santa’s Stolen Sleigh
problem, a subject of Kaggle Christmas 2015 challenge (https://www.
kaggle.com/c/santas-stolen-sleigh) and deﬁned by FICO. It is a
variant of Vehiche Routing Problem (VRP), with characteristic (spe-
ciﬁc) objective function.
1
General method description
We present a two phase approach to solving the problem. In the ﬁrst phase,
initial solution to the problem is constructed by a greedy procedure. This
solution is then improved in a second phase by making use of carefully im-
plemented Simulated Annealing (SA) algorithm.
Quality (and structure) of solution generated in the ﬁrst phase highly inﬂu-
ences the ﬁnal results, hence good quality initial solution has to be obtained
(let us say around 12.50B) in order to have ﬁnal result lower than 12.4B.
Even if initial solution procedure is quite important, the second phase of the
algorithm i.e. simulated annealing procedure is a core element of our pro-
posal and it had to be carefully designed and tuned.
SA is implemented in C++ and makes use of multi-threading. Only common
(simple) STD data structures have been used and quick evaluation has been
achieved by simple and, we believe, common strategies.
2
Initial Solution
Initial solution (clustering) is constructed by a means of simple greedy proce-
dure. The basic idea is to cluster the gifts (vertices) based on longitudes and
1

build the trips by sorting the gifts by latitudes in each cluster. Each trip will
include the gifts that are close to each other (i.e. have similar longitudes) and
will go from north to south. Total weight in each cluster should not exceed
sleigh capacity (1000). In order to have an easier search space exploration
in the second phase of the algorithm this total weight is limited by a smaller
value (980 is the value used in reported results): moving the gifts from one
trip to another will be done more easily. Some parameters tuning has been
done in order to produce better initial solution (such as deﬁning maximum
longitude diﬀerence in a single trip based on the total weight). Additionally,
set of gifts with latitude < −60 and a set of gifts with latitude ≥−60 have
been considered separately in this procedure. Initial solution constructed
this way had an objective of 12.05B (12.7B without separating two parts).
3
Simulated Annealing
Second phase of the algorithm is improving the initial solution by Simulated
Annealing local search approach. It’s a "classic" simulated annealing algo-
rithm with careful choice of parameters (i.e. starting temperature and cooling
rate) and exploring several neighborhoods. At each step, the SA considers
some neighbouring state s′ of the current state s, and probabilistically decides
between moving the system to state s′ or staying in state s. The probability
of making the transition from the current state s to a candidate new state s′
is speciﬁed by an acceptance probability function P(f, f ′, T), that depends
on the current objective function value f, new objective function value f ′
and on a global time-varying parameter T called the temperature. For suﬃ-
ciently small values of T, the system will then increasingly favor moves that
go "downhill", and avoid those that go "uphill." With T = 0 the procedure
reduces to the hill climbing algorithm, which makes only the downhill tran-
sitions. We used a classic function P(f, f ′, T) = e−f′−f
T . Move is accepted if
f ′ < f or e−f′−f
T
> RAND, where RAND is a random number between 0
and 1.
No problem decomposition is made whatsoever and only feasible moves (moves
not resulting in any capacity violation) are performed during the entire pro-
cedure.
Moves inside a single route and moves between the routes are implemented.
In order to have a reasonable computation time, a limited subset of moves
2

is considered. More precisely, only moves between near trips (routes) are
performed, i.e.
gift can be moved from trip t1 to trip t2 only if diﬀer-
ence between mean longitudes of trips t1 and t2 does not exceed deﬁned
value (longitude_max_difference). Similarly, a gift can be moved only to
a position with similar latitude value (latitude_max_difference). Those
values have been chosen experimentally. We say that two trips A and B are
neighbors (overlapping) if one of the following conditions holds: The intervals
[A.min_longitude, A.max_longitude] and [B.min_longitude, B.max_longitude]
are not separated by more than longitude_max_difference (0.02 radians
for reported results). All the moves are performed between neighbor trips.
Initial temperature and cooling speed are chosen experimentally.
Moves inside a single route
• SWAP(i, i + 1) - swap positions of two subsequent gifts i and i + 1
• Permutation(i, N) - evaluate all possible permutations of gifts between
positions i and i + N (N = 5 is used) and take the best one
• Shift(i, j) - shift a gift at position i to position j
Moves between the routes
• Shift - shift gift from one route to another: gift to shift and route
to shift to are chosen randomly (respecting constraints and range) and
the best position to shift to is chosen (in terms of objective function).
• Swap - swap two gifts between the routes. Routes and ﬁrst gift are
chosen randomly, while the second gift is chosen to minimize the ob-
jective.
• ShiftBlock (or ShiftN) - shift a block of gifts (gifts between positions i
and i+N, N ∈{2, 3}) from one route to another: routes and beginning
position i are chosen randomly as before.
• SwapBest - choose two gifts g1 and g2 from routes r1 and r2 respec-
tively, drop them from the current routes and then insert g1 to best
position in r2 and g2 to best position in r1 (can be seen as generaliza-
tion of Swap move.
3

• CROSS (or SwapTails) - exchange tail blocks between two trips.
Choose any pair of neighbor trips A and B, loop over all possible cut
i in trip A and cut j in trip B, swap all the gifts after the cut points i
and j. Pick the best move. Notice that this operation includes a merge
of two trips into one.
The last move is CUT which cuts (splits) a single trip into two. Cutting is
simply done by breaking the trip at the best position.
For Permutation(i, N) and Shift(i, j) only the moves improving the ob-
jective are accepted, while all other moves are accepted according to the
current state (temperature).
Moves evaluation is done in parallel, with NMB_THREADS being num-
ber of threads utilized (the thread locks the trip when it is doing operation
on that trip in order to avoid conﬂicts).
Final submission is obtained on 4-core machine (Intel i5) in ∼10 days of
computation.
4