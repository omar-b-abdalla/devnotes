---
status: "published"
---

# Chapter 1: The Reinforcement Learning Problem

## Table of Contents

- [Chapter 1: The Reinforcement Learning Problem](#chapter-1-the-reinforcement-learning-problem)
  - [Table of Contents](#table-of-contents)
  - [Objectives](#objectives)
  - [1.1 Learning From Consequences](#11-learning-from-consequences)
  - [1.2 The Agent–Environment Loop](#12-the-agentenvironment-loop)
    - [The Pieces](#the-pieces)
    - [The Goal](#the-goal)
  - [1.3 How RL Differs From Other Kinds of Learning](#13-how-rl-differs-from-other-kinds-of-learning)
  - [1.4 What Makes RL Hard](#14-what-makes-rl-hard)
  - [1.5 Worked Example: A Thermostat](#15-worked-example-a-thermostat)
  - [1.6 Model-Based vs Model-Free](#16-model-based-vs-model-free)
  - [1.7 Where RL Is Used](#17-where-rl-is-used)
  - [1.8 Roadmap of These Notes](#18-roadmap-of-these-notes)
  - [Key Takeaways](#key-takeaways)

## Objectives

1. Describe the problem reinforcement learning (RL) solves in one sentence.
2. Name the parts of the agent–environment loop: state, action, reward, policy.
3. Explain how RL differs from supervised, unsupervised and online learning.
4. List the three difficulties every RL method has to face.
5. Tell model-based methods from model-free ones.

---

## 1.1 Learning From Consequences

- Most of what people learn, they learn by **acting and seeing what happens**: riding a bike, playing a game, cooking. Nobody gives you the correct muscle movement for every moment. You try something, you fall or you don't, and you adjust.
- **Reinforcement learning** is the study of algorithms that learn this way: an agent takes actions, receives numerical feedback, and improves its behaviour to collect more feedback over time.
- What makes this different from just "optimizing a function" is that **actions change the situation**. The move you make now decides which positions you will face later.

---

## 1.2 The Agent–Environment Loop

![Agent and environment boxes joined by arrows for the action, the reward and the next state](figures/agent-environment-loop.svg)

*One turn of the loop. Everything else in these notes happens inside it.*

### The Pieces

- **Agent**: the decision maker (a program, a robot controller, a game player).
- **Environment**: everything outside the agent that responds to its actions.
- **Time step** $t = 0, 1, 2, \dots$: decisions happen at discrete moments.
- **State** $S_t$: a description of the situation at time $t$. Capital letter because it is **random**: before the game starts, we don't know which state we will be in at step 5.
- **Action** $A_t$: what the agent chooses to do at time $t$.
- **Reward** $R_t$: a single real number the environment returns after the agent takes $A_t$ in $S_t$. It says how good that step was.
- **Policy** $\pi$: the agent's rule for choosing actions. It can be deterministic ("in state $s$ always do $a$") or random ("in state $s$ do $a$ with probability $0.7$").

One run of the loop produces a sequence called a **trajectory**:

$$
S_0,\ A_0,\ R_0,\ S_1,\ A_1,\ R_1,\ S_2,\ \dots
$$

- **Indexing convention.** In these notes the reward for acting at time $t$ is called $R_t$, so $S_t, A_t, R_t$ share an index. Sutton & Barto's textbook calls the same reward $R_{t+1}$. Both conventions describe the same thing; the formulas just shift by one. Watch for this whenever you read another source.

### The Goal

- The agent wants to maximize the **total reward collected over time**, not the reward of the current step.
- In later chapters this "total" becomes the **discounted return** $G_0 = R_0 + \gamma R_1 + \gamma^2 R_2 + \cdots$ with $0 \le \gamma < 1$. For now, "lots of reward over the long run" is enough.
- **The reward hypothesis**: the working assumption that any goal we care about can be expressed as maximizing the expected sum of a scalar reward. It is an assumption, not a theorem. The name comes from Sutton & Barto's textbook.

---

## 1.3 How RL Differs From Other Kinds of Learning

<div align="center">

| Setting | What you get | What you want | Do your choices affect future data? |
| :-- | :-- | :-- | :--: |
| **Supervised learning** | inputs **with correct labels** | a rule predicting labels for new inputs | No |
| **Unsupervised learning** | inputs **without labels** | structure: clusters, low-dimensional summaries | No |
| **Online learning** | a stream of losses, one per round, after you choose | low total loss vs the best fixed choice in hindsight | No (the stream does not depend on your past choices) |
| **Reinforcement learning** | a reward for the action you took, nothing for the others | high long-run reward | **Yes**: actions change the next state |

</div>

- In supervised learning a teacher says "the answer was *cat*". In RL nobody says what the right action was; you only learn how good *your* action turned out to be.
- In online learning you also act and get scored, but the world doesn't carry a state forward: round 10 doesn't depend on what you did in round 3. RL adds this memory. (This is online learning in its simplest version. In some versions the stream can react to your past choices.)

---

## 1.4 What Makes RL Hard

1. **Delayed credit assignment.** A reward may arrive many steps after the action that earned it. A chess game is won at move 60, but the winning idea may have been at move 12. Which moves deserve credit?
2. **Exploration vs exploitation.** To find good actions you must try actions you are unsure about (**explore**). To collect reward you should use what already works (**exploit**). Doing only one of these fails.
3. **Data depends on behaviour.** What you observe depends on how you act. A bad early policy gives you misleading data about the world, which can lock in the bad policy.
4. **Uncertainty.** The same action in the same state can lead to different outcomes. We need probability to describe this, which is the subject of Chapter 2.

---

## 1.5 Worked Example: A Thermostat

A smart thermostat controls a room's heater once every 10 minutes.

- **States**: the room is *Cold*, *Comfortable* or *Hot*.
- **Actions**: *Heat on* or *Heat off*.
- **Reward**: $+1$ if the room is Comfortable during the step, $-1$ otherwise, minus $0.2$ whenever the heater runs (energy cost).
- **Uncertainty**: a window might be open, so "heat on in Cold" usually gives Comfortable, but sometimes the room stays Cold.

Questions RL answers here:

- What policy maximizes comfort minus energy cost over a whole day?
- If the thermostat doesn't know how fast this particular room warms up, how can it **learn** a good policy just by trying?
- Should it occasionally try "heat off in Cold" to check whether the room warms up from the sun? That is exploration.

Notice the delayed effect: turning the heater off now saves $0.2$ immediately, but may cost $-1$ per step for the next hour once the room cools down.

---

## 1.6 Model-Based vs Model-Free

- A **model** of the environment is knowledge of how it responds: for each state and action, the probabilities of the next states and the expected reward.
- **Planning / model-based**: if you have the model, you can compute a good policy without acting at all (Chapters 4–6, dynamic programming).
- **Model-free**: you don't have the model, only experience. You learn values or policies directly from sampled trajectories (Chapters 7–8 onward).
- This is a **spectrum**, not a switch. You may know some parts (the rules of a board game) and not others (the opponent's habits), and some methods learn a model from data and then plan with it (Dyna, Chapter 8).

---

## 1.7 Where RL Is Used

- **Games**: backgammon (TD-Gammon, early 1990s), Atari games from pixels (DQN, mid-2010s), Go (AlphaGo, 2016).
- **Robotics and control**: locomotion and manipulation, mostly trained in simulation first.
- **Operations**: data-centre cooling, inventory, scheduling, traffic signals.
- **Recommendation and advertising**: each recommendation changes what the user does next.
- **Large language models**: RL from human feedback (RLHF) and from verifiable rewards fine-tunes chat assistants (Chapter 14).

---

## 1.8 Roadmap of These Notes

<div align="center">

| Part | Chapters | Question answered |
| :-- | :--: | :-- |
| Foundations | 1–3 | How do we describe the problem mathematically? |
| Planning with a known model | 4–6 | If we know the rules, how do we compute the best policy? |
| Learning from experience (tables) | 7–8 | If we don't know the rules, how do we learn from trajectories? |
| Function approximation and deep RL | 9–11 | What if there are too many states to store in a table? |
| Policy-based methods | 12–13 | What if we optimize the policy directly? |
| Connections and search | 14–15 | How do RL, sequence models and search fit together? |

</div>

---

## Key Takeaways

- RL is about **sequential decisions with delayed, numerical feedback**, where actions change future situations.
- The loop is: state → action → reward and next state, repeated. A **policy** maps states to (probabilities of) actions.
- The agent maximizes **long-run** reward, not immediate reward.
- The three core difficulties are **credit assignment**, **exploration** and **behaviour-dependent data**.
- These notes use the trajectory $S_0, A_0, R_0, S_1, \dots$; Sutton & Barto shift rewards by one index.
