---
status: "published"
---

# Chapter 14: Transformers, the Decision Transformer and RLHF

## Table of Contents

- [Chapter 14: Transformers, the Decision Transformer and RLHF](#chapter-14-transformers-the-decision-transformer-and-rlhf)
  - [Table of Contents](#table-of-contents)
  - [Objectives](#objectives)
  - [14.1 Two Bridges Between RL and Sequence Models](#141-two-bridges-between-rl-and-sequence-models)
  - [14.2 Sequences and the Bottleneck Problem](#142-sequences-and-the-bottleneck-problem)
  - [14.3 Attention](#143-attention)
    - [Worked Example: One Attention Step](#worked-example-one-attention-step)
  - [14.4 The Transformer](#144-the-transformer)
  - [14.5 Language Models and In-Context Learning](#145-language-models-and-in-context-learning)
  - [14.6 The Decision Transformer](#146-the-decision-transformer)
  - [14.7 RL From Human Feedback](#147-rl-from-human-feedback)
    - [Text Generation as an MDP](#text-generation-as-an-mdp)
    - [Step 1: Supervised Fine-Tuning](#step-1-supervised-fine-tuning)
    - [Step 2: A Reward Model From Comparisons](#step-2-a-reward-model-from-comparisons)
    - [Step 3: RL With a KL Leash](#step-3-rl-with-a-kl-leash)
  - [14.8 Verifiable Rewards and GRPO](#148-verifiable-rewards-and-grpo)
    - [Worked Example: Group Advantages](#worked-example-group-advantages)
  - [14.9 Where It Is Used](#149-where-it-is-used)
  - [Key Takeaways](#key-takeaways)

## Objectives

1. Explain the two directions in which RL and transformers meet.
2. Compute attention weights and an attention output by hand.
3. Describe scaled dot-product self-attention and the parts of a transformer block.
4. Explain how the Decision Transformer turns RL into sequence prediction, and where it struggles.
5. Lay out the three steps of RLHF, including the Bradley–Terry reward model and the KL penalty.
6. Compute GRPO group-normalized advantages and explain why GRPO needs no critic.

---

## 14.1 Two Bridges Between RL and Sequence Models

1. **Transformers can do RL**: a trajectory is a sequence (returns, states, actions), and transformers are very good at predicting sequences. That gives the **Decision Transformer**.
2. **RL can train transformers**: a language model is a policy that picks the next token. Policy gradients and PPO (Chapters 12–13) can fine-tune it toward what people want. That gives **RLHF** and its successors.

The first half of this chapter builds the transformer; the second half uses it.

---

## 14.2 Sequences and the Bottleneck Problem

- **Machine translation** maps a sentence (a sequence of tokens) to another sentence.
- **Encoder–decoder with recurrent networks (RNNs)**: an encoder reads the source one token at a time, updating a hidden state $a^{\langle j\rangle}$. Its final state is a single **context vector** $c$. A decoder generates the translation from $c$.
- **The bottleneck**: one fixed-size vector must hold the meaning of the whole sentence. Quality drops for long sentences.
- **RNNs are also sequential**: step $j$ needs step $j-1$, which makes training on long sequences slow.

---

## 14.3 Attention

- **Idea** (Bahdanau, Cho & Bengio, 2015): when generating output word $i$, let the decoder **look back at all encoder states** and decide which ones matter right now.
- For output position $i$, with decoder state $s^{\langle i-1\rangle}$ and encoder states $a^{\langle 1\rangle}, \dots, a^{\langle n\rangle}$:
  1. **Score** each source position, e.g. by a dot product: $e_{ij} = \mathrm{score}(s^{\langle i-1\rangle}, a^{\langle j\rangle})$.
  2. **Normalize** with softmax (Chapter 10): $\alpha_{ij} = \dfrac{e^{e_{ij}}}{\sum_{k}e^{e_{ik}}}$. The weights are positive and sum to 1.
  3. **Combine**: a context vector specific to position $i$, $c^{\langle i\rangle} = \sum_j\alpha_{ij}\,a^{\langle j\rangle}$.
- **In words**: a soft, differentiable lookup. Positions that match the current need get most of the weight.

### Worked Example: One Attention Step

Three source positions with scores $(2, 1, 0)$ and value vectors $a^{\langle 1\rangle} = (1, 0)$, $a^{\langle 2\rangle} = (0, 1)$, $a^{\langle 3\rangle} = (1, 1)$.

1. Exponentials: $e^2 \approx 7.389$, $e^1 \approx 2.718$, $e^0 = 1$; sum $\approx 11.107$.
2. Weights: $\alpha \approx (0.665,\ 0.245,\ 0.090)$.
3. Context: $0.665(1,0) + 0.245(0,1) + 0.090(1,1) \approx (0.755,\ 0.335)$.

The output leans toward the first position, the best match, without ignoring the others.

---

## 14.4 The Transformer

The **Transformer** (Vaswani et al., 2017, "Attention Is All You Need") drops recurrence and uses attention everywhere.

- **Self-attention**: every position attends to every position of the **same** sequence. Stack the token vectors as rows of a matrix $X$ ($n$ tokens × $d$ dimensions), and learn three matrices to make
  - **queries** $Q = XW_Q$ ("what am I looking for?"),
  - **keys** $K = XW_K$ ("what do I contain?"),
  - **values** $V = XW_V$ ("what do I pass on?").
- **Scaled dot-product attention**:

$$
\mathrm{Attention}(Q, K, V) = \mathrm{softmax}\Big(\frac{QK^\top}{\sqrt{d_k}}\Big)V,
$$

  with softmax applied to each row. Row $i$ of the result is a weighted average of the value vectors, weighted by how well query $i$ matches each key.
- **Why divide by $\sqrt{d_k}$**: dot products of $d_k$-dimensional random vectors have standard deviation growing like $\sqrt{d_k}$. Without scaling, the softmax saturates (one weight near 1, the rest near 0) and gradients vanish.
- **Multi-head attention**: run several attention operations in parallel with different $W_Q, W_K, W_V$, then concatenate. Different heads can track different relationships (syntax, coreference, position).
- **Positional information**: attention ignores order (it treats inputs as a set), so a **positional encoding** is added to each token vector.
- **Causal mask**: for generating text left to right, position $i$ may only attend to positions $\le i$. Set the forbidden scores to $-\infty$ before the softmax.
- **A block**: self-attention → add the input back (residual connection) → layer normalization → a small fully connected network per position → residual → normalization. Models stack dozens of these blocks.
- **Why it won**: all positions are computed **in parallel** (fast on GPUs), and any two positions are one attention step apart, however far apart they are in the text.

![Four tokens feeding a self-attention box and a feed-forward box, with residual connections](figures/transformer-block.svg)

*The blue arcs show one token's attention. In the real block every token attends to every token at once.*

---

## 14.5 Language Models and In-Context Learning

- A **language model** predicts the next token given the previous ones, trained with the log loss (Chapter 10) on huge text collections.
- **GPT-3** (2020): about 175 billion parameters, trained on text filtered from about 45 TB of raw web data, together with books and Wikipedia.
- **In-context learning**: given a few examples in the prompt ("English: cat → French: chat; English: dog → French: …"), the model performs tasks it was never explicitly trained on, **without any weight update**. Why this works so well is still not well understood.
- **RL view**: a language model is a **policy** $\pi_\theta(\text{next token}\mid\text{text so far})$. Pre-training makes it imitate text; it doesn't make it helpful or truthful. That's where RL comes in (Section 14.7).

---

## 14.6 The Decision Transformer

**Decision Transformer** (Chen et al., 2021): treat **offline RL** (learning from a fixed dataset of trajectories, with no new interaction) as sequence modelling.

- **Return-to-go**: $\hat R_t = \sum_{k\ge t}R_k$, the total reward still to come from step $t$ (undiscounted in the original paper). *Example*: rewards $(0, 1, 0, 5)$ give returns-to-go $(6, 6, 5, 5)$.
- **Tokens**: each time step contributes three tokens, giving the sequence

$$
\hat R_0,\ S_0,\ A_0,\ \hat R_1,\ S_1,\ A_1,\ \hat R_2,\ \dots
$$

- **Training**: a causal transformer reads the last $K$ steps and predicts each action $A_t$ from everything before it, including $\hat R_t$ and $S_t$. This is plain **supervised learning**: no Bellman equation, no bootstrapping, no policy gradient.
- **Acting**: start with $\hat R_0$ set to the return you **want** (say, a high score). After each step, subtract the reward received: $\hat R_{t+1} = \hat R_t - R_t$. The model outputs actions that, in the data, tended to come before that much future reward.
- **Strengths**: simple and stable (it is just sequence prediction), with no deadly triad, and it handles long-range credit assignment through attention.
- **Weaknesses**:
  - It can't reliably do much better than the best behaviour in the data, and has trouble **stitching** together pieces of different mediocre trajectories into a good one (something Q-learning can do).
  - In **stochastic** environments, a high return in the data may have been luck, and conditioning on it doesn't make it happen.
  - Asking for a return far above anything seen gives unpredictable behaviour.

---

## 14.7 RL From Human Feedback

**RLHF** (Christiano et al., 2017; applied to language models in InstructGPT, Ouyang et al., 2022) turns human preferences into a reward signal.

### Text Generation as an MDP

<div align="center">

| RL concept | in a language model |
| :-- | :-- |
| state $S_t$ | the prompt plus the tokens generated so far |
| action $A_t$ | the next token (vocabulary of ~50,000+) |
| policy $\pi_\theta$ | the language model |
| transition | deterministic: append the token |
| episode end | an end-of-text token or a length limit |
| reward | usually only at the end: a score for the whole response |

</div>

### Step 1: Supervised Fine-Tuning

- Fine-tune the pre-trained model on human-written example responses (log loss). The result, $\pi_{\text{SFT}}$, is the starting policy and also the **reference policy** $\pi_{\text{ref}}$.

### Step 2: A Reward Model From Comparisons

- People find it easier to **compare** two answers than to score one on an absolute scale. So for prompt $x$, show two responses and record which is preferred: winner $y_w$, loser $y_l$.
- **Bradley–Terry model** (1952): each response has a hidden score $r(x, y)$, and

$$
P(y_w \succ y_l \mid x) = \sigma\big(r(x, y_w) - r(x, y_l)\big), \qquad \sigma(z) = \frac{1}{1 + e^{-z}}.
$$

  Only **differences** of scores matter; adding a constant to all scores changes nothing.
- **Training**: a network $r_\phi(x, y)$ (usually the language model with a scalar head) minimizes the log loss of the observed preferences:

$$
\mathcal{L}(\phi) = -\mathbb{E}_{(x, y_w, y_l)}\Big[\log\sigma\big(r_\phi(x, y_w) - r_\phi(x, y_l)\big)\Big].
$$

- **Example**: if $r_\phi(x, y_w) = 1.2$ and $r_\phi(x, y_l) = 0.2$, the predicted preference is $\sigma(1.0) \approx 0.731$ and the loss for this pair is $-\ln 0.731 \approx 0.313$. Training pushes the gap wider.

### Step 3: RL With a KL Leash

- Maximize the learned reward while staying close to the reference model:

$$
\max_\theta\ \ \mathbb{E}_{x,\ y\sim\pi_\theta(\cdot\mid x)}\big[r_\phi(x, y)\big] - \beta\,\mathrm{KL}\big(\pi_\theta(\cdot\mid x)\,\|\,\pi_{\text{ref}}(\cdot\mid x)\big).
$$

- **Why the KL term** (Chapter 13's divergence):
  - the reward model is only accurate near the kind of text it was trained on; far from it, the policy finds outputs that fool it (**reward hacking**: odd phrasing, excessive length, flattery);
  - it keeps the language fluent and the knowledge from pre-training intact.
- **In practice**: the KL is applied per token, as a penalty $-\beta\log\frac{\pi_\theta(A_t\mid S_t)}{\pi_{\text{ref}}(A_t\mid S_t)}$ added to each step's reward, with the reward model's score added at the last token. Then **PPO** runs with a learned critic and GAE, exactly as in Chapter 13, with the PPO ratio measured against the policy that generated the batch.

![Three boxes: supervised fine-tuning, a reward model trained on comparisons, and reinforcement learning with a KL penalty](figures/rlhf-pipeline.svg)

*Each step uses the output of the one before it.*

---

## 14.8 Verifiable Rewards and GRPO

- **RL from verifiable rewards (RLVR)**: for maths, code and similar tasks, skip the learned reward model and **check the answer**: 1 if the final answer is correct or the tests pass, 0 otherwise. A rule-based check can't be fooled the way a learned reward model can (though it can still be gamed if the check is sloppy).
- **The cost of PPO here**: a critic as large as the language model doubles memory, and it is hard to learn values for half-written answers.
- **GRPO** (Group Relative Policy Optimization; Shao et al., 2024, DeepSeekMath):
  1. For each prompt, sample a **group** of $G$ responses from the current policy.
  2. Score each one: rewards $r_1, \dots, r_G$.
  3. **Group-normalized advantage**, given to every token of response $i$:

$$
\hat A_i = \frac{r_i - \mathrm{mean}(r_1, \dots, r_G)}{\mathrm{std}(r_1, \dots, r_G)}.
$$

  4. Update with the PPO clipped objective (Chapter 13) plus a KL penalty to the reference model.
- **Why it works without a critic**: the group mean acts as a **baseline** (Chapter 12): an estimate of how well the policy does on this prompt, obtained by sampling instead of learning. Responses better than their siblings are reinforced, worse ones discouraged.

### Worked Example: Group Advantages

A group of $G = 4$ answers to one maths problem gets rewards $(1, 0, 0, 1)$.

1. Mean $= 0.5$. Standard deviation (population) $= 0.5$.
2. Advantages: $\hat A = \big(\tfrac{1-0.5}{0.5}, \tfrac{0-0.5}{0.5}, \tfrac{0-0.5}{0.5}, \tfrac{1-0.5}{0.5}\big) = (1, -1, -1, 1)$.
3. If all four had been correct, rewards $(1,1,1,1)$ give zero spread: no learning signal from this prompt (implementations add a small constant to the denominator). Prompts that are always solved or never solved teach nothing; the useful ones are in between.

(Implementations differ on whether they use the sample or the population standard deviation, and on how they average over tokens.)

---

## 14.9 Where It Is Used

- **Transformers**: language models, translation, code assistants, protein structure prediction, and as policy and value networks in modern RL agents.
- **RLHF / RLVR**: every major chat assistant is post-trained with some version of these steps. Reasoning-focused models rely heavily on RL from verifiable rewards.
- **Decision Transformer**-style models: offline RL from logged data, and multi-task "generalist" agents trained on many datasets.

---

## Key Takeaways

- **Attention** = softmax-weighted average of values, with weights from query–key matches. Transformers use **scaled dot-product self-attention**, $\mathrm{softmax}(QK^\top/\sqrt{d_k})V$, multiple heads, positional encodings and causal masks.
- A language model is a **policy over tokens**.
- **Decision Transformer**: tokens $(\hat R_t, S_t, A_t)$; supervised prediction of actions conditioned on the desired return-to-go. Simple and stable, but weak at stitching and in stochastic worlds.
- **RLHF**: SFT → reward model via **Bradley–Terry** ($P = \sigma(r_w - r_l)$) → PPO maximizing reward $- \beta\,\mathrm{KL}(\pi\|\pi_{\text{ref}})$.
- **GRPO**: sample a group, advantage = (reward − group mean)/group std, PPO-style update, **no critic**. The group mean is a sampled baseline.
