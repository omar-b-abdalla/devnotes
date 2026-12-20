---
status: "published"
---

# Chapter 9: Linear Function Approximation and the Deadly Triad

## Table of Contents

- [Chapter 9: Linear Function Approximation and the Deadly Triad](#chapter-9-linear-function-approximation-and-the-deadly-triad)
  - [Table of Contents](#table-of-contents)
  - [Objectives](#objectives)
  - [9.1 Why Tables Stop Working](#91-why-tables-stop-working)
  - [9.2 Values From Features](#92-values-from-features)
    - [State Aggregation](#state-aggregation)
    - [Other Feature Choices](#other-feature-choices)
  - [9.3 What Are We Minimizing?](#93-what-are-we-minimizing)
  - [9.4 Gradient Monte Carlo](#94-gradient-monte-carlo)
  - [9.5 Semi-Gradient TD(0)](#95-semi-gradient-td0)
    - [Worked Example: Aggregated TD Update](#worked-example-aggregated-td-update)
    - [What Linear TD Converges To](#what-linear-td-converges-to)
  - [9.6 Linear Q-Learning](#96-linear-q-learning)
  - [9.7 The Deadly Triad](#97-the-deadly-triad)
    - [The Smallest Divergence](#the-smallest-divergence)
  - [9.8 A Case Study in Discretization](#98-a-case-study-in-discretization)
  - [9.9 Where It Is Used](#99-where-it-is-used)
  - [Key Takeaways](#key-takeaways)

## Objectives

1. Explain why tabular methods fail on large or continuous state spaces.
2. Represent values as a weighted sum of features; see tables and state aggregation as special cases.
3. Derive gradient MC and semi-gradient TD(0), and explain what "semi" means.
4. Write the linear Q-learning update.
5. Name the three ingredients of the deadly triad and show a two-state divergence.

---

## 9.1 Why Tables Stop Working

- Every method so far keeps **one number per state** (or per state–action pair). That fails in two ways:
  1. **Memory and time**: a game screen of $84\times 84$ grey pixels has $256^{7056}$ possible images. No table can hold that.
  2. **No generalization**: a table learns nothing about a state it has never visited, even one almost identical to a familiar state. Continuous states (positions, speeds) are never visited exactly twice.
- **Fix**: describe states by a few **features** and learn a function of the features. Then what you learn about one state transfers to similar states.

---

## 9.2 Values From Features

- A **feature vector** $x(s) \in \mathbb{R}^d$ summarizes state $s$ with $d$ numbers, $d \ll |\mathcal{S}|$.
  - *Example (a maze game)*: distance to the nearest enemy, distance to the nearest reward, whether a power-up is active, a constant 1.
- **Linear value function** with **weights** (parameters) $\theta \in \mathbb{R}^d$:

$$
v_\theta(s) = \theta^\top x(s) = \sum_{i=1}^d \theta_i\, x_i(s).
$$

- **Symbols**: $x(s)$ is a fixed vector (designed by a person); $\theta$ is what we learn; $v_\theta(s)$ is a number for each $s$ and $\theta$.
- **Gradient**: $\nabla_\theta v_\theta(s) = x(s)$. The gradient of a linear function is just its feature vector, which makes linear methods easy to analyse.
- **Tables are a special case**: take $d = |\mathcal{S}|$ and $x(s)$ = the one-hot vector with a 1 in position $s$. Then $\theta_s = v(s)$.

### State Aggregation

- Partition the states into groups; all states in a group share one value.
- Features: $x_i(s) = 1$ if $s$ is in group $i$, else 0.
- *Example*: a walk on states $1, \dots, 1000$ split into 10 blocks of 100. Ten parameters instead of a thousand. The price: the value is a staircase, constant within each block.

![The true values of a 1000-state random walk as a smooth curve, with a ten-step staircase over it](figures/state-aggregation.svg)

*Computed for a walk that jumps up to 100 states left or right, with reward −1 off the left end and +1 off the right end. Each step of the staircase is the average true value of its block.*

### Other Feature Choices

- **Polynomials** of state variables, **radial basis functions** (bumps centred at points), **tile coding** (several overlapping grids, each contributing one active tile). (Sutton & Barto, Chapter 9, covers them in detail.)
- The weakness of all of them: **a person must design the features**, and good features require understanding the task. Chapter 10 removes this with neural networks.

---

## 9.3 What Are We Minimizing?

- With fewer parameters than states we can't be exactly right everywhere, so we must say which errors matter.
- **Mean squared value error** under a state weighting $\mu$:

$$
\overline{\mathrm{VE}}(\theta) = \sum_s \mu(s)\,\big(v_\pi(s) - v_\theta(s)\big)^2.
$$

- **Symbols**: $\mu(s) \ge 0$, $\sum_s\mu(s) = 1$. The natural choice is the **on-policy distribution**: how often $\pi$ visits $s$ in the long run (the stationary distribution of Chapter 2, for continuing tasks).
- **Why weight by visits**: states the policy actually meets matter more than states it never sees.

---

## 9.4 Gradient Monte Carlo

- If we could see $v_\pi(S_t)$, **stochastic gradient descent** (SGD) on $\overline{\mathrm{VE}}$ would update

$$
\theta \leftarrow \theta + \alpha\,\big(v_\pi(S_t) - v_\theta(S_t)\big)\,\nabla_\theta v_\theta(S_t),
$$

  with $S_t$ drawn from $\mu$ by simply following $\pi$. (This is $-\frac{\alpha}{2}$ times the gradient of one squared error.)
- We can't see $v_\pi(S_t)$, but $G_t$ is an **unbiased** sample of it. Substituting gives **gradient MC**:

$$
\theta \leftarrow \theta + \alpha\,\big(G_t - v_\theta(S_t)\big)\,x(S_t) \qquad(\text{linear case}).
$$

- Because the target doesn't depend on $\theta$ and is unbiased, this is true SGD: with decaying step sizes it converges to a minimizer of $\overline{\mathrm{VE}}$ (for linear $v_\theta$ the problem is convex, so it is the global minimum).

---

## 9.5 Semi-Gradient TD(0)

- Replace $G_t$ with the TD target $R_t + \gamma v_\theta(S_{t+1})$ (Chapter 8):

$$
\theta \leftarrow \theta + \alpha\,\delta_t\,\nabla_\theta v_\theta(S_t), \qquad \delta_t = R_t + \gamma v_\theta(S_{t+1}) - v_\theta(S_t).
$$

- **Linear case**:

$$
\theta \leftarrow \theta + \alpha\,\big[R_t + \gamma\theta^\top x(S_{t+1}) - \theta^\top x(S_t)\big]\,x(S_t).
$$

- **Why "semi-gradient"**: the target $R_t + \gamma v_\theta(S_{t+1})$ also depends on $\theta$, but we **treat it as a constant** and differentiate only $v_\theta(S_t)$. So the update is not the gradient of any fixed objective. It is "half" a gradient.
- **Why accept that**: it keeps TD's advantages (low variance, online, works in continuing tasks), and the full gradient of $\delta_t^2$ turns out to have its own problems (the residual-gradient method learns slowly and is biased with stochastic transitions). (Sutton & Barto, Chapter 11.)
- With one-hot features this is exactly tabular TD(0).

### Worked Example: Aggregated TD Update

States $1, 2, 3, 4$ in two groups: $G_1 = \{1,2\}$, $G_2 = \{3,4\}$, so $\theta = (\theta_1, \theta_2)$ and $x(2) = (1, 0)$, $x(3) = (0, 1)$. Let $\gamma = 0.9$, $\alpha = 0.1$, $\theta = (0, 0)$.

Observed: from state 2, reward $1$, next state 3.

1. $v_\theta(2) = \theta_1 = 0$ and $v_\theta(3) = \theta_2 = 0$.
2. $\delta = 1 + 0.9\cdot 0 - 0 = 1$.
3. $\theta \leftarrow (0,0) + 0.1\cdot 1\cdot(1, 0) = (0.1, 0)$.

The value of **state 1 also rose to 0.1**, although state 1 wasn't involved. That's generalization: helpful when grouped states really are similar, harmful when they aren't.

### What Linear TD Converges To

- **On-policy** (states sampled from $\mu$ by following $\pi$), with decaying step sizes, linear TD(0) converges (Tsitsiklis & Van Roy, 1997).
- It converges to the **TD fixed point** $\theta_{TD}$, the point where the expected update is zero, $\mathbb{E}_\mu[\delta_t\,x(S_t)] = 0$. That is **not** the minimizer of $\overline{\mathrm{VE}}$, but its error is within a factor:

$$
\overline{\mathrm{VE}}(\theta_{TD}) \le \frac{1}{1-\gamma}\,\min_\theta \overline{\mathrm{VE}}(\theta).
$$

  (This is the form in Sutton & Barto, Chapter 9, for continuing tasks. Other sources state it for the square root of the error, with a different constant.)
- Bias–variance again: MC reaches the best fit but slowly; TD reaches a slightly worse fit, faster.

---

## 9.6 Linear Q-Learning

- For control, approximate action values with **state–action features** $x(s,a)$:

$$
q_\theta(s,a) = \theta^\top x(s,a).
$$

- **Update**, the same pattern with the Q-learning target:

$$
\theta \leftarrow \theta + \alpha\Big[R_t + \gamma\max_{a'}\theta^\top x(S_{t+1},a') - \theta^\top x(S_t,A_t)\Big]\,x(S_t,A_t).
$$

- Act $\varepsilon$-greedily w.r.t. $q_\theta$ as before.
- **Warning**: unlike the tabular version, this **is not guaranteed to converge**, and can diverge. Next section.

---

## 9.7 The Deadly Triad

Instability can appear when all three of these are combined:

1. **Function approximation**: parameters shared across states (anything but a table).
2. **Bootstrapping**: targets built from current estimates (TD, Q-learning, DP).
3. **Off-policy learning**: updates follow a distribution different from the target policy's own (Q-learning learns the greedy policy from exploratory data).

Remove any one and the standard methods are stable: tabular Q-learning converges; linear gradient MC converges; linear on-policy TD converges.

### The Smallest Divergence

- Two states and **one** parameter $\theta$, with features $x(s_1) = 1$, $x(s_2) = 2$. So $v_\theta(s_1) = \theta$ and $v_\theta(s_2) = 2\theta$.
- All rewards are 0, so the true values are 0, and $\theta = 0$ represents them exactly.
- The data (off-policy) keeps showing the transition $s_1 \to s_2$ with reward 0, and never what happens after $s_2$.
- One semi-gradient TD update on that transition:

$$
\delta = 0 + \gamma\cdot 2\theta - \theta = (2\gamma - 1)\theta, \qquad \theta \leftarrow \theta + \alpha(2\gamma - 1)\theta\cdot 1 = \big(1 + \alpha(2\gamma - 1)\big)\,\theta.
$$

- If $\gamma > 1/2$, the factor exceeds 1, so $|\theta|$ grows **geometrically** from any nonzero start. With $\gamma = 0.9$ and $\alpha = 0.1$ the factor is $1.08$: after 100 updates $\theta$ is about $2200$ times its starting value.
- **What went wrong**: raising $\theta$ to fit $s_1$'s target also raises $s_2$'s value, and so the target itself, twice as fast. On-policy, you would also see transitions **out of** $s_2$, which would pull $\theta$ back down.
- This is the classic minimal example (Sutton & Barto, §11.2). Larger demonstrations, such as **Baird's counterexample**, diverge even with expected (noise-free) updates.

---

## 9.8 A Case Study in Discretization

- **Setting**: a driving simulator in which an agent learns to overtake a car ahead. The raw state is continuous: relative position along and across the track, speed difference, lateral position.
- **Approach**: discretize each variable into a few bins, so the state space becomes a finite grid (a few thousand cells). Discretize actions too (shift left, shift right, keep lane). Then run **tabular Q-learning** with a constant step size.
- **Lesson**: simple methods can work, but only after **careful engineering choices**:
  - how finely to discretize (too coarse loses information, too fine never visits most cells);
  - which features to encode;
  - which step size, and how long to train;
  - whether the result transfers to a **different track** (often it doesn't without training on several).
- Every one of these choices needs a human who already understands the task. That is the motivation for learning features automatically (Chapter 10).

(A simplified retelling of an overtaking study discussed in the course.)

---

## 9.9 Where It Is Used

- **Linear methods with hand-made features** were the standard way to scale RL beyond tables for decades.
- **Tile coding** and linear methods remain popular in robotics and embedded control, where compute is tight and stability matters.
- The **deadly triad** explains why deep Q-learning needed target networks and replay buffers (Chapter 11).

---

## Key Takeaways

- Large or continuous state spaces need **function approximation**: $v_\theta(s) = \theta^\top x(s)$. Tables (one-hot) and **state aggregation** are special cases.
- Objective: $\overline{\mathrm{VE}}(\theta) = \sum_s\mu(s)(v_\pi(s) - v_\theta(s))^2$, weighted by how often states are visited.
- **Gradient MC**: target $G_t$; true SGD; converges to the best fit.
- **Semi-gradient TD**: target $R_t + \gamma v_\theta(S_{t+1})$ treated as a constant; update $\theta \mathrel{+}= \alpha\delta_t x(S_t)$; converges on-policy (linear) to the TD fixed point.
- **Linear Q-learning** can diverge: **function approximation + bootstrapping + off-policy = deadly triad**.
- Two states with features 1 and 2 are enough to make $\theta$ explode when $\gamma > 1/2$.
