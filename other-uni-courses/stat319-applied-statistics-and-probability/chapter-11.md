---
status: "published"
---

# Chapter 11: Simple Linear Regression

## Table of Contents

- [Chapter 11: Simple Linear Regression](#chapter-11-simple-linear-regression)
  - [Table of Contents](#table-of-contents)
  - [Objectives](#objectives)
  - [11.8: Scatter Plots, Type of Relationships and Correlation](#118-scatter-plots-type-of-relationships-and-correlation)
    - [Types of Relationships](#types-of-relationships)
    - [Strength of Relationship](#strength-of-relationship)
    - [The Correlation Coefficient](#the-correlation-coefficient)
    - [Significance Test for Correlation](#significance-test-for-correlation)
  - [11.2: Determining the Simple Linear Regression Equation](#112-determining-the-simple-linear-regression-equation)
    - [Estimated Regression Model](#estimated-regression-model)
    - [Least Squares Criterion](#least-squares-criterion)
    - [Least Squares Regression Properties](#least-squares-regression-properties)
  - [11.3: Explained and Unexplained Variation (Measures of Variation)](#113-explained-and-unexplained-variation-measures-of-variation)
    - [Coefficient of Determination](#coefficient-of-determination)
    - [Estimate of Variance \& Standard Error of Estimate](#estimate-of-variance--standard-error-of-estimate)
  - [11.4: Hypothesis Test in Simple linear Regression (t Test)](#114-hypothesis-test-in-simple-linear-regression-t-test)
  - [11.5: Interval Estimate of the Slope and Intercept](#115-interval-estimate-of-the-slope-and-intercept)
  - [11.5 \& 11.6: Confidence Interval and Prediction Interval](#115--116-confidence-interval-and-prediction-interval)
  - [11.7: Residual Analysis: Assumptions of Regression (L.I.N.E)](#117-residual-analysis-assumptions-of-regression-line)

## Objectives

- Calculate and interpret the simple correlation between two variables.
- Determine whether the correlation is significant.
- Calculate and interpret the simple linear regression equation for a set of data.
- Understand the assumptions behind regression analysis.
- Determine whether a regression model is significant.
- Calculate and interpret confidence intervals for the regression coefficients.

## 11.8: Scatter Plots, Type of Relationships and Correlation

### Types of Relationships

- A **scatter plot** shows the relationship between two variables: the **response** $y$ (the variable whose changes we want to explain) and the **explanatory** variable $x$ (the one we use to explain them).
- **Linear relationship**: the points follow a straight line. Positive if $y$ goes up as $x$ goes up, negative if $y$ goes down.

- **Curvilinear relationship**: there is a pattern, but it isn't a straight line (e.g. a hump or an exponential curve).
- **No relationship**: as $x$ increases, $y$ sometimes goes up and sometimes down, with no pattern.

![Six scatter plots: positive linear, negative linear, a hump, an exponential curve, a cloud with no pattern, and a flat band](figures/relationship-types.svg)

### Strength of Relationship

- If the relationship is linear, how **strong** is it? Strong means the points sit close to the line; weak means they are spread far around it. The **correlation coefficient** puts a number on this.

### The Correlation Coefficient

- **Correlation analysis** measures the strength of the *linear* relationship between $x$ and $y$.
- $\rho$ (rho) is the **population** correlation coefficient, and $r$ is the **sample** correlation coefficient, our estimate of $\rho$.
- Features of $\rho$ and $r$:
  - Unit free, and always between $-1$ and $1$.
  - Closer to $-1$: stronger negative linear relationship. Closer to $1$: stronger positive. Closer to $0$: weaker.
  - The **sign** gives the direction, not the strength.
  - A rough scale I use: $|r| \ge 0.8$ strong, $0.3$ to $0.8$ moderate, $0.1$ to $0.3$ weak, below $0.1$ no linear relationship.

$$
r = \frac{S_{xy}}{\sqrt{S_{xx} S_{yy}}}
$$

where

$$
\begin{aligned}
S_{xx} &= \sum (x - \bar{x})^2 = \sum x^2 - n\bar{x}^2 = \sum x^2 - \frac{(\sum x)^2}{n} \\
S_{yy} &= \sum (y - \bar{y})^2 = \sum y^2 - n\bar{y}^2 = \sum y^2 - \frac{(\sum y)^2}{n} \\
S_{xy} &= \sum (x - \bar{x})(y - \bar{y}) = \sum xy - n\bar{x}\bar{y} = \sum xy - \frac{\sum x \sum y}{n}
\end{aligned}
$$

![Five scatter plots with r equal to -1, -0.6, 0, 0.3 and 1](figures/correlation-values.svg)

### Significance Test for Correlation

- $r$ comes from a sample, so it has sampling error. We test whether the linear relationship is real.
- Assumptions: both variables are numerical and random, and together they follow a bivariate normal distribution.

1. **Hypotheses**: $H_0: \rho \le 0$ vs $H_1: \rho > 0$, or $H_0: \rho \ge 0$ vs $H_1: \rho < 0$, or $H_0: \rho = 0$ (no correlation) vs $H_1: \rho \neq 0$ (correlation exists).
2. **Test statistic**, with $n - 2$ degrees of freedom:

$$
T_0 = \frac{r}{\sqrt{\dfrac{1 - r^2}{n - 2}}}
$$

3. **Decision with critical values**: for $H_1: \rho > 0$, reject $H_0$ if $T_0 > t_{\alpha, n-2}$.

   For $H_1: \rho < 0$, reject $H_0$ if $T_0 < -t_{\alpha, n-2}$. For $H_1: \rho \neq 0$, reject $H_0$ if $|T_0| > t_{\alpha/2, n-2}$.

4. **Decision with the p-value**: reject $H_0$ if p-value $< \alpha$, where

<div align="center">

| $H_1$ | p-value |
| --- | --- |
| $\rho > 0$ | $P(T_{n-2} > t_0)$ |
| $\rho < 0$ | $P(T_{n-2} < t_0)$ |
| $\rho \neq 0$ | $2P(T_{n-2} > \lvert t_0 \rvert)$ |

</div>

## 11.2: Determining the Simple Linear Regression Equation

- Regression is for when we want to **predict** $y$ from $x$, or explain how changes in $x$ affect $y$.
- First draw a scatter plot to see if there is a relationship. If there is, many lines could be drawn through the points; the **population regression model** is the true one:

$$
y = \beta_0 + \beta_1 x + \varepsilon
$$

- $\beta_0$ is the population $y$-intercept: the mean of $y$ when $x = 0$. This only means something if $x = 0$ is a possible value in the data.
- $\beta_1$ is the population slope: the average change in $y$ for each one-unit change in $x$.
- $\varepsilon$ is the random error (residual) term. $\beta_0 + \beta_1 x$ is the linear component.

### Estimated Regression Model

- We estimate $\beta_0$ and $\beta_1$ from the sample. To do it we assume **L.I.N.E.**:
  1. **L**inearity: the relationship between $x$ and $y$ is linear.
  2. **I**ndependence of errors.
  3. **N**ormality: for any $x$, the errors are normally distributed.
  4. **E**qual variance: the errors have the same variance for every $x$.
- The estimated regression line (also called the prediction line, the line of best fit, or the least squares line) is

$$
\hat{y} = \hat{\beta}_0 + \hat{\beta}_1 x \qquad (\text{also written } \hat{y} = b_0 + b_1 x)
$$

### Least Squares Criterion

- The **least squares** criterion picks the $\hat{\beta}_0$ and $\hat{\beta}_1$ that minimize the sum of the squared residuals, where a residual $e_i = y_i - \hat{y}_i$ is the vertical distance from a point to the line:

$$
L = \sum_{i=1}^{n} e_i^2 = \sum_{i=1}^{n} \left(y_i - (\hat{\beta}_0 + \hat{\beta}_1 x_i)\right)^2
$$

- Setting both partial derivatives to zero:

$$
\frac{\partial L}{\partial \beta_0} = -2 \sum_{i=1}^{n} \left(y_i - \hat{\beta}_0 - \hat{\beta}_1 x_i\right) = 0
\qquad
\frac{\partial L}{\partial \beta_1} = -2 \sum_{i=1}^{n} \left(y_i - \hat{\beta}_0 - \hat{\beta}_1 x_i\right) x_i = 0
$$

- Simplifying gives the **normal equations**:

$$
n\hat{\beta}_0 + \hat{\beta}_1 \sum x_i = \sum y_i
\qquad
\hat{\beta}_0 \sum x_i + \hat{\beta}_1 \sum x_i^2 = \sum x_i y_i
$$

- Solving them:

$$
\hat{\beta}_1 = \frac{S_{xy}}{S_{xx}} = \frac{\sum xy - n\bar{x}\bar{y}}{\sum x^2 - n\bar{x}^2}
\qquad
\hat{\beta}_0 = \bar{y} - \hat{\beta}_1 \bar{x}
$$

- **Interpretation**: $\hat{\beta}_0$ is the estimated mean of $y$ when $x$ is zero, and $\hat{\beta}_1$ is the estimated change in the mean of $y$ for each one-unit increase in $x$.

### Least Squares Regression Properties

- The residuals of the least squares line sum to zero: $\sum (y - \hat{y}) = 0$.
- The sum of squared residuals, $\text{SSE} = \sum (y - \hat{y})^2$, is the smallest possible for this data.
- The line always passes through $(\bar{x}, \bar{y})$.
- $\hat{\beta}_0$ and $\hat{\beta}_1$ are unbiased estimates of $\beta_0$ and $\beta_1$.
- Only predict **within the range** of the $x$ values in the data (interpolation). Outside that range (extrapolation), the line may no longer describe the relationship.

## 11.3: Explained and Unexplained Variation (Measures of Variation)

For each point, the distance from $\bar{y}$ splits into a part the line explains and a part it doesn't:

![A regression line with one point, showing the total, explained and unexplained deviations from the mean](figures/variation-decomposition.svg)

- **SST** (total sum of squares): how much the $y_i$ vary around $\bar{y}$. $\text{SST} = \sum (y_i - \bar{y})^2 = S_{yy}$.
- **SSR** (regression sum of squares): the *explained* part, due to the relationship between $x$ and $y$. $\text{SSR} = \sum (\hat{y}_i - \bar{y})^2$.
- **SSE** (error sum of squares): the *unexplained* part, due to everything else. $\text{SSE} = \sum (y_i - \hat{y}_i)^2$.

$$
\text{SST} = \text{SSR} + \text{SSE}
$$

$$
\text{SST} = S_{yy}, \qquad \text{SSR} = \hat{\beta}_1 S_{xy} = \frac{S_{xy}^2}{S_{xx}}, \qquad \text{SSE} = S_{yy} - \frac{S_{xy}^2}{S_{xx}}
$$

- The **coefficient of determination** $R^2$ (a measure of goodness of fit) is the share of the variation in $y$ that the variation in $x$ explains:

$$
R^2 = \frac{\text{SSR}}{\text{SST}}, \qquad 0 \le R^2 \le 1
$$

- With a single $x$, $R^2 = r^2$, the square of the correlation coefficient.

### Coefficient of Determination

- $R^2 = 1$: a perfect linear relationship. All the variation in $y$ is explained by $x$.
- $0 < R^2 < 1$: some, but not all, of the variation in $y$ is explained by $x$.
- $R^2 \approx 0$: no linear relationship. None of the variation in $y$ is explained by $x$.

### Estimate of Variance & Standard Error of Estimate

- The variance of the points around the regression line is estimated by the **mean squared error**:

$$
\hat{\sigma}^2 = \text{MSE} = \frac{\text{SSE}}{n - 2}
$$

- Judge it relative to the size of the $y$ values. Its square root is the **standard error of the estimate**, $s_e = \hat{\sigma} = \sqrt{\text{MSE}}$.
- The standard errors of the slope and the intercept:

$$
s_e(\hat{\beta}_1) = \sqrt{\frac{\hat{\sigma}^2}{S_{xx}}}
\qquad
s_e(\hat{\beta}_0) = \sqrt{\hat{\sigma}^2 \left(\frac{1}{n} + \frac{\bar{x}^2}{S_{xx}}\right)}
$$

- A small $s_e$ means the points are close to the line. A small $s_e(\hat{\beta}_1)$ means the slope would not change much from sample to sample.

**ANOVA table** ($k$ is the number of regressors, so $k = 1$ here):

<div align="center">

| Source | df | SS | MS | $F_0$ |
| --- | --- | --- | --- | --- |
| Regression | $k = 1$ | $\text{SSR} = S_{xy}^2 / S_{xx}$ | $\text{MSR} = \text{SSR} / k$ | $\text{MSR} / \text{MSE}$ |
| Error | $n - k - 1 = n - 2$ | $\text{SSE} = \text{SST} - \text{SSR}$ | $\text{MSE} = \text{SSE} / (n - 2)$ | |
| Total | $n - 1$ | $\text{SST} = S_{yy}$ | | |

</div>

## 11.4: Hypothesis Test in Simple linear Regression (t Test)

- Is the model useful at all? If $\beta_1 = 0$, $x$ has no linear effect on $y$.

1. **Hypotheses**: $H_0: \beta_1 = 0$ (no linear relationship) vs $H_1: \beta_1 \neq 0$. One-sided versions: $H_1: \beta_1 < \beta_{1,0}$ (negative) or $H_1: \beta_1 > \beta_{1,0}$ (positive).
2. **Assumptions**: L.I.N.E.
3. **Test statistic**, with $n - 2$ degrees of freedom:

$$
T_0 = \frac{\hat{\beta}_1 - \beta_{1,0}}{s_e(\hat{\beta}_1)} = \frac{\hat{\beta}_1 - \beta_{1,0}}{\sqrt{\hat{\sigma}^2 / S_{xx}}}
$$

4. **Decision with critical values**: for $H_1: \beta_1 > \beta_{1,0}$ reject if $T_0 > t_{\alpha, n-2}$; for $H_1: \beta_1 < \beta_{1,0}$ reject if $T_0 < -t_{\alpha, n-2}$; for $H_1: \beta_1 \neq \beta_{1,0}$ reject if $|T_0| > t_{\alpha/2, n-2}$.
5. **Decision with the p-value**: reject if p-value $< \alpha$, with the p-value from the same table as the correlation test.

![Rejection regions of a t test: upper tail, lower tail, and both tails](figures/rejection-regions.svg)

- The most important test is $H_0: \beta_1 = 0$ vs $H_1: \beta_1 \neq 0$: is there a significant linear relationship between $x$ and $y$? Then $T_0 = \hat{\beta}_1 / s_e(\hat{\beta}_1)$.
- "Estimate the average change in $y$ for a one-unit increase in $x$” means find $\hat{\beta}_1$. "Give a 95% CI for that average change" means build the CI for $\beta_1$ below.

## 11.5: Interval Estimate of the Slope and Intercept

- $\hat{\beta}_1$ is a point estimate, so we expect $\hat{\beta}_1 \neq \beta_1$. A confidence interval says how far off it may be.
- A $(1 - \alpha)100\%$ CI for the **slope**:

$$
\hat{\beta}_1 \pm t_{\alpha/2, n-2} \, s_e(\hat{\beta}_1) = \hat{\beta}_1 \pm t_{\alpha/2, n-2} \frac{s_e}{\sqrt{S_{xx}}}
$$

- A $(1 - \alpha)100\%$ CI for the **intercept**:

$$
\hat{\beta}_0 \pm t_{\alpha/2, n-2} \, s_e(\hat{\beta}_0) = \hat{\beta}_0 \pm t_{\alpha/2, n-2} \sqrt{\hat{\sigma}^2 \left(\frac{1}{n} + \frac{\bar{x}^2}{S_{xx}}\right)}
$$

## 11.5 & 11.6: Confidence Interval and Prediction Interval

- Example: predicting oxygen purity $y$ (%) from the hydrocarbon level $x$ (%). The fitted line is $\hat{y} = 74.2833 + 14.94748x$.
  - The slope is significantly different from zero ($T_0 = 11.35$, p-value $\approx 0$).
  - The model explains 87.7% of the variation in purity ($R^2 = 0.877$).
  - At $x_0 = 1.02$: $\hat{y} = 74.2833 + 14.94748(1.02) = 89.5297$. That is a point estimate: the true purity may be higher or lower.
- Two different goals at a given $x_p$:
  - **Estimate the mean** response: the average $y$ of all units with $x = x_p$ (a **confidence interval**).
  - **Predict one new** response: the $y$ of a single new unit with $x = x_p$ (a **prediction interval**).

- **Confidence interval for the mean of $y$ at $x_p$**:

$$
\hat{y} \pm t_{\alpha/2, n-2} \sqrt{\hat{\sigma}^2 \left(\frac{1}{n} + \frac{(x_p - \bar{x})^2}{S_{xx}}\right)}
$$

- **Prediction interval for one new $y$ at $x_p$**:

$$
\hat{y} \pm t_{\alpha/2, n-2} \sqrt{\hat{\sigma}^2 \left(1 + \frac{1}{n} + \frac{(x_p - \bar{x})^2}{S_{xx}}\right)}
$$

- Both get wider the farther $x_p$ is from $\bar{x}$. The extra $1$ in the prediction interval is the variation of a single unit around its mean, so it is always wider.

![A fitted line with a narrow confidence band and a wider prediction band, both narrowest at the mean of x](figures/confidence-vs-prediction.svg)

## 11.7: Residual Analysis: Assumptions of Regression (L.I.N.E)

- The residual of point $i$ is $e_i = y_i - \hat{y}_i$. We check L.I.N.E. with **residual plots** before trusting the model:
  1. **Residuals vs $x$**: there should be no pattern (checks linearity, independence and equal variance).
  2. **Normal probability plot** (or a histogram) of the residuals: the points should lie close to a straight line. With normal errors, about 95% of the standardized residuals fall in $(-2, 2)$.

![Four residual plots: a curve means not linear, a wave means not independent, a funnel means non-constant variance, and a random band is what we want](figures/residual-patterns.svg)

- A curved pattern: the relationship isn't linear. A wave or a trend over time: the errors aren't independent. A funnel: the variance isn't constant. A shapeless band around zero: all good.