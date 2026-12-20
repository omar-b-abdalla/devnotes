---
status: "published"
---

# Chapter 5: Models, Estimation and Confidence Intervals

## Table of Contents

- [Chapter 5: Models, Estimation and Confidence Intervals](#chapter-5-models-estimation-and-confidence-intervals)
  - [Table of Contents](#table-of-contents)
  - [Objectives](#objectives)
  - [5.1 The Inference Problem](#51-the-inference-problem)
  - [5.2 Statistical Models](#52-statistical-models)
  - [5.3 Estimators and Sampling Distributions](#53-estimators-and-sampling-distributions)
  - [5.4 Bias, Standard Error and MSE](#54-bias-standard-error-and-mse)
    - [Unbiased is not always best](#unbiased-is-not-always-best)
  - [5.5 Consistency and Asymptotic Normality](#55-consistency-and-asymptotic-normality)
  - [5.6 Confidence Intervals](#56-confidence-intervals)
    - [What 95% means](#what-95-means)
    - [Normal-based intervals](#normal-based-intervals)
    - [Exact intervals from a pivot](#exact-intervals-from-a-pivot)
    - [Hoeffding intervals](#hoeffding-intervals)
  - [5.7 A Preview of Testing](#57-a-preview-of-testing)
  - [Key Takeaways](#key-takeaways)

## Objectives

1. Describe parametric and nonparametric models.
2. Tell an estimator from an estimate, and picture its sampling distribution.
3. Compute bias, standard error and MSE, and use them to compare estimators.
4. Show an estimator is consistent.
5. Build and correctly interpret confidence intervals.

---

## 5.1 The Inference Problem

So far we went forward: given the distribution, what data do we expect? **Statistical inference** goes backward: given data $X_1, \dots, X_n \sim F$, what can we say about the unknown $F$?

Three standard questions:

1. **Point estimation**: what is our single best guess for some quantity?
2. **Confidence sets**: what range of values is plausible?
3. **Hypothesis testing**: is some specific claim about $F$ believable?

This chapter sets up the language for all three and covers the first two.

---

## 5.2 Statistical Models

**Statistical model**: a set $\mathfrak{F}$ of distributions that we believe contains the true $F$.

**Parametric model**: the distributions are indexed by finitely many numbers.

$$
\mathfrak{F} = \lbrace f(x; \theta) : \theta \in \Theta\rbrace,
$$

where $\theta$ is the **parameter** and $\Theta$ is the **parameter space**.

**Nonparametric model**: too big to describe with finitely many numbers, such as "all distributions with a finite variance".

**Examples.**

- Light-bulb lifetimes $\sim$ Exponential($\beta$), $\beta \gt 0$. Parametric, one parameter.
- Heights $\sim N(\mu, \sigma^2)$. Parametric, two parameters. If we only care about $\mu$, then $\sigma$ is a **nuisance parameter**.
- Response times $\sim$ any continuous distribution. Nonparametric.

**Notation.** $P_\theta$, $E_\theta$ and $V_\theta$ mean probability, expectation and variance computed *as if* the true parameter were $\theta$. They do not mean we condition on $\theta$.

The trade-off: a parametric model gives sharper answers if it is right, and misleading answers if it is wrong.

---

## 5.3 Estimators and Sampling Distributions

**Point estimator**: a function of the data, $\hat\theta_n = g(X_1, \dots, X_n)$, used to guess $\theta$.

**Estimate**: the number you get when you plug in the observed data.

The estimator is the *recipe*. The estimate is one *dish*.

**Sampling distribution**: the distribution of $\hat\theta_n$ over repeated samples.

A useful picture: imagine 1,000 parallel worlds, each running the same experiment with the same true $\theta$. Each world gets its own data and so its own estimate. Histogram those 1,000 estimates and you see the sampling distribution. In real life we live in one world, so we only see one estimate. Everything in this chapter is about describing that histogram from inside one world.

![Eight simulated samples each with its estimate marked, above a histogram of the estimates from 1,000 simulated samples](figures/sampling-distribution-worlds.svg)

*Simulated: every world draws 12 values from $N(5, 2^2)$ and estimates $\theta = 5$ by the sample mean. Top: eight of the worlds. Bottom: the estimates from 1,000 worlds.*

---

## 5.4 Bias, Standard Error and MSE

**Bias**: $\text{bias}(\hat\theta_n) = E_\theta(\hat\theta_n) - \theta$. Where the histogram is centred, compared with the truth.

**Unbiased**: $E_\theta(\hat\theta_n) = \theta$ for every $\theta$.

**Standard error**: $\text{se}(\hat\theta_n) = \sqrt{V_\theta(\hat\theta_n)}$. The width of the histogram. It usually depends on unknowns, so we report an **estimated standard error** $\widehat{\text{se}}$.

**Mean squared error**: $\text{MSE} = E_\theta\big[(\hat\theta_n - \theta)^2\big]$, the average squared miss.

**Theorem (bias–variance decomposition).**

$$
\text{MSE} = \text{bias}^2(\hat\theta_n) + V_\theta(\hat\theta_n).
$$

**Proof.** Write $\bar\theta = E_\theta(\hat\theta_n)$ and split the error as $(\hat\theta_n - \bar\theta) + (\bar\theta - \theta)$. Squaring gives three terms. The cross term is $2(\bar\theta - \theta)\,E(\hat\theta_n - \bar\theta) = 0$. What is left is $V(\hat\theta_n) + (\bar\theta - \theta)^2$. $\blacksquare$

**Example (proportion).** $X_1, \dots, X_n \sim$ Bernoulli($p$) and $\hat p = \bar X_n$. Then $E(\hat p) = p$ (unbiased), $\text{se} = \sqrt{p(1-p)/n}$, and $\widehat{\text{se}} = \sqrt{\hat p(1 - \hat p)/n}$.

**Remember.** Bias, se and MSE are formulas in the unknown $\theta$. That is expected: they describe the recipe in every possible world, not one number from your data.

### Unbiased is not always best

Let $X_1, \dots, X_n \sim N(\mu, \sigma^2)$ and compare two variance estimators, with $SS = \sum_i (X_i - \bar X)^2$:

- $S^2 = SS/(n-1)$, unbiased.
- $\hat\sigma^2 = SS/n$, biased.

For Normal data, $SS/\sigma^2 \sim \chi^2_{n-1}$, which has variance $2(n-1)$ (a standard fact, quoted here without proof). So

| | Bias | Variance | MSE |
| --- | --- | --- | --- |
| $S^2$ | $0$ | $\frac{2\sigma^4}{n-1}$ | $\frac{2\sigma^4}{n-1}$ |
| $\hat\sigma^2$ | $-\frac{\sigma^2}{n}$ | $\frac{2(n-1)\sigma^4}{n^2}$ | $\frac{(2n-1)\sigma^4}{n^2}$ |

Since $(2n - 1)(n - 1) = 2n^2 - 3n + 1 \lt 2n^2$, the biased estimator has the **smaller** MSE for every $n \ge 2$. At $n = 5$ with $\sigma = 1$: $0.36$ vs $0.50$ (a simulation of 400,000 samples gives the same values).

Lesson: a little bias can buy a big drop in variance. This is the same trade-off behind regularization in machine learning.

---

## 5.5 Consistency and Asymptotic Normality

**Consistent**: $\hat\theta_n \xrightarrow{P} \theta$. With more data, the estimator homes in on the truth.

**Sufficient condition.** If $\text{bias} \to 0$ and $\text{se} \to 0$, then $\text{MSE} \to 0$, which is convergence in quadratic mean, which implies convergence in probability (Chapter 4).

**Example.** $\hat p = \bar X_n$ has bias 0 and $\text{se} = \sqrt{p(1-p)/n} \to 0$, so it is consistent. (Or just quote the LLN.)

**Example (inconsistent).** Using only the first observation, $\hat p = X_1$, is unbiased but its variance $p(1-p)$ never shrinks. Unbiased does not imply consistent.

**Asymptotically Normal**: $\dfrac{\hat\theta_n - \theta}{\text{se}} \rightsquigarrow N(0, 1)$.

Most estimators in this course are both consistent and asymptotically Normal. That is what makes the next section work.

---

## 5.6 Confidence Intervals

**$1 - \alpha$ confidence interval**: an interval $C_n = (a, b)$ whose endpoints are functions of the data, such that

$$
P_\theta(\theta \in C_n) \ge 1 - \alpha \quad \text{for every } \theta.
$$

The left side is the **coverage**. Common choices are $\alpha = 0.05$ (95%) and $\alpha = 0.1$ (90%).

### What 95% means

The interval is random. $\theta$ is fixed. "95%" describes the *recipe*: in 95% of the parallel worlds, the interval built by the recipe catches $\theta$.

**Careful.** After you compute $(0.088, 0.152)$, it is wrong to say "there is a 95% probability that $p$ is in $(0.088, 0.152)$”. Either it is or it is not. The 95% is a promise about the long run of intervals.

![Fifty horizontal confidence intervals around a vertical line at the true value; five of them miss it](figures/ci-coverage.svg)

*Simulated: 50 worlds, each with $n = 30$ draws from $N(0, 1)$ and the interval $\bar{x} \pm 1.96/\sqrt{30}$. In the long run 95% of such intervals catch the true value; in this run 45 of 50 did.*

Confidence intervals are not unique. A one-sided interval, or one with unequal tails, can have the same coverage. Usually the shortest is preferred.

### Normal-based intervals

If $\hat\theta_n$ is asymptotically Normal, then

$$
C_n = \big(\hat\theta_n - z_{\alpha/2}\,\widehat{\text{se}},\; \hat\theta_n + z_{\alpha/2}\,\widehat{\text{se}}\big)
$$

has coverage tending to $1 - \alpha$. For 95%, $z_{0.025} \approx 1.96$.

**Why.** $P\big(-z_{\alpha/2} \lt (\hat\theta_n - \theta)/\widehat{\text{se}} \lt z_{\alpha/2}\big) \to 1 - \alpha$ by the CLT and Slutsky. Rearrange the inequalities to isolate $\theta$.

**Example.** 400 users see an ad and 48 click, so $\hat p = 0.12$.

$$
\widehat{\text{se}} = \sqrt{\frac{0.12 \times 0.88}{400}} \approx 0.0162, \qquad 0.12 \pm 1.96 \times 0.0162 = (0.088,\; 0.152).
$$

### Exact intervals from a pivot

**Pivot**: a function of the data and $\theta$ whose distribution does not depend on $\theta$.

Recipe: find a pivot $Q$, find numbers $q_1, q_2$ with $P(q_1 \le Q \le q_2) = 1 - \alpha$, then rearrange $q_1 \le Q \le q_2$ to isolate $\theta$.

**Example.** $X_1, \dots, X_n \sim$ Uniform(0, $\theta$) with maximum $X_{(n)}$. Then $Q = X_{(n)}/\theta$ is the maximum of $n$ Uniform(0, 1) variables, so $P(Q \le q) = q^n$ (Chapter 2), whatever $\theta$ is. Since $Q \le 1$ always, choose $P(\alpha^{1/n} \le Q \le 1) = 1 - \alpha$. Rearranging:

$$
\alpha^{1/n} \le \frac{X_{(n)}}{\theta} \le 1 \iff X_{(n)} \le \theta \le \frac{X_{(n)}}{\alpha^{1/n}}.
$$

This interval has coverage exactly $1 - \alpha$ for every $n$, no CLT needed. With $n = 10$, $X_{(n)} = 4.2$ and $\alpha = 0.05$: $(4.2,\; 4.2/0.05^{0.1}) \approx (4.2,\; 5.67)$.

### Hoeffding intervals

For Bernoulli data, setting the Hoeffding bound $2e^{-2n\varepsilon^2}$ equal to $\alpha$ gives

$$
\hat p \pm \varepsilon_n, \qquad \varepsilon_n = \sqrt{\frac{\log(2/\alpha)}{2n}}.
$$

Its coverage is at least $1 - \alpha$ for *every* $n$, not just large $n$. The price is width: with $n = 400$ and $\alpha = 0.05$, $\varepsilon_n \approx 0.068$, about twice the Normal interval's half-width of $0.032$.

---

## 5.7 A Preview of Testing

A **hypothesis test** asks whether the data are compatible with a specific claim, the **null hypothesis** $H_0$, such as $p = 0.1$. A natural rule: reject $H_0$ when the claimed value lies far outside a confidence interval. Chapter 8 develops this properly.

---

## Key Takeaways

- A model is a set of candidate distributions; parametric models have finitely many parameters.
- An estimator is a random variable; picture its histogram across parallel worlds.
- MSE = bias$^2$ + variance. A biased estimator can win.
- Consistency: bias and se both shrinking to 0 is enough.
- A 95% CI is a recipe that catches $\theta$ 95% of the time. The typical one is $\hat\theta \pm 1.96\,\widehat{\text{se}}$.
- Pivots give exact intervals. Hoeffding gives finite-sample guarantees at the cost of width.
