---
status: "published"
---

# Chapter 3: Markov Decision Processes, Returns and the Bellman Equation

## Table of Contents

- [Chapter 3: Markov Decision Processes, Returns and the Bellman Equation](#chapter-3-markov-decision-processes-returns-and-the-bellman-equation)
  - [Table of Contents](#table-of-contents)
  - [Objectives](#objectives)
  - [3.1 From Markov Chains to Decisions](#31-from-markov-chains-to-decisions)
  - [3.2 Definition of an MDP](#32-definition-of-an-mdp)
    - [Running Example: The Student MDP](#running-example-the-student-mdp)
  - [3.3 Policies](#33-policies)
    - [How Many Policies Are There?](#how-many-policies-are-there)
  - [3.4 Episodic and Continuing Tasks](#34-episodic-and-continuing-tasks)
  - [3.5 The Return and Discounting](#35-the-return-and-discounting)
    - [The Geometric Series](#the-geometric-series)
    - [The Recursive Form of the Return](#the-recursive-form-of-the-return)
  - [3.6 A Fixed Policy Turns an MDP Into a Markov Reward Process](#36-a-fixed-policy-turns-an-mdp-into-a-markov-reward-process)
  - [3.7 The Value Function](#37-the-value-function)
  - [3.8 The Bellman Equation, Step by Step](#38-the-bellman-equation-step-by-step)
  - [3.9 Matrix Form and Solving It](#39-matrix-form-and-solving-it)
    - [Why the System Always Has a Unique Solution](#why-the-system-always-has-a-unique-solution)
    - [Worked Example: Two Student Policies](#worked-example-two-student-policies)
  - [3.10 Where It Is Used](#310-where-it-is-used)
  - [Key Takeaways](#key-takeaways)

## Objectives

1. Define a Markov decision process (MDP) and its parts.
2. Distinguish deterministic from randomized policies, and count deterministic ones.
3. Define the discounted return and explain why discounting keeps it finite.
4. Derive the Bellman equation for a fixed policy, naming every rule used.
5. Solve for the values of a small policy using the matrix form.

---

## 3.1 From Markov Chains to Decisions

- A Markov chain (Chapter 2) moves by itself. We want an agent who **influences** the motion and is **scored** along the way.
- So we add two things to a Markov chain:
  1. **actions**, which change the transition probabilities;
  2. **rewards**, which score each step.
- The result is a **Markov decision process**. It is the standard model of an RL problem.

---

## 3.2 Definition of an MDP

An **MDP** is a tuple $(\mathcal{S}, \mathcal{A}, p, r, \gamma)$:

<div align="center">

| Symbol | Meaning | Type |
| :--: | :-- | :-- |
| $\mathcal{S}$ | finite set of states | fixed set |
| $\mathcal{A}$ | finite set of actions (sometimes $\mathcal{A}(s)$ depends on the state) | fixed set |
| $p(s' \mid s, a)$ | probability of moving to $s'$ after taking $a$ in $s$ | fixed number in $[0,1]$ |
| $r(s, a)$ | **expected** reward for taking $a$ in $s$: $\ \mathbb{E}[R_t \mid S_t = s, A_t = a]$ | fixed number |
| $\gamma$ | discount factor, $0 \le \gamma < 1$ (Section 3.5) | fixed number |

</div>

- **Markov property for MDPs**: given the current state and action, the next state is independent of all earlier states and actions:

$$
P\{S_{t+1} = s' \mid S_t = s, A_t = a, S_{t-1}, A_{t-1}, \dots\} = p(s' \mid s, a).
$$

- **Rewards can be random.** $R_t$ is random; $r(s,a)$ is its average. For everything about *expected* return, only the average matters.
- **Timing**: we observe $S_0$, choose $A_0$, receive $R_0$ and move to $S_1$, and so on. Sutton & Barto would call that first reward $R_1$.

### Running Example: The Student MDP

Each evening a student is **Fresh** (F) or **Tired** (T) and chooses to **Study** or **Rest**. Discount $\gamma = 0.9$.

<div align="center">

| state | action | reward $r$ | next state |
| :--: | :--: | :--: | :-- |
| F | Study | 2 | F w.p. 0.6, T w.p. 0.4 |
| F | Rest | 0 | F w.p. 1 |
| T | Study | 0.5 | T w.p. 1 |
| T | Rest | 0 | F w.p. 1 |

</div>

![Two states, Fresh and Tired, with arrows for Study and Rest and their rewards](figures/student-mdp.svg)

*Studying while fresh is the only action with a random outcome: it leaves you fresh with probability 0.6 and tired with probability 0.4.*

---

## 3.3 Policies

- A **policy** says how the agent picks actions.
- **Deterministic (stationary) policy**: a function $\pi : \mathcal{S} \to \mathcal{A}$. In state $s$, always take $\pi(s)$.
- **Randomized (stochastic) policy**: $\pi(a \mid s)$ = probability of taking $a$ in $s$, with $\sum_a \pi(a \mid s) = 1$.
- **Stationary** means the rule doesn't change with time. In a finite-horizon problem (Chapter 4) the best rule may depend on how many steps are left; then we allow a different rule $\pi_t$ at each step.
- A policy plus an MDP determines the probabilities of every trajectory. We write $\mathbb{E}_\pi[\cdot]$ for expectations when actions follow $\pi$.

### How Many Policies Are There?

- A deterministic stationary policy picks one of $|\mathcal{A}|$ actions in each of $|\mathcal{S}|$ states, independently:

$$
\#\{\text{deterministic stationary policies}\} = |\mathcal{A}|^{|\mathcal{S}|}.
$$

- The student MDP has $2^2 = 4$. A problem with 100 states and 4 actions has $4^{100} \approx 1.6 \times 10^{60}$. Checking them one by one is out of the question, which is why we need the theory of Chapters 4–6.
- A non-stationary policy over $K$ steps picks a stationary rule per step: $\big(|\mathcal{A}|^{|\mathcal{S}|}\big)^K$ choices.
- Randomized policies form a continuum: infinitely many.

---

## 3.4 Episodic and Continuing Tasks

- **Episodic task**: interaction breaks into episodes that end in a **terminal state** (a game ends, a robot reaches its goal). Then a new episode starts.
- **Continuing task**: interaction goes on forever (a thermostat, a stock-trading agent).
- **One framework for both**: model a terminal state as **absorbing**: once there, you stay there forever with reward 0. Then every episodic task is a continuing task whose rewards are eventually all zero.

---

## 3.5 The Return and Discounting

- We want to score a whole trajectory by one number. Adding rewards forever fails: $1 + 1 + 1 + \cdots = \infty$ and $2 + 2 + 2 + \cdots = \infty$, so "always get 1" and "always get 2" would look equally good.
- **Discounted return** from time $t$:

$$
G_t = R_t + \gamma R_{t+1} + \gamma^2 R_{t+2} + \cdots = \sum_{k=0}^{\infty} \gamma^k R_{t+k}.
$$

- **Symbols**:
  - $G_t$: random (depends on the random future rewards).
  - $R_{t+k}$: random reward $k$ steps after time $t$.
  - $\gamma \in [0, 1)$: fixed. A reward $k$ steps away is worth $\gamma^k$ of a reward now.
- **Interpretations of $\gamma$**: (i) the future is less certain than the present; (ii) at every step there is a chance $1 - \gamma$ that the process stops (this can be made exact: if the process survives each step with probability $\gamma$, the expected sum of the plain rewards collected before it stops equals the expected discounted return); (iii) a mathematical device that keeps sums finite.
- **Alternative**: the **average reward** $\lim_{T\to\infty} \frac{1}{T}\sum_{t<T} R_t$. It is the natural criterion for some continuing tasks, but these notes use discounting throughout.

### The Geometric Series

For $0 \le \gamma < 1$,

$$
1 + \gamma + \gamma^2 + \cdots = \sum_{k=0}^{\infty}\gamma^k = \frac{1}{1-\gamma}.
$$

*Why:* let $S_n = 1 + \gamma + \dots + \gamma^{n}$. Then $S_n - \gamma S_n = 1 - \gamma^{n+1}$, so $S_n = \frac{1 - \gamma^{n+1}}{1-\gamma} \to \frac{1}{1-\gamma}$ since $\gamma^{n+1} \to 0$.

**Consequence (bounded returns).** If every reward satisfies $|R_t| \le M$, then

$$
|G_t| \le \sum_{k} \gamma^k |R_{t+k}| \le M \sum_k \gamma^k = \frac{M}{1-\gamma}.
$$

This assumption (**bounded rewards**, $\gamma < 1$) is what makes every value in these notes finite.

*Example:* reward 1 every step with $\gamma = 0.9$ gives $G = 1/(1 - 0.9) = 10$. Reward 2 every step gives 20. Now the two can be compared.

### The Recursive Form of the Return

Factor $\gamma$ out of every term after the first:

$$
G_t = R_t + \gamma\big(R_{t+1} + \gamma R_{t+2} + \gamma^2 R_{t+3} + \cdots\big) = R_t + \gamma\, G_{t+1}.
$$

**Today's return = today's reward + $\gamma$ × tomorrow's return.** Every Bellman equation grows out of this line.

---

## 3.6 A Fixed Policy Turns an MDP Into a Markov Reward Process

- Fix a policy $\pi$. The actions are now chosen by a known rule, so the states alone evolve as a Markov chain with transition probabilities

$$
P_\pi(s, s') = \sum_a \pi(a \mid s)\, p(s' \mid s, a),
$$

  and the expected reward in each state is

$$
r_\pi(s) = \sum_a \pi(a \mid s)\, r(s, a).
$$

- A Markov chain with a reward attached to each state is called a **Markov reward process (MRP)**: $(\mathcal{S}, P_\pi, r_\pi, \gamma)$.
- So **evaluating a fixed policy is the same as analysing an MRP**. For a deterministic policy the sums collapse to one term: $P_\pi(s, s') = p(s' \mid s, \pi(s))$, $r_\pi(s) = r(s, \pi(s))$.

---

## 3.7 The Value Function

- **State-value function of policy $\pi$**:

$$
v_\pi(s) = \mathbb{E}_\pi\big[G_t \mid S_t = s\big].
$$

  The expected discounted return if you start in $s$ and follow $\pi$ forever.
- **Symbols**: $v_\pi(s)$ is a **number** for each $s$ (deterministic). The randomness of $G_t$ has been averaged out. Collecting all states gives a vector $v_\pi \in \mathbb{R}^{|\mathcal{S}|}$.
- In a homogeneous MDP with a stationary policy the value doesn't depend on $t$: starting in $s$ at time 0 or at time 10 looks the same going forward.
- **Why we want it:** values let us compare policies state by state, and (Chapter 5) they tell us which action to take.

---

## 3.8 The Bellman Equation, Step by Step

**Claim.** For every state $s$,

$$
v_\pi(s) = r_\pi(s) + \gamma \sum_{s'} P_\pi(s, s')\, v_\pi(s').
$$

**Derivation** (each step names its rule):

1. **Definition of value**: $v_\pi(s) = \mathbb{E}_\pi[G_t \mid S_t = s]$.
2. **Recursive return**: $= \mathbb{E}_\pi[R_t + \gamma G_{t+1} \mid S_t = s]$.
3. **Linearity of expectation**: $= \mathbb{E}_\pi[R_t \mid S_t = s] + \gamma\,\mathbb{E}_\pi[G_{t+1} \mid S_t = s]$.
4. **First term**: average the reward over the action choice, so $\mathbb{E}_\pi[R_t \mid S_t = s] = \sum_a \pi(a\mid s) r(s,a) = r_\pi(s)$.
5. **Second term, tower property**: condition additionally on the next state, then average it out:

$$
\mathbb{E}_\pi[G_{t+1} \mid S_t = s] = \sum_{s'} \mathbb{E}_\pi[G_{t+1} \mid S_t = s, S_{t+1} = s']\; P\{S_{t+1} = s' \mid S_t = s\}.
$$

6. **Markov property**: once you know $S_{t+1} = s'$, the future after $t+1$ doesn't care about $S_t$. So $\mathbb{E}_\pi[G_{t+1} \mid S_t = s, S_{t+1} = s'] = \mathbb{E}_\pi[G_{t+1} \mid S_{t+1} = s'] = v_\pi(s')$.
7. **Transition probability**: $P\{S_{t+1} = s' \mid S_t = s\} = P_\pi(s, s')$.
8. Put steps 3–7 together to get the claim. $\blacksquare$

**Order matters**: the tower property (step 5) must come before the Markov property (step 6). You can only drop $S_t$ from the condition after you have conditioned on $S_{t+1}$.

**In words**: the value of a state = the expected reward now + $\gamma$ × the expected value of the next state.

---

## 3.9 Matrix Form and Solving It

Stack the Bellman equation for all states into vectors and matrices ($v_\pi$, $r_\pi$ are column vectors, $P_\pi$ is the transition matrix):

$$
v_\pi = r_\pi + \gamma P_\pi v_\pi \quad\Longleftrightarrow\quad (I - \gamma P_\pi)\, v_\pi = r_\pi \quad\Longleftrightarrow\quad v_\pi = (I - \gamma P_\pi)^{-1} r_\pi.
$$

This is a linear system with $|\mathcal{S}|$ equations and $|\mathcal{S}|$ unknowns. Solving it directly costs about $|\mathcal{S}|^3$ operations.

### Why the System Always Has a Unique Solution

We show that $I - \gamma P$ is invertible for any stochastic matrix $P$.


- **Max norm**: $\|x\|_\infty = \max_i |x_i|$.
- **Stochastic matrices don't increase it**: each entry of $Px$ is a weighted average of entries of $x$ (weights nonnegative, summing to 1), so $|(Px)_i| \le \|x\|_\infty$, hence $\|Px\|_\infty \le \|x\|_\infty$.
- Suppose $(I - \gamma P)x = 0$. Then $x = \gamma P x$, so $\|x\|_\infty = \gamma\|Px\|_\infty \le \gamma\|x\|_\infty$.
- Since $\gamma < 1$, this forces $\|x\|_\infty = 0$, so $x = 0$. A square matrix whose only null vector is $0$ is invertible. $\blacksquare$
- This is exactly where **$\gamma < 1$** is needed: with $\gamma = 1$ the last step proves nothing, and the system need not have a unique solution.

### Worked Example: Two Student Policies

**Policy A, "always study".**

- From the table: $r_A = (2,\ 0.5)$, and $P_A$ has rows $F: (0.6, 0.4)$, $T: (0, 1)$.
- Bellman equations:
  - $v(T) = 0.5 + 0.9\,v(T)$, so $v(T) = 0.5/0.1 = 5$.
  - $v(F) = 2 + 0.9\,(0.6\,v(F) + 0.4\cdot 5) = 3.8 + 0.54\,v(F)$, so $v(F) = 3.8/0.46 \approx 8.26$.

**Policy B, "study when fresh, rest when tired".**

- $r_B = (2,\ 0)$, rows of $P_B$: $F: (0.6, 0.4)$, $T: (1, 0)$.
- Bellman equations:
  - $v(T) = 0 + 0.9\,v(F)$.
  - $v(F) = 2 + 0.9\,(0.6\,v(F) + 0.4\,v(T)) = 2 + 0.54\,v(F) + 0.36\cdot 0.9\,v(F) = 2 + 0.864\,v(F)$.
  - So $v(F) = 2/0.136 \approx 14.71$ and $v(T) \approx 13.24$.

**Lesson.** Policy B earns nothing in the Tired state, yet it is better in **both** states: resting restores the high-reward Fresh state. Immediate reward is a poor guide; value is the right one.

---

## 3.10 Where It Is Used

- The MDP is the modelling language for every chapter that follows.
- The **Bellman equation** is the basis of policy evaluation (Chapter 5), Monte Carlo and TD learning (Chapters 7–8), and every critic in actor-critic methods (Chapters 12–13).
- Small MRPs solved by linear algebra appear in reliability analysis, customer-lifetime-value models and queueing.

---

## Key Takeaways

- **MDP** = states, actions, transition probabilities $p(s'\mid s,a)$, expected rewards $r(s,a)$, discount $\gamma$.
- There are $|\mathcal{A}|^{|\mathcal{S}|}$ deterministic stationary policies: far too many to enumerate.
- **Return**: $G_t = \sum_k \gamma^k R_{t+k}$. Bounded by $M/(1-\gamma)$ when $|R| \le M$. Recursion: $G_t = R_t + \gamma G_{t+1}$.
- A fixed policy turns an MDP into an **MRP** with $P_\pi$ and $r_\pi$.
- **Bellman equation**: $v_\pi = r_\pi + \gamma P_\pi v_\pi$, derived by linearity → tower property → Markov property.
- $v_\pi = (I - \gamma P_\pi)^{-1} r_\pi$; invertibility needs $\gamma < 1$.
