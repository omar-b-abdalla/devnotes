---
status: "published"
---

# Chapter 3: Expectation and Inequalities

## Table of Contents

- [Chapter 3: Expectation and Inequalities](#chapter-3-expectation-and-inequalities)
  - [Table of Contents](#table-of-contents)
  - [Objectives](#objectives)
  - [3.1 Expectation](#31-expectation)
    - [When the expectation exists](#when-the-expectation-exists)
  - [3.2 Expectation of a Function](#32-expectation-of-a-function)
  - [3.3 Linearity and Products](#33-linearity-and-products)
  - [3.4 Variance](#34-variance)
  - [3.5 Sample Mean and Sample Variance](#35-sample-mean-and-sample-variance)
  - [3.6 Covariance and Correlation](#36-covariance-and-correlation)
  - [3.7 Means and Variances of Named Distributions](#37-means-and-variances-of-named-distributions)
  - [3.8 Conditional Expectation and Variance](#38-conditional-expectation-and-variance)
  - [3.9 Moment Generating Functions](#39-moment-generating-functions)
  - [3.10 Probability Inequalities](#310-probability-inequalities)
    - [Markov](#markov)
    - [Chebyshev](#chebyshev)
    - [Hoeffding](#hoeffding)
    - [Mill's inequality](#mills-inequality)
    - [How good are the bounds?](#how-good-are-the-bounds)
  - [3.11 Inequalities for Expectations](#311-inequalities-for-expectations)
    - [Cauchy–Schwarz](#cauchyschwarz)
    - [Jensen](#jensen)
  - [Key Takeaways](#key-takeaways)

## Objectives

1. Compute expectations, variances, covariances and correlations.
2. Use linearity and indicators to avoid hard sums.
3. Use conditional expectation and the iterated rules.
4. Use moment generating functions to find moments and the distributions of sums.
5. Bound probabilities and expectations with the classic inequalities, and know their hypotheses.

---

## 3.1 Expectation

**Expectation** (mean) of $X$:

$$
E(X) = \sum_x x\,f(x) \quad \text{(discrete)}, \qquad E(X) = \int x\,f(x)\,dx \quad \text{(continuous)}.
$$

Also written $\mu$ or $\mu_X$.

Two ways to picture it:

- **Long-run average**: average many independent copies of $X$ and you get close to $E(X)$ (made precise by the Law of Large Numbers, Chapter 4).
- **Balance point**: if the PMF or density were a physical shape, $E(X)$ is where it balances.

**Example.** A fair die: $E(X) = (1 + 2 + \cdots + 6)/6 = 3.5$. The mean need not be a possible value.

**Example.** Exponential($\beta$): integrate by parts,

$$
E(X) = \int_0^\infty x\,\frac{1}{\beta}e^{-x/\beta}\,dx = \Big[-x e^{-x/\beta}\Big]_0^\infty + \int_0^\infty e^{-x/\beta}\,dx = 0 + \beta = \beta.
$$

### When the expectation exists

$E(X)$ **exists** if $E|X| = \int |x|\,f(x)\,dx \lt \infty$. Otherwise the sum or integral is meaningless (it can give different answers depending on the order you add things up).

**Example (no mean).** For the Cauchy density $\frac{1}{\pi(1 + x^2)}$,

$$
\int_{-\infty}^{\infty} \frac{|x|}{\pi(1 + x^2)}\,dx = \frac{2}{\pi}\int_0^\infty \frac{x}{1 + x^2}\,dx = \frac{1}{\pi}\Big[\log(1 + x^2)\Big]_0^\infty = \infty.
$$

The tails are too heavy. Averages of Cauchy samples never settle down.

![Running averages of Normal draws settling at zero and of Cauchy draws that keep jumping](figures/running-mean-normal-vs-cauchy.svg)

*One simulated run of 10,000 draws from each distribution. A single huge Cauchy draw can move the average at any time, however many draws came before.*

---

## 3.2 Expectation of a Function

**Rule of the lazy statistician**: for $Y = r(X)$,

$$
E\big(r(X)\big) = \sum_x r(x)\,f_X(x) \quad \text{or} \quad \int r(x)\,f_X(x)\,dx.
$$

You do *not* need the distribution of $Y$ first. Weight $r(x)$ by the probabilities of $X$ directly. The same works for several variables: $E\,r(X, Y) = \iint r(x, y) f(x, y)\,dx\,dy$.

**Example.** $X \sim$ Uniform(0, 1): $E(X^2) = \int_0^1 x^2\,dx = 1/3$.

**Indicators turn probabilities into expectations.** The **indicator** of an event $A$ is $I_A = 1$ if $A$ happens and $0$ otherwise. Then

$$
E(I_A) = 1 \cdot P(A) + 0 \cdot P(A^c) = P(A).
$$

**Moments**: $E(X^k)$ is the $k$-th moment. If the $k$-th moment exists, all lower moments exist too, because $|x|^j \le 1 + |x|^k$ for $j \lt k$.

---

## 3.3 Linearity and Products

**Linearity**: for constants $a_i$,

$$
E\Big(\sum_i a_i X_i\Big) = \sum_i a_i\,E(X_i).
$$

This holds **always**, even when the $X_i$ depend on each other.

**Example (matching).** $n$ letters are put into $n$ addressed envelopes at random. What is the expected number of letters in the right envelope?

Let $I_j$ indicate that letter $j$ is in its own envelope. $P(I_j = 1) = 1/n$. The number of matches is $M = I_1 + \cdots + I_n$, so

$$
E(M) = n \times \frac{1}{n} = 1.
$$

The $I_j$ are dependent, yet linearity does not care. The answer is 1 for every $n$.

**Products**: if $X_1, \dots, X_n$ are **independent**, then

$$
E\Big(\prod_i X_i\Big) = \prod_i E(X_i).
$$

This one *needs* independence (or at least zero covariance, see 3.6).

---

## 3.4 Variance

**Variance**: $V(X) = E\big[(X - \mu)^2\big]$, the average squared distance from the mean. Also written $\sigma^2$.

**Standard deviation**: $\sigma = \sqrt{V(X)}$, in the same units as $X$.

**Shortcut formula**: expand the square and use linearity,

$$
V(X) = E(X^2) - \mu^2.
$$

**Example.** Uniform(0, 1): $V(X) = \frac13 - \frac14 = \frac{1}{12}$.

**Rules.**

- $V(aX + b) = a^2\,V(X)$. Shifting does not change spread; scaling by $a$ scales the variance by $a^2$.
- If $X_1, \dots, X_n$ are independent, $V\big(\sum_i a_i X_i\big) = \sum_i a_i^2\,V(X_i)$.
- In general, $V\big(\sum_i a_i X_i\big) = \sum_i a_i^2 V(X_i) + 2\sum_{i \lt j} a_i a_j\,\text{Cov}(X_i, X_j)$.

**Careful.** $V(X - Y) = V(X) + V(Y)$ for independent $X, Y$. The variances still add, because $(-1)^2 = 1$.

---

## 3.5 Sample Mean and Sample Variance

For data $X_1, \dots, X_n$:

**Sample mean**: $\bar X_n = \frac{1}{n}\sum_{i=1}^n X_i$.

**Sample variance**: $S_n^2 = \frac{1}{n-1}\sum_{i=1}^n (X_i - \bar X_n)^2$.

**Theorem.** If $X_1, \dots, X_n$ are IID with mean $\mu$ and variance $\sigma^2$, then

$$
E(\bar X_n) = \mu, \qquad V(\bar X_n) = \frac{\sigma^2}{n}, \qquad E(S_n^2) = \sigma^2.
$$

**Proof.** The first is linearity. The second uses independence: $V(\bar X_n) = \frac{1}{n^2} \cdot n\sigma^2$.

For the third, expand: $\sum_i (X_i - \bar X_n)^2 = \sum_i X_i^2 - n\bar X_n^2$. Using $E(W^2) = V(W) + (E W)^2$ on each term,

$$
E\Big(\sum_i X_i^2 - n\bar X_n^2\Big) = n(\sigma^2 + \mu^2) - n\Big(\frac{\sigma^2}{n} + \mu^2\Big) = (n - 1)\sigma^2.
$$

Divide by $n - 1$. $\blacksquare$

**Why $n - 1$?** The deviations are measured from $\bar X_n$, which is fitted to the same data, so they are a little too small on average. Dividing by $n - 1$ instead of $n$ corrects exactly for this.

**Example.** For data $(2, 5, 5, 9)$: $\bar X = 5.25$, the squared deviations add to $24.75$, so $S^2 = 24.75/3 = 8.25$.

---

## 3.6 Covariance and Correlation

**Covariance**: $\text{Cov}(X, Y) = E\big[(X - \mu_X)(Y - \mu_Y)\big] = E(XY) - \mu_X\mu_Y$.

Positive: $X$ and $Y$ tend to be above their means together. Negative: one tends to be above when the other is below.

**Correlation**: $\rho(X, Y) = \dfrac{\text{Cov}(X, Y)}{\sigma_X\,\sigma_Y}$.

Correlation has no units and always lies in $[-1, 1]$ (proved with Cauchy–Schwarz in 3.11). It equals $\pm 1$ exactly when $Y = aX + b$ for some $a \ne 0$.

**Independent implies uncorrelated.** By the product rule, $E(XY) = E(X)E(Y)$, so $\text{Cov} = 0$.

**Uncorrelated does not imply independent.** Let $X \sim$ Uniform$(-1, 1)$ and $Y = X^2$. Then $\text{Cov}(X, Y) = E(X^3) - E(X)E(X^2) = 0 - 0 = 0$, yet $Y$ is a function of $X$. Correlation only measures *linear* association.

**Random vectors.** For $X = (X_1, \dots, X_k)$, the **mean vector** is $\mu = (E X_1, \dots, E X_k)$ and the **covariance matrix** $\Sigma$ has entries $\Sigma_{ij} = \text{Cov}(X_i, X_j)$. For a constant vector $a$,

$$
E(a^\top X) = a^\top \mu, \qquad V(a^\top X) = a^\top \Sigma\, a.
$$

---

## 3.7 Means and Variances of Named Distributions

| Distribution | Mean | Variance |
| --- | --- | --- |
| Bernoulli($p$) | $p$ | $p(1-p)$ |
| Binomial($n, p$) | $np$ | $np(1-p)$ |
| Geometric($p$) | $1/p$ | $(1-p)/p^2$ |
| Poisson($\lambda$) | $\lambda$ | $\lambda$ |
| Uniform($a, b$) | $(a+b)/2$ | $(b-a)^2/12$ |
| Normal($\mu, \sigma^2$) | $\mu$ | $\sigma^2$ |
| Exponential($\beta$) | $\beta$ | $\beta^2$ |
| Gamma($\alpha, \beta$) | $\alpha\beta$ | $\alpha\beta^2$ |
| Beta($\alpha, \beta$) | $\frac{\alpha}{\alpha+\beta}$ | $\frac{\alpha\beta}{(\alpha+\beta)^2(\alpha+\beta+1)}$ |
| $\chi^2_p$ | $p$ | $2p$ |
| $t_\nu$ | $0$ (if $\nu \gt 1$) | $\frac{\nu}{\nu-2}$ (if $\nu \gt 2$) |
| Cauchy | does not exist | does not exist |
| Multinomial($n, p$) | $np_j$ | $np_j(1-p_j)$; $\text{Cov}(X_i, X_j) = -np_ip_j$ |

**Example of a fast derivation.** A Binomial($n, p$) is a sum of $n$ independent Bernoulli($p$) variables. So its mean is $np$ and its variance is $np(1-p)$, with no sums over $\binom{n}{x}$ needed.

The negative multinomial covariance makes sense: the counts share a fixed total $n$, so if one count is high the others must be lower.

---

## 3.8 Conditional Expectation and Variance

**Conditional expectation** of $Y$ given $X = x$: the mean of the conditional distribution,

$$
E(Y \mid X = x) = \sum_y y\,f(y \mid x) \quad \text{or} \quad \int y\,f(y \mid x)\,dy.
$$

This is a number for each $x$, so it is a function of $x$. Plugging in the random $X$ gives a **random variable** $E(Y \mid X)$.

**Rule of iterated expectations** (tower rule):

$$
E\big[E(Y \mid X)\big] = E(Y).
$$

Average the group averages, weighting each group by how likely it is, and you get the overall average.

**Example.** From the table in Chapter 2 (section 2.7): $E(Y \mid X = 0) = 0.2/0.6 = 1/3$ and $E(Y \mid X = 1) = 0.75$. Then $E(Y) = 0.6 \times \frac13 + 0.4 \times 0.75 = 0.5$, matching the marginal.

**Conditional variance**: $V(Y \mid X = x) = E\big[(Y - E(Y \mid X = x))^2 \mid X = x\big]$.

**Law of total variance**:

$$
V(Y) = E\big[V(Y \mid X)\big] + V\big[E(Y \mid X)\big].
$$

Total spread = average spread *within* groups + spread *between* group means.

**Example (random sums).** A café gets $N \sim$ Poisson($\lambda$) customers per hour. Each spends an independent amount $Y_i$ with mean $m$ and variance $s^2$, independent of $N$. The total is $T = Y_1 + \cdots + Y_N$.

Given $N = k$, $T$ is a sum of $k$ terms, so $E(T \mid N) = Nm$ and $V(T \mid N) = Ns^2$. Then

$$
E(T) = E(Nm) = \lambda m, \qquad V(T) = E(Ns^2) + V(Nm) = \lambda s^2 + \lambda m^2.
$$

With $\lambda = 20$, $m = 8$ and $s = 3$ dollars: $E(T) = 160$ and $V(T) = 20(9 + 64) = 1460$, so the standard deviation is about 38.2 dollars.

---

## 3.9 Moment Generating Functions

**Moment generating function (MGF)**: $\psi_X(t) = E(e^{tX})$, for the $t$ where it is finite.

Why it is useful:

1. **Moments**: $\psi_X^{(k)}(0) = E(X^k)$. Differentiate, then set $t = 0$.
2. **Sums**: if $X$ and $Y$ are independent, $\psi_{X+Y}(t) = \psi_X(t)\,\psi_Y(t)$, by the product rule.
3. **Uniqueness**: if two MGFs agree on an interval around 0, the distributions are the same.
4. **Linear maps**: $\psi_{aX+b}(t) = e^{bt}\psi_X(at)$.

Point 3 is what makes MGFs a tool for identifying distributions. Compute the MGF of a sum, recognise it, done.

**Example (Poisson).**

$$
\psi(t) = \sum_{x=0}^\infty e^{tx}\frac{e^{-\lambda}\lambda^x}{x!} = e^{-\lambda}\sum_{x=0}^\infty \frac{(\lambda e^t)^x}{x!} = e^{-\lambda}e^{\lambda e^t} = e^{\lambda(e^t - 1)}.
$$

Then $\psi'(t) = \lambda e^t\,\psi(t)$, so $E(X) = \psi'(0) = \lambda$.

For independent Poisson($\lambda_1$) and Poisson($\lambda_2$), the product of MGFs is $e^{(\lambda_1 + \lambda_2)(e^t - 1)}$, the Poisson($\lambda_1 + \lambda_2$) MGF. So the sum is Poisson($\lambda_1 + \lambda_2$).

**Table of MGFs.**

| Distribution | MGF |
| --- | --- |
| Bernoulli($p$) | $1 - p + pe^t$ |
| Binomial($n, p$) | $(1 - p + pe^t)^n$ |
| Poisson($\lambda$) | $e^{\lambda(e^t - 1)}$ |
| Normal($\mu, \sigma^2$) | $e^{\mu t + \sigma^2 t^2/2}$ |
| Exponential($\beta$) | $\frac{1}{1 - \beta t}$, $t \lt 1/\beta$ |
| Gamma($\alpha, \beta$) | $\big(\frac{1}{1 - \beta t}\big)^{\alpha}$, $t \lt 1/\beta$ |

**Consequences** read straight off the table:

- Sum of $n$ IID Exponential($\beta$) is Gamma($n, \beta$).
- Independent Normals add to a Normal, with means and variances adding.
- Sum of $p$ squared independent $N(0,1)$ is $\chi^2_p$. (One extra fact is needed: $Z^2$ has MGF $(1 - 2t)^{-1/2}$, which is the Gamma($1/2$, 2) row.)

**Careful.** Some distributions (Cauchy, lognormal) do not have an MGF finite near 0. Then the MGF tools do not apply.

---

## 3.10 Probability Inequalities

Often we cannot compute $P(X \text{ is far from its mean})$ exactly. Inequalities give guaranteed upper bounds using only a little information, such as the mean or variance.

### Markov

**Markov's inequality**: if $X \ge 0$ and $t \gt 0$, then

$$
P(X \ge t) \le \frac{E(X)}{t}.
$$

**Proof.** Since $X \ge 0$, $E(X) \ge \int_t^\infty x f(x)\,dx \ge t\int_t^\infty f(x)\,dx = t\,P(X \ge t)$. $\blacksquare$

Picture: if average income is 50k, at most 1 person in 10 can earn 500k or more, or the average would be higher.

**Careful.** It needs $X \ge 0$. Without it there is no bound.

### Chebyshev

**Chebyshev's inequality**: if $X$ has mean $\mu$ and variance $\sigma^2$, then for $t \gt 0$

$$
P(|X - \mu| \ge t) \le \frac{\sigma^2}{t^2}.
$$

**Proof.** Apply Markov to the nonnegative variable $(X - \mu)^2$ at level $t^2$. $\blacksquare$

With $t = k\sigma$: at most $1/k^2$ of the probability lies more than $k$ standard deviations from the mean, for *any* distribution with a variance.

### Hoeffding

**Hoeffding's inequality**: let $Y_1, \dots, Y_n$ be independent with $E(Y_i) = 0$ and $a_i \le Y_i \le b_i$. Then for any $\varepsilon \gt 0$ and $t \gt 0$,

$$
P\Big(\sum_{i=1}^n Y_i \ge \varepsilon\Big) \le e^{-t\varepsilon}\prod_{i=1}^n e^{t^2(b_i - a_i)^2/8}.
$$

**Idea of the proof.** Exponentiate, apply Markov to $e^{t\sum Y_i}$, split the expectation by independence, and bound each $E(e^{tY_i})$ using only the fact that $Y_i$ is bounded (this bound is called Hoeffding's lemma). Then choose $t$ to make the bound as small as possible.

**Bernoulli version.** If $X_1, \dots, X_n \sim$ Bernoulli($p$), then for any $\varepsilon \gt 0$

$$
P\big(|\bar X_n - p| \gt \varepsilon\big) \le 2e^{-2n\varepsilon^2}.
$$

The bound falls *exponentially* in $n$, while Chebyshev's falls only like $1/n$.

**Example.** How many trials so that $\bar X_n$ is within $0.02$ of $p$ with probability at least $0.95$? Set $2e^{-2n(0.02)^2} \le 0.05$:

$$
n \ge \frac{\log(2/0.05)}{2 \times 0.02^2} = \frac{3.689}{0.0008} \approx 4611.1,
$$

so $n = 4612$ is enough, whatever $p$ is. Setting the bound equal to $\alpha$ and solving for $\varepsilon$ also gives a confidence interval for $p$ (see Chapter 5).

### Mill's inequality

**Mill's inequality**: if $Z \sim N(0, 1)$ and $t \gt 0$,

$$
P(|Z| \gt t) \le \sqrt{\frac{2}{\pi}}\,\frac{e^{-t^2/2}}{t}.
$$

It shows that Normal tails die off extremely fast, like $e^{-t^2/2}$.

### How good are the bounds?

| Case | True value | Markov | Chebyshev | Mill's |
| --- | --- | --- | --- | --- |
| $X \sim$ Exponential(1), $P(X \ge 3)$ | $e^{-3} \approx 0.050$ | $1/3$ | $\le P(\lvert X - 1\rvert \ge 2) \le 1/4$ | – |
| $Z \sim N(0, 1)$, $P(\lvert Z\rvert \gt 2)$ | $\approx 0.046$ | – | $1/4$ | $\approx 0.054$ |

The more you assume, the tighter the bound. Markov uses only the mean, so it is loose. Mill's uses the full Normal shape, so it is close.

![True two-sided Normal tail probability with the Chebyshev bound far above it and Mill's bound just above it](figures/tail-bounds.svg)

*Bounds on $P(|Z| > t)$ for a standard Normal, on a log scale. Chebyshev only knows the variance and is off by orders of magnitude in the tail. Mill's knows the shape and hugs the true curve.*

---

## 3.11 Inequalities for Expectations

### Cauchy–Schwarz

**Cauchy–Schwarz inequality**: if $X$ and $Y$ have finite variances,

$$
E|XY| \le \sqrt{E(X^2)\,E(Y^2)}.
$$

**Idea of the proof.** For every real $s$, $E\big[(|X| + s|Y|)^2\big] \ge 0$. This is a quadratic in $s$ that never goes negative, so its discriminant is $\le 0$, which is exactly the inequality.

**Consequence: $|\rho| \le 1$.** Apply it to $X - \mu_X$ and $Y - \mu_Y$: $|\text{Cov}(X, Y)| \le \sigma_X\sigma_Y$.

### Jensen

**Convex function**: $g$ is convex if every chord lies above the graph. Equivalently, at every point there is a line touching the graph that stays below it. Examples: $x^2$, $e^x$, $|x|$. **Concave** means $-g$ is convex, like $\log x$ and $\sqrt{x}$.

**Jensen's inequality**: if $g$ is convex, then

$$
E\big(g(X)\big) \ge g\big(E(X)\big).
$$

If $g$ is concave, the inequality flips.

**Proof.** Let $\mu = E(X)$ and let $L(x) = a + bx$ be the supporting line at $\mu$, so $L(\mu) = g(\mu)$ and $L(x) \le g(x)$ everywhere. Then $E\,g(X) \ge E\,L(X) = a + b\mu = g(\mu)$. $\blacksquare$

![A convex curve with a chord between two points and the tangent at the mean](figures/jensen-tangent.svg)

*$X$ takes the values $x_1$ and $x_2$ with equal chance. The average of the two heights (square) lies on the chord, above the curve at the average (dot). The tangent at the mean stays below the curve, which is the whole proof.*

**Examples.**

- $g(x) = x^2$: $E(X^2) \ge (E X)^2$, which is just $V(X) \ge 0$.
- $g(x) = \log x$ (concave): $E(\log X) \le \log E(X)$. For data this says the geometric mean is at most the arithmetic mean.
- $g(x) = 1/x$ on $x \gt 0$: $E(1/X) \ge 1/E(X)$. The average of reciprocals is not the reciprocal of the average. This matters whenever you estimate a rate as "1 over a mean".

**Where it is used.** Jensen is behind the evidence lower bound (ELBO) in variational inference and many proofs that some quantity is biased.

---

## Key Takeaways

- $E$ is linear, always. Products and variance sums need independence.
- Indicators turn counting problems into sums of probabilities.
- $E(S_n^2) = \sigma^2$: the $n - 1$ fixes the bias from using $\bar X_n$.
- Uncorrelated is weaker than independent.
- Tower rule and law of total variance: condition, then average.
- MGFs: multiply for independent sums, then recognise the result.
- Markov $\to$ Chebyshev $\to$ Hoeffding: more assumptions, tighter bounds. Jensen: convex of the mean $\le$ mean of the convex.
