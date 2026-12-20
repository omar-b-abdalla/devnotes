---
status: "published"
---

# Chapter 3: Discrete Random Variables & Probability Distributions

## Table of Contents

- [Chapter 3: Discrete Random Variables \& Probability Distributions](#chapter-3-discrete-random-variables--probability-distributions)
  - [Table of Contents](#table-of-contents)
  - [Objectives](#objectives)
  - [3.1: Discrete Random Variable](#31-discrete-random-variable)
  - [3.2: Discrete Probability Distribution (Probability Mass Function (PMF or PMD))](#32-discrete-probability-distribution-probability-mass-function-pmf-or-pmd)
  - [3.3 Cumulative Distribution Function (CDF)](#33-cumulative-distribution-function-cdf)
  - [3.4 Measuring the Center \& Variation](#34-measuring-the-center--variation)
    - [Properties of Expected Value and Variance](#properties-of-expected-value-and-variance)
  - [3.6: The Binomial Probability Distribution](#36-the-binomial-probability-distribution)
  - [3.8 Hyper-geometric Distribution](#38-hyper-geometric-distribution)
  - [3.9 The Poisson Distribution](#39-the-poisson-distribution)

## Objectives

1. Determine probabilities from probability mass functions and the reverse.
2. Determine probabilities and probability mass functions from cumulative distribution functions and the reverse.
3. Calculate means and variances for discrete random variables.
4. Understand the assumptions for discrete probability distributions.
5. Select an appropriate discrete probability distribution to calculate probabilities.
6. Calculate probabilities, means and variances for discrete probability distributions.

---

## 3.1: Discrete Random Variable

**Random Variable**: a possible numerical value from a random experiment.
Usually, it is from the end of the alphabet.

There are two classes:

1. **Discrete**: counting process
2. **Continuous**: measurement

Examples of Discrete Random Variable: the number of times heads appear in a 2 time coin toss.

---

## 3.2: Discrete Probability Distribution (Probability Mass Function (PMF or PMD))

It is a function such that

1. the values are mutually exclusive
2. the values are collectively exhaustive
3. $0 \le P(X = x_i) \le 1$ (axiom 1)
4. $\sum_{\text{all } i} P(X = x_i) = 1$ (axiom 2)
5. $f(x_i) = P(X = x_i)$

---

## 3.3 Cumulative Distribution Function (CDF)

$$
F(x) = P(X \le x) = \sum_{x_i \le x} f(x_i)
$$

It satisfies the following:

1. $0 \le F(x) \le 1$
2. If $x \le y$, then $F(x) \le F(y)$

It is always a piecewise function.

---

## 3.4 Measuring the Center & Variation

1. Expected Value or Mean

   $$
   \mu_X = E(X) = \sum_{\text{all } i} x_i\, P(X = x_i)
   $$

2. Variance

   $$
   \begin{aligned}
   \sigma_X^2 = \operatorname{Var}(X) &= E\big[(X - \mu_X)^2\big] = \sum_{\text{all } i} (x_i - \mu_X)^2\, P(X = x_i) \\
   &= \sum_{\text{all } i} x_i^2\, P(X = x_i) - \mu_X^2 = E(X^2) - \big[E(X)\big]^2
   \end{aligned}
   $$

3. Standard Deviation

   $$
   \sigma_X = \sqrt{\operatorname{Var}(X)}
   $$

### Properties of Expected Value and Variance

1. If $Y = aX \pm b$, where $a \neq 0$ and $b$ are real numbers, then

$$
\mu_Y = E(aX \pm b) = aE(X) \pm b = a\mu_X \pm b
\qquad
\sigma_Y^2 = \operatorname{Var}(aX \pm b) = a^2 \operatorname{Var}(X) = a^2 \sigma_X^2
$$

   Adding a constant shifts the mean but doesn't change the spread.

2. If $X$ and $Y$ are **independent** and $Z = aX \pm bY$, then

$$
\mu_Z = a\mu_X \pm b\mu_Y
\qquad
\sigma_Z^2 = a^2 \sigma_X^2 + b^2 \sigma_Y^2
$$

   The variances add even when we subtract, because $(-b)^2 = b^2$.

---

## 3.6: The Binomial Probability Distribution

If an experiment has the following characteristics, it follows a binomial distribution

1. Fixed number of trials (n)
2. trials are Independent of each other (with replacement)
3. each trial has only Two possible outcomes (success/ failure)
4. Same probability of a "success" is p, and prob of failure is 1-p.

Fixed - Independent - Two - Same = FITS!

PMF: given $X \sim B(n, p)$,

$$
P(X = x) = \binom{n}{x} p^x (1-p)^{n-x}, \qquad x = 0, 1, 2, \ldots, n
$$

where $x$ is the number of successes, $n$ the number of trials and $p$ the probability of success in one trial.

- Mean: $E(X) = np$
- Variance: $\operatorname{Var}(X) = np(1-p)$
- Standard deviation: $\sqrt{\operatorname{Var}(X)} = \sqrt{np(1-p)}$

The shape depends on the value of $p$:

- $p = 0.5$ → symmetric
- $p > 0.5$ → left-skewed
- $p < 0.5$ → right-skewed

---

## 3.8 Hyper-geometric Distribution

It is applicable when selecting from a finite population without replacement.

- n trials in a sample from a finite population f size N
- Sample taken without replacement
- Outcomes of trials are dependent
- Concerned with finding prob of x successes in the sample from X successes in the population

Formula:

$$
P(x) = \frac{\binom{X}{x}\binom{N-X}{n-x}}{\binom{N}{n}}
$$

- $N$ = population size
- $X$ = number of items of interest in the population
- $N - X$ = number of items not of interest in the population
- $n$ = sample size
- $x$ = number of items of interest in the sample
- $n - x$ = number of items not of interest in the sample

Mean and variance:

$$
\mu = \frac{nX}{N}, \qquad \sigma^2 = \frac{nX}{N}\left(1 - \frac{X}{N}\right)\frac{N-n}{N-1}
$$

- Binomial → infinite population, or finite with replacement
- Hyper-geometric → finite population without replacement

## 3.9 The Poisson Distribution

Number of times an event occurs in a given area of opportunity

An **area of opportunity** is a continuous unit or interval of time or volume.

We use it when:

1. Individual events happen at random and independently
2. We know the average number of events per unit, $\lambda$

Formula:

$$
P(x) = \frac{(\lambda t)^x e^{-\lambda t}}{x!}, \qquad x = 0, 1, 2, \ldots
$$

- $x$ = number of events in the segment
- $t$ = size of the segment of interest (number of units)
- $\lambda$ = expected number of events per unit
- $e$ = base of the natural log

Mean $= \lambda t$, variance $= \lambda t$, standard deviation $= \sqrt{\lambda t}$.

Shape depends on value of $\lambda t$, but it is always right-skewed.
