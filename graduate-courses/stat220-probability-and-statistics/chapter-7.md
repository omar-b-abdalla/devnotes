---
status: "published"
---

# Chapter 7: Parametric Inference

## Table of Contents

- [Chapter 7: Parametric Inference](#chapter-7-parametric-inference)
  - [Table of Contents](#table-of-contents)
  - [Objectives](#objectives)
  - [7.1 When You Trust a Model](#71-when-you-trust-a-model)
  - [7.2 The Method of Moments](#72-the-method-of-moments)
  - [7.3 Maximum Likelihood](#73-maximum-likelihood)
    - [A recipe for finding the MLE](#a-recipe-for-finding-the-mle)
    - [Examples](#examples)
    - [When calculus does not find the maximum](#when-calculus-does-not-find-the-maximum)
  - [7.4 Properties of the MLE](#74-properties-of-the-mle)
    - [Fisher information](#fisher-information)
    - [Asymptotic normality and intervals](#asymptotic-normality-and-intervals)
  - [7.5 Functions of a Parameter: the Delta Method](#75-functions-of-a-parameter-the-delta-method)
  - [7.6 Several Parameters](#76-several-parameters)
  - [7.7 A Non-Regular Case: the Uniform Maximum](#77-a-non-regular-case-the-uniform-maximum)
  - [7.8 Comparing Estimators: Relative Efficiency](#78-comparing-estimators-relative-efficiency)
  - [Key Takeaways](#key-takeaways)

## Objectives

1. Estimate parameters by the method of moments.
2. Write a likelihood and find the MLE, including cases where calculus fails.
3. State the large-sample properties of the MLE.
4. Compute Fisher information and use it for standard errors and confidence intervals.
5. Get standard errors for functions of parameters with the delta method.
6. Recognise a non-regular model and its different rate of convergence.

---

## 7.1 When You Trust a Model

In Chapter 6 we assumed nothing about $F$. Now assume a parametric model, $X_1, \dots, X_n \sim f(x; \theta)$ with $\theta = (\theta_1, \dots, \theta_k)$.

Why do this? If the model is right, a few numbers describe everything. Estimates are sharper, and quantities like tail probabilities follow straight from $\hat\theta$. The risk is that a wrong model gives confident wrong answers.

Two ways to estimate $\theta$:

- **method of moments**: quick and simple,
- **maximum likelihood**: the main tool, with excellent large-sample behaviour.

---

## 7.2 The Method of Moments

**$j$-th moment** of the model: $\alpha_j(\theta) = E_\theta(X^j)$.

**$j$-th sample moment**: $\hat\alpha_j = \frac{1}{n}\sum_{i=1}^n X_i^j$.

**Method of moments estimator (MoM)**: the value $\hat\theta_n$ that solves the $k$ equations

$$
\alpha_j(\hat\theta_n) = \hat\alpha_j, \qquad j = 1, \dots, k.
$$

In words: choose the parameters so that the model's first $k$ moments match the data's.

**Example (Gamma, scale convention).** For Gamma($\alpha, \beta$), $E(X) = \alpha\beta$ and $V(X) = \alpha\beta^2$. Matching the mean and the variance (equivalent to matching the first two moments):

$$
\alpha\beta = \bar X, \qquad \alpha\beta^2 = \hat\sigma^2, \qquad \hat\sigma^2 = \frac1n\sum_i (X_i - \bar X)^2.
$$

Divide the second by the first: $\hat\beta = \hat\sigma^2/\bar X$. Then $\hat\alpha = \bar X/\hat\beta = \bar X^2/\hat\sigma^2$.

If a sample has $\bar X = 4$ and $\hat\sigma^2 = 8$, then $\hat\beta = 2$ and $\hat\alpha = 2$.

**Properties.** Under mild conditions the MoM estimator is consistent and asymptotically Normal (sample moments obey the LLN and CLT, and the delta method carries that through). It is usually *less* efficient than the MLE, but it is a good starting value for a numerical MLE search.

---

## 7.3 Maximum Likelihood

**Likelihood function**: for observed data $x_1, \dots, x_n$,

$$
\mathcal{L}_n(\theta) = \prod_{i=1}^n f(x_i; \theta).
$$

This is the joint density of the data, but read as a function of $\theta$ with the data held fixed. It is **not** a density in $\theta$, and it need not integrate to 1.

**Log-likelihood**: $\ell_n(\theta) = \log\mathcal{L}_n(\theta) = \sum_i \log f(x_i; \theta)$. Logs turn products into sums and do not move the maximum.

**Maximum likelihood estimator (MLE)**: the $\hat\theta_n$ that maximizes $\mathcal{L}_n(\theta)$.

Idea: among all candidate distributions, choose the one under which the observed data were most probable.

Constants that do not involve $\theta$ can be dropped from $\mathcal L_n$. They change the height of the curve, not where its peak is.

### A recipe for finding the MLE

1. Write the density $f(x; \theta)$ **including its support**.
2. Form $\mathcal{L}_n(\theta) = \prod_i f(x_i; \theta)$.
3. Take logs to get $\ell_n(\theta)$.
4. Solve $\ell_n'(\theta) = 0$ (one equation per parameter).
5. Check it is a maximum: $\ell_n'' \lt 0$, and compare with the boundaries of $\Theta$ and the support constraints.
6. For a function $\tau = g(\theta)$, use $\hat\tau = g(\hat\theta)$ (equivariance, 7.4).

Step 5 is the one people skip. It matters whenever the support depends on $\theta$.

### Examples

**Poisson($\lambda$).** Server errors per hour: $3, 1, 4, 2$.

$$
\ell_n(\lambda) = \sum_i \big(x_i\log\lambda - \lambda - \log x_i!\big) = \Big(\sum_i x_i\Big)\log\lambda - n\lambda + \text{const}.
$$

$$
\ell_n'(\lambda) = \frac{\sum_i x_i}{\lambda} - n = 0 \;\Longrightarrow\; \hat\lambda = \bar X.
$$

$\ell_n''(\lambda) = -\sum x_i/\lambda^2 \lt 0$, so it is a maximum. Here $\hat\lambda = 10/4 = 2.5$.

**Exponential($\beta$), scale convention.**

$$
\ell_n(\beta) = -n\log\beta - \frac{\sum_i x_i}{\beta}, \qquad \ell_n'(\beta) = -\frac{n}{\beta} + \frac{\sum_i x_i}{\beta^2} = 0 \;\Longrightarrow\; \hat\beta = \bar X.
$$

**Normal($\mu, \sigma^2$).** Setting both partial derivatives to zero gives

$$
\hat\mu = \bar X, \qquad \hat\sigma^2 = \frac{1}{n}\sum_i (X_i - \bar X)^2.
$$

The MLE of the variance divides by $n$. It is biased, as in Chapter 5.

### When calculus does not find the maximum

**Uniform(0, $\theta$).** The density is $1/\theta$ on $[0, \theta]$. Every observation must lie below $\theta$, so

$$
\mathcal{L}_n(\theta) = \begin{cases} \theta^{-n} & \theta \ge x_{(n)} \\ 0 & \theta \lt x_{(n)} \end{cases}
$$

where $x_{(n)} = \max_i x_i$. Setting a derivative to zero gives $-n\theta^{-n-1} = 0$, which has no solution. Look at the graph instead: the likelihood is 0 up to $x_{(n)}$, jumps up there, then decreases. So

$$
\hat\theta = X_{(n)}.
$$

![Likelihood that is zero up to the largest observation, jumps there, and then decreases](figures/uniform-likelihood.svg)

*Drawn for n = 5 observations whose largest value is 4.2, scaled so the peak is 1.*

Lesson: when the support depends on the parameter, draw the likelihood.

---

## 7.4 Properties of the MLE

Under **regularity conditions** (roughly: the support does not depend on $\theta$, and $f$ is smooth in $\theta$), the MLE has four big properties.

1. **Consistent**: $\hat\theta_n \xrightarrow{P} \theta$.
2. **Equivariant**: if $\hat\theta_n$ is the MLE of $\theta$, then $g(\hat\theta_n)$ is the MLE of $g(\theta)$.
3. **Asymptotically Normal**: $(\hat\theta_n - \theta)/\text{se} \rightsquigarrow N(0, 1)$, with se from the Fisher information.
4. **Asymptotically efficient**: among well-behaved estimators, none has a smaller asymptotic variance.

**Equivariance example.** For Poisson data, $P(X = 0) = e^{-\lambda}$. Its MLE is $e^{-\hat\lambda} = e^{-2.5} \approx 0.082$. No new optimization needed.

### Fisher information

**Score function**: $s(X; \theta) = \dfrac{\partial}{\partial\theta}\log f(X; \theta)$, the slope of one observation's log-likelihood.

Under regularity, $E_\theta\big(s(X; \theta)\big) = 0$: at the true $\theta$, the slope is zero on average.

**Fisher information**:

$$
I(\theta) = V_\theta\big(s(X; \theta)\big) = -E_\theta\Big(\frac{\partial^2}{\partial\theta^2}\log f(X; \theta)\Big).
$$

For $n$ IID observations, $I_n(\theta) = n\,I(\theta)$.

**Intuition.** Fisher information measures how sharply the log-likelihood is curved near the truth. A sharp peak means the data pin $\theta$ down well, so the estimate has small variance. A flat peak means many values of $\theta$ explain the data almost equally well.

![Two log-likelihood curves with the same peak, one sharp and one flat](figures/fisher-information-curvature.svg)

*Poisson log-likelihoods with the same MLE 2.5, for 4 observations and for 40. Ten times the data gives ten times the Fisher information, so the peak is much sharper.*

**Example (Poisson).** $\log f(x; \lambda) = x\log\lambda - \lambda - \log x!$, so

$$
\frac{\partial^2}{\partial\lambda^2}\log f = -\frac{x}{\lambda^2}, \qquad I(\lambda) = \frac{E(X)}{\lambda^2} = \frac{1}{\lambda}.
$$

**Example (Bernoulli).** $I(p) = \dfrac{1}{p(1-p)}$. Information is lowest at $p = 1/2$, where outcomes are least predictable.

### Asymptotic normality and intervals

**Theorem.** Under regularity,

$$
\frac{\hat\theta_n - \theta}{\text{se}} \rightsquigarrow N(0, 1), \qquad \text{se} = \sqrt{\frac{1}{I_n(\theta)}}.
$$

The same holds with the estimated $\widehat{\text{se}} = \sqrt{1/I_n(\hat\theta_n)}$. So an approximate $1 - \alpha$ confidence interval is

$$
\hat\theta_n \pm z_{\alpha/2}\,\widehat{\text{se}}.
$$

**Example (Poisson, continued).** $\widehat{\text{se}} = \sqrt{\hat\lambda/n} = \sqrt{2.5/4} \approx 0.791$. The 95% interval is

$$
2.5 \pm 1.96 \times 0.791 \approx (0.95,\; 4.05).
$$

With only 4 observations, "large sample" is a stretch. Treat this interval as rough.

**Check with Bernoulli.** $1/I_n(p) = p(1-p)/n$, the familiar variance of $\hat p$. The general theory reproduces the special case.

---

## 7.5 Functions of a Parameter: the Delta Method

Often we want $\tau = g(\theta)$, not $\theta$ itself. Equivariance gives the estimate $\hat\tau = g(\hat\theta_n)$. The delta method gives its standard error:

$$
\widehat{\text{se}}(\hat\tau) = |g'(\hat\theta_n)|\;\widehat{\text{se}}(\hat\theta_n), \qquad g'(\theta) \ne 0.
$$

**Example.** The probability of a quiet hour, $\tau = e^{-\lambda}$, from the Poisson data. $g'(\lambda) = -e^{-\lambda}$, so

$$
\widehat{\text{se}}(\hat\tau) = e^{-2.5} \times 0.791 \approx 0.082 \times 0.791 \approx 0.065.
$$

---

## 7.6 Several Parameters

For $\theta = (\theta_1, \dots, \theta_k)$ the MLE solves $\partial\ell_n/\partial\theta_j = 0$ for every $j$.

**Fisher information matrix**: the $k \times k$ matrix

$$
I_n(\theta) = -\Big[E_\theta\Big(\frac{\partial^2\ell_n}{\partial\theta_j\,\partial\theta_m}\Big)\Big]_{j,m}.
$$

Let $J_n = I_n^{-1}$. Then, approximately,

$$
\hat\theta_n \approx N(\theta, J_n).
$$

The standard error of $\hat\theta_j$ is $\sqrt{J_n(j, j)}$, the square root of the $j$-th diagonal entry of the **inverse**. (Not 1 over the diagonal of $I_n$, unless $I_n$ is diagonal.)

**Example (Normal).** For one observation with $\theta = (\mu, \sigma^2)$,

$$
I(\mu, \sigma^2) = \begin{pmatrix} 1/\sigma^2 & 0 \\ 0 & 1/(2\sigma^4) \end{pmatrix}.
$$

So $\text{se}(\hat\mu) = \sigma/\sqrt n$ and $\text{se}(\hat\sigma^2) = \sigma^2\sqrt{2/n}$. The zero off-diagonal says the two estimates are asymptotically uncorrelated.

**Multiparameter delta method.** For $\tau = g(\theta)$ with gradient $\nabla g$,

$$
\widehat{\text{se}}(\hat\tau) = \sqrt{(\widehat{\nabla g})^\top\,\hat J_n\,(\widehat{\nabla g})}.
$$

**Example (a Normal percentile).** The 95th percentile of $N(\mu, \sigma^2)$ is $\tau = \mu + z\sigma$ with $z \approx 1.645$. Write it as $g(\mu, \sigma^2) = \mu + z\sqrt{\sigma^2}$, so $\nabla g = (1,\; z/(2\sigma))$. Then

$$
V(\hat\tau) \approx \frac{\sigma^2}{n} + \frac{z^2}{4\sigma^2}\cdot\frac{2\sigma^4}{n} = \frac{\sigma^2}{n}\Big(1 + \frac{z^2}{2}\Big).
$$

With $\hat\sigma = 2$ and $n = 50$: $\widehat{\text{se}} = 2\sqrt{(1 + 1.353)/50} \approx 0.43$.

---

## 7.7 A Non-Regular Case: the Uniform Maximum

For Uniform(0, $\theta$) the support depends on $\theta$, so the regularity conditions fail. The MLE $X_{(n)}$ behaves differently from 7.4.

**Its limiting distribution.** For $t \gt 0$ and $n \gt t$,

$$
P\Big(\frac{n(\theta - X_{(n)})}{\theta} \gt t\Big) = P\Big(X_{(n)} \lt \theta\big(1 - \tfrac{t}{n}\big)\Big) = \Big(1 - \frac{t}{n}\Big)^n \to e^{-t}.
$$

The first step rearranges the inequality. The second uses the max CDF $(x/\theta)^n$ from Chapter 2. The limit is the Exponential(1) tail. So

$$
\frac{n(\theta - X_{(n)})}{\theta} \rightsquigarrow \text{Exponential}(1).
$$

What is different:

- **Rate $n$, not $\sqrt n$.** The error shrinks like $1/n$, much faster than regular estimators. The method of moments estimator $2\bar X$ has error of order $1/\sqrt n$, so the MLE wins by a lot here.
- **Not Normal.** The error is one-sided: $X_{(n)} \lt \theta$ always, so the MLE is biased downward ($E X_{(n)} = \frac{n}{n+1}\theta$).
- **Standard tools break.** Fisher-information standard errors and the bootstrap (Chapter 6, section 6.7) both fail. Use the pivot from Chapter 5 instead.

---

## 7.8 Comparing Estimators: Relative Efficiency

If two estimators satisfy $\sqrt n(T_n - \theta) \rightsquigarrow N(0, t^2)$ and $\sqrt n(U_n - \theta) \rightsquigarrow N(0, u^2)$, the **asymptotic relative efficiency** of $U$ to $T$ is

$$
\text{ARE}(U, T) = \frac{t^2}{u^2}.
$$

Read it as: $U$ needs about $1/\text{ARE}$ times as much data as $T$ to be equally precise.

**Example.** For Normal data, the sample median has asymptotic variance $\pi\sigma^2/(2n)$, against $\sigma^2/n$ for the mean. So $\text{ARE}(\text{median}, \text{mean}) = 2/\pi \approx 0.64$. The median needs about 57% more data. The trade: for heavy-tailed data the median can be far better.

---

## Key Takeaways

- MoM: match model moments to sample moments. Quick, consistent, often not efficient.
- MLE: maximize the likelihood. Always write the support. Draw the likelihood when the support depends on $\theta$.
- MLE properties: consistent, equivariant, asymptotically Normal, efficient (under regularity).
- Fisher information = curvature of the log-likelihood. se $\approx 1/\sqrt{I_n(\hat\theta)}$.
- Delta method for functions; use the inverse information matrix for several parameters.
- Uniform(0, $\theta$): rate $n$, Exponential limit, standard tools fail.
