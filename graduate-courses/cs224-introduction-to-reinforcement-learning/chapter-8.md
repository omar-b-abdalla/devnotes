---
status: "published"
---

# Chapter 8: Temporal-Difference Learning, SARSA and Q-Learning

## Table of Contents

- [Chapter 8: Temporal-Difference Learning, SARSA and Q-Learning](#chapter-8-temporal-difference-learning-sarsa-and-q-learning)
  - [Table of Contents](#table-of-contents)
  - [Objectives](#objectives)
  - [8.1 Running Averages and Step Sizes](#81-running-averages-and-step-sizes)
  - [8.2 TD(0): Learning From One Step](#82-td0-learning-from-one-step)
    - [Why the Target Makes Sense](#why-the-target-makes-sense)
    - [Worked Example: TD by Hand](#worked-example-td-by-hand)
  - [8.3 TD vs Monte Carlo](#83-td-vs-monte-carlo)
  - [8.4 SARSA: TD for Control](#84-sarsa-td-for-control)
  - [8.5 Q-Learning](#85-q-learning)
    - [The Optimality Equation for Action Values](#the-optimality-equation-for-action-values)
    - [The Update](#the-update)
    - [Worked Example: Q-Learning by Hand](#worked-example-q-learning-by-hand)
  - [8.6 SARSA vs Q-Learning](#86-sarsa-vs-q-learning)
  - [8.7 Dyna: Learning a Model and Replaying It](#87-dyna-learning-a-model-and-replaying-it)
  - [8.8 Exploration Schedules](#88-exploration-schedules)
  - [8.9 Where It Is Used](#89-where-it-is-used)
  - [Key Takeaways](#key-takeaways)

## Objectives

1. Write an average as an incremental update with a step size, and say what step-size schedules do.
2. State the TD(0) update and explain why its target is reasonable.
3. Compare TD and Monte Carlo in bias, variance and practicality.
4. State and use the SARSA and Q-learning updates, and explain on-policy vs off-policy.
5. Explain how Dyna speeds up learning by replaying a learned model.

---

## 8.1 Running Averages and Step Sizes

- Suppose numbers $X_1, X_2, \dots$ arrive one at a time, and we want their mean without storing them all.
- With $\hat x_n = \frac1n\sum_{i\le n}X_i$, a little algebra gives

$$
\hat x_n = \hat x_{n-1} + \frac{1}{n}\big(X_n - \hat x_{n-1}\big).
$$

- **General form**, used everywhere in RL:

$$
\text{new estimate} = \text{old estimate} + \alpha\,\big(\text{target} - \text{old estimate}\big).
$$

  $\alpha \in (0,1]$ is the **step size** (learning rate); "target − old estimate" is an **error** to be corrected.
- **Step-size schedules**:
  - $\alpha_n = 1/n$: the exact sample mean. All samples weigh the same.
  - **Constant $\alpha$**: an exponentially weighted average. A sample $k$ steps old has weight $\alpha(1-\alpha)^k$. Good when the target **drifts** (nonstationary), as it does inside control algorithms.
  - **Classic convergence conditions** (Robbins–Monro): $\sum_n\alpha_n = \infty$ (you can always move far enough) and $\sum_n\alpha_n^2 < \infty$ (noise eventually averages out). $\alpha_n = 1/n$ satisfies both.
- **In practice**, $1/n$ decays too fast when the early estimates are bad: it takes forever to forget them. Slower decays such as $1/\sqrt{n}$, or a small constant, usually work better. (Note that $1/\sqrt n$ breaks the second classic condition, because $\sum_n 1/n = \infty$. Its use rests on practice and on other analyses.)

---

## 8.2 TD(0): Learning From One Step

- Monte Carlo waits until the episode ends to see $G_t$. Can we learn **after a single step**?
- **Idea**: $G_t = R_t + \gamma G_{t+1}$, and our current estimate of $\mathbb{E}[G_{t+1}]$ is $v(S_{t+1})$. So use $R_t + \gamma v(S_{t+1})$ as the target.
- **TD(0) update** (after observing $S_t, R_t, S_{t+1}$ while following $\pi$):

$$
v(S_t) \leftarrow v(S_t) + \alpha_t\,\delta_t, \qquad \delta_t = R_t + \gamma\, v(S_{t+1}) - v(S_t).
$$

  All other states keep their values.
- **Symbols**:
  - $v$: the current table of estimates (updated over time; so $v(S_t)$ is random).
  - $\delta_t$: the **TD error**, random. "How much better the step went than expected".
  - $\alpha_t$: step size, fixed by a schedule.
  - At a terminal $S_{t+1}$, use $v(S_{t+1}) = 0$.
- **Bootstrapping**: the target uses our own current estimate $v(S_{t+1})$. MC targets don't bootstrap; dynamic programming does (it uses $v$ of next states too).

### Why the Target Makes Sense

- If $v$ were already correct ($v = v_\pi$), then

$$
\mathbb{E}_\pi\big[R_t + \gamma v_\pi(S_{t+1}) \mid S_t = s\big] = r_\pi(s) + \gamma\sum_{s'}P_\pi(s,s')v_\pi(s') = (T_\pi v_\pi)(s) = v_\pi(s).
$$

  So on average the TD error is zero exactly at the right answer.
- More generally, the expected TD target is $(T_\pi v)(s)$: **TD is policy evaluation ($v \leftarrow T_\pi v$) with the expectation replaced by one sample, applied to one state at a time.**
- **Convergence (tabular)**: TD(0) converges to $v_\pi$ provided every state is updated infinitely often and the step sizes decay appropriately. The proof uses stochastic approximation theory and is not given here.

### Worked Example: TD by Hand

Student MDP (Chapter 3), policy "study when fresh, rest when tired", $\gamma = 0.9$, $\alpha = 0.5$, start with $v = (0, 0)$. Observed transitions:

1. F, Study, $R = 2$, next F: $\delta = 2 + 0.9\cdot 0 - 0 = 2$, so $v(F) = 0 + 0.5\cdot 2 = 1$.
2. F, Study, $R = 2$, next T: $\delta = 2 + 0.9\cdot 0 - 1 = 1$, so $v(F) = 1 + 0.5\cdot 1 = 1.5$.
3. T, Rest, $R = 0$, next F: $\delta = 0 + 0.9\cdot 1.5 - 0 = 1.35$, so $v(T) = 0 + 0.5\cdot 1.35 = 0.675$.

The Tired state got value from the Fresh state it leads to, **before** any episode ended. That's bootstrapping at work. With many more steps and decaying $\alpha$, the values approach $(14.71, 13.24)$.

---

## 8.3 TD vs Monte Carlo

<div align="center">

| | Monte Carlo | TD(0) |
| :-- | :-- | :-- |
| target | $G_t$ (full return) | $R_t + \gamma v(S_{t+1})$ |
| bias of target | unbiased | biased while $v$ is wrong |
| variance of target | high (sum of many random rewards) | low (one random reward + one random next state) |
| when it can update | end of episode | after every step |
| continuing tasks | needs truncation | works directly |
| uses the Markov property | no | yes (relies on it) |

</div>

- **Typical behaviour**: on Markov problems TD usually learns faster with a fixed amount of data, because its targets are less noisy.
- **Illustration**: a random walk on a line of 5 states that starts in the middle, with a reward of 1 only for leaving at the right end. The figure shows the error of the value estimates against the number of episodes, for MC and TD at two step sizes each, averaged over 200 runs. TD's curves drop faster. A larger constant step size learns faster at first but levels off at a higher, noisier error.

![Error against episodes for TD and Monte Carlo at two step sizes each on a five-state random walk](figures/td-vs-mc-random-walk.svg)

*Simulated with a fixed seed. All estimates start at 0.5; the true values are 1/6, 2/6, …, 5/6.*

- **Batch view** [K]: given a fixed dataset replayed until convergence, MC finds the values that best fit the observed returns, while TD finds the exact values of the **maximum-likelihood Markov model** of the data ("certainty equivalence"). When the problem really is Markov, the TD answer generalizes better. (Sutton & Barto, §6.3.)
- **When MC can be better**: when the state isn't really Markov (partial observability), because MC doesn't rely on the Markov property.

---

## 8.4 SARSA: TD for Control

- For control without a model we need **action values** (Chapter 7). Apply the TD idea to $q$:

$$
q(S_t, A_t) \leftarrow q(S_t, A_t) + \alpha_t\big[R_t + \gamma\, q(S_{t+1}, A_{t+1}) - q(S_t, A_t)\big].
$$

- The name comes from the five quantities used: $(S_t, A_t, R_t, S_{t+1}, A_{t+1})$.
- **Algorithm (SARSA)**:
  1. In $S_t$, pick $A_t$ $\varepsilon$-greedily w.r.t. $q$.
  2. Observe $R_t$, $S_{t+1}$; pick $A_{t+1}$ $\varepsilon$-greedily w.r.t. $q$.
  3. Update $q(S_t, A_t)$ as above. Move on with $A_{t+1}$ (it **is** the next action taken).
- **On-policy**: it evaluates the very $\varepsilon$-greedy policy it follows, so it learns the values of "acting with exploration". Combined with greedy improvement, it is GPI with one-step sampled evaluation.
- **Expected SARSA** [K]: replace $q(S_{t+1}, A_{t+1})$ by its average under the policy, $\sum_a\pi(a\mid S_{t+1})q(S_{t+1},a)$. Same mean, less variance.

---

## 8.5 Q-Learning

### The Optimality Equation for Action Values

- **Optimal action value**: $q^\star(s,a) = r(s,a) + \gamma\sum_{s'}p(s'\mid s,a)\,v^\star(s')$, the value of taking $a$ now and then acting optimally.
- Since $v^\star(s') = \max_{a'}q^\star(s',a')$:

$$
q^\star(s,a) = r(s,a) + \gamma\sum_{s'}p(s'\mid s,a)\,\max_{a'}q^\star(s',a').
$$

- With $q^\star$ in hand, acting optimally needs no model: $\pi^\star(s) \in \arg\max_a q^\star(s,a)$.

### The Update

$$
q(S_t, A_t) \leftarrow q(S_t, A_t) + \alpha_t\Big[R_t + \gamma\max_{a'}q(S_{t+1}, a') - q(S_t, A_t)\Big].
$$

- **The target has the right mean**: if $q = q^\star$, then $\mathbb{E}[R_t + \gamma\max_{a'}q^\star(S_{t+1},a') \mid S_t = s, A_t = a]$ equals the right-hand side of the optimality equation, which is $q^\star(s,a)$. It is a sampled version of value iteration on $q$.
- **Off-policy**: the target uses the greedy next action **whatever action is actually taken next**. So the behaviour policy can explore freely ($\varepsilon$-greedy, random, even a human), while $q$ learns about the greedy policy.
- **Convergence (tabular)**: $q \to q^\star$ if every state–action pair is updated infinitely often with suitable step sizes (Watkins & Dayan, 1992).
- **History**: Q-learning was introduced in Chris Watkins' 1989 PhD thesis.

### Worked Example: Q-Learning by Hand

Student MDP, $\gamma = 0.9$, $\alpha = 0.5$, all $q = 0$. The agent explores and sees:

1. (F, Rest, $0$, F): target $= 0 + 0.9\max\{q(F,S), q(F,R)\} = 0$. $q(F,R)$ stays $0$.
2. (F, Study, $2$, T): target $= 2 + 0.9\max\{0, 0\} = 2$. $q(F,S) = 0 + 0.5\cdot 2 = 1$.
3. (T, Rest, $0$, F): target $= 0 + 0.9\max\{1, 0\} = 0.9$. $q(T,R) = 0.45$.
4. (F, Study, $2$, F): target $= 2 + 0.9\max\{1, 0\} = 2.9$. $q(F,S) = 1 + 0.5(2.9 - 1) = 1.95$.

Already, the greedy policy reads "Study in F, Rest in T" ($q(T,R) = 0.45 > 0 = q(T,S)$), the optimal policy, even though the values are still far from $q^\star$.

---

## 8.6 SARSA vs Q-Learning

- **Cliff path**: a grid where the shortest route from start to goal runs along the edge of a cliff; stepping off costs $-100$ and sends you back to the start; every step costs $-1$. The agent explores with a fixed $\varepsilon$.
  - **Q-learning** learns the values of the greedy policy, so it learns the edge route (optimal **if you never explore**). While it is still exploring, random steps sometimes throw it off the cliff, so its **reward during learning** is worse.
  - **SARSA** learns the values of the $\varepsilon$-greedy policy it actually follows, so it learns a safer route away from the edge, and earns more while exploring.
  - If $\varepsilon \to 0$, both converge to the optimal route.

![A 4 by 12 grid with a cliff along the bottom and the routes learned by SARSA and Q-learning, and their reward per episode](figures/cliff-walk.svg)

*Simulated: $\varepsilon = 0.1$, $\alpha = 0.5$, $\gamma = 1$, averaged over 30 runs of 500 episodes. Q-learning's route is shorter, but with exploration switched on it falls off more often, so it earns less per episode.*
- **Which to use**: Q-learning when you care about the final greedy policy and exploration mistakes are cheap (simulation). SARSA when mistakes during learning are costly.
- **The GPI spectrum**: Monte Carlo control, SARSA and Q-learning all alternate evaluation and improvement. They differ in how much they sample (whole episode vs one step) and in which policy they evaluate (behaviour vs greedy).

---

## 8.7 Dyna: Learning a Model and Replaying It

- **Problem**: in one-step TD and Q-learning, reward information travels **backward one step per visit**. In a long corridor with a reward at the end, it takes many episodes before the start state learns anything.
- **Idea**: every real transition $(s, a, r, s')$ is also stored in a **model** (for a deterministic world, a table "from $(s,a)$ you get $r$ and $s'$”). Between real steps, **replay** transitions from the model as extra training data.
- **Algorithm (Dyna-Q)**, after each real step:
  1. **Direct RL**: Q-learning update on the real transition.
  2. **Model learning**: record $(s,a) \mapsto (r, s')$.
  3. **Planning**: repeat $n$ times: pick a previously seen $(\tilde s, \tilde a)$ at random, look up $(\tilde r, \tilde s')$ in the model, apply the Q-learning update to it.
- **Why it helps**: with $n$ planning steps per real step, value information propagates many steps back per episode, so far fewer real interactions are needed. Real experience is expensive and computation is cheap.
- **Caveats**: if the environment changes, the model can become wrong, and planning then spreads outdated information. Adding a small exploration bonus for long-unvisited pairs (Dyna-Q+) helps.
- **Connection**: Dyna is the ancestor of **experience replay** in DQN (Chapter 11), which replays real stored transitions rather than model predictions.

---

## 8.8 Exploration Schedules

- **$\varepsilon$-greedy with decay**: start with large $\varepsilon$ (lots of exploration) and decay it, e.g. linearly from 1 to 0.05 over the first part of training, or as $\varepsilon_t = c/t$.
- **Optimistic initial values**: initialize $q$ high (above any achievable return). Every tried action then looks disappointing, which pushes the agent to try the others. Simple and effective in tabular problems; it fades out on its own.
- **Softmax (Boltzmann) exploration**: choose $a$ with probability $\propto e^{q(s,a)/\tau}$. Better-looking actions are tried more often, and a temperature $\tau$ controls how random the choice is.
- **Optimism with confidence bonuses** (UCB) is the principled version; it is developed in Chapter 15.

---

## 8.9 Where It Is Used

- **TD learning** powered TD-Gammon (backgammon, early 1990s) and is the critic inside actor-critic and PPO (Chapters 12–13).
- **Q-learning** is the base of DQN and its descendants (Chapter 11), and is used directly in small control problems: traffic signals, network routing, simple game AI.
- **TD errors** have a famous parallel in neuroscience: dopamine neuron firing resembles a reward-prediction error. (Schultz, Dayan & Montague, 1997.)
- **Dyna-style planning** appears in modern model-based RL, which learns a model and trains on imagined experience.

---

## Key Takeaways

- Incremental form: **estimate ← estimate + $\alpha$ (target − estimate)**. $1/n$ gives the exact mean; constant $\alpha$ tracks drifting targets.
- **TD(0)**: target $R_t + \gamma v(S_{t+1})$. Its expectation is $T_\pi v$: a sampled policy-evaluation step. Biased while $v$ is wrong, but low variance, and it updates every step.
- **SARSA** (on-policy): target $R_t + \gamma q(S_{t+1}, A_{t+1})$.
- **Q-learning** (off-policy): target $R_t + \gamma\max_{a'}q(S_{t+1}, a')$, a sampled version of value iteration on $q^\star$.
- Q-learning learns the greedy policy's values; SARSA learns the exploring policy's values, which matters when exploration is risky.
- **Dyna**: store transitions in a model and replay them to spread value information faster.
