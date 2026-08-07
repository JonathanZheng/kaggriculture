---
title: Elo Ratings for Large Tournaments of
id: elo-ratings-for-large-tournaments-of
tags:
- kaggriculture-agent-training-techniques-ab3404
created: '2026-08-06T17:09:04.207746Z'
updated: '2026-08-06T19:43:03.797874Z'
source: https://arxiv.org/pdf/2105.00839
source_domain: arxiv.org
fetched_at: '2026-08-06T17:09:04.207462Z'
fetch_provider: crawl4ai
status: review
type: note
tier: institutional
content_type: paper
deprecated: false
summary: Elo Ratings for Large Tournaments of
raw_file: raw/elo-ratings-for-large-tournaments-of.pdf
doi: arXiv:2105.00839
utility_score: 13.0
citation_count: 3
venue: arXiv.org
is_retracted: false
---

Elo Ratings for Large Tournaments of
Software Agents in Asymmetric Games∗
Ben P. Wise†
Abstract
The Elo rating system has been used world wide for individual sports and team sports, as exempliﬁed
by the European Go Federation (EGF), International Chess Federation (FIDE) , International Federation
of Association Football (FIFA), and many others. To evaluate the performance of artiﬁcial intelligence
agents, it is natural to evaluate them on the same Elo scale as humans, such as the rating of 5185 at-
tributed to AlphaGo Zero [10]
There are several fundamental diﬀerences between humans and AI that suggest modiﬁcations to the
system, which in turn require revisiting Elo’s fundamental rationale. AI is typically trained on many
more games than humans play, and we have little a-priori information on newly created AI agents. Fur-
ther, AI is being extended into games which are asymmetric between the players, and which could even
have large complex boards with diﬀerent setup in every game, such as commercial paper strategy games.
We present a revised rating system, and guidelines for tournaments, to reﬂect these diﬀerences.
Keywords: machine learning, artiﬁcial intelligence, asymmetric games, strategy, games, chess, per-
formance, rating, Elo, FIDE, FIFA, playing strength, binomial, trinomial, statistics, numerical methods,
uncertainty.
∗This work was partially sponsored by the Defense Advanced Research Project Agency under award number HR001118C0145.
The views, opinions, and/or ﬁndings expressed are those of the authors and should not be interpreted as representing the oﬃcial
views or policies of the Department of Defense or the U.S. Government.
†Group W, email: bwise@groupw.com.
1
arXiv:2105.00839v1  [cs.AI]  23 Apr 2021


---

CONTENTS
CONTENTS
Contents
1
Introduction
5
2
The Classic Elo Rating System
6
2.1
Bradley-Terry Model . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
6
2.2
Adjusting Elo Ratings . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
7
2.2.1
Numerical Stability of SC-Elo . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
11
2.2.2
Draws . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
13
2.2.3
SC-Elo with uninformative priors . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
13
2.2.4
SC-Elo in Limit of Large Tournaments . . . . . . . . . . . . . . . . . . . . . . . . . . .
13
2.3
Adjusting Variances
. . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
14
2.3.1
Estimation from Series . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
15
2.3.2
Estimation from Binomial Process . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
15
2.3.3
Estimation from Posterior Distribution . . . . . . . . . . . . . . . . . . . . . . . . . . .
16
2.4
Elo Averages
. . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
17
2.4.1
Generalized Averages . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
17
2.4.2
Averages of Mixed Capabilities . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
19
2.4.3
Averages for Initial Ratings . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
20
2.5
Precision . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
21
2.6
Group Total of Ratings
. . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
23
3
Simultaneous Adjustment of Ratings
29
4
Basic Assumption of Elo Ratings
33
4.1
Non-Multiplicative Odds . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
33
4.2
Uncertainty in LLS Estimates . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
38
4.2.1
Whole History Weighting . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
38
4.3
Example of Non-Additive Advantage . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
39
4.4
English Chess Federation Rating . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
43
1 of 74


---

CONTENTS
CONTENTS
4.5
Comparison of Elo Rating Algorithms . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
45
5
Multi-Dimensional Advantage
48
5.0.1
Well Ordered Clusters . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
48
5.0.2
Separating Hyperplanes . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
49
5.1
Two-Factor Elo Parameters . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
49
6
Asymmetric Games
54
6.1
Battle for Moscow
. . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
54
6.2
ANOVA for Asymmetric Tournaments . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
55
6.3
Tournament for Evaluating AI
. . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
58
7
Margin of Victory
60
7.1
Train for Decisive Victory . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
60
7.2
Uncertain Victory
. . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
61
8
Conclusion
64
A Constant Sum versus Negative Correlation
65
B Weighted Estimates
66
C Moving Averages
67
D Elo as Moving Averages
68
E Simple Mean and Variance
69
F Risk-Averse Betting
71
F.1
Individual Betting
. . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
71
2 of 74


---

LIST OF FIGURES
LIST OF FIGURES
List of Figures
1
Elo’s Expressions of Reliability . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
23
2
True capability and PML-ﬁtted Elo ratings
. . . . . . . . . . . . . . . . . . . . . . . . . . . .
30
3
Nonmultiplicative Odds
. . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
39
4
Nonadditive Elo Advantages . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
40
5
Nonadditive English Advantages
. . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
41
6
Elo vs English Advantages . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
43
7
True capability and LLS-ﬁtted Elo ratings . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
46
8
Diﬀerence in ratings estimated by PML and LLS . . . . . . . . . . . . . . . . . . . . . . . . .
47
9
Battle for Moscow Map
. . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
54
10
Two Agent Asymmetric Tournament . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
56
11
Four Agent Asymmetric Tournament . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
57
3 of 74


---

LIST OF TABLES
LIST OF TABLES
List of Tables
1
Overshoot in Classic Elo . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
10
2
Average Ratings with One Mixed Capability . . . . . . . . . . . . . . . . . . . . . . . . . . . .
19
3
Average Ratings with High Blue Capability . . . . . . . . . . . . . . . . . . . . . . . . . . . .
19
4
Average Ratings of with Two Mixed Capabilities
. . . . . . . . . . . . . . . . . . . . . . . . .
19
5
Required Sample Sizes . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
22
6
Circular Ratings
. . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
34
7
Elo Ratings from Nonmultiplicative Odds . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
40
8
ECF Ratings from Nonmultiplicative Odds
. . . . . . . . . . . . . . . . . . . . . . . . . . . .
44
9
Heterogenous, Non-Interactive Competition Scores . . . . . . . . . . . . . . . . . . . . . . . .
62
10
Heterogenous, Non-Interactive Competition Results . . . . . . . . . . . . . . . . . . . . . . . .
62
11
Scoring with Margin of Victory . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
62
12
Elo and SC-Elo Scores with Margin of Victory
. . . . . . . . . . . . . . . . . . . . . . . . . .
63
13
Approximation mean and standard Deviation, small numbers . . . . . . . . . . . . . . . . . .
70
14
Approximation mean and standard Deviation, large numbers
. . . . . . . . . . . . . . . . . .
70
4 of 74


---

1
INTRODUCTION
1
Introduction
There are several fundamental diﬀerence between humans and AI, or between Chess and commercial paper
strategy games, which require modiﬁcations to the system, which in turn require revisiting Elo’s
fundamental rationale. We present a revised rating system, and guidelines for tournaments, to reﬂect the
following fundamental diﬀerences:
• AI is typically trained and evaluated on many more games than occur in ordinary Chess tournaments.
The change in scale causes the classic Elo system to behave poorly. This is discussed in section 2.2.
• While the variability of human performance has been estimated from the extensive literature on
ordinary Chess tournaments, the variability of each newly trained AI system is completely unknown.
This is discussed in section 2.3.
• The Elo rating system is based on a fairly strong assumption about the ability to rank players on an
ordinal scale. This is known to be inaccurate in important cases, and it is easy to construct plausible
examples which violate this assumption. Relaxing this assumption leads not only to a more complete
inventory of the uncertainty in ratings but also to a simpler and faster algorithm for updating ratings.
This is discussed in section 4.
• Chess and Go are symmetric games, while commercial paper strategy games typically are not:
opposing players typically have diﬀerent forces, on diﬀerent terrain, and judge performance by
diﬀerent criteria, which change from scenario to scenario. Methods to take this into account are
discussed in section 6.
• In most strategy games, succeeding with a comfortable margin is better than with a narrow one. In
Chess tournaments, outcomes are scored merely as win, lose, or tie, with no estimated margin of
victory. Methods to take account of the margin of victory are discussed in section 7.
5 of 74


---

2
THE CLASSIC ELO RATING SYSTEM
2
The Classic Elo Rating System
Arpad Elo1 developed his rating system initially for the game of Chess; it was adopted by the US Chess
Federation in 1960 and the International Chess Federation (FIDE) in 1970. As of September 2020, the US
Chess Federation used the Elo formula to deﬁne the “Standard Winning Expectancy” at the core of their
rating system.
We will frequently cite Chess as a running example, but the Elo system has been used not only in Chess
but also in Go, Scrabble, Diplomacy, and many other board games. The European Go Federation (EGF)
uses a system that incrementally updates players’ ratings after each tournament. It has also been used in
one-on-one non-board games, such as tennis and video games. Similarly, it has been used to rate teams in
American football, European football, basketball, baseball, and others. The oﬃcial FIFA World Rankings
have used a version of the Elo system since 2018. As will become clear from the fundamentals discussed
below, it can be adapted to any situation in which a meaningful win-or-lose comparison can be made.
2.1
Bradley-Terry Model
The Bradley-Terry model is used to estimate the relative strength of two players. It forms the foundation of
the rating systems for individual sports like Chess, Go, or Tennis, as well as team sports such as American
or European Football [7]. It simply states that the probability one will defeat the other depends on the
ratio of their strengths. Note that this is taken as the operational deﬁnition of “strength”, as estimated from
observed probabilities of victory: strength is whatever increases the odds of success. This operational
deﬁnition has been successfully extended to political and economic strength of contending factions and
groups [4] [9] [11] [12] [13].
For reasons which will become clear later, we carefully distinguish between a “contest” and a “comparison”.
In Chess or Go, each comparison in the Bradley-Terry model corresponds directly to exactly one contest.
For more general games, it may be necessary to rearrange the results from contests to make sure that only
fair comparisons are made.
P[A ≻B] =
SA
SA + SB
(2.1)
Thus, if actor A is observed to defeat B about 50% of the time, their strengths are inferred to be equal. If
A wins 75% of the time, then SA must be three times SB. If we rate players from weakest to strongest,
where each has a constant probability of defeating the earlier one (e.g. 75%) then their strengths will be
exponentially increasing (e.g. 1, 3, 9, 27, and so on). To avoid inconvenient large numbers, it is common to
deﬁne a “rating” as the logarithm of the strength, so that the ratings would increase linearly.
Note that we can swap A and B to calculate P[B ≻A] and observe that the two probabilities add up to
exactly 1, not more or less. This means that the Bradley-Terry model requires that either A wins or B
wins: it is not possible for both to win or for both to lose or a draw to occur. Nevertheless, it is common
practice to use a ﬂoating point margin of victory in the Elo system, which is 1.0, 0.5, or 0.0 for a win, draw,
or loss; see section 7.
1The Hungarian pronunciation of the last name is more like “ee-loo” than “ee-low”.
6 of 74


---

2.2
Adjusting Elo Ratings
2
THE CLASSIC ELO RATING SYSTEM
S = eβR
(2.2)
The constant β can be chosen for convenience. In Elo’s system, equation (2.3), β = ln(10)/400, as follows:
S = 10R/400
(2.3)
To avoid the inconvenience and round-oﬀerror of handling large S values that largely cancel, equations
(2.1) and (2.3) are often combined in the Elo system to get the following:
P[A ≻B]
=
SA
SA + SB
=
eβRA
eβRA + eβRB
=
1
1 + eβ(RB−RA)
=
1
1 + 10(RB−RA)/400
(2.4)
Thus, equal Elo ratings correspond to 50/50 odds, while a 200 point advantage in Elo rating corresponds to
about 75% chance of victory2. Of course, Elo chose β so as to approximate the easily-remembered numbers
of 200 and 75%.
Note that in the Elo system, only the diﬀerence in ratings matters: if all ratings were raised by 500 points,
or all decreased by 500 points, it would not matter. In other words, there is no intrinsic way to determine a
“zero point”. It is deﬁned by a simple convention: in chess, human beginners are assigned an initial rating of
1000, and the minimum possible rating is 100. Thus, the set of absolute beginners has a ﬁxed, unalterable
rating of 1000, and individual ratings are adjusted as they accumulate a record of play (and thus are not
“absolute beginners” any more). It has been suggested that the minimum rating of 100 was introduced to
allow the same rating system to be used for humans and for software when some programs play almost
randomly.
2.2
Adjusting Elo Ratings
Equation (2.4) is usually cited as the foundation of the Elo system, and many ingenious algorithms have
been devised to estimate strengths from an entire database of win/loss records.3 However, when new games
are played, how can the new win/loss be incrementally combined with the old records to get new estimates,
without reanalyzing the entire database? This is necessary so that a simple hand-calculation can be done,
on-site after a tournament, using only the data from that tournament and not the complete database of all
2A 75% probability of victory actually corresponds to an advantage of 190.85 points, while a 200 point advantage gives
75.97% chance of victory. As even a 20 point advantage would take hundreds of games to reliably detect, diﬀerences on the
order of a dozen Elo points have little practical signiﬁcance.
3Our proposed approaches to using an entire database can be found in sections 3 and 4.
7 of 74


---

2.2
Adjusting Elo Ratings
2
THE CLASSIC ELO RATING SYSTEM
tournaments. Humans constantly change as they learn and age, so incremental update is clearly necessary
for people on the scale of years. However, they do not change signiﬁcantly during the span of a single
tournament. Therefore, a system was needed that met three criteria:
• Feasible to calculate with the hand-held calculators of Elo’s day
• Process all the results of a tournament in one batch, simultaneously
• Incrementally update performance across tournaments.
Elo’s formulation was to treat the assigned rating as an estimate of the true rating based on prior
tournaments, then apply Bayes’ Theorem to update that estimate using all the games from the current
tournament. Elo assumed that the errors in measuring a particular player’s rating are normally distributed
around that player’s true rating (not that true ratings are normally distributed). A normal distribution is
characterized by its mean and variance, µ and σ2, where the prior probability of any given R value given µ
and σ is as follows:
p[R] = e−(R−µ)2
2σ2
√
2π σ
(2.5)
Elo formulated the problem as calculating the most likely value of R, given the prior estimate µ and the
new win/loss records. We will call win/loss records from a tournament collectively as T, with each
individual outcome designated Ti. For now, we assume there are N comparisons with J wins and K losses.
Again, in chess, each comparison refers to a single contest.
We start with Bayes’ Theorem for posterior probabilities:
p[R|T] =
P[T|R] p[R]
R
ρ P[T|ρ] p[ρ] dρ
(2.6)
Notice that the denominator is a constant unaﬀected by µ or by σ, so it can be safely ignored in what
follows (because it is a constant, its derivative is zero).
P[T|R]p[R]
=
ΠN
i P[Ti|µ, σ] p[R]
P
=
 ΠJ
j=1P[R ≻Rj|µ, σ]
  ΠK
k=1P[Rk ≻R|µ, σ]

p[R]
Because individual comparisons in the tournament are conditionally independent, we can factor the
numerator into N = J + K terms for J individual wins and K individual losses as follows:4
4Strictly speaking, the term Rk should be RJ+k, but we simplify notation without ambiguity.
8 of 74


---

2.2
Adjusting Elo Ratings
2
THE CLASSIC ELO RATING SYSTEM
P
=

ΠJ
j=1
eβR
eβR + eβRj
 
ΠK
k=1
eβRk
eβR + eβRk
 e−(R−µ)2
σ2
√
2π σ
=

ΠJ
j=1
1
1 + eβ(Rj−R)
 
ΠK
k=1
1
1 + eβ(R−Rk)
 e−(R−µ)2
2σ2
√
2π σ
(2.7)
Elo’s formula is simply the R value to maximize the posterior probability in equation (2.7).5 To obtain the
simple update formula, we take the logarithm of both sides, then take the derivative with respect to R, set
it to zero, and solve.
ln(P)
=
J
X
j=1
−ln(1 + eβ(Rj−R)) +
K
X
k=1
−ln(1 + eβ(R−Rk)) −(R −µ)2
2σ2
−ln(
√
2π σ)
∂ln(P)
∂R
=
J
X
j=1
β
eRj
eR + eRj
+
K
X
k=1
−β
eR
eR + eRk −R −µ
σ2
=
β


J
X
j=1
eRj
eR + eRj
−
K
X
k=1
eR
eR + eRk

−R −µ
σ2
0
=
β


J
X
j=1

1 −
eR
eR + eRj

−
K
X
k=1
eR
eR + eRk

−R −µ
σ2
(2.8)
This complicated expression simpliﬁes remarkably. First, we notice that both summations include the
estimated probability that this actor would beat the opponent, using the new rating. Obviously, if they
have 100% estimated probability of winning each comparison, then the sums would be J and K
respectively, so we call the sum of the two summations simply the expected number of wins, given the new
rating. Call that E(R). The summation over j has 1 in each of J terms, which add up to the number of
actual wins, A = J. To be speciﬁc, if we deﬁne a win (by any amount) as w = 1, a loss (by any amount) as
w = 0, and a draw as w = 0.5, then A is the sum of the w values.
With these two substitutions, the ﬁnal line becomes the following
0
=
β (A −E(R)) −R −µ
σ2
(2.9)
Rearranging, we get equation (2.10), which we call the Self-Consistent Elo (SC-Elo) update, which is the
posterior maximum likelihood (PML) estimate:
R
=
µ + βσ2 (A −E(R))
(2.10)
One interpretation of (2.10) is that it adds a correction term to µ. Whenever the actual result is above the
expected result, there is a positive correction. This is similar to the goal-seeking proportional feedback in
section C.
5The alert reader will notice a problem: the ratings of opponents are assumed to be known with certainty. The implications
of this assumption are discussed around Table 1 on page 10.
9 of 74


---

2.2
Adjusting Elo Ratings
2
THE CLASSIC ELO RATING SYSTEM
N
Elo
SC-Elo
4
1319.6
1291.8
40
1946.0
1342.5
400
8210.0
1355.8
4000
70850.0
1357.4
Table 1: Overshoot in Classic Elo
The classic Elo update formula is almost the same, but with one crucial diﬀerence:
R
=
µ + βσ2 (A −E(µ))
(2.11)
In the Elo equation, the old estimate of the rating (µ) is used to calculate the estimated number of wins,
even though the derivation actually shows that the new estimate of rating (R) should be used. In other
words, the Elo formula relies on the approximation that E(R) ≈E(µ), which has at least two signiﬁcant
eﬀects. The ﬁrst eﬀect is that the Elo formula has consistent and predictable errors: it will always adjust by
more than the true PML estimate, so it is not an “unbiased estimator” of the true rating. The problem of
overshoot with small samples can be explained as follows. When A > E and the score should be increased,
E should be increased from E(µ) to E(R), reducing the adjustment, but Elo does not do this. When the
score should be increased, Elo always increases it too much, in every case, even for small tournaments.
When it should be decreased, Elo always decreases it too much. The second eﬀect is that the adjustment
increases linearly with N, leading to implausibly large adjustment when N is large. In ordinary
human-scale tournaments, which might involve tens of games by each player at most, the approximation
makes little diﬀerence. In AI training, where there might be several hundred games in a tournament, the
eﬀect can be quite large. During the training of Alpha Go, each new AI was evaluated against the previous
best in a tournament of 400 games; a 55% win rate (or 34.86 Elo points) was required to accept the AI as
the new best. To illustrate the overshoot problem, we applied equation (2.11) for various N, assuming
µ = 1250, opponent rating also 1250, βσ2 = 116, and a 65% win rate. The second column of table 1
indicates that Elo cannot be directly applied to a 400-game data set without risking substantial error. The
third column shows that the SC-Elo formula does not have increasing error.
Over time, over multiple small tournaments, the Elo formula should converge like a feedback control system
to the approximate true rating6 and then do a random walk around the true value depending on the
player’s luck. However, as we shall see, the consistent over-adjustments are just two of the reasons why the
variance of the Elo estimate (i.e. average error) is much higher than that of the SC-Elo.
Large tournaments present a dilemma. First, a large tournament of 400 games could be broken up into (for
example) forty mini-tournaments of ten games each, and the Elo formula applied forty times in order.
Obviously, processing 400 games in blocks of 10 each means that the random variation does not "average
out" as much in 10 games as in 400. As mentioned above, the Elo estimate is accurate when averaged over
time for non-learning players, but the standard error is quite large due to both overshoot and lack of
smoothing, depending on the players luck in each mini-tournament. Second, we could average out the
random variations by processing the whole tournament in one 400-game batch with classic Elo - but the
results are usually far outside the bounds of plausibility.
6Over multiple large tournaments, the overshoot could cause diverging oscillations, as is well-known from control theory.
10 of 74


---

2.2
Adjusting Elo Ratings
2
THE CLASSIC ELO RATING SYSTEM
The problem of over-adjustment in large tournaments can be explained as follows. Suppose that the
tournament has N games, the estimated probability of beating each opponent is ˆp = E(µ)/N, and the
observed empirical frequency of winning is f = A/N. We can then write the classic Elo update formula as
follows:
R
=
µ + βσ2 (A −E(µ))
=
µ + βσ2N (f −ˆp)
(2.12)
As N becomes large, the adjustment in R increases without limit, causing over extrapolation. The
diﬀerence between the prior estimated wins, E(µ) and the posterior estimate of wins, E(R), is only a small
error for small N, but it grows steadily. The error rapidly becomes quite large: for just a few hundred
games, this can cause the C-Elo formula to be oﬀby thousands of points. Table 1 shows the results with
65% win rate, which corresponds to an Elo advantage of 107.54 points. As the opponent has rating 1250,
the SC-Elo rating approaches 1357.54 = 1250 + 107.54 as the ever-larger tournament data outweighs the
prior estimate more and more.
2.2.1
Numerical Stability of SC-Elo
While equation (2.10) deﬁnes the self-consistent estimate, it is not easy to solve directly. The basic problem
is that the slope of E(R) with respect to R is proportional to the tournament size N, so it becomes quite
numerically sensitive. It can be solved with a simple and eﬃcient iterative procedure by explicitly taking
the slope into account.
If we designate the estimated probability of victory for an r-rated player over opponent i as pi(r), then we
can calculate two very useful expressions as follows.
E(r) =
X
i
pi(r)
(2.13)
∂E
∂r = β
X
i
pi(r)(1 −pi(r))
(2.14)
Note that because only the diﬀerence in ratings matters, and the expected Blue wins plus expected Red
wins is always N, we have
∂EB
∂rB
= ∂ER
∂rR
(2.15)
Deﬁne s as the slope of E at the old estimate µ, and we can approximate E(R) with the initial terms of a
standard Taylor series expansion:
E(R)
≈
E(µ) + s (R −µ)
(2.16)
11 of 74


---

2.2
Adjusting Elo Ratings
2
THE CLASSIC ELO RATING SYSTEM
If we use this expression for E(R) in equation (2.10), we get the following:
R
=
µ + βσ2 (A −(E(µ) + s (R −µ)))
=
µ + βσ2 (A −E(µ)) + βσ2sµ
1 + βσ2s
(2.17)
Notice that if s = 0, this reduces to the classic Elo formula, because equation (2.16) then reduces to the
classic Elo-approximation E(R) ≈E(µ).
We can write these equations in iterative form, starting with R0 = µ. At any given iteration t + 1, equation
(2.10) applies, which gives the ﬁrst line. We then substitute the most recent estimate using the most recent
slope, and expand terms.
Rt+1
=
R0 + βσ2 (A −E(Rt+1))
=
R0 + βσ2 (A −[E(Rt) + st(Rt+1 −Rt)])
=
R0 + βσ2 (A −E(Rt) −stRt+1 + stRt)
=
R0 + stβσ2Rt + βσ2 (A −E(Rt)) −stβσ2Rt+1
(2.18)
Solving for Rt+1, we can see how the new estimate is a weighted average:
ˆRt+1 = R0 + βσ2 (A −E(Rt)) + stβσ2Rt
1 + stβσ2
(2.19)
Equation (2.19) oscillates around the ﬁnal value, so we can signiﬁcantly improve stability and reduce
convergence time by averaging the new estimate with the most recent value. Any weight between 0 and 1
could be used; we use 0.5 for simplicity. If we re-arrange terms to reduce computation, we get the following,
where K is a constant for this particular update of this particular player:
K
=
βσ2
(2.20)
st
=
∂E
∂r

Rt
(2.21)
ˆRt+1
=
R0 + K (A −E(Rt) + stRt)
1 + stK
(2.22)
Rt+1
=
ˆRt+1 + Rt
2
(2.23)
Even for a tournament of several hundred games, equation (2.23) generally falls within 10 or so points of
the exact answer on the ﬁrst iteration and converges to a fraction of an Elo point in three or four iterations.
See section 2.5 for a discussion of how tight a convergence is desirable.
In summary, the classic Elo system will always severely overshoot in large tournaments, producing
estimated ratings which are oﬀby thousands of Elo points: the SC-Elo system should always be preferred
for tournaments of more than a few dozen games per player.
12 of 74


---

2.2
Adjusting Elo Ratings
2
THE CLASSIC ELO RATING SYSTEM
2.2.2
Draws
In most board games, it is possible for a draw to occur. Strictly speaking, the Bradley-Terry and Elo
models assume a binary win or lose outcome, not a ternary win, draw, or lose outcome. In terms of betting
on outcomes, this could matter a great deal when a substantial fraction of grandmaster chess games result
in draws. However, for ratings, the common approach is to assign a ﬂoating-point margin of victory. Each
player gets 1.0 for a win, 0.0 for a loss, and 0.5 for a draw in the A term of the Elo formula. This is
consistent with P[A ≻B] = 1/2 when their ratings are equal. If the ratings are equal and they draw every
game, then A = N/2 = E, the results were exactly as expected, and the estimated rating is unchanged.
When the actual results are close to (far from) the expected, the uncertainty in R should decrease
(increase) because the evidence conﬁrms (contradicts) the prior expectation; see section 2.3
Note that when margin of victory is taken into account, e.g. by equation (7.1), the actual score A is the
sum of the weighted victories:
A =
X
i
wi
(2.24)
2.2.3
SC-Elo with uninformative priors
In the standard usage of Elo ratings, not only do the individual players have past history but the rating
organizations have a great deal of prior experience with ratings. Hence, there are widely accepted ways to
estimate σ2 or K for a player based on past experience with this or with other players.
However, neither is true for a newly created AI agent. A standard approach is to use a so-called
uninformative prior, which is equivalent to taking the limit as σ →∞(see section 3 for a numerical
example). This makes K extremely large in equation (2.19).
Rt+1 = Rt + A −E(Rt)
st
(2.25)
Unsuprisingly, this is the iterative algorithm to reproduce exactly the observed win-fraction: it converges to
Rt+1 = Rt when A = E(R).
2.2.4
SC-Elo in Limit of Large Tournaments
One of the motivations of (2.17) was to deal with large tournaments, so we explicitly explore that limit by
looking at arbitrarily large tournaments. This shows that the SC-Elo never overshoots but smoothly
approaches an obviously plausible value. Separating the terms of equation (2.17),
R
=
µ
1 + βσ2s + βσ2 (A −E(µ))
1 + βσ2s
+
βσ2sµ
1 + βσ2s
(2.26)
As the tournament size N increases, s increases proportionally, so we can write the limit as N →∞as
13 of 74


---

2.3
Adjusting Variances
2
THE CLASSIC ELO RATING SYSTEM
R
=
0 + A −E(µ)
s
+ µ
(2.27)
Because s = ∂E/∂R, this turns into another Taylor expansion:
R
= µ + ∂R
∂E (A −E(µ))
(2.28)
This shows that even for arbitrarily large tournaments, the updated rating R converges to a deﬁnite limit,
which is precisely the value needed to reproduce exactly the observed win-fraction. Notice that the initial
uncertainty σ in the rating does not appear in the large-tournament estimate. This is because the large
amount of empirical data from a large tournament completely outweighs any prior information.
While equations (2.10) and (2.23) solve the problem of updating ratings in both large and small
tournaments, they do not address one crucial question: how do we estimate σ?
2.3
Adjusting Variances
While equation (2.11) deﬁnes the Elo update, it is usually written in a diﬀerent form, with an empirical
parameter K:
R′
=
R + K (A −E)
(2.29)
By comparison of formulas, it is clear that K = βσ2. In the Elo system for Chess, the K values were at one
point set to 116 for beginners, 10 for very skilled players, and 32 for everyone in between. The logic is
directly tied to empirical observations about σ. For beginners, there is simply a wide range of talent, but no
record of performance. Further, they are likely to learn most quickly, so even if the rating were known
precisely last year, it could easily have changed signiﬁcantly over a year. For grand masters, there is
obviously a long record of games on which to base the rating (which reduces uncertainty) and they are
likely to improve their skills much more slowly. Given that β = ln(10)/400, this means that the empirical
estimates for human players are σ of 142.0, 74.6, and 41.7 respectively. Note that an Elo-advantage of 42
points gives only estimated odds of 56:44, so uncertainty of ±41.7 is plausibly small.
As discussed in section 2.6, having lower K values for players with higher ratings turns out to be crucial to
the fairness and stability of the whole system. Therefore, for any of the methods proposed here, it must be
veriﬁed that the necessary statistical condition applies to the system as a whole.
When developing a series of AI players, we cannot simply assume that they have the same variability as do
humans. It might be that a newly developed AI agent plays extremely consistently (consistently well or
consistently poorly), and so had a very low σ. It might be that the agent is extremely good in some areas,
but very weak in others, giving very inconsistent play and hence high σ. For people, the most highly rated
players have long records of play, so it is intuitively plausible that their σ (i.e. K) values should be low.
14 of 74


---

2.3
Adjusting Variances
2
THE CLASSIC ELO RATING SYSTEM
However, an AI agent might be trained on a large data set before its ﬁrst Elo rating, so it might produce
grand master performance in its very ﬁrst rated game: it would be manifestly wrong to assign it an initial
Elo rating of 1000 ± 100 when we already know it was able to consistently defeat AI opponents which
themselves had 2500 ratings. We can estimate the average Elo rating of one or several new agents using
equations (2.49) and (2.51). The σ value for an AI agent must be estimated from the observed play of that
agent, and fortunately there are several reasonable candidate methods to do so in Elo’s framework. The
best estimate is from equation (4.10) which also takes into account the degree to which observed data does
not ﬁt Elo’s framework.
2.3.1
Estimation from Series
The standard way to estimate the mean of a series is to take a simple average. If the average might change
over time, the series is non-stationary, and the optimal estimate is an exponentially weighted moving
average, e.g. Kalman ﬁltering. Of course, a stationary process with stable parameters is just a special case
of a non-stationary process. The variance of any quantity is deﬁned as the average of the squared deviation,
so the optimal estimate of the variance of a non-stationary process is an exponentially weighted moving
average of the square diﬀerences.
This leads directly to a simple formula for updating an estimated variance, σ2. We count tournaments with
t, where the most recent had Nt games. The parameter M reﬂects a judgment as to how many previous
games of the AI agent should be used to estimate σ (note that this is not an estimate of σ itself). First, we
update the estimated rating from Rt−1 to Rt using SC-Elo:
Rt
= Rt−1 + βσ2 (At −E(Rt))
(2.30)
Second, we update the moving average estimate of the variance, depending on how much R changed:
σ2
t
=
Nt (Rt −Rt−1)2 + Mσ2
t−1
Nt + M
(2.31)
2.3.2
Estimation from Binomial Process
Particularly with large tournaments, it is theoretically possible to estimate directly how much noise is in
the observation At, and hence a theoretical lower bound on σt, the uncertainty in R. The ﬁrst key
observation is that a tournament between an AI agent and some opponents is a binomial process, for which
the mean and variance are well understood. The second key is to observe that if Y = cX, and the
uncertainty in X is σX, then σY = cσX. This is like a conversion of units: because one dollar is one
hundred cents, plus or minus one dollar is the same thing as plus or minus one hundred cents.
If we have N trials of a binomial process that has probability p of success at each trial, then the mean
number of actual successes is µ[A] = Np with variance σ2[A] = Np(1 −p). Notice that σ[A] only grows as
√
N, so the relative error σ[A]/µ[A] in our empirical estimate of p will fall as
√
N. As the estimated
probabilities in a tournament vary with the opponent, the expected number of actual successes and the
15 of 74


---

2.3
Adjusting Variances
2
THE CLASSIC ELO RATING SYSTEM
variance, given r, are quite similar to equations (2.13) and (2.14)7.
µ[A|r]
=
X
i
pi(r)
(2.32)
σ2[A|r]
=
X
i
pi(r)(1 −pi(r))
(2.33)
We can replace A by A ± σ[A] in equation (2.17) to immediately get an estimate of the posterior
uncertainty in R, which we will designate σt. If we use this in equation (2.10), we get the following
expression for the uncertainty in R, where Rt is the SC-Elo update, and s is the slope at Rt (not µ):
σt
=
β σ2
t−1σ[At|Rt]
1 + β σ2
t−1s
(2.34)
≈
σ[At|Rt]
s
(2.35)
Notice that the uncertainty in R should fall roughly as
√
N for large N, as expected. This happens because
σ[A|R] grows as
√
N in the numerator while s grows as N in the denominator. Equation (2.34) is used in
Table 1 to illustrate the scale of uncertainty in R which the binomial approach produces.
Again, we can write out s as a partial derivative and see that equation (2.35) is actually a simple conversion
of units, from uncertainty in outcomes (A and E) to uncertainty in ratings (R).
σt
=
∂R
∂E σ[At|Rt]
(2.36)
Because we know that equation (2.34) is the theoretical lower bound on the uncertainty in R, it is
suggested that the estimated variance of an actor’s rating be updated to the maximum of equations (2.31)
and (2.34). The ideal approach would be to compute the posterior likelihood of R, taking into account not
only that the uncertainty in rating is normally distributed but also that the uncertainty in tournament
results is binomially distributed. However, the algebra was found to be intractable.
2.3.3
Estimation from Posterior Distribution
The original goal of Elo was to develop a formula simple enough to apply at tournaments with the tools of
his day, such as a hand-held calculator. However, the SC-Elo computation is complex enough that a
general-purpose computer is required: we pay no additional computational cost by looking at the full
Bayesian computation.
Equation (2.7) gives the posterior probability of a rating, up to a normalizing constant. If we take p[R] = 1
as an uninformative prior, we can numerically calculate the posterior probability (up to a constant) and
thus directly compute the ﬁrst and second moments of the posterior distribution.
7Hence, we can calculate σ2[A|r] and s = βσ2[A|r] at each iteration of the SC-Elo algorithm for calculating R, then use the
ﬁnal σ[A|R] to calculate the ﬁnal uncertainty at negligible computational cost.
16 of 74


---

2.4
Elo Averages
2
THE CLASSIC ELO RATING SYSTEM
For a set of possible ratings, r1, ..., rn, we can use equation (2.7) to calculate p1, ..., pn (except for the
constant denominator). Then we can calculate the posterior mean and variance:
Q
=
X
i
pi
(2.37)
M1(R)
=
P
i ripi
Q
(2.38)
M2(R)
=
P
i r2
i pi
Q
(2.39)
R1
=
M1(R)
(2.40)
σ2
=
M2(R) −R2
1
(2.41)
As long as the players have mixed records of wins and losses, the posterior likelihood function has a clear
peak: the PML estimate is very close to the true Bayesian expectation. The beneﬁt of equation (2.41) is
not so much a new estimate forR1 but for σ.
We have found that taking the range of possible ratings to be n = 100 values, evenly spaced from 200
points below the rating of the weakest player to 200 points above the rating of the strongest player was
quite accurate. Raising n to 1000 or more typically changed the R1 and σ by only a fraction of an Elo
point, which is insigniﬁcant when σ is on the order of 50 Elo points or so.
Of course, a more theoretically consistent approach would be to postulate prior distributions over both R
and σ, then do a Markov Chain Monte Carlo calculation to get the posterior probabilities, and ﬁnally take
the posterior expectations of R and σ. However, it is expected that the diﬀerence would be small compared
to the uncertainty arising from the binomial nature of the contests themselves.
2.4
Elo Averages
Equation (2.4) can be used not only to rate individual players but also to determine useful summary
statistics about populations. We review a generalized deﬁnition of averages before applying it to deﬁne two
diﬀerent kinds of "Elo average."
2.4.1
Generalized Averages
The essence of the averaging operation is to ﬁnd a single value, a, which gives the same result when it is
substituted for a set of xi values:
X
i
f(xi, wi)
=
X
i
f(a, wi)
(2.42)
Obviously, the product of terms is just the sum of their logarithms, so equation (2.42) covers both cases, as
well as any other nonlinear transformations of the individual terms.
17 of 74


---

2.4
Elo Averages
2
THE CLASSIC ELO RATING SYSTEM
While the most common kind of average is a simple arithmetic average, there are many useful variations on
the concept. In equation (2.43), the value a is a kind of weighted average of the various xi, given the vector
of parameters θ = [w1, ..., wn, d] for weights wi and the exponent d.
f(x, w)
=
xw
X
i
wixd
i
=
X
i
wiad
(2.43)
If d = 1, equation (2.43) speciﬁes a as the familiar weighted arithmetic average. When d = 2, a is the
weighted root mean square.
As d →0, a becomes the weighted geometric average:
X
i
wixd
i
=
X
i
wiad
X
i
wied ln(xi)
=
X
i
wied ln(a)
(2.44)
Because ez ≈1 + z for small z,
X
i
wi(1 + d ln(xi))
=
X
i
wi(1 + d ln(a))
X
i
wid ln(xi)
=
X
i
wid ln(a)
X
i
wi ln(xi)
=
X
i
wi ln(a)
Πixwi
i
=
Πiawi
(2.45)
The arithmetic, geometric, and RMS averages all share the property that when one xi increases without
limit, so does a: the result is dominated by the largest term.
When d = −1, equation (2.43) deﬁnes the weighted harmonic average:
X
i
wi
xi
=
X
i
wi
a
(2.46)
The harmonic average is commonly encountered when considering velocities. Unlike the other three, the
harmonic average is not dominated by the largest term. For example, if a particle traverses one mile at one
mile per hour, then another mile at inﬁnite speed, then it takes one hour to go two miles. It goes the same
distance in the same time as if it had moved at a steady pace of two miles per hour. The harmonic average
of 1 and +∞is 2:
1
1 + 1
∞= 1 = 1
2 + 1
2
(2.47)
18 of 74


---

2.4
Elo Averages
2
THE CLASSIC ELO RATING SYSTEM
Agent X
Agent Y
P[Y ≻X]
1200
1400
0.7597
1200
1100
0.3599
1200
1241.8
0.5599
Table 2: Average Ratings with One Mixed Capability
Agent X
Agent Y
P[Y ≻X]
1200
2500
0.9994
1200
1100
0.3599
1200
1330.7
0.6797
Table 3: Average Ratings with High Blue Capability
2.4.2
Averages of Mixed Capabilities
A similar eﬀect occurs with equation (2.4), because the rating-diﬀerence appears in the denominator.
Suppose player X has an Elo rating of 1000. Suppose player Y is a software agent that half the time plays at
1000, but half the time plays to the best of its ability and defeats X every time, which would have the same
eﬀect as an enormous Elo rating. Thus, Y would win 75% of the time, which corresponds to an advantage
of 191 Elo points. Thus, the "elo-average" of 0 points advantage and ∞points advantage is 191 points.
Because they model real combat, where diﬀerent sides face diﬀerent conditions, this example is particularly
relevant for paper strategy games. Suppose we have a game in which Red and Blue start from diﬀerent
sides of the map and thus face diﬀerent terrains, as well as potentially have diﬀerent initial forces. One
might expect that a single agent might exhibit diﬀerent capabilities in various situations, based on their
experience and skill. Suppose agent X can play Red and Blue equally well, e.g. with Elo rating 1200.
Further suppose that, because of some quirk of software, agent Y can play Red with level 1100 but can play
Blue with level 1400. Perhaps the geometric terrain analysis capabilities of Y just work better on the kind
of terrain prevalent on Blue’s side of the map.
What overall Elo rating should Y have? According to equation (2.4), the diﬀerence in rating is determined
solely by Y’s probability of defeating X. Table 2 shows that if X plays Red and Y plays Blue, then the
1200:1400 means Y as Blue has pB = 0.7597 probability of winning. If the colors are reversed, then Y as
Red has pR = 0.3599 of winning. If roles are assigned randomly, then both combinations are equally likely
and Y’s overall probability of winning is just the average probability p = (pR + pB)/2 = 0.5598 of winning,
which corresponds to an Elo advantage of about 41.8 points, so Y should have rating about 1242. Table 3
Agent X
Agent Y
P[Y ≻X]
1370
1400
0.5431
1200
1100
0.3599
Table 4: Average Ratings of with Two Mixed Capabilities
19 of 74


---

2.4
Elo Averages
2
THE CLASSIC ELO RATING SYSTEM
shows that if Y’s ability to play Blue were increased to 2500, then the overall probability of winning would
be p = 0.6797 = (0.3599 + 0.9994)/2, which is equivalent to an overall rating of about 1331. It is worth
noting that the arithmetic, geometric, and harmonic averages of 1100 and 2500 are 1800, 1658, and 1528
respectively, so even though the "elo-average" is clearly deﬁned, it is also clearly something quite diﬀerent
from those three.
A more realistic situation is that the abilities of both X and Y vary according to which color they play, as
in table 4. In this case, Y’s overall probability of winning is 0.4515, so equation (2.4) speciﬁes that X has an
Elo advantage of about 33.8 points. Speciﬁc levels for X and Y would have to be assigned by taking into
account their performance against a wider variety of opponents in a tournament.
2.4.3
Averages for Initial Ratings
Another application might be to assess the average rating of a population of opponents, given how one
player fared. This is the converse of the usual application. Usually, we want to estimate the rating of an
individual, assuming the collection of opponent ratings is known and ﬁxed. In this case, we want to
estimate the average rating of a collection of opponent ratings, assuming that the rating of an individual is
known and ﬁxed. As AI agents do not learn or change after they are trained, but new unrated agents are
generated, this second case is useful for machine learning but non-existent for human play.
Suppose we have a player X (human or software) with a rating of X = 1320, who won an average of
p1 = 0.675 of their games. We need to determine the average opponent rating, A to match that probability.
We use the formula of equation (2.4) in each term of equation (2.42) to deﬁne a new generalized average.
Equation (2.4) deﬁnes each individual term of the sum. In this case, the Ri terms are being averaged:
f(Rj, X) =
eβX
eβX + eβRj
(2.48)
We substitute this into equation (2.42), noting that the overall probability of victory is the arithmetic
average of the probability against each particular opponent:
N
X
j=1
eβX
eβX + eβRj
=
N
X
j=1
eβX
eβX + eβA
Np1
=
N
eβX
eβX + eβA
p1
=
eβX
eβX + eβA
=
1
1 + eβ(A−X)
1 −p1
p1
=
eβ(A−X)
A −X
=
1
β ln
1 −p1
p1

(2.49)
20 of 74


---

2.5
Precision
2
THE CLASSIC ELO RATING SYSTEM
Finally,
A1 = X + 1
β ln
1 −p1
p1

(2.50)
Substituting the provided numbers, we see that the right hand term is −127 points, so the average rating of
the opponents is A1 = 1193. Again, we note that the probability of winning or losing only determines the
diﬀerence in Elo ratings. The Elo advantage is strictly proportional to the log-odds of victory.
The primary use of this equation is to determine the Elo rating of a new population. For example, a genetic
algorithm could use the probability of success as the evaluation metric for hundreds of agents, using some
agents of known capability as the training opponents. After convergence, we would only want the Elo rating
of a dozen or so of the best, and we would have their recorded probabilities to start the SC-Elo calculation.
If the new probability fell to p2 = 0.423, then we could put the new value into equation (2.50) and
immediately see that the new population should have average Elo rating of A2 = 1374 with individual agent
ratings spread around this value.
A useful application of equation (2.50) is to estimate the improvement in capability between two
populations (e.g. two diﬀerent eras of a genetic algorithm) that have some overlap. Suppose that there are
M + N in both populations, where N agents appear in both populations. We denote p1 as the average win
rate of those N agents when playing against the M agents only in the ﬁrst populations. Similarly, p2 is the
average win rate of those same N agents when playing against the M agents only in the second population.
Then we can take the diﬀerence of equation (2.50), so that X cancels, to get the average Elo improvement
of the second population over the ﬁrst:
Finally,
A1 −X
=
1
β ln
1 −p1
p1

A2 −X
=
1
β ln
1 −p2
p2

A2 −A1
=
1
β

ln
1 −p2
p2

−ln
1 −p1
p1

(2.51)
The simplest case is when M = 1 = N. If agent X wins against Y 75% of the time, then X is 200 Elo points
over Y. If X wins against Z only 25% of the time, then X is 200 Elo points below Z. Therefore, Z is 400 Elo
points higher than Y.
In this way, we can accurately determine the initial rating estimates for the new agents, which is necessary
to start the SC-Elo procedure and get individual ratings for each new agent. To simply use a default value
like 1000 would be oﬀby hundreds of points, and thus incorrectly depress the estimated ratings. The
problem would get worse with each succeeding generation of improved AI agents.
2.5
Precision
When working with Elo ratings, how precise should we be? In the iterative numerical algorithms described
in this paper, the question arises of when to stop reﬁning the estimated ratings. With 64-bit arithmetic,
21 of 74


---

2.5
Precision
2
THE CLASSIC ELO RATING SYSTEM
Advantage
p2
σ
3σ/2
2σ
1
0.5014
241,423
543,202
965,693
5
0.5072
9,657
21,729
38,629
10
0.5144
2,415
5,433
9,658
25
0.5359
387
870
1,546
34.9
0.5500
199
448
796
50
0.5715
97
218
388
100
0.6401
25
55
98
150
0.7034
11
25
44
200
0.7596
6
14
26
Table 5: Required Sample Sizes
dozens of decimals can be calculated, but they probably are not signiﬁcant. In training artiﬁcial
intelligence, we must determine what is a signiﬁcant performance improvement, and decide how to detect it.
As with any statistical problem, we can only get probabilistic answers. We will use a binomial model. In N
games where agent X has (unknown) probability p of defeating Y, the expected number of victories will be
pN with variance p(1 −p)N. Hence, the expected fraction of victories will be p with standard deviation
p
p(1 −p)/N. We will say that N trials is enough if the expected diﬀerence between the mean when
p1 = 0.5 and p2 > 0.5 is at least a given multiple of the standard deviation of that diﬀerence.8 For the fairly
large N in table 5, the errors in the observed frequencies are approximately normal, so the probability of
being correct with 2σ is about 0.977, with 3σ/2 about 0.933, and with σ about 0.841.
Clearly, for a pair of humans to play a hundred games in a row is infeasible, so one might easily consider
Elo diﬀerences of 50 points or less to have very little practical signiﬁcance for human ratings. As of early
2021, the two highest Elo ratings ever achieved were 2882 for Magnus Carlsen and 2851 for Garry
Kasparov. The 31 Elo point diﬀerence corresponds to only a 54.45% chance of the strong player winning
one game. To get a one standard deviation diﬀerence between that and an even game would take about 250
games in a row. While the format has changed frequently, the Chess world championship has recently
decided by an 8-player double round robin to pick the challenger, then a 14-game match between the
challenger and reigning champion.
However, two software agents could easily play a few thousand games, so diﬀerences of around 10 points are
still feasible to detect, though probably only diﬀerences of 20 or more should be considered meaningful.
Considering the row with Elo-advantage of 34.9 points, it is not surprising that the AlphaGo system
accepted a newly trained agent as a meaningful improvement if it achieved at least 55% wins in 400 games,
i.e. 1.4 standard deviations diﬀerence, or at least 35 Elo points with 92% probability.
Elo presented his system in [5]. In Figure 1 we reproduce a table from section 2, paragraph 55, which
presents the uncertainty in Elo ratings for various sizes of tournaments. While the exact formula Elo used is
unclear, his point was that it would take a large number of games between the same two players to reliably
determine an Elo advantage of a few dozen points. He then emphasized that a 15-round tournament has a
probable error of 49.3 points, which sets a bound on how precise a result can be expected, simply because
tournaments are small samples from a binomial process.
8We make use of the fact that the variance of the diﬀerence between two random variables is the sum of their variances.
22 of 74


---

2.6
Group Total of Ratings
2
THE CLASSIC ELO RATING SYSTEM
Figure 1: Elo’s Expressions of Reliability
2.6
Group Total of Ratings
When a group of players are all rated using the same system, subtle group dynamics emerge which present
fundamental problems. For groups of people, the issues appear as rating inﬂation or deﬂation over time,
fairness to ongoing players when others join or leave, and the possibility of perverse incentives in choosing
with whom to play.
For groups of software agents, the most basic problem is tracking a rising level of skilled play when each
new generation of improved agents have similar probabilities of winning. For example, in the AlphaGo
system, the early AI agents played almost randomly, and each had roughly 50% win rate against other
semi-random agents of the same era. Later in training, the AI agents might have the strength of a human
grand master, but still have roughly 50% win rate against other agents of the same era. When the only
measure of performance is the win rate against a population, the win rates cannot be meaningfully
compared when the population changes over time.
The root of the problem goes back to the fundamental rating formula. In both the classic and
self-consistent Elo systems, for rating players in a tournament, each player i gets updated ratings according
to the usual formula:
23 of 74


---

2.6
Group Total of Ratings
2
THE CLASSIC ELO RATING SYSTEM
R′
i = Ri + Ki(Ni −Ei)
(2.52)
For the following analysis, it turns out that the details of how E is estimated (speciﬁcally, classic Elo or
self-consistent Elo) do not matter. The Ni term is the sum over opponents of i’s actual wins over each
opponent:
Ni =
X
j
Nij
(2.53)
Of course, for all i, j pairs, Nij + Nji = 1
The Ei term is the sum over opponents of i’s estimated probability of wins over opponents, whether the
initial are used in classic Elo or ﬁnal ratings are used in SC-Elo:
Ei =
X
j
Eij
(2.54)
Regardless of how they are estimated, for all i, j pairs, Eij + Eji = 1.
If we denote the discrepancy between performance and expectation as dij = Nij −Eij, then it is clear that
for any i, j pair that played each other in the tournament, dij + dji = 0. Hence, the sum over all i, j pairs
that did play each other is also zero. We can simplify the summation indices without changing the sum by
adding zeros for all those pairs that did not play each other. For that purpose, we adopt the convention
that dij = dji = 0 when i and j did not play each other9. We can rewrite the rating-update equation as a
sum over all players:
R′
i = Ri + Ki
X
j
dij
(2.55)
If all the players had Ki = K, then we could demonstrate that the sum of the ﬁnal ratings was the same as
the sum of the initial ratings:
X
i
R′
i
=
X
i
Ri + K
X
i
X
j
dij
=
X
i
Ri + K
X
i<j
(dij + dji)
=
X
i
Ri
(2.56)
Because the dij terms spread out of the whole group of players, it is perfectly possible in a large group for a
few excellent players to increase their ratings signiﬁcantly - but the constant-sum eﬀect guarantees that all
9When no play is observed, no discrepancy in outcome can be observed.
24 of 74


---

2.6
Group Total of Ratings
2
THE CLASSIC ELO RATING SYSTEM
the rest will have exactly compensating small declines in their ratings. In short, the constant-sum condition
on each individual pairwise contest extends to the whole group because addition is associative.
The practical implication of this result for strategy games is that it will be diﬃcult to incrementally update
the Elo ratings in a small group (either human players of strategy games or AI agents being trained). If
raising the rating of one player means an exactly corresponding decrease spread over the ratings of just a
few others, it is impossible to show a series of agents increasing in Elo rating over time: that would require
the sum of their ratings to increase over time, which we have just shown is impossible unless the formula is
modiﬁed somehow.
With a large, diverse group of players who each play a wide variety of opponents, the constant-sum eﬀect is
concealed by the large direct eﬀects of statistical noise of games, changing levels of skill as people improve
their game, players joining or leaving the group, and so on. Nevertheless, the eﬀect would still show up at
the group level over time, and there are ongoing debates in the chess community about exactly what might
or might not be happening, and what (if anything) should be done.
Most techniques to deal with this problem involve carefully changing the K values so that the sum of the
ratings not only does change, but does so in a way that is perceived as fair by human players and
accurately measuring the changing group performance of software agents.
As of February 2021, the FIDE rules have several pages of detailed and complex calculations for computing
diﬀerent eﬀective K values for each player, but the general intent is to make K larger for lower-rated
players whose skills are less well known and more likely to be improving rapidly and smaller for
higher-rated players whose skills are well known and less likely to be changing.
If the K were set purely by the ratings, then play between higher and lower rated players would tend to
consistently raise the sum. The following analysis indicates that this is due to a second-order eﬀect whereby
giving low K to high-rated players produces asymmetric errors in the estimated win-probabilities. While
that sounds like a technical error, it is actually necessary to assure fair treatment of experienced players
when facing low-rated opponents. It also helps stabilize the whole system, thus making the “average Elo
rating” a more useful point of comparison, by making the ratings of the most skilled players be the most
stable ratings.
For just two players, we will call the condition that KB ≥KA whenever RA > RB the “KR-condition”. For
a whole population, the KR-condition is that there be a negative correlation between K and R, but not
necessarily an absolute guarantee for every pair. Suppose we have two players, A and B, where the
KR-condition holds. Given those ratings, the Elo formula predicts a probability that A wins which we call
Q. The actual observed frequency of a victory by A is f.
In the case of victory by A, we have the following expression for the change in A’s rating:
R′
A
=
RA + KA(1 −Q)
∆AV
=
KA(1 −Q)
(2.57)
Similarly for B’s rating:
R′
B
=
RB + KB(0 −(1 −Q))
∆BV
=
−KB(1 −Q)
(2.58)
25 of 74


---

2.6
Group Total of Ratings
2
THE CLASSIC ELO RATING SYSTEM
Adding, we get the change in the sum when A wins:
∆SV = −(KB −KA)(1 −Q)
(2.59)
Regardless of what system is used to produce the estimate Q, the total of the ratings will fall when A wins
if KB > KA. Similar expressions apply in the case of a loss by A:
R′
A
=
RA + KA(0 −Q)
∆AL
=
−KAQ
(2.60)
R′
B
=
RB + KB(1 −(1 −Q))
∆BL
=
+KBQ
(2.61)
∆SL = +(KB −KA)Q
(2.62)
The total of the ratings will rise when A loses if KB > KA.
E[∆A]
=
f∆AV + (1 −f)∆AL
=
KA [f(1 −Q) −(1 −f)Q]
(2.63)
Similarly,
E[∆B] = KB [f(1 −Q) −(1 −f)Q]
(2.64)
Given that A wins with frequency f, the expected changes are the weighed sums. As one would expect,
when the ratings accurately reﬂect current strengths, Q = f, both A and B will (on average) have no
change in their ratings. In particular, we can set K within broad limits to achieve other goals, so long at
the KR-condition holds. The expected change in the sum is therefore the following:
E[∆S] = [KB −KA] [(1 −f)Q −f(1 −Q)]
(2.65)
The ﬁrst term in the right hand side of equation (2.65) is never negative because KB ≥KA. The second
term is positive when Q > f. Thus, the average rating will rise over time if the probability of strong players
defeating weaker ones is overestimated more often than not.
Exactly as before, the positive expectation on each individual pairwise contest extends to the whole group
because addition is associative. This would tend to produce an overall slow rise in the sum of the ratings,
26 of 74


---

2.6
Group Total of Ratings
2
THE CLASSIC ELO RATING SYSTEM
except for the contrary eﬀect of entry and exit. New players enter the system with low ratings while senior
players exit the system with higher ratings, which tends to pull down the average.10
One way to ensure that the KR-condition, and hence Q > f, holds in practice is the use of provisional
ratings. For some online game forums, there is a certain period (e.g. twenty games) in which the new player
B’s rating is rapidly adjusted (large KB) but the scores of their opponent is never altered (zero KA)11.
Without the provisional ratings, experienced players who are new to the forum would come in with the lower
rating of a true novice, which would then rapidly rise at the expense of other players. The constant-sum
problem would show up as unfair lowering of the ratings of good players just because a new one joined.
With provisional ratings, talented players who are new to the forum can rapidly receive a realistic initial
rating and experienced players run no risk by welcoming newcomers. For example, suppose a new player
had the skills of an Elo-1500 player but was assigned the standard novice rating 1000. An experienced
Elo-1700 player would be rapidly pulled down, even though they were actually better than the new player.
Because the sum of the ratings would stay at 2700, the ratings would equilibrate at 1250 and 1450
respectively, an outcome unfair to both. The two players with artiﬁcially low ratings would then play
others, and pull them down as well until those two had risen up to realistic ratings - but only by pulling
down all the others slightly. Temporarily using KA = 0 eliminates this unfair outcome. In our example, the
initial situation of Q = 0.95 but f = 0.76 would cause the new player’s rating to rise until Q = 0.76 = f,
without penalizing the better player. The new ratings would equilibrate at 1500 and 1700 because the sum
was allowed to rise from 2700 to 3200. During the equilibration period, Q > f would hold and the sum
would increase. This example shows that Q > f is not a permanent problem with the rating system but
simply an accurate description of the transient equilibration period.
To avoid the constant-sum problem for non-novices, the same systematic variation of K, and hence Q > f,
must apply to the non-novice players as well. For a very highly-rated A facing a highly rated B, the same
process would happen again (but at a higher level) because A’s rating would adjust downward more slowly
than B’s adjusted upward. This preceding analysis indicates that the KR-condition is important for fairness
at the low, middle, and high ratings - which is exactly the FIDE system mentioned at the start of section
2.3. The stated rationale is that the quality of play is better known for players with long records, but it also
turns out that decreasing K with R, i.e. the KR-condition, is necessary to allow excellent players to reach a
rating equal to their actual capability without pushing good players below theirs.
The fact that the KR-condition can escape the constant-sum problem for even small groups leads to the
following suggestion for AI in strategy games. When training agents with population-based methods (e.g.
genetic algorithms), we could rate them in batches as follows. First, a set of hand-written scripts are
produced and assigned a ﬁxed, permanent rating of Elo 1000 with σ = 0 so no adjustment occurs. In the
ﬁrst era, we might generate N = 50 random agents and train them against the scripts. We can then rate
the new agents and scripts together in a batch, starting with R = 1000 and σ = 1000 for the new agents
while keeping σ = 0 for the scripts. The eﬀect is that the new agents have provisional ratings that change
rapidly without aﬀecting the rating of non-provisional players (the scripts).
We might then use the K = 10 best agents as a ﬁxed set of opponents against which to train the next N
10More deﬁnitive analysis to explain the changes in average chess ratings would have to rely on empirical data to settle several
outstanding issues. Merely comparing the average of recorded ratings would have to deal with confounding issues. For example,
with increasing online play over the past few decades, it is entirely possible that a diﬀerent population of players - strong or
weak - can now play who were previously excluded, which would make comparisons between years problematic because they
might be based on quite diﬀerent populations.
11When two provisional players have a game, the result aﬀects neither rating.
27 of 74


---

2.6
Group Total of Ratings
2
THE CLASSIC ELO RATING SYSTEM
agents. We could then rate the new agents and old agents together in a batch, keeping the R of the old
agents via σ = 0. The second generation of agents are given provisional ratings that change rapidly, without
aﬀecting the ratings of the non-provisional players (previous generation). In this way, each set of agents has
its Elo ratings anchored by the rating of earlier agents, all the way back to the scripts.
As equation (2.65) indicates, any system in which A > B implies KA < KB would lead to gradual increase
in ratings over time, because of the second order eﬀect that Q > f. Many such systems could be designed;
the above are just a few suggestions.
The analysis of this section applies only to a series of incremental updates such as that experienced by a
person playing a series of tournaments over their chess career. When all the ranks are adjusted
simultaneously in one batch job, as discussed in section 3, there is no way to determine - before the ratings
are calculated - which agents should have large K or small. All that is necessary (or possible) is that all
agents have an uninformative prior, i.e. large σ.
28 of 74


---

3
SIMULTANEOUS ADJUSTMENT OF RATINGS
3
Simultaneous Adjustment of Ratings
As mentioned in section 2.2, adjusting a single rating under the approximation that all other do not change
is convenient, but leads to problems in some circumstances (e.g. 382 point gap when 191 is correct).
Humans always mix learning and performance. Young players develop their skills, old players lose their
edge, everyone gains experience with every game, and skills get rusty when not practiced. Thus, constant
incremental update of ratings after every tournament (more generally, after every N ≥1 games) makes
sense for tracking their ever-changing abilities. However, many software agents are completely static: once
they have been trained, their abilities do not change. Of course, a new agent might be developed by
altering the neural network weights of an agent, but that would be the creation of a second agent: the
performance of the initial set of weights would be unchanged.
In this sense, AlphaGo is best viewed not as a single agent that got better over time but as a system for
producing a sequence of ever-improved agents. While Lee Sedol played a particular agent, using a
particular set of weights in a neural network, the graphs of improving performance over time have a
diﬀerent agent’s performance at each moment - even though all were produced by the AlphaGo system.
This presents an argument for simultaneous updates over incremental updates. Suppose that agents A and
B both have ratings 1100. Suppose that A defeats B in 4 out of 5 games, which indicates roughly 250 Elo
point advantage. Because of the anchoring eﬀect of prior uncertainty, they would adjust by considerably
less. Suppose they both shift 50 points and are assigned new ratings of (e.g.) 1150 and 1050. Over the next
few hundred games, B loses to Elo-1000 agents 76% of the time, so that B’s rating gets adjusted to 800 over
time. But because B’s true ability was the same all along, this means that A actually defeated an opponent
with a rating of just 800. However, A still retains the 1150 rating, as if it had defeated an opponent of
rating 1100. Even though the 4 out of 5 result was clearly based on a random ﬂuctuation, there is no way
to go back and revise A’s rating based on later information. While retroactive adjustment would be
manifestly unfair to humans whose performance changes constantly, it seems only logical for software agents
with static performance.
Simultaneous batch update ﬁxes this problem. As all the games of A, B, and all others are updated at once,
the later performance of B is used to set the rating against which A’s early play is compared. Indeed, the
order of games is not used and does not matter. This is exactly the same situation as when using equation
(2.11) to update ratings after a FIDE tournament: the order of games inside the tournament is not used
and does not matter.
Analytically, the solution is simply to repeat the entire derivation of the maximum posterior likelihood,
except that the joint probability of all Ri is maximized. The same formula for the PML estimate of each Ri
is obtained, except that the expected win rate is based on all the new ratings:
Ri = µi + βσ2
i (Ai −Ei(R1, . . . , RM)) ,
1 ≤i ≤M
(3.1)
Because the posterior probability of Ri is inﬂuenced by the prior, the formula works even if a particular
sub-group has no games linking them to another sub-group. Indeed, if some Rk is completely isolated and
has no games with any other player, then the A and E terms are summed over zero opponents, and we get
Rk = µk for that player: no new information quite reasonably leads to no change and does not cause the
algorithm to produce nonsense or even crash with an error.
29 of 74


---

3
SIMULTANEOUS ADJUSTMENT OF RATINGS
Figure 2: True capability and PML-ﬁtted Elo ratings
As before, numerical stability is a problem, so the slope must be taken into account. The end result is much
the same as equation (2.23), except that the new Ei,t and si,t calculations use not only the new Ri,t but all
the other new Rj,t values as well. Because diﬀerent players should usually have diﬀerent K values, such as
provisional players with K = 0, the algorithm allows diﬀerent K values for each agent. Equation (2.13) for
Ei(r) and the same (2.14) for si,t use the ratings of all the opponents already, so the only change in
software is to remember to update them at each iteration of the batch ﬁtting algorithm.
Ki
=
βσ2
i
(3.2)
si,t
=
∂Ei
∂ri

Ri,t
(3.3)
ˆRi,t+1
=
Ri,0 + Ki [Ai −E(Ri,t) + si,tRi,t]
1 + si,tKi
(3.4)
Ri,t+1
=
ˆRi,t+1 + Ri,t
2
(3.5)
30 of 74


---

3
SIMULTANEOUS ADJUSTMENT OF RATINGS
The variable batch size M solves several problems. First, for M = 1 we would just update one agent’s
rating, holding all the others constant. For M = 2, we can adjust two opponents so as to avoid creating a
double-sized gap between them. The C++ code for ﬁtting was tested with M = 1 and M = 2 in cases
which could easily be veriﬁed by hand-calculation.
To test that no unexpected problems arose on larger cases, we generated a series of M = 200 simulated
agents in 10 eras of 20 new agents each with slowly increasing capability each era. Note that these "agents"
had no real capability to play, just assigned numbers to designate capability: the purpose was to test
ﬁtting, regardless of how the data was generated.
In each era, the ﬁve agents which had the highest win percentage in the previous era (if any) were carried
over so that all eras after the ﬁrst had 25 agents playing each other. Each new agent played 100 games as
Red against the carry overs and 100 as Blue. Thus, each of 20 agents played 200 games, so each era
involved 4000 simulated-games.
On average, 20/25 of the agents in an era did not make it into the next era. While it was typical for ﬁve of
those agents to be carried over from the previous era, some highly capable agents got carried over twice.
To ensure that the ﬁtting procedure did not implicitly depend on the agents having exactly the form in
equation (2.4), we designed the simulated agents so that it was diﬃcult to clearly deﬁne exactly what the
"true capability" of each agent might be. Similar to section 2.4.2, each agent was assigned diﬀerent
capabilities when playing Red and when playing Blue. The average capability was raised by 150 Elo points
each era to simulate the eﬀect of training new AI agents. Each agent was assigned the level for that era,
plus or minus 200 points. That base capability was perturbed by plus or minus 200 points to get the Red
capability, and similarly for Blue. Thus it was possible (but unlikely) for an agent to have both capabilities
400 points above the average for that era or up to 400 points below the average. Similarly, it was possible
for the Red and Blue capabilities of an agent to diﬀer by as much as 400 points. As illustrated in section
2.4.2, there is no obvious formula for combining Red and Blue capabilities of an agent to get an overall
capability that precisely predicts the overall win probability against a fully-speciﬁed opponent.
To play one agent against another, they were randomly assigned the Red and Blue roles, then their
respective Red or Blue capabilities were used in equation (2.4) to stochastically determine a winner for that
game. This stochastically generated a series of 40,000 game-outcomes. Note that the random draws
according to equation (2.4) will inevitably introduce statistical noise, preventing a perfect ﬁt.
Fitting 200 ratings from 40,000 games all in one batch update produced Figure 2. The blue line shows the
capability for each of the 200 simulated agents in the order they were created. We simply combined the Red
and Blue capabilities of each agent using the harmonic average, for reasons discussed in section 2.4.2.
The red line shows the ratings ﬁtted by equation (3.5) based on all 40,000 games; the correlation is over
99.7%.
To start the ﬁtting algorithm, some prior information about agent ratings must be used. Because we knew
little except that there would be a wide variety of capabilities, an uninformative ﬂat prior distribution was
used: every agent was modeled has µ = 1000 with σ = 1000. In future work, the methods of section 2.3.3
could be applied to estimate the posterior uncertainty.
In light of section 2.5, the termination criterion on the ﬁtting was that every estimated rating fall within
the tolerance | ˆRi,t+1 −Ri,t| < 0.05. This provides one decimal accuracy in the Elo ratings, which is both far
31 of 74


---

3
SIMULTANEOUS ADJUSTMENT OF RATINGS
more precise than is needed for Elo ratings and far less precise than can be achieved with 64 bit double
precision numbers. While convergence only takes a few iterations when M = 2, several thousand iterations
were required when M = 200. One of the reasons for the increase is the need to propagate inﬂuence from
the very earliest ratings to the later. Because the nearly-uninformative was centered on 1000 points, the
ﬁtting algorithm tended to make the middle ratings near 1000, the early ones considerably less, and the
later ones considerably more. For some runs, this caused some of the early ratings to hit the absolute
minimum of 100 Elo points. To make the diﬀerence in ratings correspond to the victory probabilities, it was
therefore necessary to raise all the ratings. Propagating this inﬂuence from the early ratings across
hundreds of rating to the later ones required more iterations.
As has been frequently mentioned, only the diﬀerence in Elo ratings has meaning in terms of probabilities.
Absolute values of Elo ratings are meaningless (except when compared to a large population with a stable
average, like the chess community). A set of ratings can be shifted up or down, but may not be rescaled.
Adding 1000 to all Elo ratings would not change the Elo-advantages, but scaling them all up by 50% would
raise the Elo-advantages. A 100-point advantage would become 150, while 200 would become 300: not only
would the probabilities change, but they would change diﬀerently for each case. To make it visually obvious
that the Elo-diﬀerences in red ﬁtted ratings closely matched the Elo-diﬀerences in the blue capabilities, we
shifted the ﬁtted ratings (without any rescaling) to make the means coincide.
When training agents with population-based methods (e.g. genetic algorithms), we could rate them in
batches as follows. In the ﬁrst era, we might generate N = 50 random agents and train them against
hand-written scripts. We can then rate the new agents and scripts together in a batch, setting the
R = 1000 and σ = 0 for the scripts. We might then use the K = 10 best agents as a ﬁxed set of opponents
against which to train the next N agents. We could then rate the new agents and old agents together in a
batch, keeping the R of the old agents with σ = 0. In this way, each set of agents has its Elo ratings
anchored by the rating of earlier agents, all the way back to the scripts.
32 of 74


---

4
BASIC ASSUMPTION OF ELO RATINGS
4
Basic Assumption of Elo Ratings
While equation (2.4) is usually cited as the foundation of the rating system, Elo’s development of the
equations did not start there. Elo presented basis of his system in [5], section 8, starting at paragraph 8.33,
which we quote here with some reformatting of his equation:
Assume three chessplayers, x, who has a certain chance - odds in his favor - of scoring over y,
who in turn has some other odds of scoring over the third player z. The odds of x to score over z
are
Pxy
Pyx
 Pyz
Pzy

= Pxz
Pzx
(4.1)
Taking logarithms, Elo introduces the quantity we called the “Elo advantage” in equation (2.49), where his
C is our 1/β.
C ln
Pxy
Pyx

= Dxy
(4.2)
He notes that equation (4.1) obviously implies that diﬀerences in rank are additive:
Dxy + Dyz = Dxz
(4.3)
He then builds the standard Elo scale of ratings and equation (2.4), all based on assumption (4.1). In the
rest of this paper, we will use Axy for the observed Elo-advantage of X over Y , not Dxy.
4.1
Non-Multiplicative Odds
However, it should be noted that equation (4.1) is a very strong assumption, and it is easy to generate
plausible examples which violate it: the odds of victory are not always multiplicative so the diﬀerences in
ratings are not always additive as equation (4.3) requires. Elo himself, and many others since, have
cautioned that while Elo ratings can be calculated from the unbroken records of chess games going back
hundreds of years, comparison of ratings from diﬀerent generations are largely meaningless. The reason is
that chess is a complex game, there are diﬀerent styles that utilize diﬀerent areas of capability, and the
styles of play have changed greatly over time. While it is easy to compare players from the early 1800’s to
each other and to compare players from the early 2000’s to each other, it is not at all clear how either one
would fair against the other.
While many articles have been written in debate over this topic by many authors, we present a simple
algebraic example of how this can happen, based on the Condorcet Voting Paradox [2]. This is not really a
paradox at all, but just a surprising example of how majority rule will typically produce circular preferences
33 of 74


---

4.1
Non-Multiplicative Odds
4
BASIC ASSUMPTION OF ELO RATINGS
Tesuji
Joseki
Ko
Alice
300
600
900
Bob
900
300
600
Carol
600
900
300
Table 6: Circular Ratings
in groups when more than two voters have preferences over more than two candidates12. The simplest way
to produce a counter-example to equation (4.1) is to explicitly include three or more diﬀerent areas of
capability, like players from diﬀerent eras or the voting paradox.
In table 6, we have three Go players. Each has some level of capability in three areas, nominally tesuji,
joseki, and ko. If a player out-performs their opponent in at least two out of three areas, they win that
game. The numbers in the matrix show the capability for each player in each area, stated as (ironically) Elo
ratings in each area. Thus, Alice has a 0.849 chance of out-performing Bob in joseki, a 0.840 chance in ko,
but only a 0.031 chance of out-performing him in tesuji. This works out to a 0.729 probability of
out-performing him in two or three areas. By equation (2.49), this probability of victory is an overall Elo
advantage of AAB = +172 points13. Similarly, we can see that Bob is likely to beat Carol, because he is
better at both tesuji and ko: ABC = +172.
According to equation (4.3), Alice should have a +343 Elo advantage over Carol. However, Carol is actually
better than Alice at both tesuji and joseki, so Alice is actually at a 172 point disadvantage; the resulting
515 point error is quite signiﬁcant. The graph of who is likely to defeat whom is not linear but circular.
It is easy to extend this example to N players with N attributes, where each contiguous list of N −1
players (with wrap-around) has transitive ranking, but N is circular. One need only rotate the numbers 1
through N on each row, to ensure that each player is superior to the neighboring one in N −1 areas, similar
to table 6.
The situation is reminiscent of a Riemann manifold, such as a sphere: while it looks planar in any small
area, and every small area merges smoothly and continuously into the neighboring areas, there is no way to
connect them all to make one big planar surface. Indeed, it is not even possible to distinguish a sphere from
a Klein bottle based only on local information. The same applies to table 6 or its N × N generalization:
while every subgroup of less than N adjacent players can be rated in a linear order, and each rated
subgroup merges smoothly and continuously in neighboring subgroups, the whole group of N forms a circle.
In a real graph of games, it is quite likely that some sort of high-dimensional manifold would be formed
that was more complicated than either a line or an N-sphere. See section 5.
The problem with ratings over time is that such a comparison is impossible without an explicit model of
what capabilities mattered, how much capability each player had in each area, and so on. This may be why
debates about how to compare players from diﬀerent eras focus precisely on the issues what capabilities
12A similar situation can happen when trying to attribute “combat worth” to weapon systems that exhibit the circular pattern
of rock-paper-scissors dominance.
A real-world example can be found in the early 1960’s when some American strategists
assumed that their (expected) ability to defeat the Russian superpower would automatically translate into the ability to easily
defeat the Vietnamese regional power. However, it turned out that the capabilities for ﬁghting high-intensity conﬂict against
the Soviet Union were qualitatively diﬀerent from the capabilities required to wage guerrilla war in Vietnam.
13More precisely, AAB = 171.635, but we have rounded; the numbers in this and other examples might not add up exactly.
34 of 74


---

4.1
Non-Multiplicative Odds
4
BASIC ASSUMPTION OF ELO RATINGS
players might hypothetically have in diﬀerent styles of play. If the careers of Alice and Bob overlapped, Bob
and Carol overlapped, but Alice retired before Carol played, all we would know for certain was that Alice
rated higher than Bob and Bob rated higher than Carol. Because diﬀerences in odds are not always
multiplicative, the relationship between Alice and Carol would remain unknowable unless we apply some
assumption about their capability in diﬀerent areas. Particularly in the presence of statistical noise, it is
hard to determine either how large a subgroup of players is well-approximated by a linear order or where
linearity breaks down.
Circularity is an extreme case of non-transitive ranking. It is also possible that the ranking relations are
transitive, but not additive. Suppose Carol has an Elo advantage of 210 points over Bob, Bob has a 220 Elo
point advantage over David, but Carol only has a 270 advantage over David (not 430). While C ≻B,
B ≻D, and B ≻D as transitivity requires, the Elo advantages do not add up, so any set of RB, RC, and
RD will have some uncertainty when comparing any two players. This will be quantiﬁed in equation (4.10).
Reexamining Elo’s assumption leads to some useful results. First, we go back to basics and note that we
cannot observe probability of game outcomes: we can only observe particular game outcomes. Probabilities
are inferred from observations, and frequencies are not probabilities. For example, if A defeats B in one out
of one games, it would be unreasonable to infer that A will defeat B in 100% future games: few would
accept a 100% probability even with the observed 100% frequency. We will adopt the usual, practical
methods of dealing with these problems, even as we acknowledge that doing so evades a host of
philosophical and deﬁnitional issues which have been discussed for hundreds of years.
A widely used method of estimating probabilities from observed outcomes is the binomial distribution,
where the probability of success itself follows a beta distribution. When there are N wins and M loses in
the binomial, the posterior mean and variance of the probability’s beta distribution are given by the
following standard formulas:
α
=
N + 1
β
=
M + 1
µ[p]
=
α
α + β
=
N + 1
N + M + 2
σ2[p]
=
αβ
α + β + 1

1
α + β
2
(4.4)
The generalization to more than two outcomes is the Dirichlet distribution, which has highly analogous
results: αi = Ni + 1, µ[pi] = αi/ P
j αj, and so on.
Notice that, for all N, M ≥0, equation (4.4) ensures that 0 < µ −σ < µ + σ < 1. As the Elo-advantage Axy
is directly related to estimated probabilities, we can use the posterior Beta distribution to get the mean and
variance of A, similar to what Elo provided in paragraph 2.55 of [5]. If we calculate Axy from the beta
distribution, then we would model it as a random variable with known mean and variance, µij and σ2
ij, for
every observed pair of players i and j.
These equations imply that there will be no problem with overshoot when rating large tournaments. If N
35 of 74


---

4.1
Non-Multiplicative Odds
4
BASIC ASSUMPTION OF ELO RATINGS
and M are both multiplied by a large factor k, all that happens is that the estimated probability µ becomes
closer to the observed frequency N/(N + M), and the statistical uncertainty σ2 declines as roughly 1/k.
This is in marked contrast to equation (2.12).
Elo’s assumption can be restated as the assumption of the existence of a set of ranks that reproduce the
observed Aij for N players:
∀1 ≤i, j ≤N : Ri −Rj = Aij
(4.5)
Because Aij + Aji = 0 and Aii = 0, there are N(N −1)/2 independent Aij data variables but only N
dependent variables for Ri. Thus, we have more linear equations than free variables, so the best we can do
is to ﬁnd some good approximation, e.g. to minimize the expected squared error, S.
S = E

(Ri −(Rj + Aij)2
(4.6)
This is diﬀerent from the system in [8], which minimizes the mean squared error in predicting points in
European football. Equation (4.6) minimizes the error in predicting log-odds. Not only is log-odds exactly
what Elo speciﬁes and which is directly related to non-multiplicative odds, but it is also the relevant
quantity in actually making sports bets; see section F
Because there is no natural zero-point for Elo ratings, it will be mathematically convenient to let the
ratings sum to an arbitrary value, then shift the resulting ratings as appropriate (e.g. so that new players
start at 1000). The derivatives of equation (4.6) provide a form suitable for iterative solution. For any given
set of numbers, the value which minimizes the mean squared error is the arithmetic average. Each line of
the above system states that the Rx of that line is the arithmetic average of what would be expected from
the Ry and the advantage Axy for the observed x, y pairs. Where Ni is the number of opponents for which
Aij values were recorded: Ni = |Ii|. This Ni is not the number of games played by agent i; it is the number
of edges coming out of i’s node in a graph of the tournament. Each edge has a separate (α, β) pair
summarizing how many wins and losses happened on that edge. Ai is the average over j of Aij, we have the
following condition to minimize S:
Ri
=
1
Ni

X
j∈Ii
Rj + Aij


=

1
Ni
X
j
Rj

+

1
Ni
X
j
Aij


=

1
Ni
X
j
Rj

+ Ai
(4.7)
(4.8)
This can be solved as an iterative system, where iterations start at t = 0. Unlike (3.5), the Ak factor does
36 of 74


---

4.1
Non-Multiplicative Odds
4
BASIC ASSUMPTION OF ELO RATINGS
not need to be recomputed every iteration. Again, the summation is only over those j indices which
connect to i, of which there are Ni.
R′
t,i
=
1
Ni
X
j
Rt,j + Ai
Rt+1,i
=
Rt,i + R′
t,i
2
(4.9)
As E

x2
= µ2
x + σ2
x for any random variable x, we can easily get the mean squared error between Ri and
any other Rj + Aij. This is the expected square error when we estimate the Elo-advantage Aij from ﬁtted,
linear ranks.
Niσ2
i =
Ni
X
j=1
[Ri −(Rj + µij)]2 + σ2
ij
(4.10)
Unlike previous estimates this author has found in the literature, this equation includes two sources of
uncertainty:
• Statistical uncertainty because observed games are just small samples from a binomial process
• Structural uncertainty because pairwise advantages may not ﬁt exactly into a transitive, additive
order.
We can separate out the two components by looking at two special cases.
If a linear ranking ﬁt perfectly, then we would have Ri = Rj + µij for all pairs. There would still be
uncertainty due to limited sample size from binomial sampling. Therefore, this establishes an minimum
level of statistical uncertainty:
σ2
i = 1
Ni
Ni
X
j=1
σ2
ij
(4.11)
As usual, increasing sample sizes (e.g. playing tournaments with more games) would increase the sample
size and reduce the statistical uncertainty. Suppose that the statistical uncertainty were zero, σij = 0 for all
pairs. If the advantages did not exactly match the transitive, additive assumption, there would still be
structural uncertainty:
σ2
i = 1
Ni
Ni
X
j=1
[Ri −(Rj + µij)]2
(4.12)
The measurement of structural uncertainty can be done for any set of R and A values, regardless of the
algorithm used to produce the R values.
37 of 74


---

4.2
Uncertainty in LLS Estimates
4
BASIC ASSUMPTION OF ELO RATINGS
4.2
Uncertainty in LLS Estimates
As discussed in section B, the least squares estimator can take into account the relative uncertainties in
ratings. In practice, this would be necessary because highly rated players have less uncertainty, new players
have great uncertainty, and the KR-condition is necessary, as discussed in section 2.6. We treat the prior
ratings and new tournament results as uncertain estimates according to equation (B.1). The new estimate
is R′
i to minimize the weighted errors. In the right hand term, we make use of the fact that the variance of
the sum of two variables is the sum of their variances.
S = (R′
i −Ri)2
σ2
i
+
X
j
[R′
i −(Rj + Aij)]2
σ2
j + σ2
ij
(4.13)
The solution is the following update rule. While the expressions are long, the estimate for R′
i is just the
precision-weighted average of the old value and new observations.
pi
=
1
σ2
i
pij
=
1
σ2
j + σ2
ij
R′
i
=
piRi + P
j pij [Rj + Aij]
pi + P
j pij
(4.14)
Notice that equation takes into account not only the uncertainty in players’ ratings, σj but also the number
of games which each pair have played. The more games a pair plays together, the lower is the statistical
uncertainty σij from equation (4.4).
If the prior uncertainty in σi is low for an experienced player, then their precision is high and their rating
will be shifted less than that an a new player with large σj and low precision. Equation (4.6) is just the
special case of (4.13) when the precisions are all equal. For the numerical examples to follow, we will use
(4.6) to keep the algebra simple.
4.2.1
Whole History Weighting
Separating the Axy diﬀerences from the ratings Rx, without assuming additivity, allows us to draw a close
analogy to Kalman ﬁltering, where the R are a vector of estimated state variables and Axy are new
observations about that state.
It is common for time-varying estimates to put exponentially decaying weights on old data. A simple
example is equation (C.3). Kalman ﬁltering also has exponential weights, except that they are weighting
matrices rather than scalars.
The problem of tracking ratings over time can also be phrased as balancing the mismatch between R and A
with the changes in R. This is entirely analogous to the derivation of Kalman ﬁltering, where the mismatch
of state and observations is balanced against the changes in state variables:
38 of 74


---

4.3
Example of Non-Additive Advantage
4
BASIC ASSUMPTION OF ELO RATINGS
S =
X
i,t


Ri,t −Ri,t−1
σ2
it
2
+
X
j
 
Ri,t −[Rj,t + Aijt]
σ2
jt + σ2
ijt
!2

(4.15)
Again, the solution is a generalized average, except that we would obtain diﬀerent estimates for each player
at each time. The equations can be arranged as a moving average, exactly like a Kalman ﬁlter.
Exponentially decaying weights on old data can be expressed as exponentially decaying precision in equation
(4.14). However, it would seem to be more computationally eﬃcient to repeatedly update a single estimate
rather than maintain a long history (exactly the original motivation of Kalman ﬁlters). Computationally,
this means using equation (C.1) rather than the exactly equivalent equation (C.3), i. e. updating the vector
of Ri values as an average of their old values and the new observations via equation (4.14).
4.3
Example of Non-Additive Advantage
Figure 3: Nonmultiplicative Odds
Figure 3 presents the graph of a tournament between four players, Alice, Bob, Carol, and David. Each node
represents a player and each line represents a set of games between that pair of players. While Alice
probably played many games, she was only directly connected to two opponents. To simplify the example,
we depict only the directed arrows for observed pairs with Pxy > 0.5. Notice that Bob has 3.3:1 odds of
victory over Carol, and Carol has 3.5:1 odds of victory over David, but Bob has only 4.7:1 odds over
David, not 11.9:1, which violates (4.1). To emphasize that the probabilities are the underlying data while
rating advantages are derived from them, we used equation (4.21) to compute both the Elo advantages of
Figure 4 and the English advantages of Figure 5.
39 of 74


---

4.3
Example of Non-Additive Advantage
4
BASIC ASSUMPTION OF ELO RATINGS
Figure 4: Nonadditive Elo Advantages
Base
Shifted
Uncertainty
Alice
148.65
1354.65
218.7
Bob
29.33
1235.33
171.2
Carol
18.68
1224.68
171.2
David
-220.65
985.35
19.4
Table 7: Elo Ratings from Nonmultiplicative Odds
The advantages between Alice, Bob, and Carol clearly form a cycle. Aside from the C ≻A relationship, the
other four arrows do form a transitive graph, even though they are not additive: ABC + ACD = 429.8 while
ABD = 269.4.
The earlier equations used summations and averages only over the observed Axy; in this example we can be
more explicit about how many terms are used for each Ri.
Figure 4 shows ﬁve A values which are to be approximated by four R values. We can write the Lagrangian
to minimize the sum of the squared errors, subject to a speciﬁed average rating r as follows:
40 of 74


---

4.3
Example of Non-Additive Advantage
4
BASIC ASSUMPTION OF ELO RATINGS
Figure 5: Nonadditive English Advantages
L(RA, RB, RC, RD, λ)
=
1
2 [RA −(RB + AAB)]2
+
1
2 [RA −(RC + AAC)]2
+
1
2 [RB −(RC + ABC)]2
+
1
2 [RB −(RD + ABD)]2
+
1
2 [RC −(RD + ACD)]2
−
λ(RA + RB + RC + RD −4r)
(4.16)
Setting the derivatives with respect to λ and each R to zero, we get the following system:
41 of 74


---

4.3
Example of Non-Additive Advantage
4
BASIC ASSUMPTION OF ELO RATINGS
RA
=
1
2 [(RB + AAB) + (RC + AAC) + λ]
RB
=
1
3 [(RA + ABA) + (RC + ABC) + (RD + ABD) + λ]
RC
=
1
3 [(RA + ACA) + (RB + ACB) + (RD + ACD) + λ]
RD
=
1
2 [(RB + ADB) + (RC + ADC) + λ]
4r
=
RA + RB + RC + RD
(4.17)
This is an example of equation (4.8) where IA = {B, C} so NA = 2, IB = {A, C, D} so NB = 3, and so on.
Note that once we have any set of ranks, we can add a constant to all Rx in equation without aﬀecting the
error terms of equation (4.16). It is simplest to set λ = 0, then shift the R values to the desired mean:
RA
=
1
2 [(RB + AAB) + (RC + AAC)]
RB
=
1
3 [(RA + ABA) + (RC + ABC) + (RD + ABD)]
RC
=
1
3 [(RA + ACA) + (RB + ACB) + (RD + ACD)]
RD
=
1
2 [(RB + ADB) + (RC + ADC)]
(4.18)
This is exactly what we would expect from equation (4.9).
With the given data, we can solve for the ﬁrst column of Table 7. As λ = 0 for convenience, the average of
the base ratings is −6.0; we can add 1206 to all values so as to shift the average to 1200. This gives the
second column. We can then insert the R values into equation (4.10), with all σ = 0 for now, to assess the
structural uncertainty in predicting game-advantages. This gives the third column. Notice that while Alice,
Bob, and Carol are all involved in the non-transitive relationship at the top of Figure 3, the structural
uncertainty for Bob and Carol is considerably reduced because they are also involved in the transitive (but
non-additive) relationship at the bottom of the ﬁgure. David has the least, because he is not involved in the
non-transitive cycle, but the structural uncertainty in his rating is non-zero because the advantages for Bob,
Carol, and David are non-additive.
If we start with the unequal weights of (4.13), rather than the equal weights of (4.6), we get a version of
(4.18) which uses the appropriately weighted averages.
42 of 74


---

4.4
English Chess Federation Rating
4
BASIC ASSUMPTION OF ELO RATINGS
4.4
English Chess Federation Rating
Figure 6: Elo vs English Advantages
It is useful to contrast the Elo rating system with that used by the English Chess Federation (ECF)14.
Mathematically, it seems quite diﬀerent, but in games where the players have fairly similar abilities, the
rating-advantages are highly correlated.
The ECF issues ratings to players twice a year, at the end of June and December. The new rating is based
on the average score over the last six months or 30 games, whichever is more. Each player is awarded a
score for a game based on the ECF ratings (RX and RY ) of the two players and whether X gets a win, loss,
or draw. The basic rule is that X’s score for the game is 50 points over the opponent’s rating when X wins
and 50 points under if X loses:
SX =





max (RY + 50, RX + 10) ,
if X ≻Y
min (RY −50, RX −10) ,
if Y ≻X
RY ,
if Draw
(4.19)
14As of early 2021, the ECF website stated that there were plans to adopt an Elo-like system in late 2020, but lacked a clear
statement as to whether or not that change had occurred.
43 of 74


---

4.4
English Chess Federation Rating
4
BASIC ASSUMPTION OF ELO RATINGS
Rating
Uncertainty
Alice
116.9
26.1
Bob
105.5
20.8
Carol
103.4
20.8
David
74.2
1.2
Table 8: ECF Ratings from Nonmultiplicative Odds
The max operation ensures that X gets at least 10 points for a victory, even when Y is more than 40 points
below X: the winner is never punished for having won. Similarly for the min operation and a loss, which
prevents weak players from improving their rating by losing games against very strong opponents.
We can use (4.19) to infer PXY , assuming the diﬀerence in ECF rating is less than 40 points. If we assume
that the expected score of each player for the game is their current rating, we can conclude the following
simple formula for the ECF advantage RX −RY :
RX
=
PXY (RY + 50) + (1 −PXY )(RY −50)
=
RY + 50(2PXY −1)
Similarly,
RY
=
RX + 50(2(1 −PXY ) −1)
=
RX + 50(1 −2PXY )
Taking the diﬀerence and dividing by two, we get the elegant formulas converting between probability of
victory and the ECF advantage:
RX −RY
=
100

PXY −1
2

PXY
=
1
2 + RX −RY
100
(4.20)
If we denote the Elo advantage by A and the ECF advantage by B, we reach a simple conversion formula
for advantages in terms of victory probability p. Again, this applies when |B| < 40 and |A| < 382, i.e.
0.1 < p < 0.9.
50 −B
50 + B = 1 −p
p
= e+βA
(4.21)
As B > 40 implies an estimated win probability over 90%, which is an advantage of over 382 Elo points, it
would seem rather unsporting to play games where |B| > 30. Equation (4.21) speciﬁes a relationship
44 of 74


---

4.5
Comparison of Elo Rating Algorithms
4
BASIC ASSUMPTION OF ELO RATINGS
between A and B which is clearly nonlinear, but in the range of |B| ≤35, it is surprisingly close to straight
line as illustrated in Figure 6. Several diﬀerent ﬁtting procedures give almost exactly the same relationship
between ECF advantages and Elo advantages:
A ≈8B
(4.22)
The relationship is almost exact when B ≈30 and A ≈240. We could expect this relationship to hold
closely if the underlying probabilities met the assumptions of both models, which our example data does
not. As of early 2021, the ECF was considering a change to an Elo-like system. The new ratings were to be
speciﬁed by a linear conversion: R′ = 7.5 × R + 700. This would imply that a factor of 7.5 between ECF
advantages and Elo advantages better reﬂects the various diﬀerences between the real-world data and the
theoretical systems.
The Elo and ECF systems diverge when considering games between very dissimilar players. If X has 95%
chance of defeating Y , the Elo advantage is about 552 points, but equation (4.21) is not valid for p > 0.9
The ECF system does not directly provide a way to estimate the win probability when one player has more
than an 80-90% chance of defeating the other.
Given the win-probabilities of ﬁgure 3, we can write the equations stating that the expected scores in the
ECF system match the current ratings. Assuming that the marked arrows are played with equal probability,
RA
=
1
2 [RB + (2PAB −1) + RC + (2PAC −1)]
RB
=
1
3 [RA + (2PBA −1) + RC + (2PBC −1) + RD + (2PBD −1)]
RC
=
1
3 [RA + (2PCA −1) + RB + (2PCB −1) + RD + (2PCD −1)]
RD
=
1
2 [RB + (2PDB −1) + RC + (2PDC −1)]
(4.23)
Assuming an average ECF rating of 100, we can solve for the ﬁrst column of Table 8. Similar to the Elo
case, we can look at the RMS error to get the second column. As would be desirable, the ratings of the
players are in the same order, and the magnitudes of uncertainties follow the same pattern.
The Elo and ECF ratings show about 99.8% correlation, where the deviations from their respective means
have about the expected proportionality:
ELOX −1200 = 8.48(ECFX −100)
(4.24)
4.5
Comparison of Elo Rating Algorithms
Notice that we now have two very diﬀerent ways to calculate Elo ratings. First, there is the posterior
maximum likelihood (PML) estimator (3.1) as calculated by the algorithm in (3.5). This requires a
Bayesian prior estimate for the ratings, which may be an uninformative prior if desirable.
45 of 74


---

4.5
Comparison of Elo Rating Algorithms
4
BASIC ASSUMPTION OF ELO RATINGS
Figure 7: True capability and LLS-ﬁtted Elo ratings
Second, there is the linear least squares (LLS) error estimator (4.6) as calculated by the algorithm in (4.9).
This does not use a Bayesian prior for the ratings, although it does use a Bayesian prior for the win
probabilities. Unlike the PML method, equation (4.10) provides a very simple way to include uncertainty
from both the small-sample eﬀect and the structural uncertainty from non-multiplicative probabilities.
The classic Elo system suﬀers from overshoot for large tournaments. The minimum squared error estimator
does not: large tournaments result only in the statistical uncertainty becoming smaller.
There are signiﬁcant mathematical diﬀerences between the LLS and PML estimators, but the results are
largely the same numerically. Figures 2, 7 and 8 illustrate the following points, where the same dataset was
given to both algorithms.
1. Convergence
(a) For the same data set, the LLS algorithm typically takes one quarter to one tenth as many
iterations to reach the same level of precision as the PML algorithm (decimals after convergence).
(b) Each iteration of the LLS algorithm is faster than each iteration of PML. Each iteration of LLS
is just a simple average. For the PML, the new expected win rate for each player must be
46 of 74


---

4.5
Comparison of Elo Rating Algorithms
4
BASIC ASSUMPTION OF ELO RATINGS
Figure 8: Diﬀerence in ratings estimated by PML and LLS
recalulated from the latest estimated ratings of the other players at each iteration.
(c) For the same data set and the same precision, the PML and LLS algorithm consistently produce
almost exactly the same answer. For this data set, the correlation of the PML and LLS estimates
was slightly over 99.99%. Figures 2 and 7 would have been very diﬃcult to distinguish if they
had used the same color scheme. Figure 8 shows “detrended” data by subtracting the estimated
capability from the PML and from the LLS estimates. The blue and green lines are both above
zero when both estimators were high, both below zero when both estimators were low, and so on.
The diﬀerences had about 94.3% correlation, because statistical variations in the game outcomes
aﬀected both equally. The RMS diﬀerence of the PML is 46.1 Elo points, while the LLS was
about 41.1, which is not a signiﬁcant diﬀerence.
(d) For this particular dataset, there is some tendency in ﬁgure 8 for the PML estimate to be slightly
higher than the LLS for low capabilities and slightly lower for high capabilities. However, it is
less than the random variation of either.
(e) Both FIDE for Chess and EGF for Go avoid the classic Elo update formula in the case where a
player has won (or lost) all the games. The reason is that a 100% win (or loss) rate can only be
obtained by an inﬁnitely high (or low) Elo rating. The LLS estimator does not suﬀer from this
47 of 74


---

5
MULTI-DIMENSIONAL ADVANTAGE
problem, even in the extreme case of a single game, so no special formulas or procedures are
necessary.
2. For small numbers of games, the LLS algorithm consistently produces smaller diﬀerences in players’
ratings. For example, if a strong player defeats a weak player in two out of three games, the LLS
algorithm uses the Beta distribution to estimate a probability of (2 + 1)/(3 + 2) = 0.600 (about 70 Elo
points) while the PML estimates 2/3 = 0.667 probability (about 120 Elo points). The relative
advantages are simply scaled down because LLS takes more games to prove a high win rate; whether
this is a bug or a feature might be debated. The deviations of the LLS ratings from their average is
almost perfectly correlated with the deviations of the PML ratings from their average (routinely over
99%). The contraction toward the mean is a simple rescaling that aﬀects all players equally, without
aﬀecting their relative ratings at all.
3. The contraction can be largely eliminated by reducing the prior weight in the beta distribution from
1.0 to something like 0.1. This brings the estimated probabilities much closer to the observed
frequencies. For winning two out of three games, this would shift the observed probability to
(2 + 0.1)/(3 + 0.2) = 0.656, which is about 112 Elo points. The lower prior weight was used to
produce ﬁgure 7 which is why it shows no contraction to the mean.
While both algorithms are analytically correct and yield equivalent results, the LLS algorithm appears to
have superior numerical performance. However, small numbers of games (less than a hundred for each
player) will inherently have the statistical variations pointed out by Elo in ﬁgure 1, with consequent high
uncertainty in Elo points, regardless of what rating algorithm is used.
5
Multi-Dimensional Advantage
Notice that if we change the 1-dimensional scalar ranks, Ri to K dimensional points Pi on a manifold, then
the optimization problem becomes one of ﬁnding points such that the distance between them matches the
observed Elo-advantages. If each Aij > 0 deﬁnes a directed line segment, what is the minimum number of
dimensions to embed the graph? For the Alice, Bob, Carol example above, we could obviously achieve a
perfect ﬁt in two dimensions by any equilateral triangle with directed edges of length 172: one dimension is
not enough but two will suﬃce.
5.0.1
Well Ordered Clusters
A modiﬁed version of K-means could used to ﬁnd clusters so that the total ordering error was minimized.
That is, i and j are well-ordered if the mismatch of Ri −Rj and Aij is small compared to the uncertainty in
Aij. We denote this by C(i, j, k) for distinct indices:
C(i, j, k) = (Aij + Ajk −Aik)2
σ2
ij + σ2
jk + σ2
ik
(5.1)
For a given group of points, G, can deﬁne the measure m(G) as the maximum of C(i, j, k) for distinct
48 of 74


---

5.1
Two-Factor Elo Parameters
5
MULTI-DIMENSIONAL ADVANTAGE
indices in G. Analogous to K-means, we could randomly assign points to groups then start shifting them to
reduce the RMS or maximum of m(G) until no more progress could be made.
If we deﬁne c-consistency of a group to mean m(G) ≤c2, then several questions immediately arise:
1. For a given set of A and a given c > 0, how many diﬀerent c-consistent groups exist?
2. How much do they overlap?
5.0.2
Separating Hyperplanes
The hyperplane through Pi perpendicular to the segment from Pi to Pj is the set of Q
Hij = {Q | (Q −Pi) · (Pj −Pi) = 0}
(5.2)
This deﬁnes a half-space of points with positive value:
Sij = {X | (X −Pi) · (Pj −Pi) > 0}
(5.3)
Obviously, Pj is in the positive half-space Sij. Because Aij + Aji = 0, we can, without loss of generality,
consider only those i, j for which Aij > 0. The hyperplane H deﬁnes a local rating scale, where point Pi is
rated higher than point Pj.
We want the spacing of Pi and Pj to correspond to the diﬀerence Aij, while respecting the sign. If it were
possible to assign K-dimensional locations to all Pi such that the following held for all i, j where Aij > 0,
then we would have a perfect ﬁt:
A2
ij = (Pj −Pi) · (Pj −Pi)
(5.4)
One obvious algorithm is to generate the initial estimates Pi at random, then incrementally shift each to
reduce its error, while keeping the cloud centered on the origin. In this way, we could begin to look for
subsets that were correctly ordered by a single hyperplane. Finding the minimum number of hyperplanes
such that every pair was correctly ordered by at least one hyperplane would probably reveal underlying
structure.
5.1
Two-Factor Elo Parameters
In [6] several ways of rating competitive team sports teams, speciﬁcally the 47 teams of the English Premier
League. The mathematical foundations of the classic Elo system are reviewed, as well as corrections to
several misconceptions that have grown up around the system since Elo introduced and explained it.
Alternative rating systems are analyzed; we discuss some but not all. The Elo system was developed for
games like Chess or Go, where there are simply win, lose or draw outcomes. In games like football or
basketball, the winner is determined by who gets the most points, and large margins of victory are
49 of 74


---

5.1
Two-Factor Elo Parameters
5
MULTI-DIMENSIONAL ADVANTAGE
important for betting. The ﬁnal, and most detailed, analysis of the paper uses a non-Elo system to predict
the outcome by points.
First, they present the classic Elo system as a one-factor model, where h is the home-team advantage:
Aij
=
Zij + hij + ηij
Zij
=
Ri −Rj
(5.5)
They mention that this can be extended to a two-factor model:
Aij
=
Zij + hij + ηij
Zij
=
uivj −ujvj
(5.6)
Of course, with 2N parameters to ﬁt the data instead of just N, the RMS error falls, but not greatly. The
cost is that there is no simple way to incrementally update the (u, v) pair for a player. This author did
calculate the PML estimate for u, and it is essentially the same as the SC-Elo except that the wins and
expected wins are unevenly weighted by the opposing v.
As we have mentioned, the Z of equation (5.5) is not altered if a constant is added to both R terms on the
right side. However, this is not true of equation (5.6): neither u nor v can be shifted without changing the
left side.
Z′
ij
=
(ui + a) (vj + b) −(uj + a) (vi + b)
=
Zij + a (vj −vi) + b (ui −uj)
(5.7)
Note that the eﬀect of a cancels when vi = v. The one-factor model is a special case of the two-factor, with
R = u and v = 1, which is why the one-factor model can have R arbitrarily shifted. This no longer happens
in the two-factor model, which has natural zero points for both u and v, and thus inherently has both
positive and negative values for u.
However, we could rescale them in complementary ways:
Z′
ij
=
(aui) (bvj) −(auj) (bvi))
=
abZij
(5.8)
There is obviously no change if ab = 1.
For brevity, we will write dot products as P
i uivi = uv, P
ij A2
ij = AA, P
ij Zijηij = Zη, and so on. As
mentioned, even if we rescale v so that vv = 1, so that the u values have the same magnitude as the R
values, the u values will turn out both negative and positive.
50 of 74


---

5.1
Two-Factor Elo Parameters
5
MULTI-DIMENSIONAL ADVANTAGE
The scale of u and v is jointly set by A. If we assume h = 0 temporarily and that Z is the optimal ﬁt in
equation (5.6), so that Zη = 0, we get the following:
AA = 2 [(uu)(vv) −(uv)(uv)] + ηη
(5.9)
The ηη term is just the sum of the squared errors, so it is always non-negative. The term in square brackets
is also non-negative by the Cauchy-Schwarz in equality, so both sides are non-negative as expected. Because
the AA term is a constant, minimizing the error term ηη should make u and v nearly perpendicular (which
does not drive Z to zero).
Secondly, the discussion in [6] also considers several models with ternary outcomes, i.e. {win, draw, loss}.
The model ﬁrst estimates the log-odds of each independently, which does not even guarantee that the
probabilities sum to one. Presumably, in practice the optimal estimates would add to nearly one, then be
rescaled to exactly one, but then they are no longer the optimal estimates (which did not add to one).
When large quantities of money are bet, or franchises valued, and so on, it would be important to preserve
optimality.
The second model ﬁts two parameters, Lij and φij, when team i faces team j, using the familiar sigmoid
function, σ(x)
σ(x)
=
(1 + e−x)−1
σ(x) + σ(−x)
=
1
lim
x→+∞σ(x)
=
1
lim
x→−∞σ(x)
=
0
(5.10)
They estimate the probabilities as follows:
Wij
=
σ(L)
Lij
=
σ(−L −φ)
Dij
=
1 −(Wij + Lij)
(5.11)
A problem with this model is that if L is large, W ≈1. If φ = −2L, then L ≈1, so D ≈−1. Because
Bayes’ Theorem requires integrating over the full range of parameters, this presents a problem: we have to
integrate over negative probabilities, even though they are likely to have a very low prior probability.
Numerically, we can get around this by limiting the range of integration, eﬀectively setting the prior to zero
for (L, φ) combinations which yield invalid results for the given data set. However, this puts us in the odd
position of having to inspect the data to determine a posteriori what should be our a priori beliefs. Like
the ﬁrst model, the fact that it is even possible to generate invalid probabilities shows that there is a
fundamental problem with the model.
The problem is easily ﬁxed. This author proposes the following two parameters.
51 of 74


---

5.1
Two-Factor Elo Parameters
5
MULTI-DIMENSIONAL ADVANTAGE
αij
=
ln
Wij
Lij

βij
=
ln

Dij
1 −Dij

(5.12)
It is easy to see that any (α, β) pair yields estimates consistent with the constraints that W + D + L = 1
and 0 ≤W, D, L.
The discussion in [6] uses the frequentist or maximum likelihood estimates p = N/M for the estimated
probability of winning if the team won N out of M games, and similarly for the probabilities of loss or draw.
For a whole season of play, this presents no problem, as every team is likely to have both wins, draws and
losses. However, in the context of small tournaments, like updating an Elo rating after just a dozen games
or so, it is quite possible that a player may have won none (or all) the games, lost all (or none), or drawn all
(or none). Anatoly Karpov defended his chess world champion title against Viktor Korchnoi in 1978 with 6
wins, 5 loses, and 21 draws, then again in 1981 with 6 wins, 2 loses, and 10 draws. In bouts against Garry
Kasparov in 1984, 1985, 1986, 1987 and again in 1990, Karpov achieved 19 wins, 21 loses, and 104 draws.
Thus, substantial sequences of drawn games are not implausible even between the same two players. In
1907, Edward Lasker achieved eight wins, seven draws, and zero losses against Frank Marshall. In 1921,
Capablanca defeated Lasker with four wins, zero losses, and 10 draws. If we treated observed frequencies as
probabilities, both these contests would create problems with either inﬁnite odds or logarithm of zero odds.
In equation (5.11), setting any of the W, L, or D values to observed frequencies of either zero or one gives
numerically unreasonable results. The log-odds go to plus or minus inﬁnity, the estimated ratings go to plus
or minus inﬁnity, squared-error estimators fail, and so on.
To avoid the problem of probabilities being either 1 or 0, we recommend using the Dirichlet distribution for
the posterior probability estimates based on observed outcomes:
N
=
NW + ND + NL
W
=
NW + 1
N + 3
D
=
ND + 1
N + 3
L
=
NL + 1
N + 3
W
L
=
NW + 1
NL + 1
D
1 −D
=
ND + 1
NW + NL + 2
(5.13)
Fourthly, [6] focuses on the margin of victory, as an integral number of points. For sports betting, this is far
more useful than a simple win probability, as bets are often made on whether a team can exceed the point
spread, not just win or lose. Most English football matches score in the single digits, unlike American
52 of 74


---

5.1
Two-Factor Elo Parameters
5
MULTI-DIMENSIONAL ADVANTAGE
basketball, so the integer nature of football scores is important. The probability of a win is then simply the
probability of a positive margin, draws are a zero margin, and losing is a negative margin.
As it is not an Elo-type system, we do not discuss their model of margin of victory.
53 of 74


---

6
ASYMMETRIC GAMES
6
Asymmetric Games
6.1
Battle for Moscow
Figure 9: Battle for Moscow Map
Games like Chess and Go are essentially symmetrical between Black and White. Games like Football are
nominally symmetric, but the home-ﬁeld advantage is a well-known factor. In the Elo-like scheme described
in [7], the home-ﬁeld advantage is represented by adding exactly 100 Elo-points to the home team’s rating.
It would be useful to determine a value from observations rather than postulating a number, and equation
(6.2) does so.
Commercial strategy games, such as the 1970’s style paper strategy games on hexes, are often quite
asymmetric between the players. The map for a very small15 introductory game [1] is shown in Figure 9.
The task of the German player is to start at the hexes marked with Iron Cross symbols, then move east and
occupy Moscow. The Russian player starts with units in a line above Bryansk marked by stars. In this
game, the starting positions are always the same, but it is common in other strategy games for each side to
15This map is 14 by 10, totalling 140 hexes, with a few dozen ground units. Panzergruppe Guderian [3] is a fairly standard
game whose computational complexity dwarfs that of Go. The map is 59 by 31, giving 1829 hexes of open, forested, swamp,
water and city terrain, crossed by lines of road, railroad and river. About 250 units occupy the map and any number can be
moved in one turn by each player.
54 of 74


---

6.2
ANOVA for Asymmetric Tournaments
6
ASYMMETRIC GAMES
setup their pieces relatively freely within the constraints of historical plausibility. Both sides can bring a
limited number of reinforcements from their edge of the map. The game runs seven turns, and whoever
occupies Moscow at the end wins. The most fundamental diﬀerence is that one side plays oﬀense and must
change the situation to win while the other plays defense and need merely preserve the status quo (i.e.
continue holding Moscow).
Moreover, each side has diﬀerent kinds of units, with diﬀerent ways of moving. Most obviously, the initial
placement of units is quite asymmetric: German units start in a dense mass in the western third of the
map, while the Russian units start in a thin line also in the western third. The entire eastern 2/3 of the
map (including Moscow) starts as Russian-held territory but without units occupying it. The Russian units
can move swiftly along the smooth lines representing railroads, but the German units cannot: German
trains had their wheels too close together to use Russian tracks. On the other hand, the German units are
much more mobile cross country. The wiggly lines between hexes represent rivers, which are diﬃcult for
each side to cross. Each type of hex aﬀects the mobility and combat power of units in it, and the hex-types
are not distributed uniformly. There are various other diﬀerences between the two sides.
In terms of training artiﬁcial intelligence to recognize and respond to visual patterns, the two sides are
quite diﬀerent, so we might well expect a software agent to earn one Elo rating as German and a diﬀerent
one as Russian. Indeed, it may turn out that the game is “unbalanced”, in that one side in general has an
advantage – exactly like the home team advantage in football. A major design goal of recreational strategy
games is that they should be balanced despite being asymmetric. We will refer to paper strategy games
generically, but examples like of [3] and [1] should be kept in mind.
6.2
ANOVA for Asymmetric Tournaments
To introduce terminology, we will introduce two generic sides, Pink and Green. They could represent Black
and White in Chess, German and Russian in Battle for Moscow, home team and visitor in Football, and so
on. The non-standard names are chosen to avoid any association with standard tactics expected for any
particular side. For example, Black in Go is always the weaker player, always moves ﬁrst, potentially with
several sequential moves as a handicap, so the strategy and tactics of Black can diﬀer substantially from
White. Similarly, Blue in the Cold War represented NATO while Red represented the Warsaw Pact, and
there were well known tactical and technological diﬀerences between the two sides.
We will assign two Elo ratings to each agent: one rating for play as Pink and one as Green. To do this, we
extend equation (4.6) by replacing Ri with the pair (RPi, RGi)
RPi −RGj
=
DPGij
RGi −RPj
=
DGPij
(6.1)
Notice that, because RPi and RGi are separate ratings, there is no special relationship between DPGij and
DGPij. However, DPGij + DGPji = 0. Algebraically, this simply replaces LLS estimation with N ratings
by the exact same system with 2N ratings. No special solution routine is required, though the wins and
losses of an agent playing as Pink must be tracked separately from the same agent as Green to get the
input data right.
55 of 74


---

6.2
ANOVA for Asymmetric Tournaments
6
ASYMMETRIC GAMES
Figure 10: Two Agent Asymmetric Tournament
Figure 10 shows that the Pink and Green ratings do not separate out into two diﬀerent systems. The graph
depicts a round-robin tournament between agents A and B. On the top edge, A plays Pink against B as
Green, probably a few dozen times for software agents. On the left edge, A plays Pink against A as Green,
multiple times. The other edges are similar. Notice that we can compare the ratings of A as Pink with the
rating of B as Pink to determine which plays that role more skillfully, but we can only have contests
between Pink and Green. Because the LLS ﬁtting solves for all four R as one linear system based on the
four independent A values, each ratings aﬀects the others. For example, we could raise all four by 100 Elo
points with no net eﬀect, but we could not raise just the Pink ratings by 100. Following standard ANOVA
practice, we would subtract oﬀthe mean so that the sum of all Pink and Green ratings for all agents is zero.
Figure 11 shows a similar tournament with four players, arranged at the vertices of a cube. For clarity, the
four diagonal lines for self-play are omitted, but the PA:GA through PD:GD lines could be included if
desired. Again, all eight ratings are interrelated, and changing any one of the twelve independent A values
will aﬀect several Pink and several Green ratings. For simplicity, we have presented a balanced design so
that the ANOVA is equally simple. All the usual machinery, such of balanced factorial designs, could be
employed; many textbooks on those topics are readily available.
As is typical with ANOVA, we can determine the overall Pink vs Green imbalance as either the diﬀerence
between average ratings or as the average of the diﬀerence between ratings:
56 of 74


---

6.2
ANOVA for Asymmetric Tournaments
6
ASYMMETRIC GAMES
Figure 11: Four Agent Asymmetric Tournament
RP
=
1
N
N
X
i=1
RPi
RG
=
1
N
N
X
i=1
RGi
ρ
=
RP −RG
2
(6.2)
Note that RP + RG = 0, because the sum of the RGi and RPi is zero. This ρ is the handicap to make
RP −ρ = RG + ρ. It represents the Elo-advantage from playing Pink, which could represent the home team
advantage, the advantage of Pink over Green (or vice versa), and so on.
Finally, we can determine the overall rating for each agent:
57 of 74


---

6.3
Tournament for Evaluating AI
6
ASYMMETRIC GAMES
Ri
=
1
2 [(RPi −(RP −ρ)) + (RGi −(RG + ρ))]
=
1
2(RPi + RGi) −1
2(RP + RG + ρ −ρ)
=
1
2(RPi + RGi)
(6.3)
As typical ANOVA, the idiosyncratic ρi is the residual not accounted for by the overal ρ.
RPi −(ρ + ρi)
=
RGi + (ρ + ρi)
RPi −RGi
=
2(ρ + ρi)
ρi
=
(RPi −ρ) −(RGi + ρ)
2
(6.4)
6.3
Tournament for Evaluating AI
In most experiments with machine-learning in competitive games, an initial random agent (A0) is
generated. Then more agents are created and trained against A0 until one performs signiﬁcantly better
(e.g. at least 55% out of 400). It then becomes A1, and more agents are created and trained against both
A0 and A1 until A2 is found, and so on. This creates a “ladder” of progressively stronger agents, each
developed to defeat its predecessors. Two lessons from Alpha Zero may be relevant. First, training is
limited to a mix of fairly recent opponents. It would be an uninformative waste of time to play vastly
weaker opponents, and playing against only the most recent might lose the ability to defeat a variety of
opponents. Second, again to ensure that it can cope with a variety of styles, the move selection should be
stochastic, not deterministic. The Japanese rules for Go specify that Black must always setup the initial
stones on the star points, while the Chinese rules allow Black to place the initial handicap stones anywhere.
With commerical paper strategy games, the initial setup should also be varied. This ensures that there is
always variety and unexpected moves and hence that the AI agents do not develop a pathological style of
play that only works against copies of themselves.
We can follow the same basic process, adjusted to take into account the fact most paper strategy games are
asymmetric between between two sides. Learning to play several games would involve multiple terrains, and
which could use diﬀerent criteria, so the ANOVA would have to be extended in the obvious way to take into
account more factors.
For training on a speciﬁc game like [1], the most basic agent, A0, would be not a random neural network
but a pair of C2 plans for Pink and for Green; each should have basic branches and sequels. Like beginners
in chess, A0 would be assigned a ﬁxed rating of 1000, because it can never improve or learn. The next
agent, A1 could be trained against A0, being careful to compare their performance only when they are in
similar roles, in similar situations, etc. as discussed above. Once A1 is shown to be signiﬁcantly better, e.g.
a 50-point Elo improvement in 400 non-interactive competitions, it would be “frozen” and not changed
anymore, with its rating permanently ﬁxed. As many training techniques use a database of past situations
for “experience replay”, this would be achieved simply by preserving records of past play without alteration.
58 of 74


---

6.3
Tournament for Evaluating AI
6
ASYMMETRIC GAMES
Because human patience is not a factor in AI-vs-AI play, it is practical to use large tournaments (e.g. 400
games for Alpha Zero), in order to reliably assess even small advantages, like the 34 Elo-point advantage
implied by a 55% win rate. The above design of four strategy games could be expanded to 400 simply by
slightly varying the initial conditions of each scenario to give 100 variants on each.
Note that the general concept to training AI via self-play requires that each agent be able to play both Pink
and Green.16 For Alpha Zero, playing both sides of Chess, Go, or Shoji was simple because the boards,
pieces, and rules are symmetric between the two sides. This is not true in strategy games, where the two
sides may have diﬀerent types of forces, starting at diﬀerent sides of an irregular terrain. As the Ai agents
get better, they cannot continue simply playing the Pink side against the same basic Green from A0: they
would learn to beat the basic, non-adaptive Green agent and then stop learning because there was no
further challenge. It is essential to the learning process that it keep playing against better and better
versions of itself, which requires playing both Pink and Green.
16There are many proposed schemes for self-play in training AI, with widely varying names and approaches. The requirement
to play both sides applies to all of them.
59 of 74


---

7
MARGIN OF VICTORY
7
Margin of Victory
In many commercial strategy games, it is a design goal to reﬂect the fact that, in real combat, the margin
of victory is important: a decisive victory is much better than just barely winning at all. This may reﬂect
the fact that real combat outcomes are stochastic, so a wider “margin of safety” is better. Equation (2.1) is
the foundation of the Elo system, but it has no way of distinguishing between a comparison which was just
barely won and one which was decided by an overwhelming margin. There are at least two ways to address
this problem. The ﬁrst is to simply declare that seeking a wide margin of victory is a problem for training,
not for evaluation. The second is to regard actual tournament results as an imperfect, “noisy” estimate of
the outcome in real combat. We extend the idea of treating draw as 0.5 to treating near-draw as (e.g.) 0.6
and overwhelming victory as (e.g.) 0.99.
7.1
Train for Decisive Victory
The ﬁrst approach is based on the idea that the margin of victory is important only in that a wide margin
indicates a high probability of future victory – and that both Elo and SC-Elo already properly account to
probability of victory. Thus, the best approach is not to change the rating system but to train the AI to be
more aggressive, without becoming reckless.
The basic approach in reinforcement learning is to train an agent to take actions which maximize expected
future rewards from a given situation, based on past experience. The database of past experience is
produced by playing diﬀerent versions of the agent against itself. Each record is of the form (s, a, s′, r, z)
where s is a current state (e.g. state of the Go board), a is action taken (e.g. where a stone was placed), s′
is the state after the action, r is immediate reward of that action (almost always zero in Go, but +1 if the
game ended with a win immediately after that move, 0 if a tie, and −1 if an immediate loss), and z is the
eventual reward at the end of the game (win or lose). Of course, training the agent to play so as to
maximize z is precisely the same as training it to maximize the probability of victory, regardless of the
resulting margin of victory.
One solution is simply to change the ﬁnal reward from z ∈{−1, 0, +1} to something reﬂecting the margin of
victory, while preserving the lower bound, zero point, and upper bound. In Go, the score of each side is the
number of points they control at the end of the game. Because Black moves second, White has a small
advantage, so Black is automatically awarded a fractional starting score called a komi to reﬂect that
disadvantage. If the komi is one half point, and the territory on the board is equally divided at the end,
then Black wins by one-half of a stone. For example, if Black wins by n stones over White, then one could
change the ﬁnal reward from 1 to the following:
zB = n + 1
n + 2
(7.1)
With a fractional komi, ties are impossible so that if Black wins, then White loses: zW + zB = 0.
Thus, the reward for winning by the slimmest possible margin of a half-stone is 0.6, winning by a single
stone is 0.667, and winning by a wider margin produces higher rewards. Because it is more important to
win at all (+0.6 from a draw to a minimal victory and +1.2 from minimal loss to minimal victory when ties
are impossible) than to win by a huge margin (+0.4 from a minimal victory to an overwhelming victory),
60 of 74


---

7.2
Uncertain Victory
7
MARGIN OF VICTORY
the agent does not become reckless. Because 0.4 improvement is not insigniﬁcant compared to 0.6 or 1.2,
the agent still has a strong incentive to aggressively pursue a wide margin of victory (as long as the
probability of victory is not comprised). The modiﬁed reward function can be used both in training and in
any associated game play such as Monte Carlo Tree Search, neuro-genetic optimization, proximal policy
optimization, neuro-ﬁctious self play, and many others.17
7.2
Uncertain Victory
The second approach reﬂects the fact that real combat outcomes are stochastic, so a wider “margin of error”
is better. If Blue just barely beats Red in a strategy game, then this near-tie outcome indicates that, given
the stochastic nature of combat, that Blue only has a slightly better than 50% chance of winning if the
game were replayed under the same conditions, except for diﬀerent roles of the dice. Similarly, if Blue wins
by a wide margin, one should expect with high probability that Blue would also win again if the game were
replayed. A second interpretation is entirely analogous to the treatment of ties in classic Elo: we simply
treat indecisive outcomes as near-ties. With either interpretation, the key issue is an expert judgment
about the random variability in a commercial paper strategy game: how big a margin is “wide” enough that
victory is decisive?
We will consider the case where player X’s score Sx is greater than or equal to Y ’s score, Sy. To derive a
plausible estimator, ﬁrst we turn to Chebyschev’s inequality, which applies to any distribution over any
random variable z with ﬁnite mean µ and ﬁnite variance σ2:
P [|z −µ| ≥kσ] ≤1
k2 , where k ≥1
(7.2)
This implies that ratio of the squared deviation to the variance is the key quantity, for very general
distributions.
Next, we observe that if ∆= Sx −Sy is a zero margin of victory given scores, then the estimated
probability of X winning a rematch should be 0.5 (all other things being equal). As X’s margin grows,
∆→∞, then the probability should approach 1.
These two considerations suggest the following formulation:
P [X ≻Y ] = ∆2 + δ2
∆2 + 2δ2
(7.3)
The constant δ represents a subjective judgment as to how wide a margin of victory is required to make a
“decisive victory” deserving of full marks, or equivalently, the variance in scores from the inherently
stochastic nature of strategy games. Any margin less than that is scored close to a tie. Alternatively,
equation (7.3) codiﬁes a judgment about whether the victory on points in a strategy game represents a
probable real-world victory or not. In essence, we treat the binary outcome of the strategy game (on
points) as a noisy indicator of the binary outcome of combat.
17The author tested a simple MCTS library on both Go and Mancala. Replacing a simple binary reward with equation (7.1)
produced noticeably more aggressive play.
61 of 74


---

7.2
Uncertain Victory
7
MARGIN OF VICTORY
Blue
Red
Terrain
SB
SR
X
Y
North
13.7
335.2
Y
X
North
18.6
340.5
X
Y
South
23.2
140.7
Y
X
South
22.1
177.5
Table 9: Heterogenous, Non-Interactive Competition Scores
Terrain
X Role
Y Role
SX
SY
Winner
North
Blue
Blue
13.7
18.6
Y
North
Red
Red
340.5
335.2
X
South
Blue
Blue
23.2
22.1
X
South
Red
Red
177.5
140.7
X
Table 10: Heterogenous, Non-Interactive Competition Results
To see how this could work in practice, consider an example where agent X and Y get to play either Red or
Blue, in either a Northern terrain or a Southern terrain. The metric for Red is diﬀerent than that for Blue,
and generally an order of magnitude higher. Because of the diﬀering terrains, the Blue’s scores in the North
are generally somewhat lower than the South, and vice versa for Red. Purely for illustration, we suppose
that the initial ratings are Rx = 1250 and Ry = 1320 with βσ2 = 50 for both. Illustrative raw scores for
four hypothetical wargames are presented in Table 9. Again, because Red and Blue are scored in
completely diﬀerent ways, one cannot meaningfully compare 13.7 to 335.2; it would be like asking whether 5
kilos was more or less than 7 meters, i.e. whether (5 kilos) −(7 meters) > 0 or not. To compare only
like-to-like, the data from Table 9 is rearranged to produce Table 10.
In the binary SC-Elo formulation, the A term simply counts the number of victories, regardless of the
margin in each. To take into account the margin, we simply redeﬁne A to be the sum over comparisons of
equation (7.3). In Chess, the terms of A can have just three values: 0 for a loss, 0.5 for a tie, and 1 for a
win. We have merely added smooth interpolation so that near-ties are assigned values near 0.5,
transitioning smoothly to 1 as the win becomes more signiﬁcant. The procedure is illustrated by using the
notional data from Table 10 to build Table 11, assuming that δ is 10% of the RMS scores in each situation.
When we take into account that fact that out of X’s three nominal victories only one was decisive, two were
only a bit better than ties, and X’s one defeat was decisive, then their sum is A = 2.012. This corresponds
to a per-game win probability of 0.503, which is still slightly above the 0.401 suggested by the diﬀerence in
Terrain
X Role
Y Role
SX
SY
δ
Winner
P[Winner]
North
Blue
Blue
13.7
18.6
1.6
Y
0.909
North
Red
Red
340.5
335.2
33.8
X
0.506
South
Blue
Blue
23.2
22.1
2.3
X
0.553
South
Red
Red
177.5
140.7
16.0
X
0.863
Table 11: Scoring with Margin of Victory
62 of 74


---

7.2
Uncertain Victory
7
MARGIN OF VICTORY
N
Elo
SC-Elo
σSC
4
1270.5
1266.0
38.6
40
1455.0
1303.5
40.8
400
3299.7
1319.7
16.8
4000
21747.3
1321.9
5.5
Table 12: Elo and SC-Elo Scores with Margin of Victory
Elo ratings. To illustrate that Elo always overshoots, we recalculate Table 1 with outcomes depending on
the margin of victory appears to produce Table 12. Because the score should be raised, Elo raises too much,
and eventually to implausibly large values, for reasons discussed earlier. Again, SC-Elo avoids the overshoot
problem.
63 of 74


---

8
CONCLUSION
8
Conclusion
The Self-Consistent Elo (SC-Elo) system presented here is designed to solve ﬁve basic problems with the
classic Elo rating system. These challenges apply to training an AI agent to play asymmetric games,
documenting the AI’s skill, and evaluating the components aﬀecting performance.
AI is typically trained and evaluated on many more games than occur in ordinary Chess tournaments. The
change in scale causes the classic Elo system to consistently over-correct the new ratings, potentially by
thousands of Elo points. Both the self-consistent posterior maximum likelihood estimator and the linear
least squares estimator eliminate the overshoot. In particular, the least squares estimator is statistically
unbiased.
The various Elo rating systems include an empirical factor, K, for the rate of adjustment. It is based not
only on the uncertainty in the ratings of human players or teams but also on the necessity to avoid
systematic drift in the ratings. While the variability of human performance has been estimated from the
extensive literature on ordinary Chess tournaments, the variability of each newly trained AI system is
completely unknown. We present methods to estimate the rating variability based not only on the
statistical uncertainty created by small numbers of games but also on the structural uncertainty because
actual performance might not conform to the fundamental assumptions of the Elo model. We present
several examples of structural uncertainty.
The Elo rating system is based on a fairly strong assumption about the ability to rank players on an ordinal
scale. This is known to be inaccurate in important cases, such as the comparison of players from widely
separated eras. It is easy to construct small examples which violate this assumption in much the same way
as the Condorcet Voting Paradox. Relaxing this assumption leads not only to a more complete inventory of
the uncertainty in ratings but also to a simpler and faster algorithm for updating ratings based on linear
least squares estimation of the log-odds of victory. Suggestions for future research to explore the structure
of ratings by means of multi-dimensional clustering are presented.
Chess and Go are symmetric games, while commerical paper strategy games typically are not: opposing
players typically have diﬀerent forces, on diﬀerent terrain, and judge performance by diﬀerent criteria,
which change from scenario to scenario. We presented a formulation of the problem which makes it possible
to apply standard ANOVA techniques to assess the imbalance between Red and Blue, the capability of the
agent to play Red or Blue, eﬀects of terrain, and so on.
In most strategy games, succeeding with a comfortable margin is better than with a narrow one. In Chess
tournaments, outcomes are scored merely as win, lose, or tie, with no estimated margin of victory. We
present methods to represent diﬀerent margins of success similar to the way a draw is represented as half of
a success.
64 of 74


---

A
CONSTANT SUM VERSUS NEGATIVE CORRELATION
A
Constant Sum versus Negative Correlation
In common usage, the term “zero sum” is used fairly loosely to mean something like “whenever one gains,
the other loses”. This leads to some misunderstanding, because many algorithms depend on meeting the
exact zero-sum condition and hence will fail in cases where the loose condition holds. In particular,
algorithms designed for Chess, Go, or Poker could go awry when applied to an asymmetric competition. It
is also possible that the algorithms might work with little alteration, but they cannot be relied upon until
explicitly veriﬁed to behave reasonably in a variable-sum situation.
First, consider a case where Blue’s success metric is the exact opposite of Red’s. In equation (A.1), each
actor’s reward depends in some complex way on the state state-variables, x. Their sum is manifestly zero.
SB
=
+s(x1, . . . xn)
SR
=
−s(x1, . . . xn)
(A.1)
As in all constant-sum situations, the beneﬁt (loss) on Red of changing any state variable is exactly
opposite to the corresponding loss (beneﬁt) for Blue:
∂SB
∂xi
+ ∂SR
∂xi
=
0
(A.2)
Now suppose we change Blue and Red to both be somewhat risk-averse with respect to the same s (like
stock brokers who expect the classic risk-return trade oﬀ: junk bonds must pay higher returns to
compensate for their higher risk). In equation (A.4), we simply use one of the standard forms to model for
risk-aversion. As per equation (A.1), a common utility function is equation (A.3) for Blue and the opposite
in equation (A.4) for Red.
UB = 1 −e−as
a
(A.3)
UR = 1 −e+as
a
(A.4)
When s is small, UB ≈+s and UR ≈−s. However, as s becomes large, UB approaches an upper limit of
1/a, while UR falls without limit. This is the essence of risk-aversion: the pain of large losses outweigh the
pleasure of equally large gains.
Notice that in equations (A.3) and (A.4), Red and Blue value precisely opposite aspects of the situation,
but their risk-aversion makes the sum variable. In fact, UB + UR is zero only when s = 0, declines slowly on
both side, then accelerating downward rapidly when 1 ≪|as|.
Similarly, for large s, Blue enjoys few gains from increasing s more (it just approaches 1/a), while Red
suﬀers large losses. While the changes always have opposite sign, their sum is never zero (except at the
single point s = 0). When one gains, the other suﬀers (which may be the common understanding of “zero
sum”), but not in equal amounts (the literal requirement of constant-sum).
65 of 74


---

B
WEIGHTED ESTIMATES
sgn
∂UB
∂xi

+ sgn
∂UR
∂xi

= 0
(A.5)
∂UB
∂xi
+ ∂UR
∂xi
̸= 0, s ̸= 0
(A.6)
Even though the costs and beneﬁts to Red and Blue are always negatively correlated, and one can gain only
when the other loses, it is not a zero-sum situation. While Red and Blue are obviously in strict
competition, algorithms designed for zero-sum situations would likely yield spurious and unreliable results,
or even harmful recommendations.
To borrow an analogy from optimization, the algorithms for convex optimization (positive curvature) or
linear optimization (zero curvature), typically fail completely for concave optimization (even slightly
negative curvature).
B
Weighted Estimates
Suppose xi are N estimates of a quantity X, but each has a diﬀerent level of uncertainty: xi ∼X ± σi. We
can minimize the expected squared error by choosing x to minimize the following quantity:
S =
N
X
i=1
x −xi
σi
2
(B.1)
Taking the derivative with respect to x and setting it to zero, we get the following.
0
=
N
X
i=1
x −xi
σ2
i
N
X
i=1
x
σ2
i
=
N
X
i=1
xi
σ2
i
(B.2)
This can be simpliﬁed by using the “precision”, which is deﬁned as the inverse of the variance: p = 1/σ2.
0
=
N
X
i=1
pi (x −xi)
x
=
P pixi
P pi
(B.3)
66 of 74


---

C
MOVING AVERAGES
The best estimate is just the precision-weighted average of the samples. Notice that if the uncertainty σi in
one estimate falls toward zero, then the ﬁnal x moves toward xi.
C
Moving Averages
Suppose we have some quantity xt that is supposed to track some changing goal, gt over time. This is
similar to equation (2.10), where the rating is adjusted so that the predicted win probability tracks the
changing win frequency over time. The classic proportional feedback controller adds a correction term each
time period is is a fraction of the error observed that period.
The following demonstrates that this proportional feedback control is equivalent to a weighted average of
the current value and the current goal:
xt+1
=
xt + (1 −λ) (gt −xt)
=
λxt + (1 −λ) gt
=
(1 −λ) gt + λxt
(C.1)
There is a similar expression for xt, xt−1, and so on, so xt is the exponentially weighted moving average of
all the past goals. If the weight 1 > λ > 0 changes from period to period, then the past goals will have
weights that decline as a noisy exponential.
xt+1
=
(1 −λ) gt + λ [(1 −λ) gt−1 + λxt−1]
(C.2)
=
(1 −λ)

gt + λgt−1 + λ2xt−1

=
(1 −λ)
X
i=0
λigt−i
(C.3)
This logic can be extended to a state-estimation problem. We will present it as a scalar problem. Suppose
we have a series of states, xt which may change over time, and a series of noisy observations of the states,
ht. This can be modeled as random changes αt in the state with mean zero and variance σ2
x and random
noise in the observation with mean zero and variance σ2
h.
xt+1
=
xt + αt
ht
=
xt + βt
(C.4)
We need to form a series of estimated states, ˆxt, based only on the previous observations h. The sum of all
the precision-weighted changes is the following
S =
X
t
 ˆxt −ˆxt−1
σx
2
+
 ˆxt −ht
σh
2
(C.5)
67 of 74


---

D
ELO AS MOVING AVERAGES
The solution is a recursive system of equations, i.e. a precision-weighted moving average:
ˆxt = pxˆxt−1 + phht
px + ph
(C.6)
Notice that while the problem is phrased as an optimization over the whole history, it can be eﬃciently
implemented by calculating each state only in terms of the most recent observation and the immediately
prior state. Each state is a suﬃcient summary of all the previous observations. The basic logic of a Kalman
ﬁlter is analogous, though the matrix algebra is considerably more complex.
If we drop the requirement that the state observation depend only on previous information, we get the
following:
ˆxt =
px

ˆxt+1+ˆxt−1
2

+ phht
px + ph
(C.7)
This can be solved eﬃciently by iterative approximation, where each new ˆx vector is obtained by averaging
adjacent elements of the previous ˆx vector with the appropriate h. Initial estimates of ˆxt = ht would
probably converge quickly.
D
Elo as Moving Averages
Equation (2.10) does not strictly match equation (C.3) , because we are adjusting R so that the probability
derived from R is closer to the observed frequency. The Elo update has the following form, for a positive
constant c and some monotonically increasing function f:
xt+1 = xt + c (f(gt) −f(xt))
(D.1)
For this case, f is probability as a function of rating, given by (2.49).
We will write the series of updates to a rating as Rt, the actual number of wins at time t as Npt, and
expected number of wins as N ˆpt. With these substitutions, Equation (2.10) has the following form.
Rt+1 = Rt + NK (pt −ˆpt)
(D.2)
As one can see in Figure 6, the rating-advantage as a function of probability is fairly linear for reasonably
close ratings, because ECF rating diﬀerence is linear in probability for that range. We will take Ry as the
elo-average rating of the opponents in the games being considered.
We can thus write pt as a linear function of the ideal rating, which is the goal Gt we would like R to
approach. Just as in equation (2.28), Gt is precisely the value needed to reproduce exactly the observed
win-fraction. Similarly, ˆpt is that same linear function of Rt+1 for SC-Elo:
68 of 74


---

E
SIMPLE MEAN AND VARIANCE
pt
=
a(Gt −Ry) + b
ˆpt
=
a(Rt+1 −Ry) + b
(D.3)
where a = ∂p/∂R.
Rt+1
=
Rt + NK ([a(Gt −Ry) + b] −[a(Rt+1 −Ry) + b])
Rt+1
=
Rt + aNK (Gt −Rt+1)
Rt+1
=
λRt + (1 −λ) Gt
(D.4)
where λ = 1/(1 + aNK). As expected, smaller K values cause less adjustment and larger K values cause
more. Because the aN will vary, the past goals are weighted with a noisy exponential. Note that if N
increases without limit, equation (D.4) will simply bring Rt+1 closer and closer to Gt. This is the same
limit as equation (2.28) in section 2.2.4.
A very similar derivation can be done with classic Elo updates to get the following formula.
Rt+1
=
(1 −aNK) Rt + aNKGt
=
Rt + aNK (Gt −Rt)
(D.5)
Note that if N increases without limit, the right hand side of equation (D.5) will also grow without limit,
which produces the overshoot behavior discussed for equation (2.12).
We have thus reached the form of equation C.1: both classic Elo and SC-Elo are actually moving averages
of the “ideal rating”.
E
Simple Mean and Variance
For any random variable, x, we can deﬁne the following quantities, when the expectations of the ﬁrst and
second power actually exist.
µx
=
E(x)
σ2
x
=
E([x −µ]2)
=
E(x2) −E(x)2
(E.1)
In particular, consider a simple random variable which has 50/50 odds of being either x0 = m −s or
x1 = m + s. In this case, µ = m and σ = s.
69 of 74


---

E
SIMPLE MEAN AND VARIANCE
Wx
Lx
µN
σN
µA
σA
1
0
172.5
258.2
169.0
217.3
1
1
0.0
197.4
0.0
167.2
2
0
258.7
241.3
264.4
225.1
2
1
86.9
177.3
85.2
155.6
2
2
0.0
154.4
0.0
138.2
5
0
393.0
222.3
429.8
254.0
5
1
223.1
158.2
228.8
148.2
5
2
136.1
131.9
135.3
123.1
5
3
78.2
118.5
77.7
111.0
5
5
0.0
104.6
0.0
99.0
Table 13: Approximation mean and standard Deviation, small numbers
Wx
Lx
µN
σN
µA
σA
40
10
234.4
60.1
234.4
59.6
30
20
69.9
49.6
69.0
49.0
25
25
0.0
48.6
0.0
48.0
70
30
145.5
37.6
145.5
37.4
50
50
0.0
34.6
0.0
34.3
150
50
189.7
28.3
189.7
28.2
100
100
0.0
24.5
0.0
24.4
Table 14: Approximation mean and standard Deviation, large numbers
µ
=
m
=
x1 + x0
2
(E.2)
σ
=
s
=
x1 −x0
2
(E.3)
We can use these relations to approximate the mean and standard deviation of Axy. The posterior estimates
for the probability that X defeats Y are given by equation (4.4) where N = Wx = Ly and M = Lx = Wy.
First, we get the one-sigma ranges on the posterior probability from equation (4.4):
x0
=
µ −σ
x1
=
µ + σ
(E.4)
70 of 74


---

F
RISK-AVERSE BETTING
We get the corresponding A values:
A0
=
1
β ln

x0
1 −x0

A1
=
1
β ln

x1
1 −x1

(E.5)
Finally, we deﬁne our approximations for the mean and standard deviation:
µA
xy
=
A1 + A0
2
σA
xy
=
A1 −A0
2
(E.6)
These approximations can easily be checked against µN and σN as calculated by numerical integration; see
tables 13 and 14. The standard deviations are of approximately the same order of magnitude as Elo’s
results in Figure 1. Even for the small sizes, the diﬀerence is means is much less than than the uncertainty
in either.
F
Risk-Averse Betting
We consider the situation of betting on a number of exclusive and exhaustive outcomes. It might be eight
chess challengers who want to play the champion, six horses running a race, or a hundred football teams,
only one of which can eventually win the world title. “The House” would like not only to oﬀer as much
opportunity to bettors as possible but also to get a guaranteed percentage, no matter which option occurs.
Clearly, we can not play the odds. First, whose odds should we use? Any particular set is just subjective
Second, even if "true probabilities" and were known to us, unlikely events do happen. We might always win
in the long run, but we could lose big in the short term when long-shots win.
F.1
Individual Betting
First we will examine the behavior of bettors, as the design of a betting system must work with that
behavior. Let us suppose that there are N exclusive and exhaustive outcomes. If someone bets b on
outcome i, they lose that amount when placing the bet. If they win, then they get back R = rb, for a net
gain of b(r −1). Note that r > 1 always, because r < 1 would mean that the bettor lost money by winning.
The risk-neutral criterion for bet i to be worthwhile is the ﬁrst line of equation (F.1). The second two lines
are equivalent and will appear at various points later in this paper.
71 of 74


---

F.1
Individual Betting
F
RISK-AVERSE BETTING
pib(ri −1) + (1 −pi)(−b)
≥
0
p(r −1)
1 −p
≥
1
piri
≥
1
(F.1)
The bettor sees it as an exactly fair bet when equality holds; a product greater than one would have
positive expected value. The following three forms of the equality will be used repeatedly below:
piri
=
1
pi
=
1
ri
ri
=
1
pi
(F.2)
Unfortunately, risk neutrality is unrealistic in that a truly risk-neutral bettor would make vast bets for only
slight expected returns. Of course, few people are risk-neutral, which is why ﬁnancial markets demand
higher returns to compensate for higher risk: they are risk averse, and the higher the risk is the higher the
compensation required to overcome that aversion.
As mentioned above, a common and well-founded model of utility is the following:
u(x) = 1 −e−ax
a
(F.3)
As before when |ax| ≪1, u(x) ≈x. As x grows without limit, the utility asymptotically approaches 1/a,
while the dis-utility of losses worsens without bounds.
The parameter a controls the shape, and it fortunately has an intuitive interpretation. If losing D of
currency hurts twice as much as gaining D helps, then a = ln(2)/D.
With this utility function, one can work out the optimal bet, given p, r, and a as above, simply by setting
the derivative to zero and solving:
arb = ln
p(r −1)
1 −p

(F.4)
Substituting the expression for a in terms of D, we get the following:
b =
D
ln(2)r ln
p(r −1)
1 −p

(F.5)
Note that b ≥0 exactly when the second line of equation (F.1) holds. Thus, the decision whether or not to
bet is made in a risk-neutral way, but the size of the bet is determined by risk-attitude. Risk-averse actors
72 of 74


---

F.1
Individual Betting
F
RISK-AVERSE BETTING
make small bets and risk-tolerant actors make large bets, so the market as a whole acts risk-neutral, even
though every individual actor may be risk-averse. Their endowment-weighted risk attitudes determine the
volume of trading.
We can slightly rearrange equation (F.5) to emphasize that the probability-related component is the
log-odds:
b =
D
ln(2)r

ln [r −1] + ln

p
1 −p

(F.6)
Estimating the log-odds as accurately as possible is exactly what equation (4.6) does.
73 of 74


---

REFERENCES
REFERENCES
References
[1] Frank Chadwick. Battle for Moscow, 1988.
[2] Marquis de Condorcet Marie Jean Antoine Nicolas de Caritat. Essay on the application of analysis to
the probability of majority decisions. 1785.
[3] James Dunnigan. Panzergruppe Guderian, 1976.
[4] Brian Eﬁrd and Ben Wise. Toward the integration of policymaking models and economic models. In
Presented at the 18th Annual Conference on Global Economic Analysis, Melbourne, Australia,
Department of Agricultural Economics, Purdue University, West Lafayette, IN, 2015.
[5] Arpad Elo. Rating Chess Players, Past and Present. Arco Publishing, New York, New York, 1986.
[6] Franz Kiraly and Zhaozhi Qian. Modelling competitive sports: Bradley-Terry-Elo models for
supervised and on-line learning of paired competition outcomes, 2017.
[7] Jan Lasek, Zoltan Szlavik, and Sandjai Bhulai. The predictive power of ranking systems in association
football. International Journal of Applied Pattern Recognition, 1(1):27–46, 2013.
[8] Kenneth Massey. Statistical models applied to the rating of sports teams. Master’s thesis, Blueﬁeld
College, Blueﬁeld, VA, 1997.
[9] Christopher Napoli, Ben Wise, David Wogan, and Lama Yaseen. Policy Options for Reducing Water
for Agriculture in Saudi Arabia, pages 211–230. Springer Singapore, Singapore, 2018.
[10] David Silver, Julian Schrittwieser, Simonyan Karen, Ioannis Antonoglou, Aja Huang, Arthur Guez,
Thomas Hubert, Lucas Baker, Matthew Lai, Adrian Bolton, Yutian Chen, Timothy Lillicrap, Hui Fan,
Laurent Sifre, George van den Driessche, Thore Graepel, and Demis Hassabis. Mastering the game of
Go without human knowledge. Nature, 39:354–359, 10 2017.
[11] Ben Wise. Group choice with interdependent sublinear voting. Technical Report KS-1629-MP023B,
King Abdullah Petroleum Studies and Research Center, Riyadh, KSA, 2016.
[12] Ben Wise, Leo Lester, and Brian Eﬁrd. An introduction to the KAPSARC toolkit for behavioral
analysis (KTAB) using one-dimensional spatial models. Technical Report KS-1517-DP011A, King
Abdullah Petroleum Studies and Research Center, Riyadh, KSA, 2015.
[13] Ben Wise, Leo Lester, and Brian Eﬁrd. Multidimensional bargaining using KTAB. Technical Report
KS-1524-DP018A, King Abdullah Petroleum Studies and Research Center, Riyadh, KSA, 2015.
74 of 74
