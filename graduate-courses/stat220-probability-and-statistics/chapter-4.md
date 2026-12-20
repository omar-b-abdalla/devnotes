---
status: "published"
---

# Chapter 4: Convergence of Random Variables

## Table of Contents

- [Chapter 4: Convergence of Random Variables](#chapter-4-convergence-of-random-variables)
  - [Table of Contents](#table-of-contents)
  - [Objectives](#objectives)
  - [4.1 Why We Need New Kinds of Limits](#41-why-we-need-new-kinds-of-limits)
  - [4.2 Four Modes of Convergence](#42-four-modes-of-convergence)
  - [4.3 How the Modes Relate](#43-how-the-modes-relate)
    - [Counterexamples](#counterexamples)
  - [4.4 Rules for Combining Limits](#44-rules-for-combining-limits)
  - [4.5 The Law of Large Numbers](#45-the-law-of-large-numbers)
  - [4.6 The Central Limit Theorem](#46-the-central-limit-theorem)
    - [CLT with an estimated variance](#clt-with-an-estimated-variance)
  - [4.7 The Delta Method](#47-the-delta-method)
    - [When the delta method misleads](#when-the-delta-method-misleads)
  - [4.8 Multivariate Versions](#48-multivariate-versions)
  - [Key Takeaways](#key-takeaways)

## Objectives

1. State the four modes of convergence and the implications between them.
2. Build counterexamples showing which implications fail.
3. Combine limits with the continuous mapping theorem and Slutsky's theorem.
4. State and use the Law of Large Numbers and the Central Limit Theorem.
5. Use the delta method to get approximate distributions of functions of averages.

---

## 4.1 Why We Need New Kinds of Limits

In calculus, $x_n \to x$ means the numbers eventually stay as close to $x$ as you like. For random variables this is too strict. $\bar X_n$ is random, and no matter how large $n$ is, there is *some* tiny chance it lands far from $\mu$.

So we need limits that allow rare exceptions. Different ways of allowing them give different modes of convergence. The two that matter most are:

- **in probability**: the random variable itself ends up close to the target (used for the Law of Large Numbers),
- **in distribution**: the *histogram* ends up close to a target shape (used for the Central Limit Theorem).

Big picture: these two results are the reason statistics works. The first says estimates home in on the truth. The second says how their errors are shaped, which is what error bars need.

---

## 4.2 Four Modes of Convergence

Let $X_1, X_2, \dots$ be a sequence of random variables and $X$ another random variable. $F_n$ and $F$ are their CDFs.

**Convergence in probability**, $X_n \xrightarrow{P} X$: for every $\varepsilon \gt 0$,

$$
P(|X_n - X| \gt \varepsilon) \to 0 \quad \text{as } n \to \infty.
$$

**Convergence in distribution**, $X_n \rightsquigarrow X$: at every point $t$ where $F$ is continuous,

$$
F_n(t) \to F(t).
$$

**Convergence in quadratic mean** (in $L^2$), $X_n \xrightarrow{qm} X$:

$$
E\big[(X_n - X)^2\big] \to 0.
$$

**Almost sure convergence**, $X_n \xrightarrow{as} X$:

$$
P\big(\lbrace \omega : X_n(\omega) \to X(\omega)\rbrace\big) = 1.
$$

Reading the definitions in words:

- **in probability**: at a large fixed $n$, being far away is unlikely.
- **in distribution**: only the CDFs need to match up. The variables themselves can be unrelated.
- **in quadratic mean**: the average squared error goes to 0.
- **almost surely**: for nearly every outcome $\omega$, the sequence of numbers $X_n(\omega)$ converges in the ordinary sense.

**Why "where $F$ is continuous".** Let $X_n = 1/n$ (a constant) and $X = 0$. Clearly $X_n$ should converge to $0$. But $F_n(0) = P(1/n \le 0) = 0$ for every $n$, while $F(0) = 1$. The definition skips the jump point $t = 0$ so this case still counts.

---

## 4.3 How the Modes Relate

$$
\text{qm} \;\Longrightarrow\; \text{P} \;\Longrightarrow\; \text{distribution}, \qquad \text{as} \;\Longrightarrow\; \text{P}.
$$

And one partial converse: if $X_n \rightsquigarrow c$ where $c$ is a **constant**, then $X_n \xrightarrow{P} c$.

**Proof that qm implies P.** By Markov's inequality applied to $(X_n - X)^2$,

$$
P(|X_n - X| \gt \varepsilon) = P\big((X_n - X)^2 \gt \varepsilon^2\big) \le \frac{E\big[(X_n - X)^2\big]}{\varepsilon^2} \to 0. \quad \blacksquare
$$

**Idea of P implies distribution.** If $X_n$ is close to $X$ with high probability, then $\lbrace X_n \le t\rbrace$ is squeezed between $\lbrace X \le t - \varepsilon\rbrace$ and $\lbrace X \le t + \varepsilon\rbrace$ up to small probabilities. Let $\varepsilon \to 0$ at a continuity point of $F$.

### Counterexamples

**P does not imply qm.** Let $U \sim$ Uniform(0, 1) and $X_n = \sqrt n \cdot I(U \lt 1/n)$.

- $P(|X_n| \gt \varepsilon) \le P(U \lt 1/n) = 1/n \to 0$, so $X_n \xrightarrow{P} 0$.
- $E(X_n^2) = n \cdot \frac{1}{n} = 1$ for every $n$, so not in quadratic mean.

The variable is usually 0, but on a rare event it is huge, and that rare event keeps the average squared error from shrinking.

**Distribution does not imply P.** Let $X \sim N(0, 1)$ and $X_n = -X$ for every $n$.

- $X_n \sim N(0, 1)$, the same distribution as $X$, so $X_n \rightsquigarrow X$ trivially.
- But $|X_n - X| = 2|X|$, and $P(2|X| \gt \varepsilon)$ does not depend on $n$ and is not 0.

Same histogram, completely different variables.

**P does not imply as** (sketch). Cut $[0, 1]$ into halves, then thirds, then quarters, and so on, and let $X_n$ be the indicator of the next small interval in this list, evaluated at $U \sim$ Uniform(0, 1). The intervals shrink, so $X_n \xrightarrow{P} 0$. But they sweep across $[0, 1]$ again and again, so for every $U$ the sequence hits 1 infinitely often and does not converge.

---

## 4.4 Rules for Combining Limits

**Continuous mapping theorem.** If $g$ is continuous:

- $X_n \xrightarrow{P} X$ implies $g(X_n) \xrightarrow{P} g(X)$,
- $X_n \rightsquigarrow X$ implies $g(X_n) \rightsquigarrow g(X)$.

**Sums and products in probability.** If $X_n \xrightarrow{P} X$ and $Y_n \xrightarrow{P} Y$, then $X_n + Y_n \xrightarrow{P} X + Y$ and $X_n Y_n \xrightarrow{P} XY$.

**Careful.** These fail for convergence in distribution in general. If $X_n \rightsquigarrow X$ and $Y_n \rightsquigarrow Y$, we cannot say $X_n + Y_n \rightsquigarrow X + Y$, because convergence in distribution knows nothing about how $X_n$ and $Y_n$ move together. (Take $Y_n = -X_n$ with $X_n \sim N(0,1)$: the sum is 0, not $N(0, 2)$.)

**Slutsky's theorem.** The fix when one of the two goes to a **constant**: if $X_n \rightsquigarrow X$ and $Y_n \xrightarrow{P} c$, then

$$
X_n + Y_n \rightsquigarrow X + c, \qquad X_n Y_n \rightsquigarrow cX, \qquad X_n / Y_n \rightsquigarrow X/c \;\; (c \ne 0).
$$

Slutsky is used constantly to replace unknown quantities by consistent estimates of them (see 4.6).

---

## 4.5 The Law of Large Numbers

**Weak Law of Large Numbers (WLLN).** If $X_1, X_2, \dots$ are IID with mean $\mu$, then

$$
\bar X_n \xrightarrow{P} \mu.
$$

**Proof (assuming a finite variance $\sigma^2$).** By Chebyshev,

$$
P(|\bar X_n - \mu| \gt \varepsilon) \le \frac{V(\bar X_n)}{\varepsilon^2} = \frac{\sigma^2}{n\varepsilon^2} \to 0. \quad \blacksquare
$$

(The theorem is true with only $E|X_1| \lt \infty$, but that proof is harder.)

**Strong Law of Large Numbers.** Under the same condition $E|X_1| \lt \infty$, the convergence is almost sure: $\bar X_n \xrightarrow{as} \mu$.

**Example.** Roll a fair die. The running proportion of sixes converges to $1/6$, because it is the average of the indicators $I(\text{roll}_i = 6)$, whose mean is $1/6$.

![Running share of sixes over 5,000 simulated rolls, settling at one sixth](figures/lln-proportion-of-sixes.svg)

*One simulated run of 5,000 rolls of a fair die. The horizontal axis is on a log scale so the early wobble is visible.*

**Careful.** The LLN needs a finite mean. Averages of Cauchy draws do not converge (Chapter 3).

**Where it is used.** Monte Carlo methods: to estimate $E\,g(X)$, simulate many $X_i$ and average $g(X_i)$. The LLN guarantees this converges to the right answer.

---

## 4.6 The Central Limit Theorem

**Central Limit Theorem (CLT).** If $X_1, X_2, \dots$ are IID with mean $\mu$ and finite variance $\sigma^2 \gt 0$, then

$$
Z_n = \frac{\bar X_n - \mu}{\sigma/\sqrt n} = \frac{\sqrt n(\bar X_n - \mu)}{\sigma} \rightsquigarrow N(0, 1).
$$

Equivalent ways to write it: $\bar X_n \approx N(\mu, \sigma^2/n)$, or $\sqrt n(\bar X_n - \mu) \rightsquigarrow N(0, \sigma^2)$.

<div data-figure="clt"></div>

Read it carefully: the LLN says $\bar X_n - \mu \to 0$. The CLT zooms in by the factor $\sqrt n$ and finds a bell curve. Errors shrink like $1/\sqrt n$, and they are Normal-shaped *whatever* the shape of the original distribution.

**Idea of the proof.** Use MGFs. For standardized variables, the MGF of $Z_n$ is $\big(\psi(t/\sqrt n)\big)^n$. A second-order Taylor expansion gives $\psi(s) \approx 1 + s^2/2$ near 0, so the MGF behaves like $\big(1 + \frac{t^2}{2n}\big)^n \to e^{t^2/2}$, the $N(0,1)$ MGF. (This sketch assumes the MGF exists. The theorem does not need it.)

**Example.** Flip a fair coin 100 times. $\bar X$ has mean $0.5$ and standard deviation $\sqrt{0.25/100} = 0.05$. So

$$
P(\bar X \ge 0.6) \approx P\Big(Z \ge \frac{0.6 - 0.5}{0.05}\Big) = P(Z \ge 2) \approx 0.023.
$$

The exact Binomial probability $P(\text{heads} \ge 60)$ is about $0.028$. The approximation is decent at $n = 100$ and improves with $n$.

**A step beyond the lectures.** Most of the gap comes from approximating a count by a smooth curve. "At least 60 heads" really means "more than 59.5" on a continuous scale. Using 59.5 gives $P(Z \ge 1.9) \approx 0.029$, almost exactly the true value. This trick is called a **continuity correction**.

![Three histograms of standardized means of Exponential draws for n = 1, 5 and 30 with the standard Normal curve](figures/clt-exponential-means.svg)

*Simulated: 40,000 means in each panel. One Exponential draw (n = 1) is strongly skewed. By n = 30 the histogram is close to the N(0, 1) curve.*

### CLT with an estimated variance

In practice $\sigma$ is unknown. Replace it with the sample standard deviation $S_n$:

$$
\frac{\sqrt n(\bar X_n - \mu)}{S_n} \rightsquigarrow N(0, 1).
$$

**Why it still works.** $S_n \xrightarrow{P} \sigma$ (by the LLN and continuous mapping), so $\sigma/S_n \xrightarrow{P} 1$. Write the statistic as $Z_n \times (\sigma/S_n)$ and apply Slutsky. This one line is the basis of most large-sample confidence intervals and tests.

---

## 4.7 The Delta Method

**Problem.** We know $\bar X_n$ is approximately Normal. What about $g(\bar X_n)$, such as $\log \bar X_n$ or $1/\bar X_n$?

**Delta method.** If $\sqrt n(Y_n - \mu) \rightsquigarrow N(0, \sigma^2)$ and $g$ is differentiable at $\mu$ with $g'(\mu) \ne 0$, then

$$
\sqrt n\big(g(Y_n) - g(\mu)\big) \rightsquigarrow N\big(0,\; g'(\mu)^2\,\sigma^2\big).
$$

In words: $g(Y_n) \approx N\big(g(\mu),\; g'(\mu)^2\sigma^2/n\big)$.

**Idea.** Near $\mu$, $g$ looks like its tangent line: $g(Y_n) \approx g(\mu) + g'(\mu)(Y_n - \mu)$. A straight-line function of a Normal is Normal, with standard deviation multiplied by $|g'(\mu)|$. The Taylor remainder is negligible because $Y_n \to \mu$, and Slutsky makes this rigorous.

![A curve with its tangent at mu, a narrow bell on the horizontal axis and the stretched bell it maps to on the vertical axis](figures/delta-method-tangent.svg)

*The bell on the horizontal axis is the distribution of the average. Pushed through the tangent line, it becomes the bell on the vertical axis, wider by the factor $|g'(\mu)|$.*

**Example (odds).** $X_1, \dots, X_n \sim$ Bernoulli($p$). The odds are $g(p) = p/(1 - p)$, estimated by $g(\bar X_n)$. We have $\sigma^2 = p(1-p)$ and $g'(p) = 1/(1 - p)^2$, so

$$
V\big(g(\bar X_n)\big) \approx \frac{1}{(1-p)^4}\cdot\frac{p(1-p)}{n} = \frac{p}{n(1-p)^3}.
$$

With $n = 400$ and $\bar X = 0.2$: estimated odds $0.25$, standard error $\approx \sqrt{0.2/(400 \times 0.8^3)} \approx 0.031$.

### When the delta method misleads

- **$g'(\mu) = 0$.** The first-order term vanishes and the limit above is degenerate. A second-order expansion is needed, and the limit is then a scaled $\chi^2_1$, not a Normal. Example: $g(x) = x^2$ at $\mu = 0$.
- **The curvature matters.** The method assumes the spread of $Y_n$ is small compared with how fast $g$ bends. For averages, the spread shrinks like $1/\sqrt n$, so this eventually holds. It can fail if you apply the idea to a quantity whose spread does **not** shrink, such as a *sum* $\sum X_i$ inside a fast-growing function like $e^x$.

---

## 4.8 Multivariate Versions

**Multivariate CLT.** If $X_1, X_2, \dots$ are IID random vectors with mean $\mu$ and covariance matrix $\Sigma$, then

$$
\sqrt n(\bar X_n - \mu) \rightsquigarrow N(0, \Sigma).
$$

**Multivariate delta method.** If $g : \mathbb{R}^k \to \mathbb{R}$ has gradient $\nabla g(\mu) \ne 0$, then

$$
\sqrt n\big(g(\bar X_n) - g(\mu)\big) \rightsquigarrow N\big(0,\; \nabla g(\mu)^\top \Sigma\, \nabla g(\mu)\big).
$$

**Example.** For a ratio $g(a, b) = a/b$ of two means (say revenue per visit, from total revenue and total visits), $\nabla g = (1/b,\; -a/b^2)$. Its variance needs the covariance between the two averages, which the univariate method cannot provide.

---

## Key Takeaways

- qm $\Rightarrow$ P $\Rightarrow$ distribution; as $\Rightarrow$ P. Distribution to a constant gives P.
- Convergence in distribution is about histograms, not values; sums need Slutsky.
- LLN: averages converge to the mean (needs a finite mean).
- CLT: errors of averages are Normal with scale $\sigma/\sqrt n$ (needs a finite variance).
- Replace $\sigma$ by $S_n$ freely, thanks to Slutsky.
- Delta method: multiply the standard deviation by $|g'(\mu)|$; watch out when $g'(\mu) = 0$.
