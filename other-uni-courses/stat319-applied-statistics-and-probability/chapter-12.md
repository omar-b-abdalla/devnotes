---
status: "published"
---

# Chapter 12: Multiple Regression

## Table of Contents

- [Chapter 12: Multiple Regression](#chapter-12-multiple-regression)
  - [Table of Contents](#table-of-contents)
  - [Objectives](#objectives)
  - [12.1: Developing a Multiple Regression Model](#121-developing-a-multiple-regression-model)
    - [Multiple Regression Model](#multiple-regression-model)
    - [Assumptions of Regression](#assumptions-of-regression)
    - [The Model Building](#the-model-building)
    - [The Correlation Matrix](#the-correlation-matrix)
    - [R2 and Adjusted R2 and test of overall significance (F test)](#r2-and-adjusted-r2-and-test-of-overall-significance-f-test)
  - [12.2: Inferences Concerning the Population Regression](#122-inferences-concerning-the-population-regression)
    - [Testing each regressor individually](#testing-each-regressor-individually)
    - [Regression Analysis for Description](#regression-analysis-for-description)
    - [Testing Portions of Multiple Regression Model](#testing-portions-of-multiple-regression-model)
      - [The Partial F Test](#the-partial-f-test)
  - [12.3 \& 12.4: Confidence Intervals and Prediction of New Observation](#123--124-confidence-intervals-and-prediction-of-new-observation)
  - [12.5: Model Adequacy Checking](#125-model-adequacy-checking)

## Objectives

- How to develop a multiple regression model
- How to interpret the regression coefficients
- How to determine which independent variables to include in the regression model
- How to determine which independent variables are more important in predicting a dependent variable
- How to measure the correlation among the independent variables

## 12.1: Developing a Multiple Regression Model

- **Idea**: model the linear relationship between one response $y$ and **two or more** explanatory variables $x_1, \ldots, x_k$.
- Population model with $k$ independent variables:

$$
y = \beta_0 + \beta_1 x_1 + \beta_2 x_2 + \cdots + \beta_k x_k + \varepsilon
$$

- $\beta_0$ is the intercept. $\beta_j$ is the expected change in $y$ for a one-unit change in $x_j$ **when all the other regressors are held constant**. $\varepsilon$ is the random error.
- Estimated model: $\hat{y} = \hat{\beta}_0 + \hat{\beta}_1 x_1 + \cdots + \hat{\beta}_k x_k$. In this chapter we get the estimates from R.

### Multiple Regression Model

- With two regressors, $y = \beta_0 + \beta_1 x_1 + \beta_2 x_2 + \varepsilon$, and the fitted model $\hat{y} = \hat{\beta}_0 + \hat{\beta}_1 x_1 + \hat{\beta}_2 x_2$ is a **plane** instead of a line. The coefficients are again the ones that minimize $\sum e_i^2$, where $e_i = y_i - \hat{y}_i$ is the vertical distance from a point to the plane.

### Assumptions of Regression

- Same as simple regression: **L.I.N.E.** (linearity, independence of errors, normality of errors, equal variance, also called *homoscedasticity*).
- Check them with residual plots before using the model: residuals vs each $x$ (no pattern), and a normal plot of the residuals (about 95% of the standardized residuals in $(-2, 2)$).

### The Model Building

1. **Model specification**: decide what you want to do, pick the response, list the candidate regressors, and collect data on all of them. A bigger sample reduces sampling error, and we need $n > k + 1$ to fit the model at all.
2. **Model building**: construct the equation.
3. **Model diagnosis**: judge the model with $R^2$, the estimate of the error variance, and the error assumptions.

### The Correlation Matrix

- Recall that $r$ measures the strength of the linear relationship between two variables, and $\rho$ is its population version.
- The **correlation matrix** is a table of the pairwise correlations between all the variables: the response with each regressor, and the regressors with each other. Each correlation can be tested for significance with a $t$ test.

Same ideas for the single linear regression but more generalized.

### R2 and Adjusted R2 and test of overall significance (F test)

- **Multiple coefficient of determination**: $R^2 = \dfrac{\text{SSR}}{\text{SST}}$, the share of the variation in $y$ explained by all the regressors together, $0 \le R^2 \le 1$.
- Adding a regressor **always** increases $R^2$, even a useless one. But each new regressor costs one degree of freedom in $\text{MSE} = \dfrac{\text{SSE}}{n - k - 1}$. So when comparing models we need a measure that pays for that.

- **Adjusted $R^2$** penalizes regressors that don't help, is always smaller than $R^2$, and is the one to use to compare models:

$$
R^2_{\text{adj}} = 1 - (1 - R^2) \frac{n - 1}{n - k - 1}
$$

- Example: pull strength of a wire bond from wire length and die height ($n = 25$, $k = 2$). R gives $R^2 = 0.9811$, so 98.11% of the variation in pull strength is explained by length and height. Then $R^2_{\text{adj}} = 1 - (1 - 0.9811)\frac{24}{22} = 0.979$: 97.9% once the sample size and the number of regressors are taken into account.

## 12.2: Inferences Concerning the Population Regression

**Is the overall model significant? (F test)** Is there a linear relationship between $y$ and the $x$'s taken together?

1. $H_0: \beta_1 = \beta_2 = \cdots = \beta_k = 0$ (no linear relationship, the model is not valid) vs $H_1$: at least one $\beta_j \neq 0$ (at least one regressor affects $y$).
2. Assumptions: L.I.N.E.
3. Test statistic, with $d_1 = k$ and $d_2 = n - k - 1$ degrees of freedom:

$$
F_0 = \frac{\text{MSR}}{\text{MSE}} = \frac{\text{SSR} / k}{\text{SSE} / (n - k - 1)}
$$

4. Reject $H_0$ if $F_0 > F_{\alpha, k, n-k-1}$, or if the p-value $< \alpha$. The rejection region is only in the upper tail.

<div align="center">

| Source | df | SS | MS | $F_0$ |
| --- | --- | --- | --- | --- |
| Regression | $k$ | $\text{SSR}$ | $\text{MSR} = \text{SSR} / k$ | $\text{MSR} / \text{MSE}$ |
| Residual | $n - k - 1$ | $\text{SSE}$ | $\text{MSE} = \text{SSE} / (n - k - 1)$ | |
| Total | $n - 1$ | $\text{SST}$ | | |

</div>

### Testing each regressor individually

**Is each regressor significant? (t test)**

1. $H_0: \beta_j = 0$ (no linear relationship between $x_j$ and $y$) vs $H_1: \beta_j \neq 0$.
2. Test statistic, with $n - p$ degrees of freedom, where $p = k + 1$ is the number of coefficients:

$$
T_0 = \frac{\hat{\beta}_j - 0}{s_e(\hat{\beta}_j)}
$$

3. Reject $H_0$ if $|T_0| > t_{\alpha/2, n-p}$, or if the p-value $= 2P(T_{n-p} > |t_0|) < \alpha$.

### Regression Analysis for Description

- $\hat{\beta}_j$ is a point estimate of $\beta_j$, so we give a $(1 - \alpha)100\%$ confidence interval too:

$$
\hat{\beta}_j \pm t_{\alpha/2, n-k-1} \, s_e(\hat{\beta}_j), \qquad j = 1, 2, \ldots, k
$$

### Testing Portions of Multiple Regression Model

- This is the **general regression significance test**, or the **extra sum of squares** method. It asks whether a subset of the regressors, taken together, adds to the model.
- With the full model $y = \beta_0 + \beta_1 x_1 + \cdots + \beta_k x_k + \varepsilon$, we test whether $x_1, \ldots, x_r$ ($r < k$) contribute, given that the others are already in.
- $H_0: \beta_1 = \cdots = \beta_r = 0$ vs $H_1$: at least one of them $\neq 0$.
- The contribution of the subset is the increase in $\text{SSR}$ when it is added:

$$
\text{SSR}(\text{subset} \mid \text{rest}) = \text{SSR}(\text{full}) - \text{SSR}(\text{reduced})
$$

  where the **reduced** model is the full model without the subset. Both $\text{SSR}$ values come from the ANOVA tables of the two fits.

- Example with two regressors: to test $H_0: \beta_1 = 0$ vs $H_1: \beta_1 \neq 0$ given that $x_2$ is in the model,

$$
\text{SSR}(x_1 \mid x_2) = \text{SSR}(\text{full: } x_1, x_2) - \text{SSR}(\text{reduced: } x_2 \text{ only})
$$

#### The Partial F Test

- Does $x_j$ (or a subset of $r$ regressors) significantly improve the model after all the other variables are included?
- $H_0$: it does not improve the model. $H_1$: it does.
- Test statistic:

$$
F_0 = \frac{\text{SSR}(\text{subset} \mid \text{rest}) / r}{\text{MSE}_{\text{full}}}
$$

  where $r = k_{\text{full}} - k_{\text{reduced}}$, and $\text{MSE}_{\text{full}}$ has $n - k - 1$ degrees of freedom in the full model.
- Reject $H_0$ if $F_0 > F_{\alpha, r, n-k-1}$.

## 12.3 & 12.4: Confidence Intervals and Prediction of New Observation

- Same idea as simple regression, except that the new point is now a vector $\mathbf{x}_0$ of values, one per regressor.
- **Confidence interval** for the mean response $E(y \mid \mathbf{x}_0)$:

$$
\hat{\mu}_{y \mid \mathbf{x}_0} \pm t_{\alpha/2, n-p} \sqrt{\operatorname{Var}(\hat{\mu}_{y \mid \mathbf{x}_0})}
$$

- **Prediction interval** for a new value $y$ at $\mathbf{x}_0$:

$$
\hat{\mu}_{y \mid \mathbf{x}_0} \pm t_{\alpha/2, n-p} \sqrt{\operatorname{Var}(y \mid \mathbf{x}_0)}
$$

## 12.5: Model Adequacy Checking

**1. Normality**: draw a normal Q-Q plot of the residuals. If the points lie close to a straight line, the assumption holds.

```r
resid <- residuals(reg)
qqnorm(resid)
qqline(resid)
```

**2. Equal variance and linearity**: plot the standardized residuals against the fitted values. No pattern means both assumptions hold.

![Four residual-vs-fitted plots: a random band, a funnel opening up, a band widening with the fitted values, and a curve](figures/residuals-vs-fitted.svg)

```r
fitted <- predict(reg)
resid <- residuals(reg)
plot(fitted, resid, pch = 16, xlab = "Fitted values", ylab = "Residuals")
abline(h = 0)
```

- A funnel shape means the variance isn't constant; a curve means the linear form isn't right.

**3. Independence**: plot the standardized residuals in the order the data was collected. If there is no clear run of positive or negative values (no autocorrelation), the errors are independent.

```r
plot(rstandard(reg), type = "o", main = "Versus order", ylab = "Standardized residuals", pch = 19)
```