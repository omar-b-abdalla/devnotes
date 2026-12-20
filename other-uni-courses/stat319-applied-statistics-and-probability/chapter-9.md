---
status: "published"
---

# Chapter 9: Hypothesis Testing of a Single Sample

## Table of Contents

- [Chapter 9: Hypothesis Testing of a Single Sample](#chapter-9-hypothesis-testing-of-a-single-sample)
  - [Table of Contents](#table-of-contents)
  - [Objectives](#objectives)
  - [9.1: Hypothesis-Testing Methodology](#91-hypothesis-testing-methodology)
    - [Two Types of Hypotheses](#two-types-of-hypotheses)
    - [Types of Errors](#types-of-errors)
      - [Calculating them](#calculating-them)
    - [P-value](#p-value)
      - [Finding p-value](#finding-p-value)
    - [Hypothesis Testing Process (VIP)](#hypothesis-testing-process-vip)
  - [9.2 \& 9.3: Cases on testing the mean of a normal population](#92--93-cases-on-testing-the-mean-of-a-normal-population)
  - [9.5: Testing for the Population Proportion](#95-testing-for-the-population-proportion)

## Objectives

1. The basic principles of hypothesis testing.
2. Structure engineering decision – making problem as hypothesis tests.
3. How to use hypothesis testing to test a mean or to test proportion.
4. Explain and use the relationship between confidence interval and hypothesis test.

## 9.1: Hypothesis-Testing Methodology

- A **hypothesis** is a claim about a population parameter. A **test of a hypothesis** is the procedure that decides about the claim.
- The claim can be about a mean $\mu$ (the mean monthly phone bill is \$42), a proportion $p$ (less than 10% of students don't have a phone), or a variance $\sigma^2$ (the life of a TV model has a standard deviation of 3 years), or about the difference between two populations.
- In this chapter: claims about one mean $\mu$ or one proportion $p$.

### Two Types of Hypotheses

- The **null hypothesis** $H_0$ is the claim being tested. It is always about the population parameter, never the sample statistic: $H_0: \mu = 42$, not $H_0: \bar{x} = 42$.
- We start by assuming $H_0$ is true, and keep it unless the evidence against it is strong enough.
- It always contains “$=$”, “$\le$” or “$\ge$”. It may or may not be rejected.

- The **alternative hypothesis** $H_1$ is the opposite of $H_0$, e.g. $H_1: \mu \neq 42$.
- It never contains “$=$”, “$\le$” or “$\ge$”.
- It is usually what the researcher is trying to show (the research hypothesis).
- Wording: we say "reject $H_0$” or "do not reject $H_0$”. Never "accept $H_0$”.

### Types of Errors

<div align="center">

| Decision | $H_0$ true | $H_0$ false |
| --- | --- | --- |
| Do not reject $H_0$ | Correct, probability $1 - \alpha$ | **Type II error**, probability $\beta$ |
| Reject $H_0$ | **Type I error**, probability $\alpha$ | Correct, probability $1 - \beta$ (the **power**) |

</div>

- **Type I error**: rejecting a true $H_0$. It's considered the more serious one. Its probability $\alpha$ is the **level of significance** (also the size of the test), and the researcher sets it in advance.
- **Type II error**: not rejecting a false $H_0$. Its probability is $\beta$.

- The two errors can't happen at the same time: a Type I error needs $H_0$ true, a Type II error needs $H_0$ false.
- For a fixed $n$, making $\alpha$ smaller makes $\beta$ bigger.
- $\beta$ is bigger when the true value is closer to the hypothesized one, when $\alpha$ is smaller, when $\sigma$ is bigger, and when $n$ is smaller.
- **Very important**: if $\alpha$ isn't given, assume $\alpha = 0.05$.

#### Calculating them

- $\alpha$ is chosen in advance. $\beta$ usually can't be computed because it depends on the unknown true $\mu$, but it can be for given values of $\mu$, $\sigma$ and $n$.
- Recall the distribution of $\bar{x}$ (our estimator of $\mu$), for a normal population:
  - Large sample: $\bar{x}$ is normal with mean $\mu$ and standard deviation $\sigma/\sqrt{n}$ if $\sigma$ is known, or $s/\sqrt{n}$ if not.
  - Small sample with $\sigma$ unknown: $\bar{x}$ follows a t distribution with mean $\mu$ and standard deviation $s/\sqrt{n}$.

### P-value

- The **p-value** is the probability, assuming $H_0$ is true, of a test statistic at least as extreme as the one observed.
- It is the smallest $\alpha$ at which $H_0$ would be rejected with this data, which is why it's also called the observed level of significance.
- **Decision rule**: reject $H_0$ if p-value $< \alpha$; otherwise don't reject it.

#### Finding p-value

- The test statistic is

$$
Z_0 = \frac{\text{point estimate} - \text{hypothesized value}}{s_e(\text{point estimate})}
$$

  that is, $Z_0 = \frac{\bar{x} - \mu_0}{\sigma / \sqrt{n}}$ ($\sigma$ known), $Z_0 = \frac{\bar{x} - \mu_0}{s / \sqrt{n}}$ ($\sigma$ unknown, large $n$), or $T_0 = \frac{\bar{x} - \mu_0}{s / \sqrt{n}}$ ($\sigma$ unknown, small $n$).
- The p-value for a $z$ test:

<div align="center">

| Hypotheses | p-value |
| --- | --- |
| $H_0: \mu \le \mu_0$ vs $H_1: \mu > \mu_0$ | $P(Z > z_0)$ |
| $H_0: \mu \ge \mu_0$ vs $H_1: \mu < \mu_0$ | $P(Z < z_0)$ |
| $H_0: \mu = \mu_0$ vs $H_1: \mu \neq \mu_0$ | $2P(Z > \lvert z_0 \rvert)$ |

</div>

### Hypothesis Testing Process (VIP)

- The goal is to use the sample to decide whether to reject $H_0$. To test a claim about $\mu$ we use $\bar{x}$.
- e.g. the claim is that the mean age in a population is 50 ($H_0: \mu = 50$). We take a sample and get $\bar{x} = 20$. Is $\bar{x} = 20$ likely if $\mu = 50$?
  - If $\bar{x}$ is close to 50, we don't reject $H_0$.
  - If $\bar{x}$ is far from 50, as 20 is, we reject it.
- But how far is "far enough"?

- The **critical value** answers "how far is far enough". It comes from the distribution of $\bar{x}$ under $H_0$:
  - $\sigma$ known: $\bar{x}$ is normal with mean $\mu$ and standard deviation $\sigma / \sqrt{n}$.
  - $\sigma$ unknown, large sample: approximately normal with standard deviation $s / \sqrt{n}$.
  - $\sigma$ unknown, small sample: t with $\nu = n - 1$ degrees of freedom and standard deviation $s / \sqrt{n}$.

- The level of significance $\alpha$ defines which sample values are too unlikely if $H_0$ is true: the **rejection region**. Typical values are 0.01, 0.05 and 0.1.
- Where the region sits depends on $H_1$:
  - $H_1: \mu > \mu_0$: **right-tailed** test, area $\alpha$ in the right tail.
  - $H_1: \mu < \mu_0$: **left-tailed** test, area $\alpha$ in the left tail.
  - $H_1: \mu \neq \mu_0$: **two-tailed** test, area $\alpha/2$ in each tail.

![Rejection regions of a test: upper tail, lower tail, and both tails](figures/rejection-regions.svg)

## 9.2 & 9.3: Cases on testing the mean of a normal population

**Case I**: normal population, $\sigma$ **known**.

1. Hypotheses: $H_0: \mu \le \mu_0$ vs $H_1: \mu > \mu_0$; or $H_0: \mu \ge \mu_0$ vs $H_1: \mu < \mu_0$; or $H_0: \mu = \mu_0$ vs $H_1: \mu \neq \mu_0$.
2. Test statistic: $Z_0 = \frac{(\bar{x} - \mu_0)\sqrt{n}}{\sigma}$
3. Decision:

<div align="center">

| $H_1$ | Reject $H_0$ if | or if p-value $< \alpha$, where p-value $=$ |
| --- | --- | --- |
| $\mu > \mu_0$ | $Z_0 > z_\alpha$ | $P(Z > z_0)$ |
| $\mu < \mu_0$ | $Z_0 < -z_\alpha$ | $P(Z < z_0)$ |
| $\mu \neq \mu_0$ | $\lvert Z_0 \rvert > z_{\alpha/2}$ | $2P(Z > \lvert z_0 \rvert)$ |

</div>

**Case II**: normal population, $\sigma$ **unknown**, **large** sample. Same as Case I with $s$ in place of $\sigma$:

$$
Z_0 = \frac{(\bar{x} - \mu_0)\sqrt{n}}{s}
$$

**Case III**: normal population, $\sigma$ **unknown**, **small** sample. The statistic follows a t distribution with $\nu = n - 1$:

$$
T_0 = \frac{(\bar{x} - \mu_0)\sqrt{n}}{s}
$$

<div align="center">

| $H_1$ | Reject $H_0$ if | or if p-value $< \alpha$, where p-value $=$ |
| --- | --- | --- |
| $\mu > \mu_0$ | $T_0 > t_{\alpha, n-1}$ | $P(T_\nu > t_0)$ |
| $\mu < \mu_0$ | $T_0 < -t_{\alpha, n-1}$ | $P(T_\nu < t_0)$ |
| $\mu \neq \mu_0$ | $\lvert T_0 \rvert > t_{\alpha/2, n-1}$ | $2P(T_\nu > \lvert t_0 \rvert)$ |

</div>

## 9.5: Testing for the Population Proportion

- Recall $\hat{p} = \frac{x}{n}$. If $np \ge 5$ and $n(1 - p) \ge 5$, then $\hat{p}$ is approximately normal with mean $\mu_{\hat{p}} = p$ and standard error $\sigma_{\hat{p}} = \sqrt{\frac{p(1-p)}{n}}$.

1. Hypotheses: $H_0: p \le p_0$ vs $H_1: p > p_0$; or $H_0: p \ge p_0$ vs $H_1: p < p_0$; or $H_0: p = p_0$ vs $H_1: p \neq p_0$.
2. Test statistic (the same thing written with counts on the right):

$$
Z_0 = \frac{\hat{p} - p_0}{\sqrt{\dfrac{p_0(1 - p_0)}{n}}} = \frac{x - np_0}{\sqrt{np_0(1 - p_0)}}
$$

3. Decision: exactly as in Case I. For $H_1: p > p_0$ reject if $Z_0 > z_\alpha$, for $H_1: p < p_0$ if $Z_0 < -z_\alpha$, and for $H_1: p \neq p_0$ if $|Z_0| > z_{\alpha/2}$; or reject if the p-value is below $\alpha$.