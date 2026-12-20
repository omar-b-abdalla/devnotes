---
status: "published"
---

# Chapter 8: Hypothesis Testing and p-values

## Table of Contents

- [Chapter 8: Hypothesis Testing and p-values](#chapter-8-hypothesis-testing-and-p-values)
  - [Table of Contents](#table-of-contents)
  - [Objectives](#objectives)
  - [8.1 The Idea of a Test](#81-the-idea-of-a-test)
  - [8.2 The Vocabulary](#82-the-vocabulary)
    - [Two kinds of error](#two-kinds-of-error)
    - [Power, size and level](#power-size-and-level)
  - [8.3 A First Example: a Normal Mean](#83-a-first-example-a-normal-mean)
  - [8.4 The Wald Test](#84-the-wald-test)
    - [Tests and confidence intervals](#tests-and-confidence-intervals)
  - [8.5 p-values](#85-p-values)
    - [What a p-value is not](#what-a-p-value-is-not)
  - [8.6 The Chi-Squared Distribution and Pearson's Test](#86-the-chi-squared-distribution-and-pearsons-test)
  - [8.7 The Likelihood Ratio Test](#87-the-likelihood-ratio-test)
  - [8.8 The Permutation Test](#88-the-permutation-test)
  - [8.9 Multiple Testing](#89-multiple-testing)
    - [Bonferroni](#bonferroni)
    - [Benjamini–Hochberg](#benjaminihochberg)
  - [8.10 The Neyman–Pearson Lemma](#810-the-neymanpearson-lemma)
  - [8.11 Goodness-of-Fit Tests](#811-goodness-of-fit-tests)
  - [Key Takeaways](#key-takeaways)

## Objectives

1. Set up null and alternative hypotheses, a test statistic and a rejection region.
2. Compute the size and the power function of a test.
3. Carry out Wald, Pearson $\chi^2$, likelihood ratio and permutation tests.
4. Compute and correctly interpret p-values.
5. Control errors when running many tests at once.

---

## 8.1 The Idea of a Test

A test is a courtroom.

- The **null hypothesis** $H_0$ is "innocent": the default, boring explanation (no effect, no difference).
- The data are the evidence.
- We **reject** $H_0$ ("guilty") only if the evidence would be very surprising were $H_0$ true.
- Otherwise we **fail to reject**. That is "not proven", not "proven innocent".

The asymmetry is deliberate. We control the chance of convicting an innocent $H_0$, and accept that some guilty ones go free.

---

## 8.2 The Vocabulary

Partition the parameter space as $\Theta = \Theta_0 \cup \Theta_1$ (disjoint) and test

$$
H_0 : \theta \in \Theta_0 \qquad \text{vs} \qquad H_1 : \theta \in \Theta_1.
$$

**Simple hypothesis**: a single value, like $\theta = \theta_0$. **Composite hypothesis**: a set of values, like $\theta \gt \theta_0$.

**Two-sided test**: $H_0 : \theta = \theta_0$ vs $H_1 : \theta \ne \theta_0$. **One-sided test**: for example $H_0 : \theta \le \theta_0$ vs $H_1 : \theta \gt \theta_0$.

**Test statistic**: a function $T(X_1, \dots, X_n)$ of the data that measures evidence against $H_0$.

**Rejection region** $R$: the set of data values for which we reject $H_0$. Usually $R = \lbrace T \gt c\rbrace$ for a **critical value** $c$.

### Two kinds of error

| | $H_0$ true | $H_1$ true |
| --- | --- | --- |
| Fail to reject | correct | **Type II error** (missed effect) |
| Reject | **Type I error** (false alarm) | correct |

### Power, size and level

**Power function**: $\beta(\theta) = P_\theta(X \in R)$, the probability of rejecting when the true parameter is $\theta$.

- For $\theta \in \Theta_0$, $\beta(\theta)$ is a Type I error probability. We want it small.
- For $\theta \in \Theta_1$, $\beta(\theta)$ is the **power**, the chance of catching a real effect. We want it large.

**Size**: $\alpha = \sup_{\theta \in \Theta_0}\beta(\theta)$, the worst-case Type I error.

**Level $\alpha$**: a test whose size is at most $\alpha$.

The standard approach: fix the level (often $0.05$), then among level-$\alpha$ tests prefer the one with the highest power.

---

## 8.3 A First Example: a Normal Mean

Let $X_1, \dots, X_n \sim N(\mu, \sigma^2)$ with $\sigma$ known. Test $H_0 : \mu = 0$ vs $H_1 : \mu \ne 0$.

**Statistic**: $Z = \dfrac{\bar X}{\sigma/\sqrt n}$, which is $N(0, 1)$ under $H_0$.

**Rule**: reject if $|Z| \gt z_{\alpha/2}$. The size is exactly $\alpha$.

**Power.** If the true mean is $\mu$, then $Z \sim N(\sqrt n\mu/\sigma,\, 1)$, so

$$
\beta(\mu) = P\big(Z' \gt z_{\alpha/2} - \tfrac{\sqrt n\mu}{\sigma}\big) + P\big(Z' \lt -z_{\alpha/2} - \tfrac{\sqrt n\mu}{\sigma}\big), \qquad Z' \sim N(0, 1).
$$

**Numbers.** With $\sigma = 1$, $n = 25$, $\alpha = 0.05$:

| true $\mu$ | 0 | 0.25 | 0.5 | 0.75 | 1 |
| --- | --- | --- | --- | --- | --- |
| power $\beta(\mu)$ | 0.050 | 0.240 | 0.705 | 0.963 | 0.999 |

![U-shaped power curve of the two-sided test, with minimum 0.05 at the null](figures/power-curve.svg)

*Power of the two-sided test of $\mu = 0$ with $n = 25$, $\sigma = 1$ and $\alpha = 0.05$. The two marked points are entries of the table above.*

Observations:

- At $\mu = 0$ the power equals the size.
- Small effects are hard to detect. At $\mu = 0.25$ the test misses three times out of four.
- Power grows with $n$. To have power $0.8$ at $\mu = 0.5$ you need $n \ge \big((1.96 + 0.84)/0.5\big)^2 \approx 31.4$, so $n = 32$. This is how experiments are sized before data are collected.

---

## 8.4 The Wald Test

The large-sample version of 8.3 works for any asymptotically Normal estimator.

**Wald test**: for $H_0 : \theta = \theta_0$ vs $H_1 : \theta \ne \theta_0$, with $\hat\theta$ asymptotically Normal,

$$
W = \frac{\hat\theta - \theta_0}{\widehat{\text{se}}}, \qquad \text{reject } H_0 \text{ if } |W| \gt z_{\alpha/2}.
$$

Its size tends to $\alpha$ as $n \to \infty$, by the CLT and Slutsky.

**Example (comparing two proportions).** An A/B test: the old button gets 48 buyers out of 1,000, the new one gets 66 out of 1,000. Test $H_0 : p_B - p_A = 0$.

$$
\hat\delta = 0.066 - 0.048 = 0.018, \qquad \widehat{\text{se}} = \sqrt{\frac{0.048 \times 0.952}{1000} + \frac{0.066 \times 0.934}{1000}} \approx 0.0104.
$$

$$
W = \frac{0.018}{0.0104} \approx 1.74 \lt 1.96.
$$

We do not reject at the 5% level.

This is the Wald form: each group's variance is estimated separately. Some books instead pool the two groups, since under $H_0$ they share one rate ($114/2000 = 0.057$). Here the pooled standard error is also $0.0104$ and the statistic is again $1.74$. The two versions only differ noticeably when the groups have very different sizes or rates.

### Tests and confidence intervals

The Wald test rejects $H_0 : \theta = \theta_0$ exactly when $\theta_0$ lies **outside** the interval $\hat\theta \pm z_{\alpha/2}\widehat{\text{se}}$.

In the example, the 95% interval for $\delta$ is about $(-0.002,\; 0.038)$. It contains 0, matching "do not reject". The interval tells you more than the test: the effect could be anywhere from slightly negative to about 4 percentage points.

---

## 8.5 p-values

A yes/no decision at one level hides how strong the evidence is. The p-value reports it on a continuous scale.

**p-value**: the smallest level $\alpha$ at which the test would reject. Equivalently, for a test that rejects for large $T$:

$$
\text{p-value} = P_{\theta_0}\big(T \ge t_{\text{obs}}\big),
$$

the probability, **assuming $H_0$ is true**, of a statistic at least as extreme as the one observed.

**Wald p-value**: $p = P(|Z| \gt |w|) = 2\Phi(-|w|)$.

**Example.** For the A/B test, $p = 2\Phi(-1.74) \approx 0.082$.

![Standard Normal curve with both tails beyond 1.74 shaded](figures/p-value-two-tails.svg)

*The Wald statistic is $N(0, 1)$ if $H_0$ is true. The two shaded tails are the results at least as extreme as ours, and together they hold 8.2% of the area.*

**Decision rule**: reject at level $\alpha$ exactly when $p \le \alpha$.

**Under $H_0$, the p-value is Uniform(0, 1)** (for a continuous test statistic). So if $H_0$ is true, $p \lt 0.05$ happens 5% of the time, by design. This fact drives the multiple testing problem in 8.9.

### What a p-value is not

- It is **not** $P(H_0 \text{ is true} \mid \text{data})$. That would need a prior (Bayesian inference).
- A large p-value is **not** evidence that $H_0$ is true. The test may just lack power.
- A small p-value says the effect is detectable, **not** that it is large or important. With a huge $n$, tiny useless effects get tiny p-values. Always report an estimate and an interval too.

---

## 8.6 The Chi-Squared Distribution and Pearson's Test

**Chi-squared distribution**: if $Z_1, \dots, Z_k$ are independent $N(0, 1)$, then $V = \sum_{i=1}^k Z_i^2 \sim \chi^2_k$, with $k$ **degrees of freedom**. It has mean $k$ and variance $2k$. $\chi^2_{k,\alpha}$ denotes its upper $\alpha$ quantile.

**Pearson's $\chi^2$ test** for counts. Data: counts $X = (X_1, \dots, X_k) \sim$ Multinomial($n, p$). Test $H_0 : p = p_0$.

$$
T = \sum_{j=1}^k \frac{(X_j - np_{0j})^2}{np_{0j}} = \sum \frac{(\text{observed} - \text{expected})^2}{\text{expected}}.
$$

Under $H_0$, $T \rightsquigarrow \chi^2_{k-1}$. Reject for large $T$; the p-value is $P(\chi^2_{k-1} \gt t)$.

Why $k - 1$? The counts must add to $n$, so only $k - 1$ of them are free.

**Example (is a die fair?).** 60 rolls give counts $(5, 8, 9, 8, 10, 20)$. Under fairness each face expects 10.

$$
T = \frac{25 + 4 + 1 + 4 + 0 + 100}{10} = 13.4, \qquad p = P(\chi^2_5 \gt 13.4) \approx 0.020.
$$

Reject fairness at the 5% level. Most of $T$ comes from face 6.

**Rule of thumb.** The $\chi^2$ approximation needs the expected counts to be not too small. "At least 5 in every cell" is the usual rule. It is a convention, not a theorem.

---

## 8.7 The Likelihood Ratio Test

**Likelihood ratio statistic** for $H_0 : \theta \in \Theta_0$ vs $H_1 : \theta \notin \Theta_0$:

$$
\lambda = 2\log\frac{\sup_{\theta \in \Theta}\mathcal{L}(\theta)}{\sup_{\theta \in \Theta_0}\mathcal{L}(\theta)} = 2\big(\ell(\hat\theta) - \ell(\hat\theta_0)\big),
$$

where $\hat\theta$ is the unrestricted MLE and $\hat\theta_0$ is the MLE within $\Theta_0$.

Idea: how much better does the best unrestricted model explain the data than the best model allowed by $H_0$?

**Theorem.** Under regularity, if $\Theta$ has $r$ free parameters and $\Theta_0$ has $q$, then under $H_0$

$$
\lambda \rightsquigarrow \chi^2_{r - q}.
$$

Reject for large $\lambda$; the p-value is $P(\chi^2_{r-q} \gt \lambda_{\text{obs}})$.

**Example (Poisson).** Errors per hour $3, 1, 4, 2$, so $n = 4$ and $\hat\lambda = 2.5$. Test $H_0 : \lambda = 1$. Up to constants that cancel, $\ell(\lambda) = (\sum x_i)\log\lambda - n\lambda$, so

$$
\lambda_{\text{LR}} = 2\Big[\textstyle\sum x_i\,\log\frac{\hat\lambda}{1} - n(\hat\lambda - 1)\Big] = 2\,[10\log 2.5 - 6] \approx 6.33.
$$

With $r - q = 1 - 0 = 1$: $p = P(\chi^2_1 \gt 6.33) \approx 0.012$.

For comparison, the Wald test gives $W = (2.5 - 1)/\sqrt{2.5/4} \approx 1.90$ and $p \approx 0.058$. The two tests agree for large $n$, but with 4 observations they can differ a lot. Neither should be trusted much here.

---

## 8.8 The Permutation Test

**Problem.** Compare two groups without assuming any distribution.

**Idea.** If $H_0$ says both groups come from the same distribution, the group labels are arbitrary. Shuffling the labels should give statistics as extreme as ours fairly often.

**Permutation test**:

1. Compute the statistic on the real labels, $t_{\text{obs}}$ (for example $|\bar X - \bar Y|$).
2. Recompute it for every way of reassigning the labels (or many random ones).
3. p-value = fraction of reassignments with a statistic $\ge t_{\text{obs}}$.

**Example.** A new process gives $(7, 9)$, the old one gives $(3, 4, 5)$. Observed difference in means: $8 - 4 = 4$. There are $\binom{5}{2} = 10$ ways to choose which two values are "new". Only the real labelling gives a difference of 4 or more in absolute value, so

$$
p = \frac{1}{10} = 0.1.
$$

Note that with 5 data points the smallest possible p-value is $0.1$, so this test can *never* reject at 5%. Small samples have little power whatever method you use.

The test is **exact**: its size is correct for every $n$, with no approximation.

---

## 8.9 Multiple Testing

Run 20 independent tests at level $0.05$ where every null is true. The chance of at least one false rejection is $1 - 0.95^{20} \approx 0.64$. With many tests, "significant" results appear by luck.

Let $m$ tests have p-values $P_1, \dots, P_m$.

### Bonferroni

**Bonferroni method**: reject test $i$ if $P_i \lt \alpha/m$.

By the union bound, the probability of *any* false rejection (the **family-wise error rate**) is at most $m \cdot \alpha/m = \alpha$. Safe, but very conservative when $m$ is large.

### Benjamini–Hochberg

**False discovery rate (FDR)**: the expected fraction of false rejections among all rejections. Controlling it is more forgiving than controlling the chance of even one.

**Benjamini–Hochberg (BH) procedure**:

1. Sort the p-values: $P_{(1)} \le \cdots \le P_{(m)}$.
2. Find the largest $i$ with $P_{(i)} \le i\alpha/m$. Call it $k$.
3. Reject the $k$ hypotheses with the smallest p-values.

If the p-values are independent, BH controls the FDR at level $\alpha$.

**Example.** Ten tests, $\alpha = 0.05$, sorted p-values

$$
0.001,\ 0.008,\ 0.039,\ 0.041,\ 0.042,\ 0.060,\ 0.074,\ 0.205,\ 0.212,\ 0.216.
$$

- **No correction**: 5 rejections (all below 0.05).
- **Bonferroni** (threshold $0.005$): 1 rejection.
- **BH** (thresholds $0.005, 0.010, 0.015, \dots$): $0.001 \le 0.005$ and $0.008 \le 0.010$, but no later p-value is under its threshold ($0.039 \gt 0.015$, $0.041 \gt 0.020$, and so on). So $k = 2$: 2 rejections.

![Ten sorted p-values against their rank with the Benjamini–Hochberg line; the two smallest lie under it](figures/bh-procedure.svg)

*The ten p-values of the example on a log scale. The last point under the BH line has rank 2, so two hypotheses are rejected. Bonferroni's flat threshold rejects only the first.*

**Where it is used.** Genomics (thousands of genes), A/B testing platforms that track many metrics, and model comparisons across many benchmarks.

---

## 8.10 The Neyman–Pearson Lemma

Which test is *best*? For the simplest case there is a complete answer.

**Neyman–Pearson lemma.** For a simple null vs a simple alternative, $H_0 : \theta = \theta_0$ vs $H_1 : \theta = \theta_1$, let

$$
T = \frac{\mathcal{L}(\theta_1)}{\mathcal{L}(\theta_0)}.
$$

The test that rejects when $T \gt k$, with $k$ chosen so that $P_{\theta_0}(T \gt k) = \alpha$, has the **highest power** among all tests of size $\alpha$.

Idea: put the data values with the highest "evidence ratio" for $\theta_1$ over $\theta_0$ into the rejection region first, until the size budget $\alpha$ is used up.

**Example.** For $N(\mu, 1)$ data with $\mu_0 = 0$ and $\mu_1 \gt 0$, the ratio is an increasing function of $\bar X$, so the best test rejects when $\bar X$ is large. The one-sided Z-test is most powerful, and since this does not depend on which $\mu_1 \gt 0$ we picked, it is most powerful against every such alternative at once.

---

## 8.11 Goodness-of-Fit Tests

**Question**: does the data come from a particular distribution or family?

- **Pearson $\chi^2$ for a fully specified distribution**: bin the data into $k$ cells, compare observed counts with expected counts, as in 8.6, with $k - 1$ degrees of freedom.
- **Pearson $\chi^2$ for a family with estimated parameters**: if $s$ parameters are estimated from the data, use $k - 1 - s$ degrees of freedom. Strictly, this holds when the parameters are estimated from the binned counts. If they are estimated from the raw data, the limit lies somewhere between $\chi^2_{k-1-s}$ and $\chi^2_{k-1}$, so $k - 1 - s$ makes the test reject a little too often.
- **ECDF-based tests**: compare $\hat F_n$ with the hypothesised $F_0$ using $\sup_x|\hat F_n(x) - F_0(x)|$ (the Kolmogorov–Smirnov idea). DKW (Chapter 6) already gives a conservative version: reject if $F_0$ leaves the DKW band. The Kolmogorov–Smirnov test itself is beyond these notes.

**Careful.** Failing to reject a goodness-of-fit test does not show the model is right. It shows the data cannot rule it out, which with small $n$ means little.

---

## Key Takeaways

- $H_0$ is the default. We control the false-alarm rate $\alpha$ and try to maximize power.
- Power depends on effect size, $n$ and $\sigma$. Use it to plan sample sizes.
- Wald: $(\hat\theta - \theta_0)/\widehat{\text{se}}$ against $N(0, 1)$. It is the confidence interval in disguise.
- p-value: probability under $H_0$ of data at least this extreme. Not the probability $H_0$ is true.
- Pearson $\chi^2$ for counts, LRT with $\chi^2_{r-q}$, permutation for no assumptions.
- Many tests: Bonferroni controls any false rejection; BH controls the false discovery rate.
- Neyman–Pearson: for simple vs simple, the likelihood ratio test is most powerful.
