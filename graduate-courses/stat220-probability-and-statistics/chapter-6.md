---
status: "published"
---

# Chapter 6: Nonparametric Estimation: The ECDF, Plug-in and the Bootstrap

## Table of Contents

- [Chapter 6: Nonparametric Estimation: The ECDF, Plug-in and the Bootstrap](#chapter-6-nonparametric-estimation-the-ecdf-plug-in-and-the-bootstrap)
  - [Table of Contents](#table-of-contents)
  - [Objectives](#objectives)
  - [6.1 Estimating Without a Model](#61-estimating-without-a-model)
  - [6.2 The Empirical CDF](#62-the-empirical-cdf)
    - [How good is the ECDF?](#how-good-is-the-ecdf)
    - [A confidence band for the whole CDF](#a-confidence-band-for-the-whole-cdf)
  - [6.3 Statistical Functionals and Plug-in Estimators](#63-statistical-functionals-and-plug-in-estimators)
    - [Linear functionals](#linear-functionals)
    - [Normal-based intervals for functionals](#normal-based-intervals-for-functionals)
  - [6.4 The Bootstrap Idea](#64-the-bootstrap-idea)
  - [6.5 Bootstrap Standard Errors](#65-bootstrap-standard-errors)
    - [Worked example: the median](#worked-example-the-median)
  - [6.6 Bootstrap Confidence Intervals](#66-bootstrap-confidence-intervals)
  - [6.7 When the Bootstrap Fails](#67-when-the-bootstrap-fails)
  - [Key Takeaways](#key-takeaways)

## Objectives

1. Build the empirical CDF and state how well it estimates the true CDF.
2. Construct a DKW confidence band.
3. Write quantities of interest as functionals $T(F)$ and estimate them by plug-in.
4. Explain why the bootstrap works and use it for standard errors and intervals.
5. Recognise a case where the bootstrap fails.

---

## 6.1 Estimating Without a Model

Chapter 5 asked "how good is this estimator?" but its examples leaned on formulas for specific estimators. What if:

- you do not want to assume a parametric model, and
- the statistic is awkward (a median, a trimmed mean, a correlation), with no simple formula for its standard error?

This chapter answers both with one idea, used twice.

1. The data themselves give an estimate of the whole distribution: the **empirical CDF** $\hat F_n$.
2. Anything that depends on $F$ can be estimated by **plugging in** $\hat F_n$ for $F$. This gives estimates (6.3).
3. Plugging in *again*, inside the sampling process, gives standard errors and intervals. That is the **bootstrap** (6.4 to 6.6).

Running example: the four values $(2, 5, 5, 9)$.

---

## 6.2 The Empirical CDF

**Empirical distribution function (ECDF)**: for data $X_1, \dots, X_n$,

$$
\hat F_n(x) = \frac{1}{n}\sum_{i=1}^n I(X_i \le x) = \frac{\#\lbrace i : X_i \le x\rbrace}{n}.
$$

It is the CDF of a distribution that puts mass $1/n$ on each data point. Repeated values get repeated mass.

**Example.** For $(2, 5, 5, 9)$:

$$
\hat F_4(x) = \begin{cases} 0 & x \lt 2 \\ 1/4 & 2 \le x \lt 5 \\ 3/4 & 5 \le x \lt 9 \\ 1 & x \ge 9 \end{cases}
$$

![Staircase empirical CDF of the four data points](figures/ecdf-four-points.svg)

*Empirical CDF of (2, 5, 5, 9).*

### How good is the ECDF?

Fix a point $x$. Each $I(X_i \le x)$ is Bernoulli with success probability $F(x)$. So $n\hat F_n(x) \sim$ Binomial($n, F(x)$), and

$$
E\big(\hat F_n(x)\big) = F(x), \qquad V\big(\hat F_n(x)\big) = \frac{F(x)\big(1 - F(x)\big)}{n}.
$$

So at each $x$, $\hat F_n(x)$ is unbiased and its MSE goes to 0. By the LLN it is consistent.

**Glivenko–Cantelli theorem.** The convergence is uniform over all $x$ at once:

$$
\sup_x \big|\hat F_n(x) - F(x)\big| \xrightarrow{as} 0.
$$

Pointwise convergence says each $x$ is eventually fine. Glivenko–Cantelli says the *worst* $x$ is eventually fine.

### A confidence band for the whole CDF

**Dvoretzky–Kiefer–Wolfowitz (DKW) inequality.** For any $\varepsilon \gt 0$,

$$
P\Big(\sup_x \big|\hat F_n(x) - F(x)\big| \gt \varepsilon\Big) \le 2e^{-2n\varepsilon^2}.
$$

Set the right side equal to $\alpha$ and solve: $\varepsilon_n = \sqrt{\log(2/\alpha)/(2n)}$. Then

$$
L(x) = \max\big(\hat F_n(x) - \varepsilon_n,\, 0\big), \qquad U(x) = \min\big(\hat F_n(x) + \varepsilon_n,\, 1\big)
$$

form a **$1 - \alpha$ confidence band**: with probability at least $1 - \alpha$, the *entire* true CDF lies between $L$ and $U$.

**Example.** At 95%: for $n = 4$, $\varepsilon_4 \approx 0.68$, a band so wide it says almost nothing. For $n = 100$, $\varepsilon_{100} \approx 0.136$. The width shrinks like $1/\sqrt n$.

![Empirical CDF of 100 simulated points with its DKW band and the true CDF inside the band](figures/dkw-band.svg)

*Simulated: 100 draws from N(0, 1). The band is the empirical CDF shifted up and down by 0.136 and clipped at 0 and 1.*

The formula has the same shape as the Hoeffding interval for a proportion (Chapter 5). DKW is the uniform-in-$x$ version.

---

## 6.3 Statistical Functionals and Plug-in Estimators

**Statistical functional**: a number computed from a distribution, $\theta = T(F)$.

**Plug-in estimator**: $\hat\theta_n = T(\hat F_n)$. Do to the data exactly what you would do to the true distribution.

| Quantity | $T(F)$ | Plug-in $T(\hat F_n)$ |
| --- | --- | --- |
| mean | $\int x\,dF(x)$ | $\bar X_n$ |
| variance | $\int (x - \mu)^2\,dF(x)$ | $\frac{1}{n}\sum (X_i - \bar X_n)^2$ |
| $p$-th quantile | $F^{-1}(p)$ | $\hat F_n^{-1}(p)$ |
| correlation | $\frac{\text{Cov}(X, Y)}{\sigma_X\sigma_Y}$ | sample correlation |

Notation: $\int r(x)\,dF(x)$ means $\sum_x r(x)f(x)$ for discrete $F$ and $\int r(x)f(x)\,dx$ for continuous $F$. For $\hat F_n$ it is just the average $\frac{1}{n}\sum_i r(X_i)$.

**Example.** For $(2, 5, 5, 9)$:

- mean: $21/4 = 5.25$,
- variance (plug-in divides by $n$): $\frac14\big(3.25^2 + 0.25^2 + 0.25^2 + 3.75^2\big) = 24.75/4 = 6.1875$,
- median: $\hat F_4^{-1}(1/2) = \inf\lbrace x : \hat F_4(x) \ge 1/2\rbrace = 5$.

Note the plug-in variance is the biased $1/n$ version from Chapter 5.

### Linear functionals

**Linear functional**: $T(F) = \int r(x)\,dF(x)$ for some function $r$.

Its plug-in estimator is an average: $T(\hat F_n) = \frac{1}{n}\sum_i r(X_i)$. So the LLN and CLT apply directly. The mean ($r(x) = x$) and $P(X \in A)$ ($r = I_A$) are linear. The variance, median and correlation are not.

### Normal-based intervals for functionals

Plug-in estimators are often approximately Normal, which gives

$$
T(\hat F_n) \pm z_{\alpha/2}\,\widehat{\text{se}}.
$$

For the mean, $\widehat{\text{se}} = \hat\sigma/\sqrt n$, using the plug-in $\hat\sigma$. But for the median, what is $\widehat{\text{se}}$? There is no simple formula. This is the gap the bootstrap fills.

---

## 6.4 The Bootstrap Idea

The standard error of a statistic $T_n = g(X_1, \dots, X_n)$ is the spread of its values over parallel worlds, each drawing a fresh sample from $F$. We cannot visit those worlds because we do not know $F$.

**Bootstrap idea**: we do know $\hat F_n$, which is close to $F$. So pretend $\hat F_n$ is the truth and draw fresh samples from *it*.

| Real world | Bootstrap world |
| --- | --- |
| truth $F$ (unknown) | truth $\hat F_n$ (known) |
| sample $X_1, \dots, X_n \sim F$ | resample $X_1^{\ast}, \dots, X_n^{\ast} \sim \hat F_n$ |
| statistic $T_n$ | statistic $T_n^{\ast}$ |
| $V_F(T_n)$, what we want | $V_{\hat F_n}(T_n^{\ast})$, what we can compute |

**Drawing from $\hat F_n$** means picking $n$ values from the data **with replacement**, each pick equally likely to be any data point.

**Two approximations**:

$$
V_F(T_n) \;\overset{\text{(1)}}{\approx}\; V_{\hat F_n}(T_n) \;\overset{\text{(2)}}{\approx}\; \frac{1}{B}\sum_{b=1}^{B}\big(T_{n,b}^{\ast} - \bar T^{\ast}\big)^2.
$$

- (1) is **statistical error**: $\hat F_n$ is not $F$. It shrinks only with more data.
- (2) is **simulation error**: finite $B$. It shrinks by making $B$ bigger, which is just computer time.

---

## 6.5 Bootstrap Standard Errors

**Bootstrap variance estimate**:

1. Draw $X_1^{\ast}, \dots, X_n^{\ast}$ from the data with replacement.
2. Compute $T_n^{\ast} = g(X_1^{\ast}, \dots, X_n^{\ast})$.
3. Repeat $B$ times, giving $T_{n,1}^{\ast}, \dots, T_{n,B}^{\ast}$.
4. Report $v_{\text{boot}} = \frac{1}{B}\sum_b \big(T_{n,b}^{\ast} - \bar T^{\ast}\big)^2$, where $\bar T^{\ast}$ is the average of the $T_{n,b}^{\ast}$, and $\widehat{\text{se}}_{\text{boot}} = \sqrt{v_{\text{boot}}}$.

A typical $B$ is in the thousands. Some books divide by $B - 1$ instead of $B$ in step 4. With $B$ that large it makes no visible difference.

### Worked example: the median

For $(2, 5, 5, 9)$ there are only $4^4 = 256$ equally likely resamples, so instead of simulating we can list them all and get the bootstrap answer exactly ($B = \infty$).

- Bootstrap standard error of the **median**: $\approx 1.557$.
- Bootstrap standard error of the **mean**: $\approx 1.244$.

**Sanity check.** For the mean, the bootstrap must reproduce the plug-in formula $\hat\sigma/\sqrt n = \sqrt{6.1875}/2 \approx 1.244$. It does. For the median there is no formula to check against, which is exactly why the bootstrap is useful.

The 256 bootstrap medians take only six values:

| median | 2 | 3.5 | 5 | 5.5 | 7 | 9 |
| --- | --- | --- | --- | --- | --- | --- |
| count (of 256) | 13 | 48 | 128 | 6 | 48 | 13 |

![Bar chart of the 256 bootstrap medians](figures/bootstrap-median-bars.svg)

*All 256 resamples, counted exactly (nothing is simulated here).*

---

## 6.6 Bootstrap Confidence Intervals

Let $\hat\theta_n = T(\hat F_n)$ and let $\theta^{\ast}_{\beta}$ be the $\beta$ quantile of the bootstrap replications $\hat\theta^{\ast}_{n,1}, \dots, \hat\theta^{\ast}_{n,B}$.

**Normal interval**: $\hat\theta_n \pm z_{\alpha/2}\,\widehat{\text{se}}_{\text{boot}}$. Simple, but assumes the sampling distribution is roughly Normal.

**Pivotal interval**:

$$
\big(2\hat\theta_n - \theta^{\ast}_{1-\alpha/2},\;\; 2\hat\theta_n - \theta^{\ast}_{\alpha/2}\big).
$$

Idea: the bootstrap estimates the distribution of the error $\hat\theta_n - \theta$ by the distribution of $\hat\theta^{\ast}_n - \hat\theta_n$. If the replications tend to land *above* $\hat\theta_n$, the real estimate probably landed above $\theta$, so the interval shifts *down*. That is why the quantiles appear flipped.

**Percentile interval**:

$$
\big(\theta^{\ast}_{\alpha/2},\;\; \theta^{\ast}_{1-\alpha/2}\big).
$$

The most intuitive: take the middle $1 - \alpha$ of the bootstrap replications. It is justified when some transformation of $\hat\theta_n$ is roughly Normal and symmetric.

**Example.** For the median of $(2, 5, 5, 9)$, the Normal interval is $5 \pm 1.96 \times 1.557 \approx (1.95,\; 8.05)$. With $n = 4$ no bootstrap interval should be trusted much. The bootstrap is a large-sample method too.

**Where it is used.** Error bars on a model's test accuracy, AUC or F1 score, on median latencies, and on any metric with no tidy variance formula.

---

## 6.7 When the Bootstrap Fails

The bootstrap needs $\hat F_n$ to imitate $F$ well *for the statistic in question*. It fails for statistics that depend on the extreme edge of the distribution.

**Example (the maximum).** Let $X_1, \dots, X_n \sim$ Uniform(0, $\theta$) and $\hat\theta_n = X_{(n)}$, the sample maximum.

- **Real world**: $X_{(n)}$ has a continuous distribution, so $P(\hat\theta_n = \theta) = 0$.
- **Bootstrap world**: the resample maximum equals the data maximum unless the largest point is missed in all $n$ draws. So

$$
P\big(\hat\theta^{\ast}_n = \hat\theta_n\big) = 1 - \Big(1 - \frac1n\Big)^n \to 1 - e^{-1} \approx 0.632.
$$

For $n = 20$ this is already about $0.642$. The bootstrap distribution has a big spike at one value, while the real sampling distribution has none. No amount of $B$ fixes it.

The deeper reason: the maximum converges at rate $n$ rather than $\sqrt n$, and its limit is not Normal (Chapter 7, section 7.7).

---

## Key Takeaways

- $\hat F_n$ puts mass $1/n$ on each point. It is unbiased at each $x$ and converges uniformly (Glivenko–Cantelli).
- DKW: a band of half-width $\sqrt{\log(2/\alpha)/(2n)}$ holds the whole CDF with probability at least $1 - \alpha$.
- Plug-in: estimate $T(F)$ by $T(\hat F_n)$. Linear functionals become averages.
- Bootstrap: resample the data with replacement to imitate new samples. Its spread estimates the standard error.
- Normal, pivotal and percentile intervals. Pivotal flips the quantiles.
- The bootstrap fails at the edges (the maximum).
