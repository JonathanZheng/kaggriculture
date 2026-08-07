---
title: Journal of Machine Learning Research 1 (2021) 1-48
id: journal-of-machine-learning-research-1-2021-1-48
tags:
- kaggriculture-agent-training-techniques-ab3404
created: '2026-08-06T17:08:55.684651Z'
updated: '2026-08-06T19:43:03.793175Z'
source: https://arxiv.org/pdf/2108.09478
source_domain: arxiv.org
fetched_at: '2026-08-06T17:08:55.684203Z'
fetch_provider: crawl4ai
status: review
type: note
tier: institutional
content_type: paper
deprecated: false
summary: Journal of Machine Learning Research 1 (2021) 1-48
raw_file: raw/journal-of-machine-learning-research-1-2021-1-48.pdf
doi: arXiv:2108.09478
utility_score: 16.0
citation_count: 1
venue: arXiv.org
is_retracted: false
---

Journal of Machine Learning Research 1 (2021) 1-48
Submitted 4/00; Published 10/00
MimicBot: Combining Imitation and Reinforcement
Learning to win in Bot Bowl
Nicola Pezzotti
nicola.pezzotti@gmail.com
AI, Data Science and Digital Twin Department
Philips Research, Eindhoven, The Netherlands
Department of Mathematics and Computer Science
Eindhoven University of Technology, Eindhoven, The Netherlands
Editor: Kevin Murphy and Bernhard Sch¨olkopf
Abstract
This paper describe an hybrid agent trained to play in Fantasy Football AI which par-
ticipated in the Bot Bowl III competition. The agent, MimicBot, is implemented using
a speciﬁcally designed deep policy network and trained using a combination of imitation
and reinforcement learning. Previous attempts in using a reinforcement learning approach
in such context failed for a number of reasons, e.g. due to the intrinsic randomness in
the environment and the large and uneven number of actions available, with a curriculum
learning approach failing to consistently beat a randomly paying agent. Currently no ma-
chine learning approach can beat a scripted bot which makes use of the domain knowledge
on the game. Our solution, thanks to an imitation learning and a hybrid decision-making
process, consistently beat such scripted agents. Moreover we shed lights on how to more
eﬃciently train in a reinforcement learning setting while drastically increasing sample ef-
ﬁciency. MimicBot is the winner of the Bot Bowl III competition, and it is currently the
state-of-the-art solution.
Keywords:
Reinforcement Learning, Imitation Learning, Behavioural Cloning, Deep
Learning, FFAI, Bot Bowl
1. Introduction
Games are the perfect test bench to verify the performance of agent-based machine learning
algorithms. Examples of such approaches can be found in agents that can play ATARI
games, Go, DOTA or Starcraft (Mnih et al., 2015; Silver et al., 2017; Berner et al., 2019;
Vinyals et al., 2017). Recently, Justesen et al. (2019) presented the Fantasy Football AI
(FFAI) framework.
FFAI is based on the Blood Bowl board game, a fully-observable,
stochastic, turn-based and modern-style board game played on grid-based game board.
The framework provides environments to train reinforcement learning algorithms, as well
as the implementation of scripted agents that can compete against each others. Together
with the FFAI framework, the authors organized three competitions, called Bot Bowl, where
diﬀerent agents compete against each other to deﬁne the winner.
Although the game seems to be approachable by existing game-playing algorithms, it
presents several challenges.
First, all pieces on the board belonging to a player can be
moved several times each turn. Moreover, the number of actions available to each piece
can vary considerably, from the ability to attack a single enemy piece, to a movement in
©2021 Nicola Pezzotti.
License: CC-BY 4.0, see https://creativecommons.org/licenses/by/4.0/. Attribution requirements are provided
at http://jmlr.org/papers/v1/pezzotti21a.html.
arXiv:2108.09478v1  [cs.AI]  21 Aug 2021


---

Pezzotti
an area equal to half the playing board. This makes the turn-wise branching overwhelming
for traditional search-based algorithms. Scoring points, corresponding to a touchdown in
the game, is rare and diﬃcult. On top of that, the game has an intrinsic randomness and
punishes harshly poor decisions, which act as a confounder for Monte-Carlo based methods.
The combination of the two factors above makes diﬃcult to deﬁne heuristics for search
algorithms or the application of a reinforcement-learning approach.
In the previous two Bot Bowl completions organized on FFAI, machine-learning bots,
were only able to play successfully against a randomly playing agent, not being able to beat
a scripted baseline model. The winner in the Bot Bowl competitions relied only on scripted
behaviour that encoded domain-expert knowledge.
In this work we present a novel bot, MimicBot, which implement a machine-learning
based training strategy which is consistently and largely beating the scripted model provided
in the FFAI framework. MimicBot is the winner of the Bot Bowl III competition, as well
as the winner of the award for the most innovative machine learning solution for playing
Blood Bowl1. This result is achieved thanks to three contributions of this work:
1. We observe that, despite the large decision space, the game is characterized by several
symmetries. We propose a deep-learning based actor-critic model that leverages such
symmetries using a channel-wise attention mechanism. Such model, is small enough
to be executed only on a low-end CPU, as required by the Bot Bowl competition, and
in stark contrast to the architecture that are often employed in similar settings.
2. We propose a training strategy that combines imitation- and reinforcement-learning.
Such an approach allows to increase the training eﬃciency by several orders of mag-
nitude. Moreover, thanks to a hybrid training combining the two paradigms, great
ﬂexibility is provided in changing the reward for pretrained models, as it counters
the so-called catastrophic forgetting that can arise when a shift is introduced in the
learned value function.
3. Finally, we show that a hybrid agent, in which some behaviour is scripted, can be
eﬃciently implemented in the bot. The ﬂexibility of our method, allows to introduce
such scripted behaviour from the start, only during inference, or to retrain a bot.
2. Related work
In this section we introduce key concept needed to understand our contributions. We ﬁrst
describe the FFAI framework and the Blood Bowl game. We then provide an overview of
the reinforcement learning problem. Finally, we introduce imitation learning, with a focus
on behavioural cloning.
2.1 Fantasy Football AI
Fantasy Football AI is based on Blood Bowl, a board game that is played on a 26x15 square
board representing an American football ﬁeld. The game has perfect information, it is
stochastic and it is turn-based with multiple actions performed by each player. Two
1. https://njustesen.github.io/ﬀai/bot-bowl-iii
2


---

MimicBot: Combining Imitation and Reinforcement Learning
players play against each other in a 16 turns game, divided in two halves of 8 turns each,
with the goal of scoring a touchdown in the opposing player endzone. In every turn, a player
may activate all his pieces on the board. Normally, 11 pieces are at the disposal of a player,
but the number may reduce during the game due to injuries suﬀered by the pieces. In the
activation, a piece on the board can perform numerous actions based on their status. The
piece can be moved by an amount of squares deﬁned by its movement characteristic. The
piece can block an enemy piece in its tackling zone. The block consists in rolling one, two
or three dices depending on the strength characteristic of the activated and enemy piece,
as well as the number of supporting pieces the two players have. A supporting piece is one
that has the enemy piece in its tackling zone, without being in the tackling zone of any
enemy pieces. The outcome of the dice roll decides whether the enemy piece is pushed, the
enemy or the player piece are going to the ground, meaning that they cannot interact with
the enemy until the beginning of the owner’s turn. When a player goes to the ground there
is a chance that is removed from the board for the rest of the game or until a touchdown
is scored, i.e. suﬀering an injury. When a piece move outside an enemy tackling zone, it
incurs the risk of going to the ground, with the possibility of being removed from the board
as for a block. The risk of going to the ground increases proportionally to the number of
enemy tackling zones along the movement path. An extremely important concept in the
game, is the so called turnover. When a piece fails a critical action, that results in going
to the ground or losing the ball, the player’s turn immediately ends and the new enemy
turn starts. More detail on the ruleset can be found in Justesen et al. (2019). Moreover,
the game allows for a number of re-rolls which can be used to modify an outcome and
avoid a turnover.
The complexity of the game is high compared to Chess or Go. While for Chess the
turn-wise branching factor is of ≈30 and ≈300 for Go, for Blood Bowl it is ≈1050. As a
result, the authors of the FFAI framework reports that in 350k games, a random bot could
never score a touchdown when playing against another random bot. The high branching
factor makes it particularly challenging to adapt existing algorithms to work in this setting,
especially if they are search based. At the same time, the inability of a random bot to
perform meaningfully well, the high degree of randomness and the fact that every mistake
is punished harshly by interrupting the player turn, makes it diﬃcult to employ learning
paradigms based on trial and error. Reinforcement Learning using A2C (Mnih et al., 2016)
with Curriculum Learning (Bengio et al., 2009) was previously applied in the Bot Bowl II
competition, but the resulting bot could win only 70% of the time against a random bot,
while it could not beat a scripted bot that has roughly the performance of a novice human
player.
In this work we show that, by combining reinforcement learning, imitation learning
and a properly designed deep policy network that uses inductive biases, we do not only
achieve perfect performance against a randomly playing agent, but we consistently defeat
a scripted bot that is estimated to play as well as novice blood bowl players. Remarkably,
our solution can be executed on a laptop computer using only its CPU, and is trained on a
desktop computer with a single low end GPU.
3


---

Pezzotti
Figure 1: Initial set up of FFAI.
2.2 Reinforcement Learning
In a Reinforcement Learning (RL) setting, an agent A interacts with a given environment E
over a number of discrete steps. At every step t, the agent observe a state st and, according
to a policy π, selects an action at that is to be performed in the environment. The policy
is a mapping function that links states to actions, which in an RL setting, is learned to
optimize a scalar reward received by the agent. The reward is given by the environment to
the agent, measuring the quality of the performed action. This process continues until the
environment reaches a terminal state, concluding a so called episode in the environment.
We also deﬁne the return value at step t as the discounted sum of the rewards
Rt =
∞
X
k=0
γkrt+k,
(1)
where γ ∈(0, 1] is the discount factor. The return, encodes the value of the current state
and action pair, given the ability to look-ahead to the end of the episode. Overall, we can
deﬁne the goal of the agent as to maximize the expected return for each state.
Several ways to solve the reinforcement learning problem are possible. A common way to
classify RL algorithms is to distinguish them in methods based on the estimation of value
functions, methods that perform a policy search or hybrid methods named actor-critic.
For a comprehensive overview we refer the reader to the work of
Sutton and Barto
(2018) and Arulkumaran et al. (2017). In this work we focus on A2C (Mnih et al., 2016) as
reinforcement learning algorithm of choice, however our solution can be deployed in a wide
range of RL settings due to its ﬂexibility.
4


---

MimicBot: Combining Imitation and Reinforcement Learning
2.3 Imitation Learning
In the most generic sense, imitation learning agents aim at mimicking the human behavior
on a given task. Given the ability to access a human expert acting in the same environment
as the agent, a number of states s and the corresponding actions ˆa are captured. The agent
is then trained to mimic the performance of the human given the captured pairs. This
learning paradigm is gaining popularity for a number of reasons. It enables to train agents
on complex tasks without requiring expert knowledge on it. Compared to reinforcement
learning, where deﬁning and shaping the reward is extremely important but often diﬃcult
to achieve, imitation learning provides a convenient solution as the reward is deﬁned by the
actions of the human expert. This is relevant in a number of ﬁelds, such as autonomous
driving or robotics (Pomerleau, 1989; Dosovitskiy et al., 2017; Abbeel and Ng, 2005; Duan
et al., 2017; Codevilla et al., 2018; Coates et al., 2008). Moreover, cloud computing made
possible to access an increasingly large corpora of expert data behavior. An example, in
the context of gaming, are the available driving simulators or board game implementations
available. Using such examples to develop AI agents is therefore compelling.
Behavioural Cloning is the simplest approach to imitation learning. The idea behind
this approach is to reduce the deﬁnition of a policy to a supervised training problem. We
deﬁne ˆP = P (s|ˆπ) as the distribution of states s visited by experts, under their expert
policy ˆπ. The aim of Behavioural Cloning is to optimize a policy parameterized by θ, in a
supervised fashion, for the following objective function:
argminθE(s,ˆa)∼ˆP L (ˆa, πθ (s))
(2)
where (s, ˆa) are state-action pairs obtained from the expert distribution ˆπ, L is a loss
function that measure how close the action obtained from the learned policy π on the
current state s matches the action ˆa chosen by the expert. Based on the task at hand,
diﬀerent choice of L and how to capture the action pairs can be made.
The main strength of Behavioural Cloning lays in its simplicity. However, it has some
severe drawbacks, namely the inability to capture drifts in the distributions between the
expert policy ˆπ and the learned policy πθ. This is a common problem, as the learned policy
will often sample states that are sub-optimal which the human expert will avoid. Therefore,
the lack of such states in the training set will hamper the ability to train the agent in a
supervised fashion. More advanced approaches exist in which the drifts between the two
policies is avoided by smart sampling and interaction with the experts. An overview of the
most popular imitation learning approaches is provided by Hussein et al. (2017).
In this work, we demonstrate the potential of using Behavioural Cloning to pre-train a
reinforcement learning policy. Instead of using human experts, we demonstrate that having
access to scripted agents enables to achieve superior performance, without the need to put
in place large scale collection of human games. We also show, that combining Reinforcement
Learning and Behavioural Cloning enables to avoid the so called ”policy collapse” that can
happen when training with a RL solution.
5


---

Pezzotti
Figure 2: Overview of the MimicBot deep policy network. The spatial decision path pre-
serves spatial correlations in the input (top). Information from the non-spatial
input is translated to the spatial actions through a channel attention mechanism
where a weighting factor is learned.
3. MimicBot: a hybrid model with channel attention
In this section, we present the architecture of the deep policy network of MimicBot. The
network is of low computational complexity, as required by the Bot Bowl competition, and
requires only few milliseconds to be executed on a low-end CPU.
Before we describe the design choice for the bot, let’s introduce the observation space,
as well as the action space for the FFAI environment. The observation space can be divided
in two diﬀerent categories, namely spatial and non-spatial inputs. The spatial input is a
collection of 2D vectors having the shape of the pitch (17x28).
Several channels, more
precisely 43, encode information such as the position of the playing pieces, pieces that can
be activate during the turn, and the availability of certain skills and action types. The non-
spatial input contains 116 values which encode information about the general state of the
game. This can be the current score, the number of re-roll left, modiﬁers to the global state
of the game which may make more diﬃcult to execute certain actions. The combination of
the two inputs give an input space of size 20584.
The action space can also be seen as a combination of spatial and non-spatial actions.
Concerning the spatial actions, which again are 2D vectors of size 17x28, encodes action to
be played on the board. These can represent the movement of a given piece, or the block
action against an enemy piece. The 25 non-spatial actions encodes high-level decisions.
These can be the choice of a given dice roll, or the decision to use a re-roll.
6


---

MimicBot: Combining Imitation and Reinforcement Learning
The total amount of actions available is 8117. However, for a given state, only a limited
number of actions is available due to the situation on the board. In MimicBot, we remove
impossible actions by setting the network activation to −∞, resulting to a zero probability
of being selected after a soft-max operation is applied (see Kanervisto et al. (2020) for other
action space shaping strategies).
Figure 2 presents the architecture of the MimicBot policy network. In the next section
we present how the spatial information is processed through the network.
Section 3.2
describes how the non-spatial information is processed through the network and used to
inﬂuence the computations in the spatial channels. Finally, Section 3.3 presents how the
bot behavior can be overridden in order to impose some scripted behaviour.
3.1 Spatial actions
In previous work, the spatial observations were processed by convolutions, while the non-
spatial input was processed by fully connected layers. The two inputs where then combined
by ﬂattening the convolutions and by concatenating the result with the output of the fully
connected layer. To reach the ﬁnal action space of 8117 actions, the concatenated result
was then processed by a number of fully connected layers.
In MimicBot, we observe that the design above destroys a relevant inductive bias in
the network, more speciﬁcally the spatial correlations in the input. This results from the
fact that the spatial channels are ﬂattened and processed by the fully-connected layers
that do not enforce a preservation of such precious information. We therefore propose to
use a convolutional approach, while we still inject global information from the non-spatial
observation using the channel attention mechanism as presented in the next section. At
the top of Figure 2, the processing block of our network is presented. The input is initially
processed by Cinit, which increase the number of channels to 128. Four residual blocks (He
et al., 2016) then sequentially process the data. Each block contains three convolutions
and 3 leaky-ReLu. Before further processing is executed, the spatial input is concatenated
to the output of the last residual block to retain it in the ﬁnal decision making steps.
This information is further processed by three convolutions with channel attention, which
are described in the next section. The output of the last convolution with attention is of
shape 17x17x28, corresponding to the 17 spatial actions. This tensor is then ﬂattened and
concatenated with the computed non-spatial actions. Note that the inductive bias on the
shape of the spatial input is preserved throughout the decision process.
3.2 Non-spatial actions and channel attention
The bottom side of Figure 2 presents how the non-spatial input is processed, and how the
non-spatial actions are evaluated. Starting from the non-spatial input, four linear layers
followed by leaky ReLu produce 1024 neurons. Then, the output of the residual blocks,
used in the spatial-channels, is ﬂattened and concatenated with output of the last linear
layer. This enables to include spatial information in the resulting latent space, which is
produced by another four fully connected layers and consisting of 1024 neurons. This latent
space is then used for several purposes. First, a linear layer uses the latent space to predict
the value of the current state. This is the so called Critic in the A2C model. Then, another
7


---

Pezzotti
linear layer reduces the 1024 neural activations to the 25 available non-spatial actions which
compose the ﬁnal activation space.
Finally the latent space is used to control the so called channel attention mechanism,
which is inspired by the attention used in NLP and vision models such as transform-
ers (Vaswani et al., 2017; Devlin et al., 2018; Han et al., 2020). The latent space is converted
to a multiplicative eﬀect on the output of the individual channels. This approach allows to
inject global information derived from the latent space, into the bias-preserving convolu-
tional blocks. Intuitively, it allows to reduce the importance of given spatial actions based
on the global context.
3.3 Scripted actions
Although there are 8117 possible actions in the game, in some context, the decisions to be
taken are straightforward. To this end, it is better to script the behaviour rather than let
the bot to predict an action. As an example, during a block roll, i.e., the attack performed
against an enemy piece, the result to be chosen is often clear (always put the enemy to the
ground while not incurring in a turnover). At the same time, removing actions from those
available, allows to inﬂuence the behaviour of the bot, e.g., by focusing on safer plays or to
encode some desired behaviour. This design choice is known as action-space shaping (Kan-
ervisto et al., 2020) and it is widespread in reinforcement learning bots deployed in gaming
environments.
In MimicBot, we use several strategies to shape the action space. For decisions which are
straightforward to take, such as which die to chose in a block roll, the policy network is not
executed and a scripted routine is used instead. Similarly, the bot will automatically chose
to use a re-roll if, in not doing so, it will cause a turnover, i.e. the loss of the entire turn.
Other activities are automatically scripted for convenience and to accelerate the training of
the policy network, e.g., the placing of the ball during kick-oﬀ.
A diﬀerent approach in shaping the action space, is to make certain actions not available
to the policy network even though they are legal from a ruleset standpoint. Removing the
actions from the action space is performed similarly to the removal of invalid actions, i.e., by
setting the corresponding neuron activation to −∞before the probability of being chosen
is obtained through a soft-max. With this approach, we can encode diﬀerent behaviours.
For example, our submitted bot to Bot Bowl III, does not allow risky blocks to happen, i.e.,
by removing them from the available actions when the probability of a turnover is higher
than 70% without using a re-roll. Another scripted behaviour, is for the ball-carrier, i.e.
the piece that has the ball and can score, to be the last to perform a block action. This
is implemented by removing all blocks actions for the ball carrier only if other pieces can
perform a block action. Note that this approach can be implemented and used both during
inference and during training. This allows for the training of bots that can be optimized
around a scripted behaviour like the one described above.
4. Training
In this section, we describe how MimicBot is trained. With a randomly initialized policy,
the chance of performing meaningful actions is almost nonexistent. To address this issue, a
curriculum learning approach based on PPCG (Justesen et al., 2018) was applied to FFAI,
8


---

MimicBot: Combining Imitation and Reinforcement Learning
0
4,000,000
8,000,000
12,000,000
Step
0.0
0.2
0.4
0.6
0.8
1.0
1.2
Value
Train
Validation
Series
Figure 3: Training of πBC
θ
as a classiﬁcation task. Note that the, despite the poor gener-
alization, it achieves perfect winning rate against a random bot and, although
sub-optimally, it can stand against the scripted bot that learnt to imitate.
but achieved only limited performance against a randomly playing agent. In this work, we
do not employ a curriculum learning strategy but we present an approach based on imitation
learning, and more speciﬁcally on behavioural cloning, which is described in Section 4.1.
However, behavioural cloning (BC) cannot exceed the performance of the agent it is
imitating, in our case the baseline scripted FFAI agent. Using the pre-trained BC agent in
a reinforcement learning setting leads to a policy collapse. We address this issue by using a
hybrid training strategy, which is described in Section 4.2. Finally, we adopt a self-playing
agent with hybrid decision making to achieve to best performance for our bot.
4.1 Imitation learning via behavioural cloning
The ﬁrst stage of training MimicBot is performed using a behavioural cloning strategy, as
presented in Algorithm 1. First we collect a number of state-action pairs from an expert
policy ˆπ, which, in our case, is provided by the scripted bot in the FFAI framework. We
collected 400k state-action pairs (ˆa, s) ∈I, by letting two scripted bots play against each
other for 200 games. The set I was then split into a training set Itrain consisting of 300k
pairs, and a validation set of Ival with 100k pairs.
A deep policy network πBC
θ
, as presented in Figure 2, was then trained by treating
the action selection as a classiﬁcation problem.
We train πBC
θ
using the negative log-
likelihood over the 8117 labels that correspond to the available actions. Note that, despite
the large number of available labels, since we apply the action-space shaping as presented
in Section 3.3, eﬀectively only a limited number of action in the order of few dozens are
to be chosen for any given state. The network is optimized using the RAdam optimizer
(Liu et al., 2020), a learning-rate of 0.0001, a batch size of 4 and for 30 epochs. The best
performance on the validation set is obtained after 12 epochs, as shown in Figure 3. No
hyperparameter tuning was performed at this stage.
9


---

Pezzotti
The model was trained on an RTX 1080 for ≈48 hours, requiring only 300MB of GPU
memory, and reaching peak classiﬁcation performance after less than a day. Notably, the
model trained in this way achieves perfect results against a randomly playing agent, as it is
presented in Section 5.1, beating the RL agent trained with a curriculum learning approach2.
However, as expected it cannot beat the scripted agent from which I was sampled, this is
not surprising as πBC
θ
only approximates ˆa and does nothing to improve over it.
Algorithm 1 Behavioural cloning for training MimicBot
// Use behavioural cloning to obtain πBC
θ
Given a scripted or human agent ˆπ
Initialize the imitation buﬀer I = []
while |I| < Imax do
while initialize the environment E with two agents ˆpi do
ˆa = ˆπ (s)
add (ˆa, s) in the buﬀer I
end
end
Split I into Itrain and Ival
// Optimize the policy network θBC, with L being the negative log likelihood, and the actions
selection is treated as a classiﬁcation task
while PIval
k
L
 ˆak, πBC
θ
(sk)

decreases do
θBC := θBC −η∇L
 ˆai, πBC
θ
(si)

with (ˆai, si) ∈Itrain
end
4.2 Reinforcement Learning with imitation
To perform better than the scripted baseline, we need to move beyond the performance
achieved through behavioural cloning.
We propose to start from the pretrained policy
network πBC
θ
, and optimize the policy using reinforcement learning, while avoiding a policy
collapse using the behavioural cloning objective as presented in the section above. The
resulting policy πMB
θ
does not only outperforms the scripted agent, but it can be further
improved by using a self-playing mechanism. In this work we play against the scripted bot
and we adopt A2C (Mnih et al., 2016) as RL algorithm, however, our solution works with
other and more advanced algorithms such as TRPO (Schulman et al., 2015), PPO (Schulman
et al., 2017) and several others (Andrychowicz et al., 2020).
The policy network πBC
θ
trained with BC cannot approximate the value function needed
in an RL setting, more speciﬁcally in an actor-critic solution. During the ﬁrst training
iterations using A2C, we expect to see the policy learning such value function. However,
the quality of the predicted actions is not constrained in any way, being it derived from
the critic component, i.e., the approximated value. This leads to a policy collapse, as the
network is not able to retain the learned behaviour for the actor. This is a specif case of
the catastrophic forgetting (McCloskey and Cohen, 1989) that aﬀects neural networks in
sequential learning tasks. Figure 4 show the training curves using A2C starting from the
2. See https://njustesen.github.io/ﬀai/bot-bowl-ii
10


---

MimicBot: Combining Imitation and Reinforcement Learning
0
1,000,000
2,000,000
3,000,000
Step
−8
−7
−6
−5
−4
−3
−2
−1
0
Reward
0
1,000,000
2,000,000
3,000,000
Step
0.00
0.05
0.10
0.15
0.20
0.25
0.30
0.35
0.40
0.45
0.50
0.55
Win Rate
0
1,000,000
2,000,000
3,000,000
Step
0.0
0.5
1.0
1.5
2.0
2.5
3.0
3.5
4.0
4.5
Touchdown per Episode
MimicBot
Scripted
Series
Figure 4: Example of a policy collapse for a model trained with A2C and the pre-trained
policy πBC
θ
.
pretrained policy. It can be seen, that, although initially the bot is performing well, it soon
collapse to a bot that can neither win nor score.
We propose a simple and eﬀective way to retain what learned by πBC
θ
, by mixing the
RL objective with the BC objective as presented in Section 4.1. Our algorithm works as
follows. We execute the RL algorithm, A2C in this case, and computing the corresponding
updates to the parameter θ. We then optimize θ in the very same way as for the behavioural
cloning training for a number of iterations. In this way, πMB
θ
learns to approximate the
value function using A2C, while BC is used to correct and retain the learned behaviour by
the critic.
Algorithm 2 RL training with BC correction
// Compute πMB
θ
starting from the pretrained policy πBC
θ
πMB
θ
⇐πBC
θ
while RL learner updates θ do
execute CRL updates of θ as prescribed by the algorithm of choice
execute CBC updates of θ using Itrain
end
In practice, both the updates for A2C and BC are computed with RAdam and a batch
size of 5. Two hyper-parameters, CBC, CRL, represent how many gradient updates are
performed with a method over the other control how dominating is one update over the
other. The simple strategy as presented in Algorithm 2, can be implemented in the trainer
functions, also for distributed environments such as SEED RL (Andrychowicz et al., 2020).
At the beginning of the training of the policy πMB
θ
, they are equal, meaning that the
two methods have the same importance over the learned policy. In our case we, we set
CBC = CRL = 40, such that, with a batch size of 5, 200 state-action pairs are used for
each method. Changing the two hyper-parameters allows for controlling how much the bot
sticks to the BC policy and how much it drifts away towards the behaviour purely learned
using A2C. After 12M of steps executed using A2C, we set CBC = 0, meaning that no BC
iterations are performed.
11


---

Pezzotti
0
4,000,000
8,000,000
12,000,000
Step
−8
−6
−4
−2
0
2
4
Reward
0
4,000,000
8,000,000
12,000,000
Step
0.0
0.1
0.2
0.3
0.4
0.5
0.6
0.7
0.8
Win Rate
0
4,000,000
8,000,000
12,000,000
Step
0.0
0.2
0.4
0.6
0.8
1.0
1.2
1.4
Touchdown per Episode
MimicBot
Scripted
Series
Figure 5: Training of πMB
θ
, with CRL = 40 and CBC = 40 .
0
1,000,000
2,000,000
3,000,000
4,000,000
Step
−14
−12
−10
−8
−6
−4
−2
0
2
4
6
8
10
Reward
0
1,000,000
2,000,000
3,000,000
4,000,000
Step
0.0
0.1
0.2
0.3
0.4
0.5
0.6
0.7
0.8
Win Rate
0
1,000,000
2,000,000
3,000,000
4,000,000
Step
0.0
0.2
0.4
0.6
0.8
1.0
1.2
Touchdown per Episode
MimicBot
Scripted
Series
Figure 6: Training of πMB
θ
, with CRL = 40 and CBC = 0 .
Figure 5 shows the training curves for MimicBot when A2C is combined with BC.
It can be seen that, compared to Figure 4, the bot retains the initial performance and
actually improves the winning rate over time. After 12M game steps, we remove the BC
correction making the policy free to deviate from the behaviour which was constrained by
the scripted bot.
Figure 6 show the resulting curves, where we can see that the agent
consistently outperforms the scripted bot. Note that the only hyper-parameter exploration
we performed was on the learning rate for the updates with A2C, where we tried to set the
learning rate to 10−6, 5 × 10−6, 10−6, with 5 × 10−6 providing the best performance.
Finally, to further reﬁne the policy we train MimicBot using a self-playing strategy for
a limited number of game states. More precisely, we let the agent play against 10 enemies
- 8 of them adopt the policy πMB
θ
, while 2 still play against the scripted bot. The policy
πMB
θ
is updated for the enemies every 500 game states, and we train for 1.5M states. In
the next section, results of our model are presented.
5. Results
We test several stages of MimicBot against each other and against the random baseline
and the scripted bot which simulates a novice human player of Blood Bowl. Note that, the
best machine learning bot playing FFAI, could not achieve perfect performance against a
randomly playing agent, while could not win a single game against the scripted bot3. For
this reason, testing against the scripted bot allow to verify if state-of-the-art performance
is achieved.
3. See the results of the Bot Bowl II competion at https://njustesen.github.io/ﬀai/bot-bowl-ii and the
description of the bot at https://github.com/mrbermell/ﬀai/tree/GbgBot-master
12


---

MimicBot: Combining Imitation and Reinforcement Learning
5.1 Performance analysis
Table 1 presents how many of 300 games are won, drawn or lost, for all the diﬀerent combi-
nations of bots. The bots are Random, which randomly selects a valid action, Scripted
which is based on domain knowledge and simulate a novice human player, BC, which is
trained using behavioural cloning as in Section 4.1, MimicBot, which is trained using A2C
and the hybrid training as presented in Section 4.2, MB Self-Play, which extends the
previous bot using self play. Finally, the self-playing bot is extend with Hybrid strategies,
Basic and Advanced, where scripted actions are selected as described in Section 3.3.
Win/Draw/Loss
Random
Scripted
BC
MimicBot
MB Self-Play
Hybrid Basic
Hybrid Adv.
Random
0/300/0
0/0/300
0/0/300
0/0/300
0/0/300
0/0/300
0/0/300
Scripted
300/0/0
69/119/112
140/99/61
98/101/101
82/102/116
45/74/181
35/77/188
BC
300/0/0
61/99/140
102/96/102
51/75/174
21/66/213
12/28/260
14/32/254
MimicBot
300/0/0
114/97/89
174/75/51
104/106/90
73/90/137
37/76/187
48/83/169
MB Self-Play
299/1/0
126/97/77
213/66/21
137/90/73
113/86/101
55/90/155
64/77/159
Hybrid Basic
300/0/0
181/74/45
260/28/12
187/76/37
155/90/55
108/89/103
104/90/106
Hybrid Adv.
300/0/0
188/77/35
254/32/14
169/83/48
159/77/64
106/90/104
116/96/88
Table 1:
Results for diﬀerent bots playing in 300 games.
First, we observe that the games on the diagonal of the table present quite some vari-
ance, showing the inﬂuence of the stochastic element that is intrinsic in the game. All bots
achieve perfect performance against the randomly playing bot, with the exception of 1 game
that is lost by the self-playing MimicBot. Notably, the BC bot, performs perfectly against
the random agent, in stark contrast with previously developed solutions that achieves lim-
ited performance and requires many days of training. The BC bot, although it can win
many games against the scripted agent that is trained to replicate, it cannot beat it con-
sistently. However, after it is trained using the hybrid strategy as presented in Section 4.2,
it consistently beats it and even more so when the self-playing strategy is used. The best
results are obtained when the self-playing bot, is enriched with the hybrid decision making
as described in Section 3.3. The advanced bot, wins 62% of the game, while it loses only
11% against the scripted agent. These results are corroborated by the touchdowns scored
and suﬀered as presented in Table 2. Moreover, note that for the bots presented here, only
limited hyper-parameter tuning and training epochs were performed and we expect that
better performance can be achieve when the training is scaled up substantially.
TD Scored/ TD Suﬀered
Random
Scripted
BC
MimicBot
MB Self-Play
Hybrid Basic
Hybrid Adv.
Random
0/0
0/3.95
0/3.27
0/3.15
0/3.18
0/3.92
0/3.96
Scripted
3.95/0
0.53/0.75
0.89/0.48
0.72/0.70
0.73/0.86
0.47/1.22
0.45/1.31
BC
3.27/0
0.48/0.89
0.68/0.68
0.41/1.02
0.28/1.27
0.13/1.65
0.19/1.69
MimicBot
3.15/0
0.78/0.71
1.02/0.40
0.65/0.60
0.59/0.92
0.38/1.25
0.39/1.07
MB Self-Play
3.18/0
0.96/0.73
1.27/0.28
0.92/0.59
0.79/0.75
0.54/1.15
0.57/1.13
Hybrid Basic
3.92/0
1.22/0.47
1.65/0.13
1.25/0.38
1.15/0.54
0.86/0.81
0.74/0.78
Hybrid Adv.
3.96/0
1.31/0.45
1.69/0.19
1.07/0.39
1.13/0.57
0.78/0.74
0.83/0.72
Table 2:
Number of touchdowns scored by the two bots in the games of Table 1
13


---

Pezzotti
5.2 Model analysis
To validate our hypothesis, we conduct an analysis through dimensionality reduction of
the latent space of our deep policy network. This is a common approach to better un-
derstand how diﬀerent game states are perceived by the agent and how they relate to the
estimated value function (Mnih et al., 2015; Pezzotti et al., 2017). Figure 7, presents tSNE
embeddings (Van der Maaten and Hinton, 2008) computed with the Approximated-tSNE
method (Pezzotti et al., 2016b), of the game states obtained by letting diﬀerent bots playing
against the scripted agent for 20 games.
The ﬁrst row present the embedding, where each game state s is represented as a point
and color coded according to the predicted value, while the second row shows the action
type that the agent decided to perform. The remaining rows, shows speciﬁc types of actions
and their placement in the embedding. Note that, if two states are close in the embedding,
they are perceived as similar by the policy network and the selected action will also be
similar.
Some interesting insights are immediately visible.
The BC agent, does not learn a
meaningful value function, as expected as not explicitly modeled in the training. Moreover,
it perceives diﬀerent types of actions in its latent space. For example, the Block action, in
blue, is clearly separated by the Move action in purple. This fact demonstrated that the
agent is not able to distinguish favorable board positions, while it rather remembers states
that are then mapped to the action labels.
For the MimicBot embeddings, the results are drastically diﬀerent. The model learnt
to estimate the value function, identifying high value states, where a touchdown is about
to be scored, from low ones. Notably, the action types are now distributed along the data
manifold, showing that the agent is self-organizing along the notion of value in the game.
Note that, for the hybrid model with advanced scripted actions, no Defender Down action
is present. This is caused by the fact that this speciﬁc action is scripted, and does not
require an execution of the policy. This in turn makes the decision space smaller, and the
model more eﬃcient.
Another relevant insight is given by the Start Handoﬀand Start Pass actions.
An
Handoﬀis a rather safe action, in which a piece with the ball passes it to another piece,
which can then move much further. In this case the pieces, have to be close on the board
and only one handoﬀcan be performed in a turn. A slightly more risky action is a pass,
which works similarly to the handoﬀ, but he ball can be passed even if the two pieces are
not close on the board. The distance between the pieces decides the diﬃculty of the roll.
We can observe that the BC only performs a limited number of handoﬀs. This shows a lack
of understanding of the importance of the move, which is then recovered by the MimicBot
agents. More interestingly, the self-playing and hybrid bots learned to make use of the pass
action. This is quite interesting, as the scripted bot did not play any pass action. This
shows that the agent found a strategy that was not coded in the original bot, demonstrating
the ability to explore the state-action space despite the imitation learning approach.
Finally, the last column show the model trained with A2C after a BC pre-training. We
see that the model is actually better organizing the latent space, similarly to what is seen
in the MimicBot embeddings. However, the value function is collapsed to 0, and the agent
cannot properly organize the actions according to the notion of value as seen in Figure 4.
14


---

MimicBot: Combining Imitation and Reinforcement Learning
Behavioural Cloning
MimicBot
MB Self-Play
MB Hybrid Advanced
Collapsed Policy
Value
Actions
Block
Move
Defender Down
Start Handoff
Start Pass
Figure 7: Analysis of the latent space for 5 of the bots presented in Section 5.1. Each point
represents a game state obtained by playing against the scripted bot 20 times. A
detailed description is available in Section 5.2.
15


---

Pezzotti
6. Discussion
MimicBot achieves state-of-the-art performance on FFAI thanks to several innovations.
First, inspired by recent work on Geometric Deep-Learning (Bronstein et al., 2021), we
observe that the game is characterized by local equivariances and global invariants. An
example of equivariance is the block action and how the local support from friendly and
enemy pieces is given. We designed the policy network to support this eﬀectively, by making
use of a speciﬁc spatial processing path, which is then controlled by a channel attention
mechanism. Additional future work may comprise the addition of equivariant convolutions
in order to fully leverage local symmetries (Romero et al., 2020). The engineering of new
agents for given environments can greatly beneﬁt from the understanding of such symme-
tries, which can then leveraged in the architecture design. Such design decisions are at the
core of several award winning agents (Berner et al., 2019; Vinyals et al., 2017).
Another research direction that we integrated in MimicBot concerns hybrid deep learn-
ing models. Such models integrate strong inductive biases to boost performance of deep
learning solutions, examples of which can be found in several ﬁelds, from computer vision
to healthcare (Ardabili et al., 2019; Yang and Sun, 2018; Pezzotti et al., 2020). Note that
the hybrid agent is implemented by overriding the decisions that would be made under
the current policy.
We expect that, when the hybrid decisions are implemented during
training, a better performing can be obtained as the agent during training will have better
performance and no distribution shift will be present during inference.
Besides the agent design, our main contribution has to do with the combination of be-
havioural cloning and reinforcement learning. We demonstrate that behavioural cloning,
with its simplicity, is a valid choice to improve the training of a reinforcement learning
agent. First, we showed that it acts as a powerful way to pre-train the agents. To this end,
if scripted game engines are available, it is beneﬁcial from a sample eﬃciency perspective to
pre-train the agent with behavioural cloning. We also showed, that behavioural cloning is
not suﬃcient to eﬀectively pre-train the RL agent, but it has to be deployed together with
ways to avoid policy collapse. We present a simple and eﬀective solution and we demon-
strated it on our game. Note that this is easily integrated in most RL algorithms, including
highly parallelizable training approaches. We also demonstrated that this approach allows
to train well performing agents under resource constrains, in contrast to the trend in the
ﬁeld to favour high distribution to scale up the training.
At the same time, we did not analyze the impact of our approach w.r.t. the exploration
and exploitation trade-oﬀ. For example, it is unclear at this stage, how diﬀerent the learnt
policy is from the initial scripted agent. Some diﬀerences however are visible, as demon-
strated in Section 5.2, where we see that the agent consistently selects an action that was
not performed by the scripted agent. For example, MimicBot learns to defend the ﬁeld by
keeping piece not directly engaged with the enemy and by stacking tackle zones so that
enemy pieces cannot reach the touchdown zone. This is a behaviour that was not present
in the original bot, but we cannot conclude that all the optimal states can be reached. To
further understand the agent, we want to extend the analysis presented in Section 5.2, with
more states and hierarchical embedding representations (Pezzotti et al., 2016a).
Another practical advantage of our solution is that allows for eﬃcient experimentation
on reward shaping. During the development of an agent, the designer can deﬁne a shaped
16


---

MimicBot: Combining Imitation and Reinforcement Learning
reward such that the goals in the environment are more easily satisﬁed. However, reward
shaping, is a trial-and-error iterative process (Ng et al., 1999). When the shape of the
reward is changed, say to remove shaped rewards that are introduced just to accelerate the
learning, the value function is changed and the policy risk to collapse. By adopting our
hybrid BC-RL training policy, one can avoid such collapse by training an agent with BC,
and ’protecting’ the old policy while the new value function is learned. This is a practical
and easy to implement approach that allow for faster design iterations. Although we believe
that this holds true for several environments, this has to be tested on a diverse range of
cases and policies.
7. Conclusions and Future Work
In this work we achieve state-of-the-art results using a machine learning model in the FFAI
framework. This is demonstrated by the victory of MimicBot in Bot Bowl III, both in
the tournament and by being the recipient of the award for the most innovative machine
learning bot. Key to our performance, is a policy network that is designed to make use of
symmetries in the game and imposes strong inductive-biases in the computations. However,
the design of the network alone is not suﬃcient. Given the complexity and randomness in
the game, reinforcement learning (RL) agents are extremely sample ineﬃcient, even when a
curriculum learning approach is adopted. We propose to adopt a behavioural cloning (BC)
training as a classiﬁcation task. We then propose a hybrid imitation and reinforcement
learning setting to avoid policy collapse. In the future, we want to investigate how BC
in FFAI can beneﬁt from having access to human played games 4, and how longer and
more distributed training can improve the performance of MimicBot. Moreover, we want
to explore how our solution is beneﬁcial in diﬀerent environments and for diﬀerent RL
algorithms.
Acknowledgments
Thanks to Niels Justesen and Mattias Bermell Rudfeldt for the discussions and Niels Juste-
sen and the other FFAI creators for the support in the creation of MimicBot.
References
Pieter Abbeel and Andrew Y Ng. Exploration and apprenticeship learning in reinforcement
learning. In Proceedings of the 22nd international conference on Machine learning, pages
1–8, 2005.
Marcin Andrychowicz, Anton Raichuk, Piotr Sta´nczyk, Manu Orsini, Sertan Girgin,
Raphael Marinier, L´eonard Hussenot, Matthieu Geist, Olivier Pietquin, Marcin Michal-
ski, et al. What matters in on-policy reinforcement learning? a large-scale empirical
study. arXiv preprint arXiv:2006.05990, 2020.
4. See for example https://en.wikipedia.org/wiki/Blood Bowl 2
17


---

Pezzotti
Sina Ardabili, Amir Mosavi, and Annam´aria R V´arkonyi-K´oczy.
Advances in machine
learning modeling reviewing hybrid and ensemble methods. In International Conference
on Global Research and Education, pages 215–227. Springer, 2019.
Kai Arulkumaran, Marc Peter Deisenroth, Miles Brundage, and Anil Anthony Bharath.
Deep reinforcement learning: A brief survey. IEEE Signal Processing Magazine, 34(6):
26–38, 2017.
Yoshua Bengio, J´erˆome Louradour, Ronan Collobert, and Jason Weston. Curriculum learn-
ing.
In Proceedings of the 26th annual international conference on machine learning,
pages 41–48, 2009.
Christopher Berner, Greg Brockman, Brooke Chan, Vicki Cheung, Przemys law Debiak,
Christy Dennison, David Farhi, Quirin Fischer, Shariq Hashme, Chris Hesse, et al. Dota
2 with large scale deep reinforcement learning. arXiv preprint arXiv:1912.06680, 2019.
Michael M Bronstein, Joan Bruna, Taco Cohen, and Petar Veliˇckovi´c.
Geometric deep
learning: Grids, groups, graphs, geodesics, and gauges. arXiv preprint arXiv:2104.13478,
2021.
Adam Coates, Pieter Abbeel, and Andrew Y Ng. Learning for control from multiple demon-
strations. In Proceedings of the 25th international conference on Machine learning, pages
144–151, 2008.
Felipe Codevilla, Matthias M¨uller, Antonio L´opez, Vladlen Koltun, and Alexey Dosovit-
skiy. End-to-end driving via conditional imitation learning. In 2018 IEEE International
Conference on Robotics and Automation (ICRA), pages 4693–4700. IEEE, 2018.
Jacob Devlin, Ming-Wei Chang, Kenton Lee, and Kristina Toutanova.
Bert:
Pre-
training of deep bidirectional transformers for language understanding. arXiv preprint
arXiv:1810.04805, 2018.
Alexey Dosovitskiy, German Ros, Felipe Codevilla, Antonio Lopez, and Vladlen Koltun.
Carla: An open urban driving simulator. In Conference on robot learning, pages 1–16.
PMLR, 2017.
Yan Duan, Marcin Andrychowicz, Bradly C Stadie, Jonathan Ho, Jonas Schneider, Ilya
Sutskever, Pieter Abbeel, and Wojciech Zaremba. One-shot imitation learning. arXiv
preprint arXiv:1703.07326, 2017.
Kai Han, Yunhe Wang, Hanting Chen, Xinghao Chen, Jianyuan Guo, Zhenhua Liu, Yehui
Tang, An Xiao, Chunjing Xu, Yixing Xu, et al. A survey on visual transformer. arXiv
preprint arXiv:2012.12556, 2020.
Kaiming He, Xiangyu Zhang, Shaoqing Ren, and Jian Sun.
Deep residual learning for
image recognition. In Proceedings of the IEEE conference on computer vision and pattern
recognition, pages 770–778, 2016.
18


---

MimicBot: Combining Imitation and Reinforcement Learning
Ahmed Hussein, Mohamed Medhat Gaber, Eyad Elyan, and Chrisina Jayne.
Imitation
learning: A survey of learning methods. ACM Computing Surveys (CSUR), 50(2):1–35,
2017.
Niels Justesen, Ruben Rodriguez Torrado, Philip Bontrager, Ahmed Khalifa, Julian To-
gelius, and Sebastian Risi. Illuminating generalization in deep reinforcement learning
through procedural level generation. arXiv preprint arXiv:1806.10729, 2018.
Niels Justesen, Lasse Møller Uth, Christopher Jakobsen, Peter David Moore, Julian To-
gelius, and Sebastian Risi. Blood bowl: A new board game challenge and competition
for ai. In 2019 IEEE Conference on Games (CoG), pages 1–8. IEEE, 2019.
Anssi Kanervisto, Christian Scheller, and Ville Hautam¨aki. Action space shaping in deep
reinforcement learning.
In 2020 IEEE Conference on Games (CoG), pages 479–486.
IEEE, 2020.
Liyuan Liu, Haoming Jiang, Pengcheng He, Weizhu Chen, Xiaodong Liu, Jianfeng Gao, and
Jiawei Han. On the variance of the adaptive learning rate and beyond. In Proceedings
of the Eighth International Conference on Learning Representations (ICLR 2020), April
2020.
Michael McCloskey and Neal J Cohen. Catastrophic interference in connectionist networks:
The sequential learning problem. In Psychology of learning and motivation, volume 24,
pages 109–165. Elsevier, 1989.
Volodymyr Mnih, Koray Kavukcuoglu, David Silver, Andrei A Rusu, Joel Veness, Marc G
Bellemare, Alex Graves, Martin Riedmiller, Andreas K Fidjeland, Georg Ostrovski, et al.
Human-level control through deep reinforcement learning. nature, 518(7540):529–533,
2015.
Volodymyr Mnih, Adria Puigdomenech Badia, Mehdi Mirza, Alex Graves, Timothy Lill-
icrap, Tim Harley, David Silver, and Koray Kavukcuoglu. Asynchronous methods for
deep reinforcement learning.
In International conference on machine learning, pages
1928–1937. PMLR, 2016.
Andrew Y Ng, Daishi Harada, and Stuart Russell. Policy invariance under reward transfor-
mations: Theory and application to reward shaping. In Icml, volume 99, pages 278–287,
1999.
Nicola Pezzotti, Thomas H¨ollt, B Lelieveldt, Elmar Eisemann, and Anna Vilanova. Hierar-
chical stochastic neighbor embedding. In Computer Graphics Forum, volume 35, pages
21–30. Wiley Online Library, 2016a.
Nicola Pezzotti, Boudewijn PF Lelieveldt, Laurens Van Der Maaten, Thomas H¨ollt, Elmar
Eisemann, and Anna Vilanova. Approximated and user steerable tsne for progressive
visual analytics. IEEE transactions on visualization and computer graphics, 23(7):1739–
1752, 2016b.
19


---

Pezzotti
Nicola Pezzotti, Thomas H¨ollt, Jan Van Gemert, Boudewijn PF Lelieveldt, Elmar Eise-
mann, and Anna Vilanova. Deepeyes: Progressive visual analytics for designing deep
neural networks. IEEE transactions on visualization and computer graphics, 24(1):98–
108, 2017.
Nicola Pezzotti, Sahar Youseﬁ, Mohamed S Elmahdy, Jeroen Hendrikus Fransiscus
Van Gemert, Christophe Schuelke, Mariya Doneva, Tim Nielsen, Sergey Kastryulin,
Boudewijn PF Lelieveldt, Matthias JP Van Osch, et al. An adaptive intelligence algorithm
for undersampled knee mri reconstruction. IEEE Access, 8:204825–204838, 2020.
Dean A Pomerleau. Alvinn: An autonomous land vehicle in a neural network. Technical re-
port, CARNEGIE-MELLON UNIV PITTSBURGH PA ARTIFICIAL INTELLIGENCE
AND PSYCHOLOGY . . . , 1989.
David Romero, Erik Bekkers, Jakub Tomczak, and Mark Hoogendoorn. Attentive group
equivariant convolutional networks. In International Conference on Machine Learning,
pages 8188–8199. PMLR, 2020.
John Schulman, Sergey Levine, Pieter Abbeel, Michael Jordan, and Philipp Moritz. Trust
region policy optimization. In International conference on machine learning, pages 1889–
1897. PMLR, 2015.
John Schulman, Filip Wolski, Prafulla Dhariwal, Alec Radford, and Oleg Klimov. Proximal
policy optimization algorithms. arXiv preprint arXiv:1707.06347, 2017.
David Silver, Julian Schrittwieser, Karen Simonyan, Ioannis Antonoglou, Aja Huang,
Arthur Guez, Thomas Hubert, Lucas Baker, Matthew Lai, Adrian Bolton, et al. Master-
ing the game of go without human knowledge. nature, 550(7676):354–359, 2017.
Richard S Sutton and Andrew G Barto. Reinforcement learning: An introduction. MIT
press, 2018.
Laurens Van der Maaten and Geoﬀrey Hinton. Visualizing data using t-sne. Journal of
machine learning research, 9(11), 2008.
Ashish Vaswani, Noam Shazeer, Niki Parmar, Jakob Uszkoreit, Llion Jones, Aidan N
Gomez,  Lukasz Kaiser, and Illia Polosukhin.
Attention is all you need.
In Advances
in neural information processing systems, pages 5998–6008, 2017.
Oriol Vinyals, Timo Ewalds, Sergey Bartunov, Petko Georgiev, Alexander Sasha Vezhn-
evets, Michelle Yeo, Alireza Makhzani, Heinrich K¨uttler, John Agapiou, Julian Schrit-
twieser, et al. Starcraft ii: A new challenge for reinforcement learning. arXiv preprint
arXiv:1708.04782, 2017.
Dong Yang and Jian Sun. Proximal dehaze-net: A prior learning-based deep network for
single image dehazing. In Proceedings of the European Conference on Computer Vision
(ECCV), pages 702–717, 2018.
20
