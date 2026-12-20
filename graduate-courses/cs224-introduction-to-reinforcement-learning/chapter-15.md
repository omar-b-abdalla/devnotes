---
status: "published"
---

# Chapter 15: Bandits, Tree Search and AlphaGo

## Table of Contents

- [Chapter 15: Bandits, Tree Search and AlphaGo](#chapter-15-bandits-tree-search-and-alphago)
  - [Table of Contents](#table-of-contents)
  - [Objectives](#objectives)
  - [15.1 Why Search at Decision Time](#151-why-search-at-decision-time)
  - [15.2 Two-Player Games](#152-two-player-games)
  - [15.3 Multi-Armed Bandits](#153-multi-armed-bandits)
    - [Why Greedy Fails](#why-greedy-fails)
  - [15.4 Confidence Bounds From Hoeffding's Inequality](#154-confidence-bounds-from-hoeffdings-inequality)
  - [15.5 UCB1: Optimism in the Face of Uncertainty](#155-ucb1-optimism-in-the-face-of-uncertainty)
    - [Worked Example: One UCB Decision](#worked-example-one-ucb-decision)
  - [15.6 Monte Carlo Tree Search](#156-monte-carlo-tree-search)
    - [Rollout Averages Are Not Minimax Values](#rollout-averages-are-not-minimax-values)
    - [One Simulation, Four Phases](#one-simulation-four-phases)
    - [What Each Edge Stores](#what-each-edge-stores)
  - [15.7 UCT: UCB at Every Node](#157-uct-ucb-at-every-node)
    - [Worked Example: Selecting at the Root](#worked-example-selecting-at-the-root)
  - [15.8 AlphaGo](#158-alphago)
  - [15.9 Where It Is Used](#159-where-it-is-used)
  - [Key Takeaways](#key-takeaways)

## Objectives

1. Explain when it pays to spend computation at decision time instead of relying on a learned value.
2. Describe two-player zero-sum games and why self-play is not a fixed MDP.
3. Show that greedy action selection can fail in a bandit, and derive an optimistic confidence bound from Hoeffding's inequality.
4. Apply the UCB1 rule by hand.
5. Describe the four phases of Monte Carlo tree search and the UCT selection rule.
6. Explain how AlphaGo combined MCTS with policy and value networks.

---

## 15.1 Why Search at Decision Time

- In an MDP with an exact $q^\star$, acting optimally needs no search: $\pi^\star(s) \in \arg\max_aq^\star(s,a)$, because $q^\star$ already accounts for optimal future play (Chapter 8).
- In practice learned values are **approximate**. When the current decision matters and we have a simulator, we can **spend computation now**: simulate possible continuations from the current state and pick the move that holds up best.
- **Question**: with a limited budget of simulations, which continuations should we simulate? That is an exploration problem, and its cleanest form is the **bandit**.

---

## 15.2 Two-Player Games

- **Two-player zero-sum game**: one player's gain is the other's loss (chess, Go). Let player B maximize and W minimize the same value.
- **Minimax value**: the best guaranteed outcome against a best-responding opponent,

$$
V^\star(s) = \max_{\pi_B}\ \min_{\pi_W}\ V^{\pi_B,\pi_W}(s).
$$

- **Against a fixed opponent** (one whose policy never changes), the opponent is just part of the environment's randomness, so the problem is an ordinary MDP.
- **In self-play** both sides keep changing, so the environment each one faces is **not a fixed MDP**. A move that beats the current opponent may lose to that opponent's best reply.
- **Search helps** here: looking ahead can expose replies that the current learned policy overlooks. MCTS can be seen as searching, using what has been learned, toward an approximation of minimax play.

---

## 15.3 Multi-Armed Bandits

- **Setting**: $K$ arms (slot machines). Pulling arm $a$ gives a reward in $[0, 1]$, drawn independently from a distribution with **unknown mean** $\mu_a$. Each round, pull one arm and see **only its** reward.
- **No states and no transitions**: this is RL with only the exploration problem left.
- **Goal**: maximize $\mathbb{E}\big[\sum_{t=1}^TR_t\big]$, or equivalently minimize the **regret**

$$
\mathrm{Regret}_T = T\mu^\star - \mathbb{E}\Big[\sum_{t=1}^TR_t\Big], \qquad \mu^\star = \max_a\mu_a.
$$

  Regret is the expected reward lost by not always pulling the best arm.

### Why Greedy Fails

Two arms with Bernoulli rewards (1 with probability $\mu$, else 0): true means $\mu_A = 0.3$, $\mu_B = 0.7$.

1. Pull each once: A happens to give 1, B happens to give 0.
2. **Greedy** picks the higher average from now on: A (estimate 1) over B (estimate 0).
3. A's estimate drifts down toward $0.3$ but stays above 0, while B's estimate stays exactly 0 because B is never pulled again.
4. Greedy plays the worse arm forever: regret grows **linearly** in $T$.

A single unlucky sample of B was never corrected. The cure is to keep some value for **uncertainty**.

---

## 15.4 Confidence Bounds From Hoeffding's Inequality

- **Hoeffding's inequality**: if $R_1, \dots, R_n$ are independent, take values in $[0,1]$ and have mean $\mu$, then their average $\bar R_n$ satisfies, for any $\epsilon > 0$,

$$
P\big\{\mu > \bar R_n + \epsilon\big\} \le e^{-2n\epsilon^2}.
$$

- **Turn it into a confidence bound**: set the right side to a small $\delta$ and solve for $\epsilon$, giving $\epsilon = \sqrt{\ln(1/\delta)/(2n)}$. So, with probability at least $1 - \delta$,

$$
\mu \;\le\; \bar R_n + \sqrt{\frac{\ln(1/\delta)}{2n}}.
$$

  **Estimate + uncertainty bonus.** The bonus shrinks like $1/\sqrt n$ as evidence accumulates.
- **Example**: $n = 100$ pulls, average $\bar R_{100} = 0.4$, $\delta = 0.01$. Bonus $= \sqrt{\ln 100/200} = \sqrt{4.605/200} \approx 0.152$, so with 99% confidence $\mu \le 0.552$.

---

## 15.5 UCB1: Optimism in the Face of Uncertainty

**UCB1** (Auer, Cesa-Bianchi & Fischer, 2002):

1. Pull each arm once.
2. At each later round $t$, pull

$$
A_t \in \arg\max_a\Big[\hat\mu_a + \sqrt{\frac{2\ln t}{S_a}}\Big],
$$

   where $S_a$ is the number of times arm $a$ has been pulled so far and $\hat\mu_a$ is its average reward.

- **Symbols**: $\hat\mu_a$ and $S_a$ are random (they depend on past luck); $t$ is the round number.
- **How the bonus behaves**:
  - it **shrinks** as an arm is pulled ($S_a$ grows), so well-known arms are judged mostly on their average;
  - it **grows slowly** (like $\sqrt{\ln t}$) for arms that are neglected, so no arm is abandoned forever.
- **Optimism in the face of uncertainty**: act as if each arm is as good as it plausibly could be. Either the optimism is justified (you found a good arm) or pulling the arm shrinks its bonus (you learned something). Both are useful.
- **Guarantee** [K]: the regret of UCB1 grows only **logarithmically** in $T$ (each suboptimal arm is pulled $O(\ln T)$ times), compared with linear regret for greedy.

### Worked Example: One UCB Decision

After 100 pulls, at round $t = 101$ (so $\ln 101 \approx 4.615$):

<div align="center">

| arm | pulls $S_a$ | average $\hat\mu_a$ | bonus $\sqrt{2\ln t/S_a}$ | score |
| :--: | :--: | :--: | :--: | :--: |
| A | 70 | 0.60 | 0.363 | 0.963 |
| B | 20 | 0.45 | 0.679 | **1.129** |
| C | 10 | 0.10 | 0.961 | 1.061 |

</div>

UCB pulls **B**, although A has the highest average: B has been tried few enough times that it could plausibly be the best. C's bonus is even bigger, but its average is so low that B still wins.

---

## 15.6 Monte Carlo Tree Search

- A full game tree has about $b^d$ leaves ($b$ = moves per position, $d$ = depth). For Go, $b \approx 250$ and $d \approx 150$, which is hopeless to expand.
- **MCTS** grows a **partial** tree around the current position, spending simulations where they seem most useful. In its basic form it needs **no learned parameters at all**: only a simulator that knows the legal moves and who won.

### Rollout Averages Are Not Minimax Values

A toy game: X moves Left or Right, then O replies, then the game ends. Payoffs to X:

<div align="center">

| X's move | O's possible replies → payoff to X |
| :--: | :-- |
| Left | $+1$, $+1$, $-1$ |
| Right | $0$, $0$ |

</div>

- **Random play** (O replies uniformly): Left averages $1/3$, Right averages $0$. Random rollouts prefer **Left**.
- **Minimax** (O replies well): Left is worth $-1$ (O picks the third reply), Right is worth $0$. The right choice is **Right**.
- Pure random rollouts can be fooled by moves that are good on average but refuted by one strong reply. MCTS fixes this by **growing the tree** where it matters, so that O's choices inside the tree become selective rather than random.

![A small game tree: X chooses Left or Right, then O chooses a reply](figures/toy-game-tree.svg)

*The red branch is the reply that random rollouts mostly miss.*

### One Simulation, Four Phases

1. **Selection**: from the root, follow edges already stored in the tree, choosing at each node by a **tree policy** (UCT, below), until reaching a node with an untried move.
2. **Expansion**: add **one** new child (one new edge) to the tree.
3. **Rollout (simulation)**: from the new node, play to the end of the game with a fast **rollout policy** (random, or a cheap heuristic). Rollout moves are **not** added to the tree.
4. **Backup**: send the result back up the path, updating the statistics of every edge traversed. (This is not neural-network backpropagation.)

Repeat thousands of times, then play a move at the root, usually the **most-visited** child, which is more robust than the highest average.

### What Each Edge Stores

- $N(s,a)$: number of simulations through this edge.
- $W(s,a)$: total payoff from those simulations.
- $Q(s,a) = W(s,a)/N(s,a)$: average payoff.
- $N(s) = \sum_aN(s,a)$: visits to the node.
- **Store payoffs from the point of view of the player to move at $s$**. Then both players simply **maximize** $Q$ at their own nodes. During backup, with final payoff $z_X$ to player X: add $g = z_X$ on edges where X moves and $g = -z_X$ where O moves.

---

## 15.7 UCT: UCB at Every Node

**UCT** (Kocsis & Szepesvári, 2006) treats every tree node as a bandit whose arms are its moves:

$$
a = \arg\max_b\Big[Q(s,b) + c\sqrt{\frac{\ln N(s)}{N(s,b)}}\Big],
$$

with untried moves chosen first.

- $c > 0$ sets the exploration strength: larger $c$ explores more. With rewards in $[0,1]$, $c = \sqrt 2$ matches UCB1.
- **Why it fixes the toy game**: inside L's subtree, O also uses UCT (maximizing its own perspective), so O quickly concentrates on the $-1$ reply. L's average then falls toward $-1$, and the root switches to R. As simulations grow, UCT's values converge to the minimax values.

### Worked Example: Selecting at the Root

After 10 simulations in the toy game, with $c = 1$:

- Left: $N = 6$, $W = 2$, so $Q \approx 0.333$; bonus $\sqrt{\ln 10/6} \approx 0.620$; score $\approx 0.953$.
- Right: $N = 4$, $W = 0$, so $Q = 0$; bonus $\sqrt{\ln 10/4} \approx 0.759$; score $\approx 0.759$.

UCT selects **Left** again. Inside Left, O's statistics will soon favour the $-1$ reply, pulling Left's $Q$ down. After enough simulations Right overtakes it, matching the minimax answer.

---

## 15.8 AlphaGo

**AlphaGo** (Silver et al., 2016) beat European champion Fan Hui (2015) and world-class player Lee Sedol 4–1 (March 2016), a milestone many expected to be a decade away.

Four learned components, combined with MCTS:

1. **Supervised policy network** $p_\sigma(a\mid s)$: a convolutional network trained to predict expert human moves from millions of positions.
2. **RL policy network** $p_\rho$: initialized from $p_\sigma$ and improved by **policy gradient through self-play** (Chapter 12), playing against earlier versions of itself.
3. **Value network** $v_\theta(s)$: trained by regression to predict the winner of self-play games from a position (Chapter 9 ideas, with a deep network).
4. **Fast rollout policy**: a small, cheap model for quick rollouts.

**How they enter the search**:

- **Selection** uses a variant of UCT in which the prior $P(s,a)$ from the policy network scales the exploration bonus. Moves the network likes get explored first:

$$
a = \arg\max_b\Big[Q(s,b) + c\,P(s,b)\,\frac{\sqrt{N(s)}}{1 + N(s,b)}\Big].
$$

- **Leaf evaluation** mixes the value network with a rollout result: $V(\text{leaf}) = (1-\lambda)\,v_\theta(\text{leaf}) + \lambda\,z_{\text{rollout}}$.

**Successors**:

- **AlphaGo Zero** (2017): no human games, one network with both policy and value heads, no rollouts. It learns purely from self-play, with MCTS acting as a policy-improvement operator: the search's visit counts become the training target for the policy head.
- **AlphaZero** (2017–2018): the same algorithm masters chess, shogi and Go.

---

## 15.9 Where It Is Used

- **Bandits**: A/B testing that adapts as results arrive, news and ad recommendation, clinical-trial designs, hyperparameter search.
- **UCB-style optimism**: exploration bonuses in deep RL, and in Bayesian optimization.
- **MCTS**: game engines (Go, chess, general game playing), planning in robotics, and model-based RL agents that plan with learned models (e.g. MuZero).

---

## Key Takeaways

- With approximate values and a simulator, **search at decision time** improves decisions. In self-play the opponent is not fixed, so look ahead.
- **Bandits**: greedy can lock onto a bad arm after one unlucky sample, giving linear regret.
- **Hoeffding**: $\mu \le \bar R_n + \sqrt{\ln(1/\delta)/(2n)}$ with probability $\ge 1 - \delta$.
- **UCB1**: pull $\arg\max_a[\hat\mu_a + \sqrt{2\ln t/S_a}]$. Optimism yields logarithmic regret, and UCB can pick an arm with a lower average.
- **MCTS**: selection → expansion (one node) → rollout (not stored) → backup. Store $N, W, Q$ per edge from the mover's perspective.
- **UCT** = UCB at every node, $Q + c\sqrt{\ln N(s)/N(s,a)}$. Its values converge to minimax.
- **AlphaGo** = MCTS + policy-network priors + value network + rollouts. AlphaGo Zero removes human data and rollouts.
