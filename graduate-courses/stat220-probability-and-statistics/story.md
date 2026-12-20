---
status: "published"
---

# Probability and Statistics: The Whole Story

## Table of Contents

- [Probability and Statistics: The Whole Story](#probability-and-statistics-the-whole-story)
  - [Table of Contents](#table-of-contents)
  - [The problem](#the-problem)
  - [Part 1: A language for uncertainty](#part-1-a-language-for-uncertainty)
    - [Probability](#probability)
    - [Conditional probability and Bayes](#conditional-probability-and-bayes)
    - [Random variables and distributions](#random-variables-and-distributions)
    - [Expectation and variance](#expectation-and-variance)
  - [Part 2: Why averages can be trusted](#part-2-why-averages-can-be-trusted)
    - [Inequalities: guarantees with almost no assumptions](#inequalities-guarantees-with-almost-no-assumptions)
    - [The Law of Large Numbers](#the-law-of-large-numbers)
    - [The Central Limit Theorem](#the-central-limit-theorem)
  - [Part 3: Turning data into conclusions](#part-3-turning-data-into-conclusions)
    - [Models and estimators](#models-and-estimators)
    - [Judging an estimator](#judging-an-estimator)
    - [Confidence intervals](#confidence-intervals)
    - [Estimating without a model: plug-in and the bootstrap](#estimating-without-a-model-plug-in-and-the-bootstrap)
    - [Estimating with a model: maximum likelihood](#estimating-with-a-model-maximum-likelihood)
    - [Hypothesis testing](#hypothesis-testing)
  - [The whole picture](#the-whole-picture)
  - [The chapters](#the-chapters)

---

## The problem

A team ships a new design for the "Buy" button in their app. They show the old button to 1,000 users and the new button to another 1,000. With the old button, 48 users buy. With the new one, 66 do.

Is the new button better?

The honest answer is "maybe". If you flipped a fair coin 1,000 times twice, you would not get the same number of heads both times. Users are like that too. Even if the two buttons were exactly equally good, the two groups would almost never produce the same count. So the real question is sharper:

> Is a gap of 18 buyers bigger than what luck alone would usually produce?

This is the problem the whole subject exists to solve. We see **data**, which is a small, noisy sample. We want to say something about the **process that made the data**, which we never see directly. And we want to say how sure we are.

The subject has two halves that work as a pair:

- **Probability** goes forward: if I *know* the process, what data should I expect?
- **Statistics** goes backward: I *see* the data, so what can I say about the process?

You cannot do the backward step without the forward one. To know whether 18 extra buyers is surprising, you first need to know what luck looks like. So the story starts with probability.

---

## Part 1: A language for uncertainty

### Probability

To talk about chance precisely, we need three things:

- a **sample space** $\Omega$, the set of every outcome that could happen,
- **events**, which are subsets of $\Omega$ ("the user buys"),
- a **probability** $P$, which gives each event a number between 0 and 1.

The rules for $P$ are short. Probabilities are never negative, the whole space has probability 1, and for events that cannot happen together, probabilities add. Everything else follows from these three rules: the probability of "not $A$” is $1 - P(A)$, a bigger event never has a smaller probability, and so on.

**Small example.** Roll a fair die. $\Omega = \lbrace 1,2,3,4,5,6\rbrace$ and each face has probability $1/6$. The event "even" is $\lbrace 2,4,6\rbrace$, so its probability is $3/6 = 1/2$.

When all outcomes are equally likely, probability becomes counting, and counting can surprise you. In a room of 23 people, the chance that no two share a birthday is only about $0.49$. Most people guess far higher: a shared birthday among just 23 people feels unlikely, yet it happens more often than not.

![Curve of the probability of a shared birthday against group size, crossing one half at 23 people](figures/birthday-curve.svg)

*Chance of at least one shared birthday for groups of 1 to 60 people.*

**Where it is used.** Every risk calculation, from insurance prices to the reliability of a server cluster, starts here.

### Conditional probability and Bayes

Information changes probabilities. The probability of $A$ **given** that $B$ happened is

$$
P(A \mid B) = \frac{P(A \cap B)}{P(B)}.
$$

Think of it as zooming in: we throw away every outcome outside $B$ and rescale what is left.

Flipping this around gives **Bayes' theorem**, which says how to update a belief after seeing evidence.

**Small example.** Say 20% of emails are spam. The word "free" appears in 60% of spam emails and in 5% of normal ones. An email contains "free". What is the chance it is spam?

$$
P(\text{spam} \mid \text{free}) = \frac{0.2 \times 0.6}{0.2 \times 0.6 + 0.8 \times 0.05} = \frac{0.12}{0.16} = 0.75.
$$

Two events are **independent** when knowing one tells you nothing about the other: $P(A \cap B) = P(A)P(B)$. Independence is the assumption that makes most of what follows possible. When we say "1,000 users", we usually mean 1,000 people who do not influence each other.

**Where it is used.** Spam filters, medical screening, and fraud detection. Bayes' theorem is also the starting point of Bayesian statistics and much of probabilistic machine learning.

### Random variables and distributions

Outcomes can be anything: faces of a die, people, emails. Numbers are much easier to work with. A **random variable** $X$ turns each outcome into a number. For example, $X$ could be "1 if the user buys, 0 if not".

The full behaviour of $X$ is captured by its **distribution**. One way to write it down is the **cumulative distribution function** (CDF), $F(x) = P(X \le x)$. For counts we also use the **probability mass function** $P(X = x)$. For measurements we use a **density** $f(x)$, where areas under the curve are probabilities.

A few distributions show up so often that they have names:

- **Bernoulli($p$)**: one yes/no trial, like one user buying or not.
- **Binomial($n, p$)**: the number of yeses in $n$ independent trials, like the number of buyers out of 1,000.
- **Poisson($\lambda$)**: counts of rare events, like errors per hour.
- **Exponential**: waiting times, like the time until the next customer.
- **Normal**: the bell curve, which will come back with a vengeance in Part 2.

We can also handle several random variables at once (joint distributions), and we can work out the distribution of a function of them, such as a sum, a ratio, or the largest value. The largest of $n$ values is a nice case: $\max \le x$ happens exactly when *every* value is $\le x$, so with independence its CDF is $F(x)^n$.

**Where it is used.** Choosing a distribution is choosing a model of the world: Poisson for call-centre arrivals, Exponential for component lifetimes, Binomial for conversion counts.

### Expectation and variance

A distribution is a whole function. Often we want just two numbers: where the values sit, and how spread out they are.

The **expectation** $E(X)$ is the long-run average, the balance point of the distribution. For a Bernoulli($p$), $E(X) = p$. The **variance** $V(X) = E\big[(X - E X)^2\big]$ measures spread, and its square root is the **standard deviation**.

Expectation has one property that makes it a workhorse: it is **linear**. $E(X + Y) = E(X) + E(Y)$ always, even when $X$ and $Y$ depend on each other. Variance adds for independent variables. Put these together and you get the single most important formula in this story. If $X_1, \dots, X_n$ are independent with mean $\mu$ and variance $\sigma^2$, their average $\bar X_n$ satisfies

$$
E(\bar X_n) = \mu, \qquad V(\bar X_n) = \frac{\sigma^2}{n}.
$$

The average is centred on the truth, and its spread shrinks as $n$ grows.

**Small example.** For our button, one user is Bernoulli($p$) with variance $p(1-p)$. With $p \approx 0.05$ and $n = 1000$, the observed buying rate has standard deviation about $\sqrt{0.05 \times 0.95 / 1000} \approx 0.007$. Luck alone moves the rate by around 0.7 percentage points.

**Where it is used.** Expected profit, expected loss, the bias–variance trade-off in machine learning, portfolio risk. Almost every "on average" claim is an expectation.

---

## Part 2: Why averages can be trusted

We now know the average has the right centre and a small spread. But "small spread" is vague. How likely is the average to be badly wrong? Part 2 answers that in three steps, each stronger than the last.

### Inequalities: guarantees with almost no assumptions

Sometimes we know very little about a distribution. Inequalities give guarantees anyway.

- **Markov**: if $X \ge 0$, then $P(X \ge t) \le E(X)/t$. A variable cannot be large very often without having a large mean.
- **Chebyshev**: $P(|X - \mu| \ge t) \le \sigma^2/t^2$. Values far from the mean are rare if the variance is small.
- **Hoeffding**: for averages of bounded variables, the chance of being off by more than $\varepsilon$ shrinks *exponentially* in $n$.

**Small example.** How many users do we need so that the observed buying rate is within 2 percentage points of the true rate, with probability at least 95%? Hoeffding says $n \ge \log(2/0.05)/(2 \times 0.02^2) \approx 4612$ is enough, whatever the true rate is.

There are also inequalities that compare expectations, like **Jensen** ($g(E X) \le E\,g(X)$ for convex $g$) and **Cauchy–Schwarz**.

**Where it is used.** Sample-size planning, guarantees in learning theory (generalization bounds), and analysing randomized algorithms.

### The Law of Large Numbers

To say "the average gets close to the truth" properly, we need a notion of a *random* sequence getting close to something. That leads to **convergence of random variables**. The main kind here is **convergence in probability**: the chance of being more than any fixed distance away goes to 0.

The **Law of Large Numbers** says $\bar X_n$ converges to $\mu$ in probability. With Chebyshev it takes one line: $P(|\bar X_n - \mu| \ge \varepsilon) \le \sigma^2/(n\varepsilon^2) \to 0$.

![Running share of sixes over 5,000 simulated rolls, settling at one sixth](figures/lln-proportion-of-sixes.svg)

*One simulated run of 5,000 rolls of a fair die, on a log scale.*

**Where it is used.** It is why casinos make money, why insurance pools work, and why Monte Carlo simulation (estimating a quantity by averaging many random draws) gives the right answer.

### The Central Limit Theorem

The LLN says the average lands near $\mu$. The **Central Limit Theorem** says *how* it is scattered around $\mu$: approximately Normal, whatever the original distribution was.

$$
\frac{\bar X_n - \mu}{\sigma/\sqrt n} \approx N(0, 1) \quad \text{for large } n.
$$

This is **convergence in distribution**. It is remarkable: buying decisions are 0s and 1s, nothing like a bell curve, yet their average is bell-shaped.

![Three histograms of standardized means of Exponential draws for n = 1, 5 and 30 with the standard Normal curve](figures/clt-exponential-means.svg)

*Simulated: 40,000 means in each panel. Waiting times are heavily skewed (n = 1), but the average of 30 of them is already close to the bell curve.*

**Small example.** Flip a fair coin 100 times. The CLT says the chance of at least 60% heads is about $P(Z \ge 2) \approx 0.023$. The exact Binomial answer is about $0.028$. Close, and it gets closer as $n$ grows.

A companion tool, the **delta method**, extends this to smooth functions of averages. If $\bar X_n$ is approximately Normal, so is $g(\bar X_n)$, with standard deviation multiplied by $|g'(\mu)|$.

**Where it is used.** Nearly every error bar you have ever seen. A/B testing platforms, opinion polls and quality control charts all lean on the CLT.

---

## Part 3: Turning data into conclusions

Now we turn around. We see the data and ask about the process.

### Models and estimators

A **statistical model** is a family of possible distributions that might have produced the data. "Each user buys independently with some unknown probability $p$” is a model with one unknown number, a **parameter**. A model described by a few numbers is **parametric**. A model like "any distribution at all" is **nonparametric**.

An **estimator** is a recipe that turns data into a guess, such as $\hat p = $ (buyers)/(users). The key mental picture: imagine re-running the experiment in many parallel worlds. Each world gives a different sample, so the recipe gives a different guess. The spread of those guesses across worlds is the estimator's **sampling distribution**. All of statistics is about understanding it from the one world we actually live in.

### Judging an estimator

Three questions tell us whether a recipe is any good:

- **Bias**: on average across worlds, does it hit the truth? $\text{bias} = E(\hat\theta) - \theta$.
- **Standard error**: how much does it wobble from world to world? $\text{se} = \sqrt{V(\hat\theta)}$.
- **Mean squared error**: how far off is it on average, counting both? $\text{MSE} = \text{bias}^2 + \text{se}^2$.

An estimator is **consistent** if it converges to the truth as $n$ grows. Unbiased is not automatically best. For Normal data, dividing the sum of squares by $n$ instead of $n - 1$ gives a biased variance estimate with a *smaller* MSE.

**Where it is used.** The bias–variance trade-off in machine learning is exactly this decomposition.

### Confidence intervals

A single guess hides its own uncertainty. A **confidence interval** is a range built by a recipe that catches the true value in, say, 95% of the parallel worlds. Thanks to the CLT, many estimators are approximately Normal, which gives the all-purpose interval

$$
\hat\theta \pm 1.96\,\widehat{\text{se}}.
$$

**Small example.** For the button, the difference in buying rates is $0.066 - 0.048 = 0.018$, with estimated standard error about $0.0104$. The 95% interval is roughly $(-0.002,\ 0.038)$. It includes 0, so the data are consistent with no difference at all.

Careful: the 95% belongs to the *recipe*, not to this particular interval. Once computed, the interval either contains the truth or it does not.

![Fifty horizontal confidence intervals around a vertical line at the true value; five of them miss it](figures/ci-coverage.svg)

*Simulated: 50 parallel worlds, each building a 95% interval from its own data. In the long run 95% of them catch the true value; in this run 45 of 50 did.*

**Where it is used.** Polls ("±3%"), clinical trial reports, and benchmark results with error bars.

### Estimating without a model: plug-in and the bootstrap

What if we do not want to assume a model? The data still carry a picture of the distribution: the **empirical CDF** $\hat F_n$, which puts mass $1/n$ on each observation. It converges to the true CDF uniformly (Glivenko–Cantelli), and the DKW inequality gives a confidence band around it.

This suggests a simple principle. Most quantities we care about, like a mean, a median or a correlation, are functions of the distribution, $\theta = T(F)$. So estimate them by $T(\hat F_n)$. This is the **plug-in** estimator.

The plug-in idea gives a guess but not a standard error. The **bootstrap** gets one by plugging in a second time. We cannot rerun the experiment in parallel worlds, so we pretend $\hat F_n$ is the truth and resample from our own data, with replacement, many times. The spread of the statistic across these resamples estimates its standard error.

**Small example.** For the data $(2, 5, 5, 9)$, the plug-in median is 5. Listing all $4^4 = 256$ equally likely resamples gives a bootstrap standard error for the median of about 1.56. No formula needed.

![Bar chart of the 256 bootstrap medians](figures/bootstrap-median-bars.svg)

*The medians of all 256 resamples. Their spread is the bootstrap standard error.*

**Where it is used.** Error bars for anything complicated, such as a model's accuracy on a test set, a median latency, or a ranking metric. In machine learning evaluation it is everywhere.

### Estimating with a model: maximum likelihood

If we are willing to assume a parametric model, we can do better. The **likelihood** $\mathcal L(\theta)$ is the probability (or density) of the observed data, viewed as a function of the parameter. The **maximum likelihood estimator** (MLE) picks the parameter that makes the data most probable.

**Small example.** Server errors per hour over four hours were $3, 1, 4, 2$. Under a Poisson($\lambda$) model, the MLE is the sample mean, $\hat\lambda = 2.5$.

The MLE has great properties for large samples. It is consistent, it is approximately Normal, and its standard error comes from the **Fisher information**, which measures how sharply the likelihood peaks. No other well-behaved estimator has smaller variance asymptotically. It is also **equivariant**: the MLE of $g(\theta)$ is $g(\hat\theta)$. The delta method then gives its standard error.

The simpler **method of moments** (match sample moments to model moments) is a useful quick alternative and a good starting point for numerical MLE searches.

**Where it is used.** Logistic regression, most neural network training losses (cross-entropy is a negative log-likelihood), survival models, and nearly every fitted model in science.

### Hypothesis testing

Finally, back to the opening question. **Hypothesis testing** frames it as a decision. The **null hypothesis** $H_0$ is the boring explanation ("the buttons are equally good"). The **alternative** $H_1$ is what we suspect. We compute a test statistic and reject $H_0$ if it falls in a region that would be unlikely under $H_0$.

Two mistakes are possible: rejecting a true $H_0$ (**Type I error**, controlled at level $\alpha$, often 5%) and missing a real effect (**Type II error**). The probability of catching a real effect is the **power**.

The **p-value** is the probability, if $H_0$ were true, of seeing a result at least as extreme as ours. Small p-values mean the data are hard to explain by luck alone.

**Small example.** For the button, the **Wald statistic** is $0.018/0.0104 \approx 1.74$. The p-value is about $0.08$. At the usual 5% level we do not reject $H_0$. The new button might be better, but 2,000 users are not enough to be confident.

![Bell curve of the gap in buyers between two equally good buttons, with the tails beyond 18 shaded](figures/ab-gap-under-no-difference.svg)

*If both buttons had the same buying rate, luck alone would give a gap of 18 or more buyers about 8% of the time. That is the p-value.* A team that wants an answer should plan a larger test, using the power calculation to choose the size.

Other tests in the toolbox include the **likelihood ratio test**, Pearson's **$\chi^2$ test** for counts in categories, and the **permutation test**, which needs no distributional assumptions at all. And when you run many tests, some will reject by luck, so you need corrections such as **Bonferroni** or **Benjamini–Hochberg**.

**Where it is used.** A/B testing, drug approval, scientific claims of "significance", and comparing machine learning models on benchmarks.

---

## The whole picture

The subject is one long argument:

1. **Probability** gives a language for uncertainty.
2. **Random variables and expectation** turn uncertainty into numbers we can compute with.
3. **Inequalities, the LLN and the CLT** show that averages are reliable, and describe exactly how they wobble.
4. **Estimators, confidence intervals and tests** use that wobble to make honest statements from data.
5. **Plug-in and bootstrap** do this without a model. **Maximum likelihood** does it more efficiently with one.

Back to the button. With 48 vs 66 buyers, the honest conclusion is: promising, not proven. That sentence, with its numbers and its uncertainty, is what this whole subject was built to let you say.

---

## The chapters

Each part of the story has a chapter with the definitions, proofs and worked examples.

1. [Probability](chapter-1.md)
2. [Random Variables and Distributions](chapter-2.md)
3. [Expectation and Inequalities](chapter-3.md)
4. [Convergence of Random Variables](chapter-4.md)
5. [Models, Estimation and Confidence Intervals](chapter-5.md)
6. [Nonparametric Estimation: the ECDF, Plug-in and the Bootstrap](chapter-6.md)
7. [Parametric Inference](chapter-7.md)
8. [Hypothesis Testing and p-values](chapter-8.md)
