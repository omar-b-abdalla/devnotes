---
status: "published"
---

# Chapter 11: Deep Q-Learning

## Table of Contents

- [Chapter 11: Deep Q-Learning](#chapter-11-deep-q-learning)
  - [Table of Contents](#table-of-contents)
  - [Objectives](#objectives)
  - [11.1 Neural TD](#111-neural-td)
  - [11.2 TD-Gammon](#112-td-gammon)
  - [11.3 Naive Neural Q-Learning and Why It Breaks](#113-naive-neural-q-learning-and-why-it-breaks)
  - [11.4 DQN](#114-dqn)
    - [Experience Replay](#experience-replay)
    - [Target Networks](#target-networks)
    - [The Full Algorithm](#the-full-algorithm)
  - [11.5 Overestimation and Double DQN](#115-overestimation-and-double-dqn)
    - [Worked Example: The Max of Noisy Zeros](#worked-example-the-max-of-noisy-zeros)
  - [11.6 Which Transitions to Replay](#116-which-transitions-to-replay)
    - [Prioritized Experience Replay](#prioritized-experience-replay)
  - [11.7 Dueling Networks](#117-dueling-networks)
  - [11.8 Practical Notes and Limits](#118-practical-notes-and-limits)
  - [Key Takeaways](#key-takeaways)

## Objectives

1. Write the neural TD update and explain why it is not a true gradient method.
2. Explain the instabilities of naive neural Q-learning.
3. Describe DQN's two key fixes, experience replay and target networks, and the problem each solves.
4. Show why the max over noisy estimates overestimates, and how Double DQN corrects it.
5. Describe prioritized replay (with its importance-sampling correction) and the dueling architecture.

---

## 11.1 Neural TD

- Chapter 9's linear values $\theta^\top x(s)$ needed hand-made features. Replace them by a neural network $v_\theta(s)$ (Chapter 10) that learns its own features.
- **Neural TD(0)** for a fixed policy $\pi$: the semi-gradient update with a nonlinear $v_\theta$,

$$
\theta_{t+1} = \theta_t + \alpha_t\,\delta_t\,\nabla_\theta v_{\theta_t}(S_t), \qquad \delta_t = R_t + \gamma v_{\theta_t}(S_{t+1}) - v_{\theta_t}(S_t).
$$

  Use $v = 0$ at terminal states.
- **Why it moves the value toward the target**: by first-order Taylor,

$$
v_{\theta_{t+1}}(S_t) \approx v_{\theta_t}(S_t) + \nabla v_{\theta_t}(S_t)^\top(\theta_{t+1} - \theta_t) = v_{\theta_t}(S_t) + \alpha_t\,\delta_t\,\|\nabla v_{\theta_t}(S_t)\|^2.
$$

  Since $\|\nabla v\|^2 \ge 0$, the value at $S_t$ moves in the direction of $\delta_t$: up if the step went better than expected, down if worse.
- **Side effects**: changing $\theta$ changes the value of **every** state, not only $S_t$. That is generalization, and also the source of instability.
- With linear $v_\theta = \theta^\top x$, $\nabla v_\theta = x$ and this is exactly linear TD.
- **Not a gradient of anything**: the target is held fixed while differentiating, so there is no loss function this procedure is guaranteed to decrease. Convergence guarantees for the nonlinear case are weak.

---

## 11.2 TD-Gammon

- **Early 1990s**: Gerald Tesauro trained a neural network to evaluate backgammon positions with TD learning, purely by **self-play**: the program played against itself and learned from the outcomes.
- The network had one hidden layer. Its later versions played close to the level of the best human players, and changed how experts played some opening moves.
- **Why it worked so well**: backgammon's dice add natural randomness, so self-play explored widely without extra tricks, and the value function was smooth.
- Attempts to repeat this success in other games (chess, Go) at the time were less successful, and deep RL waited about twenty years for its next big result.

---

## 11.3 Naive Neural Q-Learning and Why It Breaks

- For control, approximate action values with a network $q_\theta(s,a)$ and apply the Q-learning target (Chapter 8):

$$
\theta \leftarrow \theta + \alpha\Big[R_t + \gamma\max_{a'}q_\theta(S_{t+1},a') - q_\theta(S_t,A_t)\Big]\nabla_\theta q_\theta(S_t,A_t).
$$

- Run online, this is often unstable. There are three reasons:
  1. **Correlated data**: consecutive transitions are nearly identical (two neighbouring video frames). SGD assumes roughly independent samples; correlated streams make the network overfit to the recent past and forget the rest.
  2. **Moving target**: the target $R_t + \gamma\max_{a'}q_\theta(S_{t+1},a')$ uses the same $\theta$ being updated. Each step moves the target too, which can produce oscillation or divergence. It is like chasing your own shadow.
  3. **Deadly triad** (Chapter 9): function approximation + bootstrapping + off-policy learning, all at once.

---

## 11.4 DQN

The **Deep Q-Network** (DQN; Mnih et al., 2013 preprint, 2015 *Nature*) learned to play dozens of Atari 2600 games **from raw pixels and the score**, with one architecture and one set of hyperparameters. (The 2015 paper reports results on 49 games.)

- **Input**: the last 4 frames, grey-scaled and downsampled (frame stacking makes the state closer to Markov, since one frame doesn't show motion).
- **Network**: convolutional layers, then fully connected layers.
- **Output**: one $q$-value **per action** in a single forward pass, so $\max_a$ needs no extra passes.

### Experience Replay

- Store every transition $(s, a, r, s', \text{done})$ in a **replay buffer** holding the last $N$ transitions (e.g. one million).
- Train on **random mini-batches** drawn from the buffer.
- **Problem it solves**: random sampling breaks the correlation between consecutive samples, and each transition is reused many times, which saves data.
- It is possible because Q-learning is **off-policy**: old transitions, generated by older policies, are still valid training data for the greedy target.

### Target Networks

- Keep a second copy of the weights, $\theta^-$, frozen most of the time. Compute targets with it:

$$
y = r + \gamma\,(1 - \text{done})\,\max_{a'}q_{\theta^-}(s', a').
$$

- Copy $\theta^- \leftarrow \theta$ every $C$ steps (e.g. every 10,000 updates). A common variant uses a slow blend instead, $\theta^- \leftarrow \tau\theta + (1-\tau)\theta^-$ with small $\tau$.
- **Problem it solves**: for $C$ steps the targets stay fixed, so each phase is an ordinary regression problem with a stationary target.

### The Full Algorithm

1. Initialize $q_\theta$ randomly, set $\theta^- = \theta$, and start with an empty buffer.
2. For each step:
   1. In state $s$, choose $a$ $\varepsilon$-greedily w.r.t. $q_\theta$ ($\varepsilon$ decays from 1 to about 0.1 early in training).
   2. Execute $a$; observe $r$, $s'$, done; store the transition.
   3. Sample a mini-batch from the buffer. For each sample compute $y$ with $\theta^-$.
   4. Take an SGD (or Adam) step on the loss

      $$
      \mathcal{L}(\theta) = \frac{1}{|B|}\sum_{(s,a,r,s')\in B}\big(y - q_\theta(s,a)\big)^2,
      $$

      with $y$ treated as a constant.
   5. Every $C$ steps set $\theta^- \leftarrow \theta$.

- **Other details from the original**: rewards clipped to $[-1, 1]$ so one learning rate fits all games; the TD error clipped to $[-1, 1]$, which amounts to the Huber loss (quadratic near 0, linear far away) instead of the squared loss and limits the effect of huge TD errors.

![Environment, replay buffer, online network, loss and target network joined in a loop](figures/dqn-loop.svg)

*The online network acts and learns. The target network only supplies targets, and is overwritten with the online weights every $C$ steps.*

---

## 11.5 Overestimation and Double DQN

- **The issue**: the target uses $\max_{a'}\hat q(s', a')$ over **noisy** estimates. The maximum of noisy numbers is biased upward:

$$
\mathbb{E}\big[\max_a \hat q(s,a)\big] \;\ge\; \max_a \mathbb{E}\big[\hat q(s,a)\big].
$$

  (The max is a convex function, so this is Jensen's inequality; intuitively, the max picks whichever estimate happened to come out too high.)
- Bootstrapping then copies this upward bias into earlier states, so overestimates spread.

### Worked Example: The Max of Noisy Zeros

Two actions, both truly worth 0. Each estimate is independently $+1$ or $-1$ with probability $1/2$.

<div align="center">

| $\hat q(a_1)$ | $\hat q(a_2)$ | max |
| :--: | :--: | :--: |
| $+1$ | $+1$ | $+1$ |
| $+1$ | $-1$ | $+1$ |
| $-1$ | $+1$ | $+1$ |
| $-1$ | $-1$ | $-1$ |

</div>

$\mathbb{E}[\max] = \frac14(1 + 1 + 1 - 1) = 0.5$, though the true max is 0. More actions make this worse.

![Bar chart of the expected maximum of n coin-flip estimates, for n from 1 to 10](figures/max-bias.svg)

*The same calculation for more actions: with $n$ actions the expected maximum is $1 - 2^{1-n}$. Every action is truly worth 0.*

- **Fix: decouple choosing from scoring.** The bias comes from using the **same** noisy estimate both to pick the best action and to report its value. **Double Q-learning** (van Hasselt, 2010) keeps two estimators: one chooses, the other evaluates.
- **Double DQN** (van Hasselt, Guez & Silver, 2016) reuses the networks DQN already has: the online network chooses, the target network evaluates:

$$
y = r + \gamma\, q_{\theta^-}\Big(s',\ \arg\max_{a'} q_\theta(s', a')\Big).
$$

- If the two estimators' errors are independent, an action chosen because its error came out high under $\theta$ isn't systematically high under $\theta^-$. This removes much of the upward bias for almost no extra cost.

---

## 11.6 Which Transitions to Replay

- Uniform replay treats every stored transition as equally useful. They aren't: most transitions in a mostly-learned region have TD error near 0 and teach almost nothing.
- **Order matters too**: if a reward is found at the end of a long path, replaying that path **backwards** propagates the reward to the start in a single pass, whereas forward replay moves it one step per pass. (This is the same propagation issue Dyna addresses in Chapter 8.)

### Prioritized Experience Replay

(Schaul et al., 2016.)

- Give each transition $i$ a **priority** based on its last TD error: $p_i = |\delta_i| + \epsilon$. The small $\epsilon > 0$ keeps every transition possible.
- Sample with probability

$$
P(i) = \frac{p_i^{\,\alpha}}{\sum_k p_k^{\,\alpha}}.
$$

  $\alpha = 0$ is uniform replay; $\alpha = 1$ is fully proportional.
- **The catch**: sampling non-uniformly changes the distribution of training data, which biases the expected update.
- **Correction, importance sampling (Chapter 7)**: weight each sample's loss by

$$
w_i = \Big(\frac{1}{N\cdot P(i)}\Big)^{\beta},
$$

  normalized by $\max_i w_i$ for stability. $\beta = 1$ fully corrects the bias; in practice $\beta$ is annealed toward 1 by the end of training.
- **Effect**: learning concentrates on surprising transitions and is often substantially faster.

---

## 11.7 Dueling Networks

(Wang et al., 2016.)

- **Observation**: in many states the action hardly matters (no enemy nearby: every move is about as good). What matters is how good the state is.
- **Advantage**: $A(s,a) = q(s,a) - v(s)$, how much better action $a$ is than the policy's average in state $s$.
- **Dueling architecture**: after shared convolutional layers, split into two heads, one estimating $v(s)$ (a single number) and one estimating $A(s,a)$ (one number per action). Combine them:

$$
q(s,a) = v(s) + \Big(A(s,a) - \frac{1}{|\mathcal{A}|}\sum_{a'}A(s,a')\Big).
$$

- **Why subtract the mean**: without it, adding a constant to $v$ and subtracting it from every $A$ gives the same $q$, so the two heads aren't separately determined (not **identifiable**). Subtracting the mean pins the advantages to average zero.
- **Why it helps**: every update to any action's $q$ also updates the shared $v(s)$, so state values are learned from every sample. That helps most when there are many similar actions.

---

## 11.8 Practical Notes and Limits

- **Combining improvements**: Double DQN, prioritized replay, dueling heads, multi-step returns and others combine well. The "Rainbow" agent (Hessel et al., 2018) combined six extensions of DQN.
- **Gradient clipping** and the **Huber loss** guard against rare huge TD errors.
- **Limits of DQN**:
  - the $\max_a$ needs a **finite, small action set**, so it doesn't apply directly to continuous control (steering angles, joint torques);
  - it learns a **deterministic** greedy policy, which is poor when randomness is needed;
  - it uses huge amounts of experience (Atari agents trained on tens of millions of frames).
- These limits motivate **policy gradient** methods (Chapter 12).

---

## Key Takeaways

- **Neural TD**: $\theta \mathrel{+}= \alpha\delta_t\nabla v_\theta(S_t)$. It moves $v(S_t)$ toward the target but changes all states, and isn't a true gradient method.
- Naive neural Q-learning suffers from **correlated samples**, a **moving target** and the **deadly triad**.
- **DQN** = Q-learning + CNN + **experience replay** (decorrelates, reuses data) + **target network** (freezes targets for $C$ steps).
- $\mathbb{E}[\max\hat q] \ge \max\mathbb{E}[\hat q]$: **overestimation**. **Double DQN**: choose with $\theta$, evaluate with $\theta^-$.
- **Prioritized replay**: sample $\propto |\delta|^\alpha$; correct with IS weights $(NP(i))^{-\beta}$.
- **Dueling**: $q = v + (A - \text{mean}\,A)$; state values learn from every update.
