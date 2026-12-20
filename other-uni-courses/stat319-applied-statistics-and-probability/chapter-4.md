---
status: "published"
---

# Chapter 4: Continuous Random Variables & Probability Distributions

## Table of Contents

- [Chapter 4: Continuous Random Variables \& Probability Distributions](#chapter-4-continuous-random-variables--probability-distributions)
  - [Table of Contents](#table-of-contents)
  - [Objectives](#objectives)
  - [4.1 - 4.4: Continuous Random Variable](#41---44-continuous-random-variable)
  - [4.6: Normal Distribution](#46-normal-distribution)
    - [Empirical rule](#empirical-rule)
    - [The Standard Normal Distribution](#the-standard-normal-distribution)
    - [The Critical Value](#the-critical-value)
  - [4.8: The Exponential Distribution](#48-the-exponential-distribution)
  - [4.10: Weibull Distribution](#410-weibull-distribution)
  - [4.11: Lognormal Distribution](#411-lognormal-distribution)

## Objectives

- Determine probabilities from the PDF (probability density function) & the CDF (cumulative distribution functions).
- Calculate the mean and the variance for continuous random variables.
- Understand the assumptions, calculate the probabilities, determine means and variances for some common continuous probability distributions.
- Standardize normal random variable.

---

## 4.1 - 4.4: Continuous Random Variable

It has only continuous values (an uncountable number of possible values). Examples:

- thickness of an item
- time required to complete a task
- height in cm
- temperature of a solution

The function associated with the continuous probability is known as **Probability Density Function (PDF)**.

Conditions:

1. Must be completely above the x-axis: $f(x) \ge 0$
2. Total area under the curve must equal 1: $\int_{-\infty}^{\infty} f(x)\,dx = 1$

The PDF gives the probability of a random variable.
The **cumulative distribution function (CDF)** for the random variable is given by

$$
F(x) = P(X \le x) = \int_{-\infty}^{x} f(u)\,du, \qquad -\infty < x < \infty
$$

Consider the following example. Assume $a$ and $b$ are points on a PDF curve.
Let $X$ be a continuous random variable, then

1. The probability of $X$ between $a$ and $b$ is equal to the area under the curve:

   $$
   P(a \le X \le b) = \int_{a}^{b} f(x)\,dx = F(b) - F(a)
   $$

2. $P(X = c) = 0$: the probability of a single number is always ZERO.
3. Expected value:

   $$
   \mu_X = E(X) = \int_{-\infty}^{\infty} x\, f(x)\,dx
   $$

4. Variance:

   $$
   \sigma_X^2 = E(X^2) - \big[E(X)\big]^2 = \int_{-\infty}^{\infty} x^2 f(x)\,dx - \left(\int_{-\infty}^{\infty} x\, f(x)\,dx\right)^2
   $$

5. Since single points have zero probability, the end points don't matter:

   $$
   P(a < X < b) = P(a \le X \le b) = P(a < X \le b) = P(a \le X < b) = \int_{a}^{b} f(x)\,dx
   $$

6. The median $m$ is the value such that the area under the curve to its left is 50%:

   $$
   P(X < m) = \int_{-\infty}^{m} f(x)\,dx = 0.5
   $$

## 4.6: Normal Distribution

A bell-shaped curve with the following properties:

1. unimodal (peaks at a single value)
2. symmetrical around the mean (mean = median = mode)
3. Random variable has an infinite range
4. Location is determined by the mean
5. Spread is determined by standard deviation

$$
f(x) = \frac{1}{\sigma\sqrt{2\pi}}\, e^{-\frac{1}{2}\left(\frac{x-\mu}{\sigma}\right)^2}, \qquad -\infty < x < \infty
$$

### Empirical rule

- About 68% of the values are within 1 standard deviation of the mean.
- About 95% of the values are within 2 standard deviations of the mean.
- About 99.7% of the values are within 3 standard deviations of the mean.

### The Standard Normal Distribution

If a normal distribution has a mean ($\mu$) and a standard deviation ($\sigma$) and $Z = \frac{X-\mu}{\sigma}$, then $Z$ has a standard normal distribution with a mean of 0 and standard deviation of 1:

$$
\begin{aligned}
\mu_Z &= E\left(\frac{X-\mu}{\sigma}\right) = \frac{1}{\sigma}\big(E(X) - \mu\big) = \frac{1}{\sigma}(\mu - \mu) = 0 \\
\sigma_Z^2 &= \operatorname{Var}\left(\frac{X-\mu}{\sigma}\right) = \frac{1}{\sigma^2}\operatorname{Var}(X) = \frac{\sigma^2}{\sigma^2} = 1
\end{aligned}
$$

Subtracting the constant $\mu$ doesn't change the variance, which is why only $\operatorname{Var}(X)$ is left.

The Z-table helps you find cumulative probabilities about the Z, or standard normal distribution.

### The Critical Value

The critical value $z_\alpha$ is the value that leaves an area $\alpha$ to its right under the standard normal curve:

$$
P(Z > z_\alpha) = \alpha
$$

## 4.8: The Exponential Distribution

Used to model the time between two occurrences of an event.

PDF, where $\lambda$ is the mean number of events per unit interval:

$$
f(x) = \lambda e^{-\lambda x}, \qquad x \ge 0
$$

- Mean: $E(X) = \mu = \dfrac{1}{\lambda}$
- Variance: $\sigma_X^2 = \dfrac{1}{\lambda^2}$

For any exponential distribution, $f(0) = \lambda$, and as $x$ increases, $f(x)$ approaches 0.

CDF:

$$
F(a) = P(X \le a) = \int_{0}^{a} \lambda e^{-\lambda x}\,dx = 1 - e^{-\lambda a}
$$

## 4.10: Weibull Distribution

Often used to model time until failure of many different systems.

PDF, with scale parameter $\delta$ and shape parameter $\beta$:

$$
f(x) = \frac{\beta}{\delta}\left(\frac{x}{\delta}\right)^{\beta-1} e^{-(x/\delta)^{\beta}}, \qquad x > 0
$$

When the shape parameter is 1, the Weibull is identical to the exponential.

CDF:

$$
F(x) = P(X \le x) = 1 - e^{-(x/\delta)^{\beta}}
$$

Mean and variance:

$$
\mu = \delta\, \Gamma\left(1 + \frac{1}{\beta}\right), \qquad
\sigma^2 = \delta^2\, \Gamma\left(1 + \frac{2}{\beta}\right) - \delta^2 \left[\Gamma\left(1 + \frac{1}{\beta}\right)\right]^2
$$

The gamma function:

1. $\Gamma(r) = \int_{0}^{\infty} x^{r-1} e^{-x}\,dx$ for $r > 0$
2. If $r$ is an integer, then $\Gamma(r) = (r-1)!$
3. For any $r$, $\Gamma(r+1) = r\,\Gamma(r)$
4. $\Gamma(\tfrac{1}{2}) = \sqrt{\pi}$
5. $\Gamma(1) = 0! = 1$

## 4.11: Lognormal Distribution

When the data contain outliers, the normal distribution might not be appropriate.

Let $W$ be a normal random variable with mean $\theta$ (scale parameter) and variance $\omega^2$ (shape parameter). Then $X = e^W$ is a lognormal random variable with

$$
f(x) = \frac{1}{x\, \omega \sqrt{2\pi}}\, e^{-\frac{(\ln x - \theta)^2}{2\omega^2}}, \qquad x > 0
$$

$$
\mu = e^{\theta + \omega^2/2}, \qquad \sigma^2 = e^{2\theta + \omega^2}\left(e^{\omega^2} - 1\right)
$$

Note that $\ln X = W$: the natural log of $X$ is normally distributed. The range of $X$ is $(0, \infty)$.

CDF: for $x > 0$, where $Z$ is a standard normal variable,

$$
\begin{aligned}
F(x) &= P(X \le x) = P(e^{W} \le x) = P(W \le \ln x) \\
&= P\left(\frac{W-\theta}{\omega} \le \frac{\ln x - \theta}{\omega}\right) = P\left(Z \le \frac{\ln x - \theta}{\omega}\right)
\end{aligned}
$$

and $F(x) = 0$ for $x \le 0$.
