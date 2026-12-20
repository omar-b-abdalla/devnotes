---
status: "published"
---

# Chapter 6: Policy Iteration and the Linear-Programming View

## Table of Contents

- [Chapter 6: Policy Iteration and the Linear-Programming View](#chapter-6-policy-iteration-and-the-linear-programming-view)
  - [Table of Contents](#table-of-contents)
  - [Objectives](#objectives)
  - [6.1 The Idea: Evaluate, Then Improve](#61-the-idea-evaluate-then-improve)
  - [6.2 The Policy Improvement Theorem](#62-the-policy-improvement-theorem)
  - [6.3 No Improvement Means Optimal](#63-no-improvement-means-optimal)
  - [6.4 The Policy Iteration Algorithm](#64-the-policy-iteration-algorithm)
    - [Why It Terminates](#why-it-terminates)
    - [How Fast It Converges](#how-fast-it-converges)
  - [6.5 Worked Example: Policy Iteration on the Student MDP](#65-worked-example-policy-iteration-on-the-student-mdp)
  - [6.6 Generalized Policy Iteration](#66-generalized-policy-iteration)
  - [6.7 The Linear-Programming Formulation](#67-the-linear-programming-formulation)
  - [6.8 Costs, and Why Dynamic Programming Is Not the End](#68-costs-and-why-dynamic-programming-is-not-the-end)
  - [Key Takeaways](#key-takeaways)

## Objectives

1. State and prove the policy improvement theorem.
2. Show that a policy that can't be improved is optimal.
3. Run policy iteration by hand and explain why it stops in finitely many steps.
4. See value iteration and policy iteration as two ends of one family.
5. Write the optimal value as the solution of a linear program.

---

## 6.1 The Idea: Evaluate, Then Improve

- Value iteration (Chapter 5) improves a **value guess** and only produces a policy at the end. Values converge slowly when $\gamma$ is near 1.
- **Policy iteration** works with **policies** directly:
  1. **Evaluate** the current policy exactly: compute $v_\pi$.
  2. **Improve** it: in every state, switch to the action that looks best when future states are valued by $v_\pi$.
- **Why expect this to work?** If acting greedily for one step and then following $\pi$ beats following $\pi$ throughout, then acting greedily **at every step** should beat it too. The next theorem makes this precise.

**Notation reminder**: $T_\pi v = r_\pi + \gamma P_\pi v$; $(Tv)(s) = \max_a[r(s,a) + \gamma\sum_{s'}p(s'\mid s,a)v(s')]$; both are monotone $\gamma$-contractions (Chapter 5). A policy $\pi'$ is **greedy w.r.t. $v$** if $T_{\pi'}v = Tv$.

---

## 6.2 The Policy Improvement Theorem

**Theorem.** Let $\pi$ and $\pi'$ be policies with

$$
T_{\pi'} v_\pi \;\ge\; v_\pi \qquad(\text{entrywise}).
$$

Then $v_{\pi'} \ge v_\pi$. In particular this holds when $\pi'$ is greedy w.r.t. $v_\pi$.

**Proof.**

1. **Monotonicity** of $T_{\pi'}$ applied to $T_{\pi'}v_\pi \ge v_\pi$ gives $T_{\pi'}^2 v_\pi \ge T_{\pi'}v_\pi \ge v_\pi$.
2. **Repeating**: $T_{\pi'}^k v_\pi \ge v_\pi$ for every $k$.
3. **Contraction**: $T_{\pi'}^k v_\pi \to v_{\pi'}$ as $k \to \infty$ (iterating $T_{\pi'}$ from any start reaches its fixed point).
4. Taking the limit in step 2 gives $v_{\pi'} \ge v_\pi$. $\blacksquare$

**Why greedy satisfies the hypothesis**: if $\pi'$ is greedy w.r.t. $v_\pi$, then $T_{\pi'}v_\pi = Tv_\pi \ge T_\pi v_\pi = v_\pi$. The inequality is “$\max \ge$ average", and the last equality is the Bellman equation for $\pi$.

**Interpretation**: $(T_{\pi'}v_\pi)(s)$ is the value of "take $\pi'$'s action now, then follow $\pi$ forever". If that is never worse than following $\pi$, then following $\pi'$ forever is never worse either.

---

## 6.3 No Improvement Means Optimal

**Claim.** If the greedy policy w.r.t. $v_\pi$ gives no improvement anywhere, i.e. $Tv_\pi = v_\pi$, then $\pi$ is optimal.

**Proof.** $Tv_\pi = v_\pi$ says $v_\pi$ is a fixed point of $T$. The only fixed point of $T$ is $v^\star$ (Chapter 5). So $v_\pi = v^\star$. $\blacksquare$

**Tie-breaking**: when improving, keep the current action if it is among the maximizers. Otherwise the algorithm can cycle between equally good policies and never notice it has finished.

---

## 6.4 The Policy Iteration Algorithm

**Algorithm (policy iteration):**

1. Start with any deterministic policy $\pi_0$.
2. For $k = 0, 1, 2, \dots$:
   1. **Policy evaluation**: compute $v_{\pi_k}$, by solving $(I - \gamma P_{\pi_k})v = r_{\pi_k}$ or by iterating $T_{\pi_k}$ to convergence.
   2. **Policy improvement**: for every state,

      $$
      \pi_{k+1}(s) \in \arg\max_a\Big[r(s,a) + \gamma\sum_{s'}p(s'\mid s,a)\,v_{\pi_k}(s')\Big],
      $$

      keeping $\pi_k(s)$ if it is a maximizer.
   3. If $\pi_{k+1} = \pi_k$, stop and return $\pi_k$ and $v_{\pi_k}$.

### Why It Terminates

- By the improvement theorem, $v_{\pi_0} \le v_{\pi_1} \le v_{\pi_2} \le \cdots$.
- If $\pi_{k+1} \ne \pi_k$ (with the tie-breaking rule), then some state has a **strict** improvement in $T v_{\pi_k}$ over $v_{\pi_k}$, which makes $v_{\pi_{k+1}} \ne v_{\pi_k}$. So no policy ever repeats.
- There are only $|\mathcal{A}|^{|\mathcal{S}|}$ deterministic policies, so the algorithm stops after at most that many iterations, and when it stops the policy is optimal (Section 6.3).
- In practice it usually stops after **a handful** of iterations, far fewer than this worst-case count.

### How Fast It Converges

Policy iteration is at least as fast as value iteration, measured per iteration:

$$
\|v_{\pi_k} - v^\star\|_\infty \le \gamma^k\,\|v_{\pi_0} - v^\star\|_\infty.
$$

*Proof sketch*:

1. Iterating the improvement argument gives $v_{\pi_{k+1}} \ge T_{\pi_{k+1}}v_{\pi_k} = Tv_{\pi_k}$.
2. Also $v_{\pi_{k+1}} \le v^\star$. So $0 \le v^\star - v_{\pi_{k+1}} \le Tv^\star - Tv_{\pi_k}$.
3. By the contraction property, $\|v^\star - v_{\pi_{k+1}}\|_\infty \le \gamma\|v^\star - v_{\pi_k}\|_\infty$. Repeat $k$ times.

The price is that each iteration is more expensive (a full evaluation).

---

## 6.5 Worked Example: Policy Iteration on the Student MDP

States F (fresh), T (tired); actions Study, Rest; $\gamma = 0.9$. From Chapter 3: Study in F gives $+2$ and leads to F/T with probability $0.6/0.4$; Rest in F gives $0$ and stays in F; Study in T gives $+0.5$ and stays in T; Rest in T gives $0$ and leads to F.

Write $Q(s,a) = r(s,a) + 0.9\sum_{s'}p(s'\mid s,a)\,v(s')$ for the improvement step.

**Iteration 0**: $\pi_0$ = "always Rest".

- Evaluate: no reward is ever collected, so $v_{\pi_0} = (0, 0)$.
- Improve: $Q(F,\text{Study}) = 2$, $Q(F,\text{Rest}) = 0$; $Q(T,\text{Study}) = 0.5$, $Q(T,\text{Rest}) = 0$.
- $\pi_1$ = "always Study".

**Iteration 1**: $\pi_1$ = "always Study".

- Evaluate (Chapter 3): $v_{\pi_1} = (8.26,\ 5.00)$.
- Improve:
  - $Q(F,\text{Study}) = 2 + 0.9(0.6\cdot 8.26 + 0.4\cdot 5) = 8.26$; $\ Q(F,\text{Rest}) = 0.9\cdot 8.26 = 7.43$. Keep Study.
  - $Q(T,\text{Study}) = 0.5 + 0.9\cdot 5 = 5.00$; $\ Q(T,\text{Rest}) = 0.9\cdot 8.26 = 7.43$. **Switch to Rest.**
- $\pi_2$ = "Study in F, Rest in T".

**Iteration 2**: $\pi_2$.

- Evaluate (Chapter 3): $v_{\pi_2} = (14.71,\ 13.24)$.
- Improve:
  - $Q(F,\text{Study}) = 2 + 0.9(0.6\cdot 14.71 + 0.4\cdot 13.24) = 14.71$; $\ Q(F,\text{Rest}) = 13.24$. Keep.
  - $Q(T,\text{Study}) = 0.5 + 0.9\cdot 13.24 = 12.41$; $\ Q(T,\text{Rest}) = 13.24$. Keep.
- $\pi_3 = \pi_2$: **stop**. Optimal policy: study when fresh, rest when tired.

Three evaluations solved the problem exactly, while value iteration's values after three sweeps (Chapter 5) were still far from the limit.

---

## 6.6 Generalized Policy Iteration

- Policy iteration evaluates **fully** before improving. Value iteration does one **single** sweep, and taking the max inside $T$ quietly does the improvement.
- **Modified policy iteration**: evaluate with $m$ sweeps of $T_\pi$ (starting from the previous estimate), then improve.
  - $m = 1$: this is value iteration. One sweep of $T_\pi$ with $\pi$ greedy w.r.t. $v$ equals one application of $T$, since $T_\pi v = Tv$.
  - $m = \infty$: this is policy iteration.
  - Values in between often work best in practice.
- **Generalized policy iteration (GPI)** is the name for the whole pattern: keep an estimate of the values and an estimate of the policy, and keep nudging each toward consistency with the other. Almost every RL algorithm in later chapters is a form of GPI with sampled, approximate evaluation steps.

![Two lines meeting at a point, with a zig-zag path between them that ends at the point](figures/gpi-zigzag.svg)

*Each evaluation makes the values right for the current policy, each improvement makes the policy greedy for the current values. The only place where both hold is the optimum.*

---

## 6.7 The Linear-Programming Formulation

- **Observation**: a vector $v$ satisfies $v \ge Tv$ exactly when, for every state $s$ and **every** action $a$,

$$
v(s) \ge r(s,a) + \gamma\sum_{s'}p(s'\mid s,a)\,v(s').
$$

  The max disappears because “$\ge$ the max" means “$\ge$ every term". These are linear inequalities in $v$.
- **Any such $v$ is an upper bound on $v^\star$**: from $v \ge Tv$, monotonicity gives $v \ge Tv \ge T^2v \ge \cdots \to v^\star$.
- And $v^\star$ itself satisfies the constraints (with equality for the best actions).
- So $v^\star$ is the **smallest** feasible vector, and we can find it with a linear program. Pick any weights $\mu(s) > 0$:

$$
\begin{aligned}
\min_{v \in \mathbb{R}^{|\mathcal{S}|}} \quad & \sum_s \mu(s)\, v(s) \\
\text{subject to} \quad & v(s) \ge r(s,a) + \gamma\sum_{s'}p(s'\mid s,a)\,v(s') \quad \text{for all } s \in \mathcal{S},\ a \in \mathcal{A}.
\end{aligned}
$$

- **Symbols**: $|\mathcal{S}|$ variables, $|\mathcal{S}||\mathcal{A}|$ constraints; $\mu$ is any fixed positive weighting (the answer doesn't depend on it).
- **Why the minimizer is $v^\star$**: every feasible $v$ has $v \ge v^\star$ entrywise, and $\mu > 0$, so $\sum_s\mu(s)v(s) \ge \sum_s\mu(s)v^\star(s)$, with equality only at $v = v^\star$.
- **Reading off a policy**: the actions whose constraints are tight at the solution are the optimal actions.
- **The dual program** has one variable per state–action pair, interpretable as a discounted visitation frequency. This viewpoint is used in constrained MDPs and some offline RL methods. These notes don't develop the dual.
- **Practical meaning**: linear programs can be solved in polynomial time, so finite MDPs can be solved in polynomial time.

---

## 6.8 Costs, and Why Dynamic Programming Is Not the End

<div align="center">

| method | cost per iteration | iterations |
| :-- | :-- | :-- |
| Value iteration | $\approx \lvert\mathcal{S}\rvert^2\lvert\mathcal{A}\rvert$ | error shrinks by $\gamma$ each time; many if $\gamma \approx 1$ |
| Policy iteration | $\approx \lvert\mathcal{S}\rvert^3 + \lvert\mathcal{S}\rvert^2\lvert\mathcal{A}\rvert$ | usually few; at most $\lvert\mathcal{A}\rvert^{\lvert\mathcal{S}\rvert}$ |
| Linear programming | one solve | polynomial in the problem size |

</div>

Dynamic programming has two limits, and the rest of the course is about getting around them:

1. **It needs the model** $p$ and $r$. Usually we don't have it, so we must learn from experience (Chapters 7–8).
2. **It sweeps every state.** Bellman called this the **curse of dimensionality**: the number of states grows exponentially with the number of variables describing a state. A board game or a camera image has astronomically many states, so we must generalize across states (Chapters 9–11).

**Where policy iteration is used**: solving small or medium MDPs exactly (inventory, queue control, maintenance scheduling), and as the template for actor-critic methods (Chapter 12), where the actor improves the policy and the critic evaluates it.

---

## Key Takeaways

- **Policy improvement theorem**: $T_{\pi'}v_\pi \ge v_\pi \Rightarrow v_{\pi'} \ge v_\pi$ (monotonicity + contraction). Greedy w.r.t. $v_\pi$ always qualifies.
- **No improvement ⇒ optimal**: $Tv_\pi = v_\pi$ forces $v_\pi = v^\star$.
- **Policy iteration**: evaluate exactly, improve greedily, break ties toward the current action. It stops after finitely many steps, typically few, at rate at least $\gamma^k$.
- **Value iteration = policy iteration with one evaluation sweep.** The general pattern is GPI.
- **LP view**: $v^\star$ is the smallest $v$ with $v \ge Tv$, a linear program with $|\mathcal{S}||\mathcal{A}|$ constraints.
- DP needs **the model** and **a sweep over all states**; the rest of RL removes these two requirements.
