---
status: "published"
---

# Chapter 2: Probability and Markov Chains

## Table of Contents

- [Chapter 2: Probability and Markov Chains](#chapter-2-probability-and-markov-chains)
  - [Table of Contents](#table-of-contents)
  - [Objectives](#objectives)
  - [2.1 Why We Need Probability](#21-why-we-need-probability)
  - [2.2 Random Variables and Distributions](#22-random-variables-and-distributions)
  - [2.3 Conditional Probability](#23-conditional-probability)
  - [2.4 Expectation](#24-expectation)
  - [2.5 Conditional Expectation and the Tower Property](#25-conditional-expectation-and-the-tower-property)
    - [Worked Example: A Die Then Some Coins](#worked-example-a-die-then-some-coins)
  - [2.6 Markov Chains](#26-markov-chains)
  - [2.7 The Transition Matrix](#27-the-transition-matrix)
  - [2.8 Pushing a Distribution Forward](#28-pushing-a-distribution-forward)
    - [Worked Example: A Café Queue](#worked-example-a-café-queue)
  - [2.9 Making a Process Markov by Widening the State](#29-making-a-process-markov-by-widening-the-state)
  - [2.10 Where It Is Used](#210-where-it-is-used)
  - [Key Takeaways](#key-takeaways)

## Objectives

1. Use random variables, conditional probability and expectation without hesitation.
2. State and apply the tower property.
3. Define a Markov chain and its transition matrix.
4. Compute the distribution of the state several steps ahead.
5. Turn a process with longer memory into a Markov chain.

---

## 2.1 Why We Need Probability

- In RL, the same action in the same state can lead to different next states and rewards. To reason about "what usually happens", we need a language for uncertainty.
- Every later formula (values, Bellman equations, gradients) is an **expectation**. This chapter collects exactly the tools those formulas use.

---

## 2.2 Random Variables and Distributions

- A **random variable** is a quantity whose value is not known until an experiment is run. We write it with a capital letter: $X$, $S_t$, $R_t$.
- A specific value it might take is written with a lowercase letter: $x$, $s$, $r$. So $\{S_3 = s\}$ is the **event** "the state at time 3 turned out to be $s$”.
- **Convention that matters most:** capital = random, lowercase = a fixed value. $v(s)$ is a number; $v(S_t)$ is a random variable, because it depends on which state you land in.
- A **discrete** random variable takes values in a finite or countable set. Its **distribution** lists $P\{X = x\}$ for every $x$. These numbers are nonnegative and sum to 1.
- **Probability zero is not the same as impossible.** For a continuous random variable every single value has probability zero, yet one of them happens. For finite state spaces this subtlety rarely bites, but keep it in mind.

---

## 2.3 Conditional Probability

- **Conditional probability** answers: "given that $B$ happened, how likely is $A$?"

$$
P(A \mid B) = \frac{P(A \cap B)}{P(B)}, \qquad P(B) > 0.
$$

- **Multiplication rule**: $P(A \cap B) = P(A \mid B)\,P(B)$.
- **Law of total probability**: if $B_1, \dots, B_k$ split the possibilities into non-overlapping cases,

$$
P(A) = \sum_{i=1}^{k} P(A \mid B_i)\,P(B_i).
$$

- **Independence**: $A$ and $B$ are independent if $P(A \cap B) = P(A)P(B)$, that is, knowing $B$ doesn't change the chance of $A$.

---

## 2.4 Expectation

- The **expectation** (mean) of a discrete random variable is its probability-weighted average:

$$
\mathbb{E}[X] = \sum_x x\, P\{X = x\}.
$$

- **Linearity of expectation**: for any random variables $X, Y$ and numbers $a, b$,

$$
\mathbb{E}[aX + bY] = a\,\mathbb{E}[X] + b\,\mathbb{E}[Y].
$$

  This holds **even if $X$ and $Y$ are dependent**. It is used in almost every derivation in RL.
- **Variance** measures spread: $\mathrm{Var}(X) = \mathbb{E}[(X - \mathbb{E}X)^2] = \mathbb{E}[X^2] - (\mathbb{E}X)^2$.

---

## 2.5 Conditional Expectation and the Tower Property

- **Conditional expectation given an event**: $\mathbb{E}[X \mid Y = y] = \sum_x x\, P\{X = x \mid Y = y\}$. This is a **number** for each $y$.
- **Conditional expectation given a random variable**: $\mathbb{E}[X \mid Y]$ is what you get by plugging the random $Y$ into the function $y \mapsto \mathbb{E}[X \mid Y = y]$. So it is a **random variable**: a function of $Y$.
- **Tower property** (law of iterated expectations):

$$
\mathbb{E}\big[\,\mathbb{E}[X \mid Y]\,\big] = \mathbb{E}[X].
$$

  In words: to average $X$, you may first average within each case of $Y$, then average those case-averages weighted by how likely each case is.
- **Why it holds** (discrete case), using the definition and then the law of total probability:

$$
\begin{aligned}
\mathbb{E}\big[\mathbb{E}[X \mid Y]\big] &= \sum_y \mathbb{E}[X \mid Y = y]\,P\{Y = y\} = \sum_y \sum_x x\,P\{X = x \mid Y = y\}\,P\{Y = y\} \\
&= \sum_x x\,P\{X = x\} = \mathbb{E}[X].
\end{aligned}
$$

- **A conditional version** you will use in every Bellman derivation:

$$
\mathbb{E}[X \mid Z] = \mathbb{E}\big[\,\mathbb{E}[X \mid Y, Z]\,\big|\, Z\big].
$$

  "Condition on more, then average the extra information away."

### Worked Example: A Die Then Some Coins

Roll a fair six-sided die and call the result $N$. Then flip $N$ fair coins and let $H$ be the number of heads. What is $\mathbb{E}[H]$?

1. **Condition on what you'd like to know.** If $N = n$, then $H$ counts heads in $n$ fair flips, so $\mathbb{E}[H \mid N = n] = n/2$. Hence $\mathbb{E}[H \mid N] = N/2$.
2. **Tower property**: $\mathbb{E}[H] = \mathbb{E}[\mathbb{E}[H \mid N]] = \mathbb{E}[N/2]$.
3. **Linearity**: $\mathbb{E}[N/2] = \tfrac12 \mathbb{E}[N] = \tfrac12 \cdot 3.5 = 1.75$.

The pattern "condition on the first random step, compute the inside, then average" is exactly how Bellman equations are derived in Chapter 3.

---

## 2.6 Markov Chains

- Suppose a system moves among a finite set of states $\mathcal{S} = \{1, \dots, n\}$, one step at a time. Call the state at time $t$ $X_t$.
- In general, $X_{t+1}$ could depend on the whole history $X_0, \dots, X_t$, and computing anything would be hopeless.
- **Markov property**: the future depends on the past only through the present.

$$
P\{X_{t+1} = j \mid X_t = i,\ X_{t-1} = i_{t-1},\ \dots,\ X_0 = i_0\} = P\{X_{t+1} = j \mid X_t = i\}.
$$

- A sequence with this property is a **Markov chain**.
- It is **homogeneous** (time-homogeneous) if these probabilities don't depend on $t$: the rules of motion are the same at every step. We always assume this.

---

## 2.7 The Transition Matrix

- For a homogeneous chain, collect the one-step probabilities in an $n \times n$ **transition matrix** $P$:

$$
P_{ij} = P\{X_{t+1} = j \mid X_t = i\}.
$$

  Row $i$ = "from $i$”; column $j$ = "to $j$”.
- **Symbols**:
  - $P_{ij}$: a fixed number in $[0,1]$, not random.
  - $i, j$: states, ranging over $\{1, \dots, n\}$.
- Every row is a probability distribution, so:
  - $P_{ij} \ge 0$ for all $i, j$,
  - $\sum_j P_{ij} = 1$ for every row $i$.
- A matrix with these two properties is called **(row-)stochastic**. Columns need **not** sum to 1, and $P$ need not be symmetric.

![Three states Empty, Short and Long with an arrow and a probability for every possible move](figures/markov-chain-cafe.svg)

*The café queue of the worked example below. From Empty: 0.5 + 0.4 + 0.1 = 1, and the same for the other two states.*

---

## 2.8 Pushing a Distribution Forward

- Usually we don't know the exact current state, only a distribution over states. Write it as a **row vector** $\mu_t$ with $\mu_t(i) = P\{X_t = i\}$.
- **One step forward**, by the law of total probability (condition on where you are now):

$$
\mu_{t+1}(j) = \sum_i P\{X_{t+1} = j \mid X_t = i\}\,P\{X_t = i\} = \sum_i \mu_t(i)\,P_{ij}, \qquad\text{i.e.}\qquad \mu_{t+1} = \mu_t P.
$$

- **$k$ steps forward**: applying this $k$ times gives $\mu_{t+k} = \mu_t P^k$. The entry $(P^k)_{ij}$ is the probability of being in $j$ exactly $k$ steps after being in $i$.
- **Column-vector convention**: some sources write distributions as columns and get $\mu_{t+1} = P^\top \mu_t$. Same math, transposed.

### Worked Example: A Café Queue

A café checks its queue every 5 minutes. States: **E**mpty, **S**hort, **L**ong.

<div align="center">

| from \ to | E | S | L |
| :--: | :--: | :--: | :--: |
| **E** | 0.5 | 0.4 | 0.1 |
| **S** | 0.3 | 0.4 | 0.3 |
| **L** | 0.1 | 0.4 | 0.5 |

</div>

The queue is empty at opening: $\mu_0 = (1, 0, 0)$.

1. $\mu_1 = \mu_0 P$ = the first row = $(0.5,\ 0.4,\ 0.1)$.
2. $\mu_2 = \mu_1 P = 0.5\cdot(0.5, 0.4, 0.1) + 0.4\cdot(0.3, 0.4, 0.3) + 0.1\cdot(0.1, 0.4, 0.5)$
   $= (0.25 + 0.12 + 0.01,\ \ 0.20 + 0.16 + 0.04,\ \ 0.05 + 0.12 + 0.05) = (0.38,\ 0.40,\ 0.22)$.
3. Check: $0.38 + 0.40 + 0.22 = 1$. ✓

After 10 minutes there is a 22% chance of a long queue.

- **Long-run behaviour.** For many chains, $\mu_t$ settles down to a distribution $\mu$ with $\mu = \mu P$, called a **stationary distribution**. It describes the fraction of time spent in each state in the long run. It reappears in Chapter 9 as the weighting of states in function approximation.

---

## 2.9 Making a Process Markov by Widening the State

- Real processes often remember more than one step. That breaks the Markov property **for that choice of state**, but you can usually repair it by **putting the memory into the state**.
- **Example: a basketball shooter with a "hot hand".** Each shot is a hit (H) or miss (M). Suppose the chance of a hit depends on the last **two** shots:

<div align="center">

| last two shots (older, newer) | $P(\text{hit next})$ |
| :--: | :--: |
| (H, H) | 0.6 |
| (H, M) or (M, H) | 0.5 |
| (M, M) | 0.4 |

</div>

- The single-shot sequence $X_t \in \{H, M\}$ is **not** Markov: knowing only the latest shot doesn't fix the next probability.
- **Widen** the state to $Y_t = (X_{t-1}, X_t)$, the last two shots. Now:
  - There are $2 \times 2 = 4$ states.
  - From $(a, b)$ you can only move to $(b, c)$: the newer shot slides into the "older" slot. So most transitions are impossible (probability 0).
  - For example, from $(H, M)$ you go to $(M, H)$ with probability $0.5$ and to $(M, M)$ with probability $0.5$.
- $Y_t$ is a Markov chain: its next value depends only on its current value.
- **General recipe**: if the next step depends on the last $m$ values, use the last $m$ values as the state. The number of states grows like $|\mathcal{S}|^m$, which is the price.
- **In RL practice**: agents that play video games from screen images stack the last few frames into one state, because a single frame doesn't show velocity.

---

## 2.10 Where It Is Used

- **Markov chains** model queues, inventory, page-ranking (the random surfer), genetics and board games with dice.
- In RL, once a policy is fixed, the sequence of states the agent visits **is** a Markov chain (Chapter 3). Everything from policy evaluation to policy gradients rests on that fact.
- **Conditional expectation and the tower property** are the two tools behind every Bellman equation.

---

## Key Takeaways

- Capital letters are random, lowercase letters are fixed values. $\mathbb{E}[X \mid Y]$ is random, $\mathbb{E}[X \mid Y = y]$ is a number.
- **Linearity** works for dependent variables too. **Tower property**: $\mathbb{E}[\mathbb{E}[X \mid Y]] = \mathbb{E}[X]$.
- A **Markov chain** forgets everything except its current state. Its rules fit in a row-stochastic matrix $P$.
- Distributions move forward by $\mu_{t+1} = \mu_t P$, so $\mu_{t+k} = \mu_t P^k$.
- If the process remembers more, **widen the state** until it doesn't.
