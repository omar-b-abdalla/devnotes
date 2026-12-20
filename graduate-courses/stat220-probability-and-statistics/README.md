---
subject: "Probability and statistics"
topic: "Mathematics and statistics"
course: "KAUST STAT 220, Fall 2026"
order: 1
summary: "From the axioms of probability to hypothesis testing, told around one question: is the new button really better?"
---

# STAT 220: Probability and Statistics

Notes for KAUST STAT 220 (Fall 2026). The course uses Wasserman's *All of Statistics* as its main textbook. These notes go from the axioms of probability to hypothesis testing.

## How to read them

Start with the [story](story.md). It tells the whole subject in one sitting, for a reader who has never studied it, around a single question: is the new "Buy" button really better? Then use the chapters to look things up.

| # | Chapter | What it covers |
| --- | --- | --- |
| 1 | [Probability](chapter-1.md) | sample spaces, axioms, counting, independence, Bayes' theorem |
| 2 | [Random Variables and Distributions](chapter-2.md) | CDF, PMF, PDF, named distributions, joint distributions, transformations |
| 3 | [Expectation and Inequalities](chapter-3.md) | mean, variance, covariance, MGFs, Markov, Chebyshev, Hoeffding, Jensen |
| 4 | [Convergence of Random Variables](chapter-4.md) | modes of convergence, LLN, CLT, delta method |
| 5 | [Models, Estimation and Confidence Intervals](chapter-5.md) | bias, standard error, MSE, consistency, confidence intervals |
| 6 | [Nonparametric Estimation](chapter-6.md) | empirical CDF, DKW band, plug-in estimators, bootstrap |
| 7 | [Parametric Inference](chapter-7.md) | method of moments, maximum likelihood, Fisher information |
| 8 | [Hypothesis Testing and p-values](chapter-8.md) | power, Wald, Pearson, likelihood ratio, permutation, multiple testing |

## Figures

Every figure is drawn by code. `figures/make_figures.py` writes all of them:

```
python figures/make_figures.py
```

It needs numpy, scipy and matplotlib. The simulations use fixed seeds, so the pictures come out the same every time.

## How these notes were made

Every worked number was recomputed by script. The notes contain no course slides, no instructor figures, and no homework or exam material.
