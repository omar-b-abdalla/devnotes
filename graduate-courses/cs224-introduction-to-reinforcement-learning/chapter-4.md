---
status: "published"
---

# Chapter 4: Finite-Horizon Dynamic Programming

## Table of Contents

- [Chapter 4: Finite-Horizon Dynamic Programming](#chapter-4-finite-horizon-dynamic-programming)
  - [Table of Contents](#table-of-contents)
  - [Objectives](#objectives)
  - [4.1 Why Start With a Finite Number of Steps](#41-why-start-with-a-finite-number-of-steps)
  - [4.2 The One-Step Game](#42-the-one-step-game)
  - [4.3 The Two-Step Game](#43-the-two-step-game)
    - [The Principle of Optimality](#the-principle-of-optimality)
  - [4.4 Backward Induction for $K$ Steps](#44-backward-induction-for-k-steps)
  - [4.5 The Bellman Operator](#45-the-bellman-operator)
  - [4.6 Worked Example: Shortest Path With a Deadline](#46-worked-example-shortest-path-with-a-deadline)
    - [Modelling Tricks](#modelling-tricks)
    - [The Backward Pass](#the-backward-pass)
  - [4.7 Does Randomizing Help?](#47-does-randomizing-help)
  - [4.8 Cost and Where It Is Used](#48-cost-and-where-it-is-used)
  - [Key Takeaways](#key-takeaways)

## Objectives

1. Solve a one-step decision problem with a known model.
2. Reduce a two-step problem to a one-step problem.
3. Run backward induction for $K$ steps and read off an optimal (time-dependent) policy.
4. Define the Bellman operator $T$ and write backward induction as $T^K$.
5. Explain why randomized policies are never better than deterministic ones.

---

## 4.1 Why Start With a Finite Number of Steps

- In this chapter we **know the model**: all $p(s' \mid s, a)$ and $r(s, a)$. The question is purely computational: what is the best policy?
- An infinite future is hard to reason about directly. A game with exactly $K$ steps is easy: the last step has no future at all. So we solve the easy end first and work backwards.
- Chapter 5 shows that the infinite-horizon problem is the limit of these finite ones as $K \to \infty$.

**Setup.** A game lasts $K$ steps, $t = 0, \dots, K-1$. At the end, the final state $S_K$ earns a **terminal reward** $v_{\text{term}}(S_K)$. The total score is

$$
R_0 + \gamma R_1 + \cdots + \gamma^{K-1} R_{K-1} + \gamma^K v_{\text{term}}(S_K).
$$

---

## 4.2 The One-Step Game

- One decision, then the game ends ($K = 1$, $v_{\text{term}} = 0$). In state $s$ you collect $r(s, a)$ and nothing else.
- Best action and best value:

$$
a^\star(s) \in \arg\max_{a} r(s, a), \qquad v^\star(s) = \max_a r(s, a).
$$

- **Symbols**: $\arg\max_a f(a)$ is the **set** of maximizers (there may be ties, hence “$\in$”). $v^\star(s)$ is a number.
- **With a terminal reward**: now an action also decides where you end up, so

$$
v^\star(s) = \max_a \Big[\, r(s, a) + \gamma \sum_{s'} p(s' \mid s, a)\, v_{\text{term}}(s') \Big].
$$

  The expected terminal reward is the "future" of a one-step game.

---

## 4.3 The Two-Step Game

- Two decisions, $A_0$ in $S_0$ and $A_1$ in $S_1$, then the game ends.
- **Key observation**: once you are at time 1 in state $s'$, what remains is a **one-step game** you already know how to solve. Its value is

$$
v_1^\star(s') = \max_{a'} r(s', a').
$$

- So the first decision is a one-step game whose terminal reward is $v_1^\star$:

$$
v_0^\star(s) = \max_a \Big[\, r(s, a) + \gamma \sum_{s'} p(s' \mid s, a)\, v_1^\star(s') \Big].
$$

- **Why this is legitimate**, in words (the full proof conditions on $S_1$ with the tower property and then uses the Markov property, exactly as in Chapter 3):
  1. Whatever you do at time 0, your expected future score from time 1 depends only on $S_1$ and on how you play from then on (Markov property).
  2. For each possible $S_1 = s'$, the best you can do from then on is $v_1^\star(s')$. That choice doesn't constrain the choice at time 0.
  3. So the best total is "best first action, assuming you'll play optimally afterwards".

### The Principle of Optimality

> An optimal policy has the property that, whatever the first state and decision, the remaining decisions are optimal for the state that results.

- This is Bellman's principle (1950s). It lets a $K$-step problem fall apart into $K$ one-step problems.

---

## 4.4 Backward Induction for $K$ Steps

Let $v_k^\star(s)$ be the best expected score from state $s$ **at time $k$** (that is, with $K - k$ steps left).

**Algorithm (backward induction):**

1. **Start at the end**: $v_K^\star(s) = v_{\text{term}}(s)$ for all $s$.
2. **For $k = K-1, K-2, \dots, 0$**, for every state $s$:

$$
v_k^\star(s) = \max_a \Big[\, r(s, a) + \gamma \sum_{s'} p(s' \mid s, a)\, v_{k+1}^\star(s') \Big],
$$

$$
\pi_k^\star(s) \in \arg\max_a \Big[\, r(s, a) + \gamma \sum_{s'} p(s' \mid s, a)\, v_{k+1}^\star(s') \Big].
$$

3. **Return** the values $v_0^\star$ and the policy $(\pi_0^\star, \dots, \pi_{K-1}^\star)$.

- **Symbols**: $k$ is a time index (fixed integer); $v_k^\star$ is a fixed vector; $\pi_k^\star$ is a deterministic rule used only at time $k$.
- **The optimal policy is non-stationary in general**: the best action can depend on how many steps remain. The worked example below shows this.

---

## 4.5 The Bellman Operator

- The update in step 2 takes a whole vector $v_{k+1}$ and returns a whole vector $v_k$. Give that map a name.
- **Bellman (optimality) operator** $T : \mathbb{R}^{|\mathcal{S}|} \to \mathbb{R}^{|\mathcal{S}|}$:

$$
(Tv)(s) = \max_{a} \Big[\, r(s, a) + \gamma \sum_{s'} p(s' \mid s, a)\, v(s') \Big].
$$

- **Symbols**: $v$ is any vector of numbers, one per state (a guess at "values of next states"); $Tv$ is another such vector.
- Backward induction is just "apply $T$ repeatedly":

$$
v_k^\star = T v_{k+1}^\star \quad\Longrightarrow\quad v_0^\star = T^K v_{\text{term}}.
$$

- $T$ is **not linear** because of the $\max$. Chapter 5 studies its properties, and those properties are what make infinite-horizon RL work.

---

## 4.6 Worked Example: Shortest Path With a Deadline

A courier must get from **S** to **E** in a road network. Travel costs (minutes):

<div align="center">

| road | S→A | S→B | A→B | A→C | B→C | B→E | C→E |
| :-- | :--: | :--: | :--: | :--: | :--: | :--: | :--: |
| cost | 2 | 5 | 1 | 6 | 2 | 7 | 1 |

</div>

![Five nodes S, A, B, C, E joined by roads with their costs in minutes](figures/shortest-path-graph.svg)

*The road network. Once at E the courier stays there at no cost.*

Everything is deterministic, and $\gamma = 1$ (a minute is a minute).

### Modelling Tricks

- **Reward = minus cost**: maximizing reward = minimizing travel time.
- **Staying at the goal**: give E a self-loop with reward 0, so arriving early is fine.
- **Must arrive**: terminal reward $v_{\text{term}}(E) = 0$ and $v_{\text{term}}(s) = -\infty$ for every other node. Any plan that isn't at E after $K$ steps scores $-\infty$.

### The Backward Pass

Write $V_j$ for the best score with $j$ steps **remaining** (so $V_j = v^\star_{K-j}$). $V_0$ is the terminal reward.

<div align="center">

| node | $V_0$ | $V_1$ | $V_2$ | $V_3$ | $V_4$ |
| :--: | :--: | :--: | :--: | :--: | :--: |
| E | 0 | 0 | 0 | 0 | 0 |
| C | $-\infty$ | $-1$ | $-1$ | $-1$ | $-1$ |
| B | $-\infty$ | $-7$ | $-3$ | $-3$ | $-3$ |
| A | $-\infty$ | $-\infty$ | $-7$ | $-4$ | $-4$ |
| S | $-\infty$ | $-\infty$ | $-12$ | $-8$ | $-6$ |

</div>

How a few entries are computed:

- $V_2(B) = \max\{-2 + V_1(C),\ -7 + V_1(E)\} = \max\{-3, -7\} = -3$ (go via C).
- $V_2(A) = \max\{-1 + V_1(B),\ -6 + V_1(C)\} = \max\{-8, -7\} = -7$ (**go to C**).
- $V_3(A) = \max\{-1 + V_2(B),\ -6 + V_2(C)\} = \max\{-4, -7\} = -4$ (**go to B**).
- $V_4(S) = \max\{-2 + V_3(A),\ -5 + V_3(B)\} = \max\{-6, -8\} = -6$.

What we learn:

- **With 4 steps** the best route is S→A→B→C→E, 6 minutes.
- **With only 3 steps** the best is $V_3(S) = -8$: S→B→C→E. The deadline changes the answer.
- **The policy depends on time**: at A, go to C if 2 steps remain, go to B if 3 remain. That is the non-stationarity from Section 4.4.
- **With 2 steps** the only feasible plan is S→B→E, 12 minutes. With 1 step, nothing works: $-\infty$.

---

## 4.7 Does Randomizing Help?

- **Question**: could a policy that flips coins ever beat the best deterministic one?
- **One step, intuition**: a randomized policy in state $s$ earns the average $\sum_a \pi(a \mid s)\, Q(a)$, where $Q(a) = r(s, a) + \gamma\sum_{s'}p(s'\mid s,a)\,v_{\text{term}}(s')$. An average of numbers can never exceed their maximum:

$$
\sum_a \pi(a \mid s)\, Q(a) \;\le\; \max_a Q(a), \qquad\text{because } \pi(a\mid s) \ge 0,\ \sum_a \pi(a \mid s) = 1.
$$

  So the deterministic choice "take an argmax" is at least as good.
- **General result**: in a finite-horizon MDP with a known model, for every randomized (even history-dependent) policy there is a deterministic Markov policy that is at least as good from every starting state. The proof applies the same "average $\le$ max" idea stage by stage with backward induction. The full multi-step proof is not written out here.
- The same holds in the infinite-horizon discounted case (Chapter 5).
- **Caution**: this is about *planning with a known model in a single-agent MDP*. Randomness is useful for **exploration** when learning (Chapters 7–8), and essential in **games against an opponent** (rock-paper-scissors), where a predictable policy can be exploited.

---

## 4.8 Cost and Where It Is Used

- **Cost**: each backward step touches every state, every action and every next state: about $|\mathcal{S}|^2 |\mathcal{A}|$ operations, so $K |\mathcal{S}|^2 |\mathcal{A}|$ in total. That is polynomial, a huge saving over checking all $(|\mathcal{A}|^{|\mathcal{S}|})^K$ policies.
- **The catch**: you need the model, and $|\mathcal{S}|$ must be small enough to store a table. Both limits drive the rest of the course.
- **Used in**: shortest paths and routing (Bellman–Ford is backward induction), inventory planning over a season, optimal stopping (when to sell an asset), sequence alignment in bioinformatics, and the Viterbi algorithm in speech recognition.

---

## Key Takeaways

- With a known model, solve the **last step first** and work backwards: backward induction.
- **Principle of optimality**: after the first decision, keep playing optimally from wherever you land.
- One backward step is the **Bellman operator** $T$; $K$ steps give $v_0^\star = T^K v_{\text{term}}$.
- Finite-horizon optimal policies can **depend on time remaining**.
- **Randomizing never helps** when planning in a known MDP: an average never beats the maximum.
