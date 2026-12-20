---
status: "published"
---

# Chapter 5: Bellman Operators, Policy Evaluation and Value Iteration

## Table of Contents

- [Chapter 5: Bellman Operators, Policy Evaluation and Value Iteration](#chapter-5-bellman-operators-policy-evaluation-and-value-iteration)
  - [Table of Contents](#table-of-contents)
  - [Objectives](#objectives)
  - [5.1 The Infinite-Horizon Problem](#51-the-infinite-horizon-problem)
  - [5.2 Two Operators](#52-two-operators)
  - [5.3 Long Finite Games Approximate the Infinite Game](#53-long-finite-games-approximate-the-infinite-game)
  - [5.4 Three Properties of the Operators](#54-three-properties-of-the-operators)
    - [Property 1: Monotonicity](#property-1-monotonicity)
    - [Property 2: Constant Shift](#property-2-constant-shift)
    - [Property 3: Contraction](#property-3-contraction)
  - [5.5 Fixed Points: Existence, Uniqueness, Convergence](#55-fixed-points-existence-uniqueness-convergence)
  - [5.6 The Bellman Equations](#56-the-bellman-equations)
  - [5.7 Greedy Policies and Optimality](#57-greedy-policies-and-optimality)
  - [5.8 Policy Evaluation](#58-policy-evaluation)
    - [Iterative Evaluation](#iterative-evaluation)
    - [Direct Solve and the Neumann Series](#direct-solve-and-the-neumann-series)
  - [5.9 Value Iteration](#59-value-iteration)
    - [When to Stop](#when-to-stop)
    - [Worked Example: The Student MDP](#worked-example-the-student-mdp)
    - [Approximate Value Iteration](#approximate-value-iteration)
  - [5.10 Where It Is Used](#510-where-it-is-used)
  - [Key Takeaways](#key-takeaways)

## Objectives

1. Define $v_\pi$, $v^\star$ and the operators $T_\pi$ and $T$ for the infinite-horizon discounted problem.
2. Prove monotonicity, the constant-shift property and the $\gamma$-contraction property.
3. Use the contraction property to show that Bellman equations have exactly one solution, reached from any start.
4. Evaluate a policy iteratively or by solving a linear system.
5. Run value iteration, decide when to stop, and extract a greedy policy.

---

## 5.1 The Infinite-Horizon Problem

- From now on the game never ends (episodic tasks are covered by absorbing terminal states, Chapter 3).
- **Standing assumptions**: finite $\mathcal{S}$ and $\mathcal{A}$; **bounded rewards** $|R_t| \le M$; discount $0 \le \gamma < 1$. Together they make every return lie in $[-\tfrac{M}{1-\gamma}, \tfrac{M}{1-\gamma}]$.
- **Value of a policy**: $v_\pi(s) = \mathbb{E}_\pi[G_0 \mid S_0 = s]$, as in Chapter 3.
- **Optimal value**: the best value achievable from $s$ by any policy:

$$
v^\star(s) = \sup_\pi v_\pi(s).
$$

- A policy $\pi^\star$ is **optimal** if $v_{\pi^\star}(s) = v^\star(s)$ for **every** state at once. It's not obvious that one policy can be best everywhere simultaneously; Section 5.7 shows it can.

---

## 5.2 Two Operators

Think of a vector $v \in \mathbb{R}^{|\mathcal{S}|}$ as a guess of "how good each state is".

- **Policy operator** (for a fixed policy $\pi$): one step of following $\pi$, then valuing the next state by $v$:

$$
(T_\pi v)(s) = \sum_a \pi(a \mid s)\Big[r(s,a) + \gamma\sum_{s'}p(s' \mid s,a)\,v(s')\Big], \qquad\text{i.e.}\qquad T_\pi v = r_\pi + \gamma P_\pi v.
$$

- **Bellman optimality operator**: one step of the best action, then valuing by $v$:

$$
(Tv)(s) = \max_a\Big[r(s,a) + \gamma\sum_{s'}p(s'\mid s,a)\,v(s')\Big].
$$

- **Symbols**: $v$ is a deterministic vector; $r_\pi$, $P_\pi$ are as in Chapter 3; $e$ will denote the all-ones vector.
- $T_\pi$ is **affine** (a matrix times $v$ plus a constant). $T$ is a maximum of affine maps, so it is **not** affine.
- **Relationship**: for every $\pi$, $T_\pi v \le Tv$ entrywise, since an average over actions never beats the best action.

---

## 5.3 Long Finite Games Approximate the Infinite Game

- **Claim**: for a fixed policy, the value of the $K$-step game (terminal reward 0) is within $\gamma^K \frac{M}{1-\gamma}$ of the infinite-horizon value. The same bound holds between $T^K 0$ and $v^\star$.
- **Why (fixed policy)**: split the return at step $K$:

$$
v_\pi(s) = \underbrace{\mathbb{E}_\pi\Big[\sum_{t=0}^{K-1}\gamma^t R_t \,\Big|\, S_0 = s\Big]}_{=(T_\pi^K 0)(s)} + \mathbb{E}_\pi\Big[\sum_{t=K}^{\infty}\gamma^t R_t \,\Big|\, S_0 = s\Big].
$$

  The tail is at most $\sum_{t \ge K}\gamma^t M = \gamma^K \frac{M}{1-\gamma}$ in absolute value (geometric series).
- **Consequence**: $v_\pi = \lim_{K\to\infty} T_\pi^K 0$ and $v^\star = \lim_{K\to\infty} T^K 0$. So **infinite-horizon RL $\approx$ dynamic programming with a long horizon**, and the error shrinks geometrically.
- *Example*: $\gamma = 0.9$, $M = 1$. To be within $0.01$ you need $0.9^K \cdot 10 \le 0.01$, i.e. $K \ge \ln(1000)/\ln(1/0.9) \approx 66$ steps.

---

## 5.4 Three Properties of the Operators

All three hold for $T$ and for every $T_\pi$. Inequalities between vectors are **entrywise**.

### Property 1: Monotonicity

$$
v \le w \quad\Longrightarrow\quad Tv \le Tw \quad\text{and}\quad T_\pi v \le T_\pi w.
$$

- *Why*: for each $s$ and $a$, $r(s,a) + \gamma\sum_{s'}p(s'\mid s,a)v(s') \le r(s,a) + \gamma\sum_{s'}p(s'\mid s,a)w(s')$, because the weights $\gamma p(s' \mid s, a)$ are nonnegative. Averaging over $a$ (for $T_\pi$) or maximizing over $a$ (for $T$) keeps the inequality.
- *Meaning*: if you think every next state is better, you think every current state is better.

### Property 2: Constant Shift

For any number $c$,

$$
T(v + c\,e) = Tv + \gamma c\,e, \qquad T_\pi(v + c\,e) = T_\pi v + \gamma c\,e.
$$

- *Why*: $\sum_{s'}p(s'\mid s,a)(v(s') + c) = \sum_{s'}p(s'\mid s,a)v(s') + c$, because the probabilities sum to 1. So every bracket increases by $\gamma c$, and so does its max or its average.
- *Meaning*: adding $c$ to every future value adds $\gamma c$ to every present value.

### Property 3: Contraction

Using the max norm $\|x\|_\infty = \max_s |x(s)|$:

$$
\|Tv - Tw\|_\infty \le \gamma\,\|v - w\|_\infty, \qquad \|T_\pi v - T_\pi w\|_\infty \le \gamma\,\|v - w\|_\infty.
$$

- **Proof (the sandwich)**. Let $c = \|v - w\|_\infty$. Then entrywise
  1. $w - c\,e \;\le\; v \;\le\; w + c\,e$ (definition of the max norm).
  2. Apply $T$ and use **monotonicity**: $T(w - c\,e) \le Tv \le T(w + c\,e)$.
  3. Use **constant shift**: $Tw - \gamma c\,e \le Tv \le Tw + \gamma c\,e$.
  4. So every entry of $Tv - Tw$ lies in $[-\gamma c, \gamma c]$, i.e. $\|Tv - Tw\|_\infty \le \gamma c$. $\blacksquare$
- *Meaning*: applying the operator pulls any two guesses at least a factor $\gamma$ closer together.

![Two number lines: two guesses far apart before applying T, closer together after](figures/contraction-lines.svg)

*One state shown. The same shrinking happens in every state at once, which is what the max norm measures.*

---

## 5.5 Fixed Points: Existence, Uniqueness, Convergence

- A **fixed point** of an operator $F$ is a vector $u$ with $Fu = u$.
- **Theorem (Banach, for our setting)**. If $F$ is a $\gamma$-contraction in $\|\cdot\|_\infty$ with $\gamma < 1$, then:
  1. **Uniqueness**: $F$ has at most one fixed point. *Proof*: if $Fu = u$ and $Fu' = u'$, then $\|u - u'\|_\infty = \|Fu - Fu'\|_\infty \le \gamma\|u - u'\|_\infty$, so $(1-\gamma)\|u - u'\|_\infty \le 0$, so $u = u'$.
  2. **Existence and convergence**: starting from **any** $v_0$, the sequence $v_{k+1} = F v_k$ converges to a fixed point $u$, and

$$
\|v_k - u\|_\infty \le \gamma^k\,\|v_0 - u\|_\infty.
$$

  *Proof idea*: successive differences shrink geometrically, $\|v_{k+1} - v_k\| \le \gamma^k\|v_1 - v_0\|$, so the sequence is Cauchy and converges (in $\mathbb{R}^n$ every Cauchy sequence converges); the limit is a fixed point because $F$ is continuous. The rate follows by applying the contraction $k$ times. (Existence can also be shown the way Section 5.3 does, as the limit of longer and longer finite games.)
- **It doesn't matter where you start**: the error shrinks by at least $\gamma$ per step regardless of $v_0$.

---

## 5.6 The Bellman Equations

- **For a fixed policy**: $v_\pi$ is the unique fixed point of $T_\pi$:

$$
v_\pi = T_\pi v_\pi.
$$

  Existence is the Bellman equation of Chapter 3; uniqueness comes from the contraction.
- **For the optimal value** (the **Bellman optimality equation**): $v^\star$ is the unique fixed point of $T$:

$$
v^\star(s) = \max_a\Big[r(s,a) + \gamma\sum_{s'}p(s'\mid s,a)\,v^\star(s')\Big].
$$

  *Why*: by Section 5.3, $v^\star = \lim_K T^K 0$, and the limit of iterating a contraction is its unique fixed point.
- **In words**: optimal value = best (immediate reward + discounted optimal value of the next state).

---

## 5.7 Greedy Policies and Optimality

- A policy $\pi$ is **greedy with respect to $v$** if it picks, in every state, an action that achieves the max in $Tv$:

$$
\pi(s) \in \arg\max_a\Big[r(s,a) + \gamma\sum_{s'}p(s'\mid s,a)\,v(s')\Big] \qquad\Longleftrightarrow\qquad T_\pi v = Tv.
$$

- **Theorem**: a stationary policy $\pi$ is optimal **if and only if** $T_\pi v^\star = T v^\star$, i.e. $\pi$ is greedy with respect to $v^\star$.
  - ($\Leftarrow$) If $T_\pi v^\star = Tv^\star = v^\star$, then $v^\star$ is a fixed point of $T_\pi$. The unique fixed point of $T_\pi$ is $v_\pi$, so $v_\pi = v^\star$.
  - ($\Rightarrow$) If $v_\pi = v^\star$, then $T_\pi v^\star = T_\pi v_\pi = v_\pi = v^\star = Tv^\star$.
- **Consequences**:
  - An optimal policy **exists**, is **stationary** and **deterministic**: take any argmax in each state.
  - **Randomizing cannot help**: no policy, randomized or not, beats $v^\star$, and a deterministic greedy policy already achieves it.
  - **Once you know $v^\star$, acting optimally is a one-step look-ahead.**
- **Caution**: greedy with respect to $v^\star$ is optimal; greedy with respect to an *approximation* of $v^\star$ is only approximately optimal.

---

## 5.8 Policy Evaluation

**Task**: given $\pi$ and the model, compute $v_\pi$.

### Iterative Evaluation

- Start anywhere (say $v_0 = 0$) and repeat $v_{k+1} = T_\pi v_k$.
- Converges to $v_\pi$ at rate $\gamma^k$ (Section 5.5). Each sweep costs about $|\mathcal{S}|^2$ operations for a deterministic policy.

### Direct Solve and the Neumann Series

- Solve the linear system $(I - \gamma P_\pi)v_\pi = r_\pi$, which costs about $|\mathcal{S}|^3$.
- **Neumann series**: since $\|\gamma P_\pi\|_\infty = \gamma < 1$,

$$
(I - \gamma P_\pi)^{-1} = \sum_{k=0}^{\infty}\gamma^k P_\pi^k \qquad\Longrightarrow\qquad v_\pi = \sum_{k=0}^{\infty}\gamma^k P_\pi^k\, r_\pi.
$$

- **Meaning of each term**: row $s$ of $P_\pi^k$ is the distribution of $S_k$ when starting from $s$ (Chapter 2), so $(P_\pi^k r_\pi)(s) = \mathbb{E}_\pi[R_k \mid S_0 = s]$. The series is just "expected reward at step 0, plus $\gamma$ × expected reward at step 1, plus …": the definition of value, unrolled.
- *Check*: iterating $T_\pi$ from $v_0 = 0$ gives exactly the partial sums $\sum_{k<K}\gamma^kP_\pi^kr_\pi$.

---

## 5.9 Value Iteration

**Task**: given the model, compute $v^\star$ and an optimal policy.

**Algorithm (value iteration):**

1. Start with any $v_0$ (often $0$).
2. Repeat $v_{t+1} = T v_t$ until a stopping rule holds.
3. Return a policy that is greedy with respect to the final $v$.

It converges to $v^\star$ at rate $\gamma^t$ from any start, because $T$ is a contraction.

<div data-figure="value-iteration"></div>

### When to Stop

You can't measure $\|v_t - v^\star\|$ directly because $v^\star$ is unknown, but you can measure the change between iterates. By the triangle inequality and the contraction:

$$
\|v_t - v^\star\|_\infty \le \|v_t - v_{t+1}\|_\infty + \|Tv_t - Tv^\star\|_\infty \le \|v_t - v_{t+1}\|_\infty + \gamma\|v_t - v^\star\|_\infty,
$$

so

$$
\|v_t - v^\star\|_\infty \le \frac{\|v_{t+1} - v_t\|_\infty}{1-\gamma}.
$$

A slightly tighter version bounds the newer iterate: $\|v_{t+1} - v^\star\|_\infty \le \frac{\gamma}{1-\gamma}\|v_{t+1} - v_t\|_\infty$.

- **Rule**: to be within $\varepsilon$ of $v^\star$, stop once $\|v_{t+1} - v_t\|_\infty \le \varepsilon(1-\gamma)$ (or $\varepsilon(1-\gamma)/\gamma$ with the tighter bound).
- When $\gamma$ is close to 1 the factor $\frac{1}{1-\gamma}$ is large: small changes can still hide a large error.

### Worked Example: The Student MDP

States F (fresh) and T (tired); actions Study and Rest; $\gamma = 0.9$; model as in Chapter 3. Start with $v_0 = (0, 0)$. The bracket $r(s,a) + 0.9\sum_{s'}p(s'\mid s,a)\,v(s')$ is written $Q_t(s,a)$.

<div align="center">

| $t$ | $Q(F,\text{Study})$ | $Q(F,\text{Rest})$ | $Q(T,\text{Study})$ | $Q(T,\text{Rest})$ | $v_t(F)$ | $v_t(T)$ | greedy at T |
| :--: | :--: | :--: | :--: | :--: | :--: | :--: | :--: |
| 1 | 2.000 | 0.000 | 0.500 | 0.000 | 2.000 | 0.500 | Study |
| 2 | 3.260 | 1.800 | 0.950 | 1.800 | 3.260 | 1.800 | **Rest** |
| 3 | 4.408 | 2.934 | 2.120 | 2.934 | 4.408 | 2.934 | Rest |
| $\infty$ | 14.706 | 13.235 | 12.412 | 13.235 | 14.706 | 13.235 | Rest |

</div>

A sample computation at $t = 2$: $Q(F,\text{Study}) = 2 + 0.9\,(0.6\cdot 2 + 0.4\cdot 0.5) = 2 + 0.9 \cdot 1.4 = 3.26$.

- The values are still far from the limit after 3 sweeps (the error shrinks only by $0.9$ per sweep), but the **greedy policy is already optimal from $t = 2$**: study when fresh, rest when tired. Policies often converge long before values do.
- The limit matches the exact value of that policy computed in Chapter 3.

![Animation: value iteration on a 5 by 5 grid, the values spreading out from the goal sweep by sweep](figures/value-iteration.gif)

*The same algorithm on a small grid: +1 for stepping onto the goal, $\gamma = 0.9$, and moves into a wall leave you where you are. Each sweep carries the goal's value one square further, and the arrows show the greedy policy.*

### Approximate Value Iteration

- In large problems each application of $T$ is computed with error (sampling, function approximation): $v_{t+1} = Tv_t + \epsilon_t$ with $\|\epsilon_t\|_\infty \le \varepsilon$.
- Contraction still controls the damage: $\|v_{t+1} - v^\star\| \le \gamma\|v_t - v^\star\| + \varepsilon$, which unrolls to

$$
\limsup_{t\to\infty}\|v_t - v^\star\|_\infty \le \frac{\varepsilon}{1-\gamma}.
$$

- Errors don't pile up without limit, but they are amplified by $\frac{1}{1-\gamma}$.

---

## 5.10 Where It Is Used

- **Contraction arguments** are the reason value iteration, TD learning and Q-learning converge in the tabular case (Chapters 8–9).
- **Value iteration** is used directly in planning for robotics on grid maps, in inventory and maintenance problems, and inside model-based RL once a model has been learned.
- **Greedy extraction** ("act by one-step look-ahead on a value estimate") is how every value-based method in later chapters turns values into actions.

---

## Key Takeaways

- $T_\pi v = r_\pi + \gamma P_\pi v$ (affine); $Tv = \max_a[\cdot]$ (not affine).
- Both are **monotone**, satisfy **constant shift** $T(v + ce) = Tv + \gamma ce$, and are **$\gamma$-contractions** in $\|\cdot\|_\infty$ (sandwich proof).
- Contraction ⇒ **unique fixed point**, reached from **any** start at rate $\gamma^k$.
- $v_\pi = T_\pi v_\pi$, $v^\star = Tv^\star$. $\pi$ is optimal ⟺ $T_\pi v^\star = Tv^\star$ ⟺ greedy w.r.t. $v^\star$.
- Optimal policies can be taken **stationary and deterministic**.
- **Value iteration**: $v_{t+1} = Tv_t$; stop when $\|v_{t+1} - v_t\|_\infty \le \varepsilon(1-\gamma)$; act greedily.
