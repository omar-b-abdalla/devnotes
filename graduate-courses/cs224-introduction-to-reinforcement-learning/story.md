---
status: "published"
---

# Reinforcement Learning as One Story

*A tour of the whole subject for someone who has never met it. No formulas are needed to follow along; the chapters fill in the math.*

---

## The problem

Imagine you are a student with an exam in a month. Every evening you face the same small question: study tonight, or rest? Studying while you feel fresh moves you forward a lot. Studying while you are tired moves you forward a little and keeps you tired. Resting moves you forward not at all, but it brings your energy back.

Nobody hands you a rulebook for this. Nobody tells you, evening by evening, which choice was correct. You only find out over weeks, from how much progress piles up. A choice you make tonight may only pay off, or cost you, many evenings later.

That is the problem reinforcement learning (RL) exists to solve: **how should someone act, again and again, when each action changes the situation they will be in next, and the only feedback is a stream of numbers saying "that was good" or "that was bad"?**

Three things make this hard, and every idea in the subject is a response to one of them.

1. **Delayed consequences.** A good result today may be the result of a choice made long ago. Working out which earlier choice deserves the credit is the core difficulty.
2. **Uncertainty.** The same action does not always lead to the same outcome. Studying while fresh might leave you fresh, or might tire you out.
3. **No teacher.** Nobody labels the right answer. You must find good behaviour by trying things, and you can only learn about the options you actually try.

The rest of this story adds one idea at a time, each one appearing at the moment the previous ideas stop being enough.

---

## Idea 1: Write the problem down as states, actions and rewards

Before anything can be solved it needs a shape. RL describes the student, or the robot, or the game player, as an **agent** interacting with an **environment** in a loop:

![Agent and environment boxes joined by arrows for the action, the reward and the next state](figures/agent-environment-loop.svg)

*The loop.*

- the agent sees the current **state** (fresh or tired),
- picks an **action** (study or rest),
- receives a **reward**, a single number (how much progress was made tonight),
- and the environment moves to a new state.

A rule for picking actions is called a **policy**. "Study when fresh, rest when tired" is a policy. The goal is to find a policy that collects as much reward as possible over the long run, not just tonight.

**Where it is used:** this loop is the common language of game-playing programs, robot controllers, recommendation systems and the training of chatbots. Anything that acts repeatedly and gets scored fits it.

---

## Idea 2: Assume the present tells you everything you need

If tomorrow depended on your entire life history, nothing could be computed. So RL makes a simplifying promise called the **Markov property**: the next state depends only on the current state and the current action, not on how you got there.

A process with this property, but without actions, is a **Markov chain**. Think of a weather model where tomorrow's weather depends only on today's. With a table of "from this state, the chance of going to that state" you can predict the distribution of the weather two days ahead, ten days ahead, as far as you like.

What if the real world remembers more than one day? Then you widen the state. If a basketball player's next shot depends on their last two shots, define the state as "the last two shots". The widened process is Markov again. This trick is used constantly: a video-game agent often sees the last four frames stacked together, because one frame alone does not show which way the ball is moving.

Add actions and rewards to a Markov chain and you get a **Markov decision process (MDP)**, the standard mathematical model of an RL problem.

---

## Idea 3: Measure the long run with a discounted sum

"As much reward as possible over the long run" needs a number. Adding up rewards forever usually gives infinity, and infinity cannot be compared with infinity. The fix is **discounting**: a reward $k$ steps in the future counts $\gamma^k$ times as much as a reward now, for some number $\gamma$ between 0 and 1. This total is called the **return**.

With $\gamma = 0.9$, a reward of 1 every evening forever is worth $1 + 0.9 + 0.81 + \dots = 10$. That's a finite number. Discounting also expresses a reasonable preference: a reward now is more certain than one far in the future.

---

## Idea 4: Value, and the equation that ties values together

The single most useful object in RL is the **value** of a state: the expected return you will collect starting from that state, if you follow a given policy. It answers "how good is it to be here?"

The key observation is that values are linked to each other. The value of being fresh tonight equals tonight's expected reward, plus $\gamma$ times the expected value of wherever you end up tomorrow. This one-step relationship is the **Bellman equation**, and almost every algorithm in the subject is a way of solving it, approximating it or sampling from it.

Here is the student problem with real numbers. Studying fresh earns 2 and leaves you fresh with chance 0.6, tired with chance 0.4. Studying tired earns 0.5 and keeps you tired. Resting earns 0 and makes you fresh. With $\gamma = 0.9$:

![Two states, Fresh and Tired, with arrows for Study and Rest and their rewards](figures/student-mdp.svg)

*The student problem as a picture.*

- Policy "always study": fresh is worth about 8.3, tired is worth 5.
- Policy "study when fresh, rest when tired": fresh is worth about 14.7, tired about 13.2.

Resting earns nothing tonight, yet the second policy is far better. That gap is the whole point of thinking in values instead of immediate rewards.

---

## Idea 5: If you know the rules, compute the answer (dynamic programming)

Suppose you know every probability and every reward, so you have the full model. Then you can compute the best policy without ever acting. This is **dynamic programming**.

- **Backward induction** handles a game with a fixed number of steps: solve the last step first, then the one before it, and so on back to the start.
- **Value iteration** handles the never-ending case: start with any guess of the values and repeatedly apply "best immediate reward plus discounted value of the next state". Each sweep shrinks the error by a factor of $\gamma$, so the guesses converge to the optimal values from any starting point. The reason is that this update is a **contraction**: it always pulls any two guesses closer together.
- **Policy iteration** alternates two steps: compute the exact values of your current policy, then switch, in every state, to whichever action looks best given those values. Each switch never makes things worse, and since there are finitely many policies it must stop at an optimal one. On the student problem it goes "always rest" → "always study" → "study fresh, rest tired" and stops.

![Animation: value iteration on a 5 by 5 grid, the values spreading out from the goal sweep by sweep](figures/value-iteration.gif)

*Value iteration on a small grid world. The numbers are the current guesses of each square's value, and the arrows are the best move under those guesses.*

**Where it is used:** route planning, inventory control, scheduling, and anywhere a reliable model exists. It is also the theoretical backbone that every later method approximates.

---

## Idea 6: When you don't know the rules, learn from experience

In most real problems nobody hands you the probabilities. A robot does not know the physics of its gripper; a game agent does not know the opponent's habits. You only have experience: sequences of states, actions and rewards. Methods that work from experience alone are called **model-free**.

**Monte Carlo methods** take the simplest route. To estimate the value of a state, play many episodes, record the return that followed each visit to the state, and average those returns. If three evenings starting fresh led to returns of 12, 15 and 16, your estimate is about 14.3. Averages of honest samples are unbiased, but returns are noisy, and you must wait until an episode ends before learning anything.

To improve a policy without a model you need values of *actions*, not just states, because without a model you cannot look one step ahead to compare actions. These action values are called **q-values**. And you need **exploration**. If you always pick the action that currently looks best, you never learn whether the others are better. A common fix is **$\varepsilon$-greedy**: act greedily most of the time, but with small probability $\varepsilon$ pick at random.

Sometimes you want to learn about one policy while behaving with another, for example learning the greedy policy while exploring. **Importance sampling** reweights each observed return by how much more or less likely the target policy was to produce it. It is correct on average, but its variance can be enormous.

---

## Idea 7: Learn from a guess about the next step (temporal-difference learning)

Waiting for a whole episode is slow and noisy. **Temporal-difference (TD) learning** updates right away, after a single step: it nudges the value of the current state toward "the reward just received plus $\gamma$ times my current estimate of the next state's value". Using your own estimate inside the target is called **bootstrapping**. It adds a little bias, because the estimate may be wrong, but it cuts variance a lot and allows learning in the middle of an episode, even in tasks that never end.

![Error against episodes for TD and Monte Carlo at two step sizes each on a five-state random walk](figures/td-vs-mc-random-walk.svg)

*A small experiment: on a five-state random walk, TD's estimates get closer to the truth faster than Monte Carlo's.*

Apply the same idea to q-values while following the policy itself and you get **SARSA**. Use the best next action in the target, whatever you actually do next, and you get **Q-learning**, which learns the optimal policy's values while exploring freely. Q-learning is the workhorse of the field. **Dyna** adds a twist: remember past transitions and replay them in between real steps, squeezing more learning out of each experience.

**Where it is used:** Q-learning variants run in robotics prototypes, elevator and traffic-light control studies, and as the basis of the deep methods below.

---

## Idea 8: Too many states? Generalize with features

A table with one entry per state is fine for two states. It is hopeless for a video game, where the screen alone allows more configurations than there are atoms in the universe. The fix is **function approximation**: describe each state by a few **features** (distance to the nearest ghost, number of pellets left) and represent its value as a weighted sum of those features. Learning now means adjusting a handful of weights, and what you learn in one state carries over to similar ones.

![The true values of a 1000-state random walk as a smooth curve, with a ten-step staircase over it](figures/state-aggregation.svg)

*The simplest features: group 1,000 states into 10 blocks and learn one number per block.*

This comes with a warning. When you combine function approximation, bootstrapping and off-policy learning, the estimates can blow up to infinity even in tiny problems. This combination is known as the **deadly triad**, and much of the later engineering exists to keep it in check.

---

## Idea 9: Let the machine pick its own features (neural networks)

Hand-made features have a catch: to choose good features for a game, you already need to understand how to play it. **Neural networks** learn features automatically. A network is a stack of simple units, each computing a weighted sum followed by a nonlinear squash. The nonlinearity matters: without it the whole stack would collapse into one weighted sum. Networks are trained by **gradient descent**, repeatedly nudging every weight in the direction that reduces the error. In practice this is done on small random batches of data (**stochastic gradient descent**), with refinements like **Adam** that give each weight its own adaptive step size. **Convolutional networks** build in the fact that an object is the same object wherever it appears in an image.

![The four XOR points on a square with a line that fails to separate them, and a small network of OR, NAND and AND](figures/xor-and-network.svg)

*A problem one layer can't solve and two layers can.*

---

## Idea 10: Put the network inside Q-learning (deep Q-networks)

Replace the q-table with a network that reads raw screen pixels, and you have the deep Q-network (**DQN**), which in the mid-2010s learned dozens of Atari games from the screen and the score alone. Making it stable took a few fixes, each aimed at a specific failure:

- **experience replay**: train on random samples from a memory of past transitions, so consecutive, highly similar frames don't dominate;
- **target networks**: compute targets with a frozen copy of the network, so the target doesn't move every time the weights move;
- **Double DQN**: choose the best next action with one network and score it with the other, because taking the max of noisy estimates systematically overestimates;
- **prioritized replay** and **dueling** architectures: replay surprising transitions more often, and separate "how good is this state" from "how much better is this action".

![Environment, replay buffer, online network, loss and target network joined in a loop](figures/dqn-loop.svg)

*DQN's moving parts.*

---

## Idea 11: Optimize the policy directly (policy gradients)

Q-learning learns values and derives a policy from them, which gets awkward when actions are continuous (how hard to turn a steering wheel) or when a deliberately random policy is best (rock-paper-scissors). **Policy gradient** methods parameterize the policy itself, say as a network that outputs action probabilities, and climb the gradient of expected return. The **policy gradient theorem** gives a usable formula: increase the log-probability of each action you took, weighted by how good the outcome was. The simplest such algorithm is **REINFORCE**.

Its weakness is high variance: outcomes are noisy, so gradient estimates are noisy and learning is slow. Two fixes follow naturally. Subtracting a **baseline** (the expected outcome from that state) leaves the gradient unbiased but less noisy. The result is the **advantage**: how much better an action was than average. Learning that baseline with a value estimate gives **actor-critic** methods: an actor that picks actions and a critic that judges them.

![Actor and critic boxes exchanging actions, rewards and the TD error with the environment](figures/actor-critic.svg)

*Actor and critic.*

---

## Idea 12: Don't change the policy too much at once (TRPO and PPO)

A small change in network weights can cause a big change in behaviour, and one bad update can wreck a good policy. **Trust-region** methods limit how far each update moves the policy, measuring distance with the **KL divergence** between the old and new action distributions. **TRPO** enforces this as a hard constraint. **PPO** gets most of the benefit with a simple trick: clip the objective so there is no reward for moving an action's probability more than about 20% away from the old policy. Advantages are usually estimated with **GAE**, which blends short-horizon and long-horizon estimates with one knob to trade bias against variance.

![The clipped objective against the probability ratio, for a positive and a negative advantage](figures/ppo-clip.svg)

*PPO's objective: no extra credit for moving an action's probability further than the shaded band.*

**Where it is used:** PPO is the default policy optimizer in robotics simulation, game agents, and the fine-tuning of large language models.

---

## Idea 13: Sequence models meet RL (transformers and RLHF)

The two fields now feed each other in both directions. **Transformers**, the architecture behind modern language models, use **attention** to let every position in a sequence look at every other. The **Decision Transformer** treats a trajectory as a sentence of returns, states and actions: ask for a high return and it predicts the actions that tend to achieve it. In the other direction, **RL from human feedback (RLHF)** trains chatbots. People compare pairs of answers, a **reward model** learns to predict which answer they prefer, and PPO then fine-tunes the language model to score highly while a KL penalty keeps it close to its original behaviour. Newer variants such as **GRPO** drop the critic: they sample a group of answers to the same question and score each one against the group's average.

---

## Idea 14: Think before you move (bandits and tree search)

The final idea returns to exploration, in its purest form. A **multi-armed bandit** is a row of slot machines with unknown payouts: no states, just the question of which to try next. Always pulling the best-looking arm can lock onto a bad one forever. **UCB** fixes this with optimism: score each arm by its average payout plus a bonus that is large when the arm has been tried only a few times, and pull the highest score.

Apply that rule at every node of a game tree and you get **Monte Carlo tree search (MCTS)**: repeatedly walk down the tree choosing moves by UCB, add a new position, play out a fast simulated game, and pass the result back up. Instead of relying only on learned values, the agent *spends computation at decision time* exploring the moves in front of it. **AlphaGo** combined MCTS with a policy network that suggests moves and a value network that judges positions, and beat the world's best Go players in 2016.

![A small game tree: X chooses Left or Right, then O chooses a reply](figures/toy-game-tree.svg)

*Why searching beats averaging: Left wins more often against random replies, but loses to the right one.*

---

## How it all fits

Read back over the story and you'll see one equation and one tension running through everything.

The equation is Bellman's: *the value of where you are equals what you get now plus the discounted value of where you go next.* Dynamic programming solves it exactly. Monte Carlo and TD sample it. Q-learning samples its optimal version. Function approximation and neural networks represent its solution compactly. Policy gradients use it to build critics and advantages.

The tension is between **exploiting** what you know and **exploring** what you don't, from $\varepsilon$-greedy and exploring starts to UCB and tree search.

Everything else is about making these two ideas work when the world is large, noisy and unknown.
