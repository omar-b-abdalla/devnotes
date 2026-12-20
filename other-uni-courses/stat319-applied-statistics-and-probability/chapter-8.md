---
status: "published"
---

# Chapter 8: Statistical Interval for Single Sample

## Table of Contents

- [Chapter 8: Statistical Interval for Single Sample](#chapter-8-statistical-interval-for-single-sample)
  - [Table of Contents](#table-of-contents)
  - [Objectives](#objectives)
  - [8.1: Point and Interval Estimates](#81-point-and-interval-estimates)
    - [Student-T Distribution](#student-t-distribution)
    - [Confidence Interval](#confidence-interval)
    - [Determining the required sample size](#determining-the-required-sample-size)
  - [Summary](#summary)

## Objectives

- Distinguish between a point estimate and a confidence interval estimate.
- Construct and interpret a confidence interval estimate for a single population mean.
- Form and interpret a confidence interval estimate for a single population proportion.
- Determine the required sample size to estimate a single population parameter within a specified margin of error.

## 8.1: Point and Interval Estimates

- For a random sample $X_1, \ldots, X_n$, the sample statistics are **point estimators** of the population parameters:
  - $\bar{x} = \frac{\sum x}{n}$ estimates the mean $\mu$.
  - $s = \sqrt{\frac{\sum x^2 - n\bar{x}^2}{n - 1}}$ estimates the standard deviation $\sigma$.
  - $\hat{p} = \frac{x}{n}$ estimates the proportion $p$.
- If the population is normal with unknown $\mu$ but **known** $\sigma$, then from chapter 7 the sample mean is normal with mean $\mu_{\bar{x}} = \mu$ and standard error $\sigma_{\bar{x}} = \sigma / \sqrt{n}$, so

$$
Z = \frac{\bar{x} - \mu_{\bar{x}}}{\sigma_{\bar{x}}} = \frac{(\bar{x} - \mu)\sqrt{n}}{\sigma} \sim N(0, 1)
$$

### Student-T Distribution

- If the population is normal and **both** $\mu$ and $\sigma$ are unknown, we replace $\sigma$ by $s$. The standard error becomes $s / \sqrt{n}$, and

$$
T = \frac{\bar{x} - \mu}{s / \sqrt{n}} = \frac{(\bar{x} - \mu)\sqrt{n}}{s}
$$

  has a **Student-t** distribution with $\nu = n - 1$ degrees of freedom.

- The t distribution is bell-shaped and symmetric like the normal (mean = median = mode = 0), but with **fatter tails**, because $s$ adds extra uncertainty.
- Its only parameter is the degrees of freedom $\nu = n - 1$. As $n$ grows, it approaches the standard normal.

![The standard normal density and t densities with 5 and 13 degrees of freedom](figures/t-vs-normal.svg)

- **Degrees of freedom**: if the mean of three values is 8 and two of them are 7 and 8, the third must be 9. Only two values are free to vary once the mean is fixed.

- The **critical value** $t_{\alpha, n-1}$ is the $t$ value with area $\alpha$ to its right: $P(T_{n-1} > t_{\alpha, n-1}) = \alpha$.

- As $n$ grows, $t$ critical values get closer to $z$ ones. Here the area in **each** tail is $\alpha/2$:

<div align="center">

| $\alpha$ (two tails) | $t_{\alpha/2, 10}$ | $t_{\alpha/2, 20}$ | $t_{\alpha/2, 30}$ | $z_{\alpha/2}$ |
| --- | --- | --- | --- | --- |
| 0.20 | 1.372 | 1.325 | 1.310 | 1.282 |
| 0.10 | 1.812 | 1.725 | 1.697 | 1.645 |
| 0.05 | 2.228 | 2.086 | 2.042 | 1.960 |
| 0.01 | 3.169 | 2.845 | 2.750 | 2.576 |

</div>

- An estimate always comes with uncertainty, because it's based on one sample. A **confidence interval** for $\mu$ is an interval $l \le \mu \le u$ whose end points are computed from the sample:
  - The probability of drawing a sample whose interval contains the true $\mu$ is $1 - \alpha$.
  - $l$ and $u$ are the **lower** and **upper confidence limits**, and $1 - \alpha$ is the **confidence coefficient**.

### Confidence Interval

- With $\sigma$ known, $Z = \frac{(\bar{x} - \mu)\sqrt{n}}{\sigma}$ is standard normal, so

$$
\begin{aligned}
& P\left(-z_{\alpha/2} \le \frac{(\bar{x} - \mu)\sqrt{n}}{\sigma} \le z_{\alpha/2}\right) = 1 - \alpha \\
\Longrightarrow \quad & P\left(\bar{x} - z_{\alpha/2}\frac{\sigma}{\sqrt{n}} \le \mu \le \bar{x} + z_{\alpha/2}\frac{\sigma}{\sqrt{n}}\right) = 1 - \alpha
\end{aligned}
$$

- So a $(1 - \alpha)100\%$ CI for $\mu$ is $\bar{x} \pm z_{\alpha/2} \frac{\sigma}{\sqrt{n}}$: the **point estimate** $\bar{x}$, plus or minus the **margin of error**, which is the **critical value** $z_{\alpha/2}$ times the **standard error** $\sigma/\sqrt{n}$. (Very important.)

- **What the interval means**: if we repeated the experiment many times and built an interval each time, about $100(1 - \alpha)\%$ of them would contain $\mu$ and $100\alpha\%$ would not.
- In practice we have one sample and we don't know $\mu$, so we don't know whether *our* interval contains it. We are $(1 - \alpha)100\%$ confident that it does. Never 100% sure.

![Fifty 95% confidence intervals from repeated samples, most covering the true mean and a few missing it](figures/repeated-intervals.svg)

- If we use $\bar{x}$ to estimate $\mu$, we are $(1 - \alpha)100\%$ confident that the error $|\bar{x} - \mu|$ is at most $e = z_{\alpha/2}\frac{\sigma}{\sqrt{n}}$.
- The width of the interval, $\ell = 2e$, measures the **precision** of the estimate. Half of it, $e$, is the bound on the error.

- **Margin of error**: $e = z_{\alpha/2}\frac{\sigma}{\sqrt{n}}$, the amount added to and subtracted from the point estimate.
- $e$ goes **down** when $\sigma$ goes down, when $n$ goes up, or when the confidence level $1 - \alpha$ goes down. So there is a trade-off between precision and confidence.

<div align="center">

| Case | When | $(1 - \alpha)100\%$ CI for $\mu$ |
| --- | --- | --- |
| 1 | Normal population, $\sigma$ known | $\bar{x} \pm z_{\alpha/2}\frac{\sigma}{\sqrt{n}}$ |
| 2 | $\sigma$ unknown, large sample ($n \ge 30$) | $\bar{x} \pm z_{\alpha/2}\frac{s}{\sqrt{n}}$ |
| 3 | Normal population, $\sigma$ unknown, small sample ($n < 30$) | $\bar{x} \pm t_{\alpha/2, n-1}\frac{s}{\sqrt{n}}$ |

</div>

If the population distrubution's mean is UNKNOWN and sample size is small, then we MUST assume that the population is NORMAL.

### Determining the required sample size

- The sample size needed for a margin of error $e$ at confidence $1 - \alpha$ depends on the cost, the confidence level, the margin of error and the standard deviation.
- $\sigma$ known:

$$
n \ge \left(\frac{z_{\alpha/2}\,\sigma}{e}\right)^2
$$

- $\sigma$ unknown: use a value at least as large as the true $\sigma$, or estimate it with $s$ from a **pilot** sample: $n \ge \left(\frac{z_{\alpha/2}\,s}{e}\right)^2$.
- Always round $n$ **up**.

- **Proportion**: $\hat{p} = \frac{x}{n}$, where $x$ (the number of successes in the sample) is binomial with $n$ and $p$.
- If $n\hat{p} \ge 5$ and $n(1 - \hat{p}) \ge 5$, then $\hat{p}$ is approximately normal with mean $p$ and standard error $\sqrt{\frac{p(1-p)}{n}}$, which we estimate by $\sqrt{\frac{\hat{p}(1-\hat{p})}{n}}$ since $p$ is unknown.
- A $(1 - \alpha)100\%$ CI for $p$:

$$
\hat{p} \pm z_{\alpha/2}\sqrt{\frac{\hat{p}(1 - \hat{p})}{n}}
$$

- Sample size: $n \ge \left(\frac{z_{\alpha/2}}{e}\right)^2 p(1 - p)$, with $p$ from a pilot sample. If there is none, use $p = 0.5$: it makes $p(1-p)$ as large as it can be, so $n$ is big enough whatever $p$ is.

## Summary

```mermaid
flowchart TB
    ci[Confidence interval] --> mean[Mean μ]
    ci --> prop[Proportion p]
    mean --> normal{"Is x̄ normal?"}
    normal -- "σ known" --> c1["x̄ ± z(α/2) σ/√n"]
    normal -- "σ unknown" --> n{"Sample size"}
    n -- "large" --> c2["x̄ ± z(α/2) s/√n"]
    n -- "small" --> c3["x̄ ± t(α/2, n−1) s/√n"]
    prop --> pn{"np ≥ 5 and n(1−p) ≥ 5?"}
    pn -- yes --> c4["p̂ ± z(α/2) √(p̂(1−p̂)/n)"]
```