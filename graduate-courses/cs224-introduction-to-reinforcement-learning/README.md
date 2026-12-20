---
subject: "Reinforcement learning"
topic: "Machine learning"
course: "KAUST CS 224, Fall 2026"
order: 1
summary: "How to act when each action changes what comes next: from Markov decision processes to PPO, RLHF and tree search."
---

# CS 224: Introduction to Reinforcement Learning

My notes for KAUST CS 224 (Fall 2026). They can be read without the course materials.

## How to Read These Notes

- **New to the subject?** Start with [story.md](story.md): the whole field as one story, with no formulas needed.
- **Studying a topic?** Each chapter has objectives, short sections, bold definitions, worked examples and key takeaways.
- **Notation** follows the trajectory $S_0, A_0, R_0, S_1, A_1, R_1, \dots$: the reward for acting at time $t$ is $R_t$. Sutton & Barto call it $R_{t+1}$.
- **Figures** are drawn by code. The script is [figures/make_figures.py](figures/make_figures.py): run it to redraw them all.

## Chapters

<div align="center">

| # | Chapter | Main ideas |
| :--: | :-- | :-- |
| 1 | [The Reinforcement Learning Problem](chapter-1.md) | agent–environment loop, how RL differs, model-based vs model-free |
| 2 | [Probability and Markov Chains](chapter-2.md) | conditional expectation, tower property, transition matrices, widening the state |
| 3 | [MDPs, Returns and the Bellman Equation](chapter-3.md) | MDPs, policies, discounting, MRPs, $v_\pi = (I - \gamma P_\pi)^{-1}r_\pi$ |
| 4 | [Finite-Horizon Dynamic Programming](chapter-4.md) | backward induction, principle of optimality, Bellman operator |
| 5 | [Bellman Operators, Policy Evaluation and Value Iteration](chapter-5.md) | monotonicity, contraction, fixed points, greedy policies, stopping rules |
| 6 | [Policy Iteration and the LP View](chapter-6.md) | policy improvement theorem, GPI, linear-programming formulation |
| 7 | [Monte Carlo Methods](chapter-7.md) | first/every-visit, action values, $\varepsilon$-soft control, importance sampling |
| 8 | [TD Learning, SARSA and Q-Learning](chapter-8.md) | TD(0), TD vs MC, SARSA, Q-learning, Dyna |
| 9 | [Linear Function Approximation and the Deadly Triad](chapter-9.md) | features, semi-gradient TD, linear Q-learning, divergence |
| 10 | [Neural Networks and How to Train Them](chapter-10.md) | perceptrons, gradient descent, SGD, softmax and log loss, Adam, CNNs |
| 11 | [Deep Q-Learning](chapter-11.md) | DQN, replay, target networks, Double DQN, prioritized replay, dueling |
| 12 | [Policy Gradients and Actor-Critic](chapter-12.md) | policy gradient theorem, REINFORCE, baselines, advantage, actor-critic |
| 13 | [Trust Regions, TRPO, PPO and GAE](chapter-13.md) | performance difference lemma, surrogate, KL, PPO clip, GAE |
| 14 | [Transformers, the Decision Transformer and RLHF](chapter-14.md) | attention, Decision Transformer, Bradley–Terry, KL-regularized RL, GRPO |
| 15 | [Bandits, Tree Search and AlphaGo](chapter-15.md) | UCB, Hoeffding, MCTS, UCT, AlphaGo |

</div>

## Main References

- R. S. Sutton and A. G. Barto, *Reinforcement Learning: An Introduction*, 2nd ed., 2018. <http://incompleteideas.net/book/the-book-2nd.html>
- M. Nielsen, *Neural Networks and Deep Learning*. <http://neuralnetworksanddeeplearning.com>
