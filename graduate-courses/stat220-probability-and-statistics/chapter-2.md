---
status: "published"
---

# Chapter 2: Random Variables and Distributions

## Table of Contents

- [Chapter 2: Random Variables and Distributions](#chapter-2-random-variables-and-distributions)
  - [Table of Contents](#table-of-contents)
  - [Objectives](#objectives)
  - [2.1 Random Variables](#21-random-variables)
  - [2.2 The Cumulative Distribution Function](#22-the-cumulative-distribution-function)
  - [2.3 Mass Functions and Densities](#23-mass-functions-and-densities)
  - [2.4 Quantiles](#24-quantiles)
  - [2.5 Named Discrete Distributions](#25-named-discrete-distributions)
  - [2.6 Named Continuous Distributions](#26-named-continuous-distributions)
    - [Scale vs rate](#scale-vs-rate)
  - [2.7 Joint, Marginal and Conditional Distributions](#27-joint-marginal-and-conditional-distributions)
  - [2.8 Independent Random Variables](#28-independent-random-variables)
  - [2.9 Multivariate Distributions](#29-multivariate-distributions)
  - [2.10 Transformations of Random Variables](#210-transformations-of-random-variables)
    - [One variable: the CDF method](#one-variable-the-cdf-method)
    - [One variable: the monotone shortcut](#one-variable-the-monotone-shortcut)
    - [Several variables](#several-variables)
  - [2.11 Minimum, Maximum and Order Statistics](#211-minimum-maximum-and-order-statistics)
  - [Key Takeaways](#key-takeaways)

## Objectives

1. Define a random variable and describe it with a CDF, PMF or PDF.
2. Recognise the common named distributions and the story behind each.
3. Work with joint, marginal and conditional distributions, and check independence.
4. Find the distribution of a function of one or more random variables.
5. Find the distribution of the minimum and maximum of a sample.

---

## 2.1 Random Variables

**Random variable**: a function $X : \Omega \to \mathbb{R}$ that assigns a number to each outcome.

Why bother? Outcomes can be anything (people, emails, card hands). Numbers can be added, averaged and plotted.

**Example.** Flip a coin three times and let $X$ = number of heads.

| $\omega$ | HHH | HHT | HTH | THH | HTT | THT | TTH | TTT |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| $X(\omega)$ | 3 | 2 | 2 | 2 | 1 | 1 | 1 | 0 |

So $P(X = 2) = P(\lbrace \text{HHT}, \text{HTH}, \text{THH}\rbrace) = 3/8$.

Notation: $\lbrace X \le x\rbrace$ is shorthand for the event $\lbrace \omega : X(\omega) \le x\rbrace$.

---

## 2.2 The Cumulative Distribution Function

**Cumulative distribution function (CDF)**: $F_X(x) = P(X \le x)$ for every real $x$.

The CDF works for every random variable: discrete, continuous or mixed. It contains everything about the distribution.

**Example.** For $X$ = heads in 3 flips:

$$
F_X(x) = \begin{cases} 0 & x \lt 0 \\ 1/8 & 0 \le x \lt 1 \\ 4/8 & 1 \le x \lt 2 \\ 7/8 & 2 \le x \lt 3 \\ 1 & x \ge 3 \end{cases}
$$

![Staircase CDF with jumps at 0, 1, 2 and 3](figures/cdf-three-flips.svg)

*CDF of the number of heads in 3 flips. A filled dot is the value the CDF takes at a jump; the open dot is the value just before it.*

**Properties.** A function $F$ is a CDF exactly when it is

1. **nondecreasing**: $x \lt y$ implies $F(x) \le F(y)$,
2. **normalized**: $F(x) \to 0$ as $x \to -\infty$ and $F(x) \to 1$ as $x \to \infty$,
3. **right-continuous**: $F(x) = \lim_{y \downarrow x} F(y)$.

Right-continuity comes from continuity of probability (Chapter 1): the events $\lbrace X \le x + 1/n\rbrace$ decrease to $\lbrace X \le x\rbrace$.

**Reading probabilities off a CDF.**

- $P(a \lt X \le b) = F(b) - F(a)$.
- $P(X \gt x) = 1 - F(x)$.
- $P(X = x) = F(x) - F(x^-)$, the size of the jump at $x$.

**Equal in distribution**: $X$ and $Y$ are equal in distribution ($X \overset{d}{=} Y$) if $F_X = F_Y$. They can still be different random variables. If $X$ is a fair coin's heads indicator, then $Y = 1 - X$ has the same distribution but $X \ne Y$ always.

---

## 2.3 Mass Functions and Densities

**Discrete random variable**: takes countably many values. Its **probability mass function (PMF)** is $f_X(x) = P(X = x)$, with $f_X(x) \ge 0$ and $\sum_x f_X(x) = 1$.

**Continuous random variable**: has a **probability density function (PDF)** $f_X \ge 0$ with

$$
P(a \lt X \lt b) = \int_a^b f_X(x)\,dx, \qquad \int_{-\infty}^{\infty} f_X(x)\,dx = 1.
$$

Then $F_X(x) = \int_{-\infty}^{x} f_X(t)\,dt$ and $f_X = F_X'$ wherever the derivative exists.

**Careful.**

- For continuous $X$, $P(X = x) = 0$ for every $x$. So $\le$ and $\lt$ give the same probabilities.
- A density is **not** a probability. It can be bigger than 1. Only areas under it are probabilities.

**Example.** Let $f(x) = 3x^2$ for $0 \le x \le 1$ and 0 otherwise. It integrates to $[x^3]_0^1 = 1$. The CDF is $F(x) = x^3$ on $[0, 1]$, so $P(X \le 1/2) = 1/8$. The density at $x = 1$ is 3, bigger than 1, which is fine.

The **support** of $X$ is the set where $f_X \gt 0$. Always state it. Many mistakes come from using a formula outside its support.

---

## 2.4 Quantiles

**Quantile function** (inverse CDF): $F^{-1}(q) = \inf\lbrace x : F(x) \ge q\rbrace$ for $q \in (0, 1)$.

In words: the smallest $x$ where the CDF reaches $q$. If $F$ is continuous and strictly increasing, this is the ordinary inverse.

- **Median**: $F^{-1}(1/2)$.
- **Quartiles**: $F^{-1}(1/4)$ and $F^{-1}(3/4)$.
- $z_{\alpha}$ is the standard Normal value with $P(Z \gt z_\alpha) = \alpha$. For example $z_{0.025} \approx 1.96$.

**Example.** For $f(x) = 3x^2$ on $[0, 1]$, solve $x^3 = 1/2$: the median is $2^{-1/3} \approx 0.794$.

The "inf" is there for staircase CDFs. For heads in 3 flips, $F(x) \ge 1/2$ first happens at $x = 1$, where the CDF jumps to $4/8$. So the median is 1.

---

## 2.5 Named Discrete Distributions

| Name | PMF | Values | Story |
| --- | --- | --- | --- |
| Point mass at $a$ | $P(X = a) = 1$ | $a$ | no randomness |
| Discrete uniform | $1/k$ | $1, \dots, k$ | fair die with $k$ faces |
| Bernoulli($p$) | $p^x(1-p)^{1-x}$ | $0, 1$ | one yes/no trial |
| Binomial($n, p$) | $\binom{n}{x} p^x (1-p)^{n-x}$ | $0, \dots, n$ | number of yeses in $n$ independent trials |
| Geometric($p$) | $p(1-p)^{x-1}$ | $1, 2, \dots$ | trials until the first yes |
| Poisson($\lambda$) | $e^{-\lambda}\lambda^x / x!$ | $0, 1, 2, \dots$ | count of rare events in a fixed window |

Means and variances are collected in Chapter 3.

**Poisson as a limit.** Split an hour into $n$ tiny slots, each with an error with probability $\lambda/n$, independently. The number of errors is Binomial($n, \lambda/n$). As $n \to \infty$,

$$
\binom{n}{x}\Big(\frac{\lambda}{n}\Big)^x\Big(1 - \frac{\lambda}{n}\Big)^{n-x} \to \frac{e^{-\lambda}\lambda^x}{x!}.
$$

That is why Poisson fits counts of many unlikely, independent events: typos per page, calls per minute.

**Useful closure facts** (proved in Chapter 3 with MGFs):

- Independent Binomial($n_1, p$) + Binomial($n_2, p$) = Binomial($n_1 + n_2, p$).
- Independent Poisson($\lambda_1$) + Poisson($\lambda_2$) = Poisson($\lambda_1 + \lambda_2$).

---

## 2.6 Named Continuous Distributions

| Name | PDF | Support | Story |
| --- | --- | --- | --- |
| Uniform($a, b$) | $\frac{1}{b-a}$ | $[a, b]$ | "any point equally likely" |
| Normal($\mu, \sigma^2$) | $\frac{1}{\sigma\sqrt{2\pi}} e^{-(x-\mu)^2/(2\sigma^2)}$ | $\mathbb{R}$ | sums of many small effects |
| Exponential($\beta$) | $\frac{1}{\beta} e^{-x/\beta}$ | $x \gt 0$ | waiting time, mean $\beta$ |
| Gamma($\alpha, \beta$) | $\frac{x^{\alpha-1} e^{-x/\beta}}{\Gamma(\alpha)\,\beta^{\alpha}}$ | $x \gt 0$ | sum of $\alpha$ Exponential($\beta$) waits (integer $\alpha$) |
| Beta($\alpha, \beta$) | $\frac{\Gamma(\alpha+\beta)}{\Gamma(\alpha)\Gamma(\beta)} x^{\alpha-1}(1-x)^{\beta-1}$ | $(0, 1)$ | a random proportion |
| $\chi^2_p$ | Gamma($p/2$, 2) | $x \gt 0$ | sum of $p$ squared standard Normals |
| $t_\nu$ | $\propto (1 + x^2/\nu)^{-(\nu+1)/2}$ | $\mathbb{R}$ | Normal with estimated spread, heavy tails |
| Cauchy | $\frac{1}{\pi(1 + x^2)}$ | $\mathbb{R}$ | $t_1$; ratio of two independent standard Normals |

The **Gamma function** is $\Gamma(\alpha) = \int_0^\infty y^{\alpha-1} e^{-y}\,dy$. It satisfies $\Gamma(\alpha + 1) = \alpha\,\Gamma(\alpha)$ and $\Gamma(n) = (n-1)!$, so it extends factorials.

![Six small plots: Binomial, Poisson and Geometric mass functions, and Normal, Exponential and Beta densities](figures/named-distributions.svg)

*Three of the discrete distributions from 2.5 and three of the continuous ones from this section. For a discrete distribution the height of a stem is a probability. For a continuous one only areas under the curve are probabilities.*

**The Normal.** $Z \sim N(0, 1)$ is **standard Normal**, with CDF written $\Phi$. Any Normal can be standardized: if $X \sim N(\mu, \sigma^2)$ then $Z = (X - \mu)/\sigma \sim N(0, 1)$.

**Example.** Test scores are $N(100, 15^2)$. Then $P(X \gt 130) = P(Z \gt 2) = 1 - \Phi(2) \approx 0.023$.

**The Exponential is memoryless.** $P(X \gt s + t \mid X \gt s) = e^{-(s+t)/\beta}/e^{-s/\beta} = e^{-t/\beta} = P(X \gt t)$. A bulb that has lasted $s$ hours is "as good as new". It is the only continuous distribution with this property.

**Beta(1, 1) is Uniform(0, 1).** Plug in $\alpha = \beta = 1$: the density is the constant 1.

### Scale vs rate

The Exponential and Gamma are written in two ways in different books.

| Convention | Exponential density | Mean |
| --- | --- | --- |
| **scale** $\beta$ (used here) | $\frac{1}{\beta} e^{-x/\beta}$ | $\beta$ |
| **rate** $\lambda = 1/\beta$ | $\lambda e^{-\lambda x}$ | $1/\lambda$ |

Always check which one a problem uses before plugging into a formula.

---

## 2.7 Joint, Marginal and Conditional Distributions

**Joint distribution** of $(X, Y)$: a joint PMF $f(x, y) = P(X = x, Y = y)$, or a joint density $f(x, y)$ with $P((X, Y) \in A) = \iint_A f(x, y)\,dx\,dy$.

**Marginal**: the distribution of one variable alone. Sum or integrate the other one out:

$$
f_X(x) = \sum_y f(x, y) \quad \text{or} \quad f_X(x) = \int f(x, y)\,dy.
$$

**Conditional**: the distribution of $Y$ once $X = x$ is known,

$$
f_{Y \mid X}(y \mid x) = \frac{f(x, y)}{f_X(x)}, \qquad f_X(x) \gt 0.
$$

For continuous variables, $P(X = x) = 0$, so this is defined by the formula rather than by Chapter 1's definition. Read it as a slice of the joint density at $X = x$, rescaled to area 1.

**Example (discrete).**

| | $Y = 0$ | $Y = 1$ | $f_X$ |
| --- | --- | --- | --- |
| $X = 0$ | 0.4 | 0.2 | 0.6 |
| $X = 1$ | 0.1 | 0.3 | 0.4 |
| $f_Y$ | 0.5 | 0.5 | 1 |

Margins are row and column sums. $P(Y = 1 \mid X = 1) = 0.3/0.4 = 0.75$.

**Example (continuous).** Let $f(x, y) = x + y$ on the unit square $[0,1]^2$.

- It integrates to $\frac{1}{2} + \frac{1}{2} = 1$.
- Marginal: $f_X(x) = \int_0^1 (x + y)\,dy = x + \frac{1}{2}$ for $0 \le x \le 1$.
- Conditional: $f_{Y \mid X}(y \mid x) = \dfrac{x + y}{x + 1/2}$ for $0 \le y \le 1$.
- $P(X \le \tfrac12, Y \le \tfrac12) = \int_0^{1/2}\int_0^{1/2} (x + y)\,dx\,dy = \frac{1}{16} + \frac{1}{16} = \frac{1}{8}$.

![Heat map of the joint density on the unit square with a slice at x = 0.3, and the conditional density along that slice](figures/joint-density-slice.svg)

*Left: the joint density, darker where it is higher. Right: the slice at x = 0.3 divided by its area 0.8, which is the conditional density of Y given X = 0.3.*

---

## 2.8 Independent Random Variables

**Independent random variables**: $X$ and $Y$ are independent if $P(X \in A, Y \in B) = P(X \in A)\,P(Y \in B)$ for all sets $A, B$. Equivalently,

$$
f(x, y) = f_X(x)\,f_Y(y) \quad \text{for all } x, y.
$$

**Factorization shortcut.** If the support is a rectangle (possibly infinite) and $f(x, y) = g(x)\,h(y)$ for some functions $g, h$, then $X$ and $Y$ are independent.

**Careful: the support must be a rectangle.** The density $f(x, y) = 2$ on the triangle $0 \lt x \lt y \lt 1$ is a constant, but $X$ and $Y$ are dependent: knowing $X = 0.9$ forces $Y \gt 0.9$.

In the examples of 2.7: the table is dependent ($0.3 \ne 0.4 \times 0.5$), and $x + y$ cannot be written as $g(x)h(y)$, so that pair is dependent too.

**IID sample**: $X_1, \dots, X_n$ are **independent and identically distributed** (IID) with distribution $F$, written $X_1, \dots, X_n \sim F$. This is the standard model for data in the rest of the course.

---

## 2.9 Multivariate Distributions

Everything above extends to random vectors $X = (X_1, \dots, X_k)$. Two named cases matter most.

**Multinomial($n, p$)**: $n$ independent trials, each landing in one of $k$ categories with probabilities $p = (p_1, \dots, p_k)$. The counts $X = (X_1, \dots, X_k)$ have

$$
P(X = x) = \frac{n!}{x_1! \cdots x_k!}\, p_1^{x_1} \cdots p_k^{x_k}, \qquad x_1 + \cdots + x_k = n.
$$

Each single count is Binomial($n, p_j$). It is the "Binomial with more than two outcomes", for example dice rolls or survey answers.

**Multivariate Normal** $N(\mu, \Sigma)$: mean vector $\mu$ and covariance matrix $\Sigma$ (symmetric, positive definite), with density

$$
f(x) = \frac{1}{(2\pi)^{k/2}|\Sigma|^{1/2}} \exp\Big(-\frac12 (x - \mu)^\top \Sigma^{-1} (x - \mu)\Big).
$$

Facts to remember:

- Every marginal and every conditional is Normal.
- Any linear map $a + BX$ is Normal, with mean $a + B\mu$ and covariance $B\Sigma B^\top$.
- For Normal vectors, zero covariance means independence. (This is false for general variables.)
- If $Z \sim N(0, I)$ then $\mu + \Sigma^{1/2} Z \sim N(\mu, \Sigma)$. This is how Normal vectors are simulated.

---

## 2.10 Transformations of Random Variables

Problem: we know the distribution of $X$ and want the distribution of $Y = r(X)$.

### One variable: the CDF method

This method always works. Three steps:

1. Write $F_Y(y) = P(Y \le y) = P(r(X) \le y)$.
2. Turn $\lbrace r(X) \le y\rbrace$ into a statement about $X$, and compute it with $F_X$.
3. Differentiate to get $f_Y$, and state the support of $Y$.

**Example (simulating an Exponential).** Let $U \sim \text{Uniform}(0, 1)$ and $Y = -\beta \log U$. For $y \gt 0$:

$$
F_Y(y) = P(-\beta \log U \le y) = P(\log U \ge -y/\beta) = P(U \ge e^{-y/\beta}) = 1 - e^{-y/\beta}.
$$

So $Y \sim$ Exponential($\beta$). This is the **inverse transform method**: computers produce uniforms, and $F^{-1}(U)$ has CDF $F$.

### One variable: the monotone shortcut

If $r$ is strictly increasing or strictly decreasing on the support of $X$, with inverse $s = r^{-1}$, then

$$
f_Y(y) = f_X(s(y))\,\Big|\frac{ds(y)}{dy}\Big|.
$$

The absolute derivative accounts for stretching. If $r$ squeezes an interval, the same probability sits on less length, so the density goes up.

**Example.** $Z \sim N(0, 1)$ and $Y = \mu + \sigma Z$ with $\sigma \gt 0$. Then $s(y) = (y - \mu)/\sigma$ and $|s'(y)| = 1/\sigma$, so $f_Y(y) = \frac{1}{\sigma}\phi\big(\frac{y - \mu}{\sigma}\big)$. This is $N(\mu, \sigma^2)$.

**Careful.** If $r$ is not monotone, like $r(x) = x^2$ on $\mathbb{R}$, the shortcut does not apply directly. Use the CDF method, or split the support into pieces where $r$ is monotone and add the contributions.

### Several variables

**CDF method for a sum.** Let $X, Y$ be independent Uniform(0, 1) and $S = X + Y$. $P(S \le s)$ is the area of the part of the unit square under the line $x + y = s$:

- for $0 \le s \le 1$ it is a triangle of area $s^2/2$,
- for $1 \le s \le 2$ it is $1 - (2 - s)^2/2$.

Differentiating: $f_S(s) = s$ on $[0, 1]$ and $f_S(s) = 2 - s$ on $[1, 2]$, a triangle peaking at 1.

![Unit square with the region below the line x + y = 0.7 shaded, next to the triangular density of the sum](figures/sum-of-two-uniforms.svg)

*Left: the event $S \le 0.7$ inside the unit square, with area $0.7^2/2 = 0.245$. Right: the same probability as an area under the density of $S$.*

**Jacobian method.** If $(U, V) = r(X, Y)$ is one-to-one with inverse $x = x(u, v)$, $y = y(u, v)$, then

$$
f_{U,V}(u, v) = f_{X,Y}\big(x(u, v), y(u, v)\big)\,|J|, \qquad J = \det\begin{pmatrix} \partial x/\partial u & \partial x/\partial v \\ \partial y/\partial u & \partial y/\partial v \end{pmatrix}.
$$

**Example.** $X, Y$ independent $N(0, 1)$, $U = X + Y$, $V = X - Y$. The inverse is $x = (u + v)/2$, $y = (u - v)/2$, so

$$
J = \det\begin{pmatrix} 1/2 & 1/2 \\ 1/2 & -1/2 \end{pmatrix} = -\frac12, \qquad |J| = \frac12.
$$

Since $x^2 + y^2 = (u^2 + v^2)/2$,

$$
f_{U,V}(u, v) = \frac{1}{2\pi} e^{-(u^2 + v^2)/4} \cdot \frac12 = \Big(\frac{1}{\sqrt{4\pi}} e^{-u^2/4}\Big)\Big(\frac{1}{\sqrt{4\pi}} e^{-v^2/4}\Big).
$$

It factors on all of $\mathbb{R}^2$, so $U$ and $V$ are independent, each $N(0, 2)$.

To get the distribution of just one new variable, invent a convenient second one, apply the Jacobian method, then integrate the second one out.

---

## 2.11 Minimum, Maximum and Order Statistics

Let $X_1, \dots, X_n$ be IID with CDF $F$ and density $f$.

**Maximum.** $\max_i X_i \le x$ exactly when every $X_i \le x$. By independence,

$$
F_{\max}(x) = F(x)^n, \qquad f_{\max}(x) = n\,F(x)^{n-1} f(x).
$$

**Minimum.** $\min_i X_i \gt x$ exactly when every $X_i \gt x$. So

$$
F_{\min}(x) = 1 - \big(1 - F(x)\big)^n, \qquad f_{\min}(x) = n\big(1 - F(x)\big)^{n-1} f(x).
$$

The trick is always the same: turn a statement about the max (or min) into a statement about *all* the variables.

**Example.** $X_1, \dots, X_n \sim$ Uniform(0, 1). Then $F_{\max}(x) = x^n$ and $f_{\max}(x) = n x^{n-1}$ on $[0, 1]$. For $n = 10$, $P(\max \le 0.9) = 0.9^{10} \approx 0.349$. The maximum piles up near 1 as $n$ grows. This fact returns in Chapter 7, where the maximum estimates the upper end of a Uniform.

**Order statistics (a step beyond the lectures).** Sort the sample: $X_{(1)} \le X_{(2)} \le \cdots \le X_{(n)}$. So $X_{(1)}$ is the minimum and $X_{(n)}$ is the maximum. The $k$-th one has density

$$
f_{X_{(k)}}(x) = \frac{n!}{(k-1)!\,(n-k)!}\,F(x)^{k-1}\big(1 - F(x)\big)^{n-k} f(x).
$$

Reading: choose which observation sits at $x$, which $k - 1$ fall below it, and which $n - k$ fall above. The lectures only needed the minimum and the maximum. Setting $k = 1$ or $k = n$ in this formula gives back the two densities above.

---

## Key Takeaways

- A random variable is a function from outcomes to numbers. Its CDF describes it completely.
- PMFs give probabilities. Densities give probabilities only through areas.
- Know the named distributions by their stories, and check the scale vs rate convention.
- Independence means the joint factors, on a rectangular support.
- Transformations: the CDF method always works. The monotone and Jacobian formulas are shortcuts.
- Max and min: rewrite as "all variables are below (or above) $x$”.
