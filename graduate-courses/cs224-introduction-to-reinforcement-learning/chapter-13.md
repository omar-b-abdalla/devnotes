---
status: "published"
---

# Chapter 13: Trust Regions, TRPO, PPO and GAE

## Table of Contents

- [Chapter 13: Trust Regions, TRPO, PPO and GAE](#chapter-13-trust-regions-trpo-ppo-and-gae)
  - [Table of Contents](#table-of-contents)
  - [Objectives](#objectives)
  - [13.1 The Step-Size Problem in Policy Space](#131-the-step-size-problem-in-policy-space)
  - [13.2 The Performance Difference Lemma](#132-the-performance-difference-lemma)
  - [13.3 The Surrogate Objective](#133-the-surrogate-objective)
  - [13.4 Measuring Policy Change: KL Divergence](#134-measuring-policy-change-kl-divergence)
  - [13.5 Monotonic Improvement](#135-monotonic-improvement)
  - [13.6 TRPO](#136-trpo)
  - [13.7 PPO](#137-ppo)
    - [Worked Example: Four Cases of the Clip](#worked-example-four-cases-of-the-clip)
  - [13.8 Estimating Advantages](#138-estimating-advantages)
    - [n-Step Advantages](#n-step-advantages)
    - [Generalized Advantage Estimation](#generalized-advantage-estimation)
    - [Worked Example: GAE Backwards](#worked-example-gae-backwards)
  - [13.9 PPO in Practice](#139-ppo-in-practice)
  - [Key Takeaways](#key-takeaways)

## Objectives

1. Explain why a good gradient direction isn't enough in policy optimization.
2. State and prove the performance difference lemma.
3. Build the surrogate objective with importance ratios, and explain when it can be trusted.
4. Define the KL divergence, and state the trust-region idea behind TRPO.
5. Compute the PPO clipped objective by hand and explain each of its cases.
6. Compute n-step and GAE advantages, and explain the role of $\lambda$.

---

## 13.1 The Step-Size Problem in Policy Space

- Policy gradient methods (Chapter 12) pick a direction and a step size in **parameter** space. What we care about is how much the **behaviour** changes.
- A small parameter step can change the policy a lot (for example, when a softmax is near-deterministic), and then:
  - the new policy visits different states, where the advantage estimates from old data are meaningless;
  - one bad step can collapse performance, and the bad policy then collects bad data, which makes recovery hard.
- Policy gradient methods are also **on-policy**: each batch of data is used for one gradient step and then thrown away. That is wasteful.
- **Goal**: take the **largest improvement step that stays trustworthy**, and reuse each batch for several steps.

**Notation**: $\pi$ is the current (old) policy and $\pi'$ a candidate new one. $A_\pi(s,a) = q_\pi(s,a) - v_\pi(s)$ is the advantage, and $d_{\pi'}(s) = \sum_t\gamma^tP_{\pi'}\{S_t = s\}$ is the discounted visitation (Chapter 12). $J(\pi) = \mathbb{E}_\pi[G_0]$ with $S_0 \sim \mu_0$.

---

## 13.2 The Performance Difference Lemma

**Lemma** (Kakade & Langford, 2002). For any two policies $\pi, \pi'$,

$$
J(\pi') - J(\pi) = \mathbb{E}_{\pi'}\Big[\sum_{t\ge 0}\gamma^t A_\pi(S_t, A_t)\Big] = \sum_s d_{\pi'}(s)\sum_a\pi'(a\mid s)\,A_\pi(s,a).
$$

**In words**: the new policy's gain equals the old policy's advantages, **added up along the new policy's trajectories**.

**Proof** (a telescoping sum):

1. Along any trajectory, add and subtract $v_\pi$ at every step:

$$
\sum_{t\ge 0}\gamma^tR_t = v_\pi(S_0) + \sum_{t\ge 0}\gamma^t\big[R_t + \gamma v_\pi(S_{t+1}) - v_\pi(S_t)\big].
$$

   To check it, expand the right side: the $+\gamma^{t+1}v_\pi(S_{t+1})$ in step $t$ cancels the $-\gamma^{t+1}v_\pi(S_{t+1})$ in step $t+1$, and the very first $-v_\pi(S_0)$ cancels the leading $v_\pi(S_0)$. Only the rewards remain. The leftover tail $\gamma^Tv_\pi(S_T)$ goes to zero because values are bounded and $\gamma < 1$.
2. Take expectations under $\pi'$. The left side is $J(\pi')$, and $\mathbb{E}_{\pi'}[v_\pi(S_0)] = J(\pi)$, since both policies start from $\mu_0$.
3. Inside the sum, condition on $(S_t, A_t)$ (tower property). The Markov property gives $\mathbb{E}[R_t + \gamma v_\pi(S_{t+1}) \mid S_t = s, A_t = a] = q_\pi(s,a)$, so each bracket has conditional mean $q_\pi(S_t,A_t) - v_\pi(S_t) = A_\pi(S_t,A_t)$.
4. That gives the first form. Regrouping by state and action gives the second. $\blacksquare$

- **Sanity check**: if $\pi'$ is greedy w.r.t. $q_\pi$, every $\sum_a\pi'(a\mid s)A_\pi(s,a) \ge 0$, so $J(\pi') \ge J(\pi)$. That is the policy improvement theorem again.

---

## 13.3 The Surrogate Objective

- The lemma needs $d_{\pi'}$, the states the **new** policy would visit, which we can't sample before choosing $\pi'$.
- **Approximation**: use the **old** policy's visitation instead:

$$
L_\pi(\pi') = J(\pi) + \sum_s d_\pi(s)\sum_a\pi'(a\mid s)\,A_\pi(s,a).
$$

- **Estimating it from old data with importance sampling** (Chapter 7): the actions were drawn from $\pi$, so reweight by the ratio

$$
L_\pi(\pi') = J(\pi) + \mathbb{E}_\pi\Big[\sum_t\gamma^t\,\frac{\pi'(A_t\mid S_t)}{\pi(A_t\mid S_t)}\,A_\pi(S_t, A_t)\Big].
$$

  Only one ratio per step is needed (not a product over the whole trajectory), because the state distribution is deliberately left as the old one.
- **Why it is a good local model**: at $\pi' = \pi$, $L_\pi(\pi) = J(\pi)$, and the gradients match: $\nabla_{\theta'}L_\pi(\pi_{\theta'})\big|_{\theta' = \theta} = \nabla J(\theta)$ (Form 3 of the policy gradient theorem). So $L$ is a first-order approximation of $J$ near the current policy.
- **Why it can't be trusted far away**: as $\pi'$ moves away from $\pi$, $d_{\pi'}$ drifts from $d_\pi$, and maximizing $L$ without limit can make $J$ worse. We need to say how far is "near".

---

## 13.4 Measuring Policy Change: KL Divergence

- **Kullback–Leibler divergence** between two distributions $p$ and $q$ over actions:

$$
\mathrm{KL}(p\,\|\,q) = \sum_a p(a)\log\frac{p(a)}{q(a)}.
$$

- **Properties**: $\mathrm{KL}(p\|q) \ge 0$, with equality iff $p = q$ (Gibbs' inequality, as in the log-loss argument of Chapter 10). **Not symmetric**: $\mathrm{KL}(p\|q) \ne \mathrm{KL}(q\|p)$ in general. It is infinite if $q(a) = 0$ where $p(a) > 0$.
- **Example**: $p = (0.5, 0.5)$, $q = (0.6, 0.4)$:

$$
\mathrm{KL}(p\|q) = 0.5\ln\tfrac{0.5}{0.6} + 0.5\ln\tfrac{0.5}{0.4} \approx 0.5(-0.182) + 0.5(0.223) \approx 0.020.
$$

- **Why KL rather than parameter distance**: it measures how differently the two policies **act**, regardless of how they are parameterized.
- For policies, compare action distributions state by state: $\mathrm{KL}(\pi(\cdot\mid s)\,\|\,\pi'(\cdot\mid s))$, then take the max or average over states.

---

## 13.5 Monotonic Improvement

- **Bound** (Kakade & Langford 2002; Schulman et al. 2015):

$$
\begin{gathered}
J(\pi') \;\ge\; L_\pi(\pi') - C\,\max_s\mathrm{KL}\big(\pi(\cdot\mid s)\,\|\,\pi'(\cdot\mid s)\big), \\
C = \frac{4\epsilon\gamma}{(1-\gamma)^2}, \qquad \epsilon = \max_{s,a}|A_\pi(s,a)|.
\end{gathered}
$$

  (This constant is the one in Schulman et al., 2015. Other sources state it differently; the structure is what matters.)
- **Minorize–maximize argument**:
  1. The right side $M(\pi')$ is a **lower bound** on $J(\pi')$ for every $\pi'$.
  2. At $\pi' = \pi$ the bound is tight: $M(\pi) = L_\pi(\pi) - 0 = J(\pi)$.
  3. Choose $\pi_{\text{new}} = \arg\max_{\pi'}M(\pi')$. Then $J(\pi_{\text{new}}) \ge M(\pi_{\text{new}}) \ge M(\pi) = J(\pi)$.
- So maximizing the penalized surrogate **never decreases** true performance. In theory, each step is a guaranteed improvement.
- **In practice** $C$ is huge, so the penalized steps would be tiny. TRPO and PPO keep the idea and replace the penalty with something practical.

![A performance curve and a lower-bound curve that touch at the current policy](figures/surrogate-lower-bound.svg)

*A sketch, not a computation. Moving to the top of the dashed curve is safe because the solid curve is above it everywhere.*

---

## 13.6 TRPO

**Trust Region Policy Optimization** (Schulman et al., 2015): replace the penalty with a **constraint** on the **average** KL:

$$
\max_{\theta'}\ \mathbb{E}_{\pi_\theta}\Big[\frac{\pi_{\theta'}(A\mid S)}{\pi_\theta(A\mid S)}\,\hat A(S,A)\Big] \quad\text{subject to}\quad \mathbb{E}_{S\sim\pi_\theta}\Big[\mathrm{KL}\big(\pi_\theta(\cdot\mid S)\,\|\,\pi_{\theta'}(\cdot\mid S)\big)\Big] \le \delta.
$$

- $\delta$ is a small trust-region size (e.g. 0.01).
- **How it is solved** [K]: approximate the objective linearly and the KL quadratically (its Hessian is the **Fisher information matrix**). The step is then a **natural gradient** step, computed with conjugate gradient, followed by a line search that checks the constraint and the improvement.
- **Pros**: reliable, steady improvement. **Cons**: complicated to implement, second-order computations, and awkward with architectures that share parameters between policy and value.

---

## 13.7 PPO

**Proximal Policy Optimization** (Schulman et al., 2017) gets most of TRPO's stability with first-order SGD.

- **Probability ratio**: $r_t(\theta) = \dfrac{\pi_\theta(A_t\mid S_t)}{\pi_{\theta_{\text{old}}}(A_t\mid S_t)}$. It equals 1 at the start of each update.
- **Clipped objective** (to be **maximized**), with a small $\epsilon$ such as $0.2$:

$$
L^{\text{CLIP}}(\theta) = \mathbb{E}_t\Big[\min\Big(r_t(\theta)\,\hat A_t,\ \ \mathrm{clip}\big(r_t(\theta),\,1-\epsilon,\,1+\epsilon\big)\,\hat A_t\Big)\Big].
$$

- **Symbols**: $\hat A_t$ is an advantage estimate computed once from old data (Section 13.8), a constant during the update; $\mathrm{clip}(x, l, u)$ clamps $x$ into $[l, u]$; $\mathbb{E}_t$ is an average over the collected time steps.
- **Idea**: the ratio gives no extra credit for moving an action's probability more than about $\pm 20\%$ in the **helpful** direction. In the **harmful** direction the full penalty stays. The $\min$ makes the objective a **pessimistic** (lower) estimate.

### Worked Example: Four Cases of the Clip

$\epsilon = 0.2$, so the clip range is $[0.8, 1.2]$.

<div align="center">

| $\hat A_t$ | $r_t$ | $r_t\hat A_t$ | $\mathrm{clip}(r_t)\,\hat A_t$ | min | gradient w.r.t. $r_t$? |
| :--: | :--: | :--: | :--: | :--: | :-- |
| $+2$ | $1.5$ | $3.0$ | $1.2\cdot 2 = 2.4$ | $2.4$ | **no**: already gained enough |
| $+2$ | $0.7$ | $1.4$ | $0.8\cdot 2 = 1.6$ | $1.4$ | yes: pushes $r$ back up |
| $-1$ | $0.5$ | $-0.5$ | $0.8\cdot(-1) = -0.8$ | $-0.8$ | **no**: already reduced enough |
| $-1$ | $1.5$ | $-1.5$ | $1.2\cdot(-1) = -1.2$ | $-1.5$ | yes: pushes $r$ back down |

</div>

- **Rows 1 and 3**: the policy has already moved past the trust region in the direction the advantage wanted. The objective is flat, so there is no incentive to go further.
- **Rows 2 and 4**: the policy moved the **wrong** way. The unclipped term is active, so the gradient pulls it back.

![The clipped objective against the probability ratio, for a positive and a negative advantage](figures/ppo-clip.svg)

*The four dots are the four rows of the table. The dashed line is the unclipped term $r\hat A$; the solid line is what PPO maximizes.*

**KL-penalty variant**: maximize $\mathbb{E}_t[r_t\hat A_t] - \beta\,\mathrm{KL}(\pi_{\text{old}}\|\pi_\theta)$, raising $\beta$ when the measured KL is too large and lowering it when it is too small. The clipped version is more common.

**Why it lets you reuse data**: since the objective stops rewarding large moves, you can safely run **several epochs** of mini-batch SGD on the same batch.

---

## 13.8 Estimating Advantages

All of the above needs $\hat A_t \approx A_\pi(S_t, A_t)$. Let $v$ be a learned critic and

$$
\delta_t = R_t + \gamma v(S_{t+1}) - v(S_t)
$$

its TD error. (If $v = v_\pi$, then $\mathbb{E}[\delta_t \mid S_t, A_t] = A_\pi(S_t,A_t)$.)

### n-Step Advantages

- **n-step return**: use $n$ real rewards, then bootstrap:

$$
G_t^{(n)} = R_t + \gamma R_{t+1} + \cdots + \gamma^{n-1}R_{t+n-1} + \gamma^n v(S_{t+n}).
$$

- **n-step advantage**: $\hat A_t^{(n)} = G_t^{(n)} - v(S_t) = \sum_{l=0}^{n-1}\gamma^l\delta_{t+l}$ (telescoping, as in Section 13.2).
- **Trade-off**:
  - $n = 1$: $\hat A = \delta_t$, low variance, biased if $v$ is wrong (actor-critic).
  - $n = \infty$: $\hat A = G_t - v(S_t)$, unbiased, high variance (REINFORCE with a baseline).

### Generalized Advantage Estimation

**GAE** (Schulman et al., 2016) averages **all** the n-step estimates with geometric weights $(1-\lambda)\lambda^{n-1}$, $\lambda \in [0,1]$. The result simplifies to

$$
\hat A_t^{\text{GAE}(\gamma,\lambda)} = \sum_{l\ge 0}(\gamma\lambda)^l\,\delta_{t+l}.
$$

- $\lambda = 0$: $\hat A_t = \delta_t$ (one-step).
- $\lambda = 1$: $\hat A_t = \sum_l\gamma^l\delta_{t+l} = G_t - v(S_t)$ (Monte Carlo).
- In between: a smooth **bias–variance knob**. Common choice: $\lambda \approx 0.95$.
- **Backward recursion** (compute in one pass from the end of the batch):

$$
\hat A_t = \delta_t + \gamma\lambda\,\hat A_{t+1}, \qquad \hat A_T = 0 \text{ past the end (or at a terminal state)}.
$$

- **Critic targets**: $\hat A_t + v(S_t)$ serve as regression targets for $v$ (they are “$\lambda$-returns").

### Worked Example: GAE Backwards

An episode ends after three steps. TD errors $\delta_0 = 1$, $\delta_1 = 0.5$, $\delta_2 = -0.2$; $\gamma = 0.9$, $\lambda = 0.8$, so $\gamma\lambda = 0.72$.

1. $\hat A_2 = \delta_2 = -0.2$.
2. $\hat A_1 = 0.5 + 0.72\cdot(-0.2) = 0.356$.
3. $\hat A_0 = 1 + 0.72\cdot 0.356 \approx 1.256$.

With $\lambda = 0$ these would be just $(1, 0.5, -0.2)$; with $\lambda = 1$ ($\gamma\lambda = 0.9$) they would be $(1.288, 0.32, -0.2)$.

---

## 13.9 PPO in Practice

**Algorithm (PPO with GAE)**, one iteration:

1. Run the current policy in $N$ parallel environments for $T$ steps each, storing states, actions, rewards, old log-probabilities and critic values.
2. Compute $\delta_t$, the GAE advantages $\hat A_t$ and the critic targets $\hat A_t + v(S_t)$.
3. **Normalize** advantages within the batch (subtract the mean, divide by the standard deviation).
4. For $K$ epochs (e.g. 3–10), split the batch into mini-batches and take Adam steps on

$$
\mathcal{L}(\theta) = -L^{\text{CLIP}}(\theta) + c_1\,\big(v_\theta(S_t) - \text{target}_t\big)^2 - c_2\,\mathcal{H}\big(\pi_\theta(\cdot\mid S_t)\big).
$$

   - The value term trains the critic (often a separate network or a shared trunk).
   - The **entropy bonus** $\mathcal{H}$ keeps the policy from becoming deterministic too early, which helps exploration.
5. Set $\theta_{\text{old}} \leftarrow \theta$ and repeat.

**Typical settings**: $\epsilon = 0.2$, $\gamma = 0.99$, $\lambda = 0.95$, gradient-norm clipping, learning rate decayed over training. These are common defaults, not rules.

**Where it is used**: PPO is the default policy optimizer for simulated robotics and game agents, and it was the RL step in the original RLHF pipelines for chat models (Chapter 14).

---

## Key Takeaways

- Policy steps must be measured in **behaviour**, not parameters. Too large a step breaks the old data's validity.
- **Performance difference lemma**: $J(\pi') - J(\pi) = \mathbb{E}_{\pi'}[\sum_t\gamma^tA_\pi(S_t,A_t)]$ (proof: telescoping sum).
- **Surrogate**: use the old states, with ratio $\pi'/\pi$ per step. It matches $J$ to first order at $\pi$.
- **KL** measures policy change. Penalized surrogate ⇒ monotonic improvement (minorize–maximize). **TRPO** constrains the average KL.
- **PPO**: $\min(r\hat A,\ \mathrm{clip}(r, 1\pm\epsilon)\hat A)$. No reward for overshooting, full penalty for going the wrong way. Several epochs per batch.
- **GAE**: $\hat A_t = \sum_l(\gamma\lambda)^l\delta_{t+l}$. $\lambda$ trades bias (0) against variance (1). Compute backwards: $\hat A_t = \delta_t + \gamma\lambda\hat A_{t+1}$.
