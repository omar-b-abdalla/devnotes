---
status: "published"
---

# Chapter 10: Neural Networks and How to Train Them

## Table of Contents

- [Chapter 10: Neural Networks and How to Train Them](#chapter-10-neural-networks-and-how-to-train-them)
  - [Table of Contents](#table-of-contents)
  - [Objectives](#objectives)
  - [10.1 Why Learn the Features](#101-why-learn-the-features)
  - [10.2 The Perceptron](#102-the-perceptron)
    - [Worked Example: AND and OR](#worked-example-and-and-or)
    - [Why One Neuron Can't Do XOR](#why-one-neuron-cant-do-xor)
  - [10.3 Activation Functions](#103-activation-functions)
  - [10.4 Feedforward Networks](#104-feedforward-networks)
  - [10.5 Calculus Toolkit](#105-calculus-toolkit)
  - [10.6 Gradient Descent](#106-gradient-descent)
    - [One Dimension: The Step-Size Rule](#one-dimension-the-step-size-rule)
    - [Many Dimensions: Curvature and Zig-Zags](#many-dimensions-curvature-and-zig-zags)
  - [10.7 Backpropagation](#107-backpropagation)
  - [10.8 Stochastic Gradient Descent](#108-stochastic-gradient-descent)
  - [10.9 Outputs and Losses](#109-outputs-and-losses)
    - [Softmax](#softmax)
    - [Proper Scoring Rules and the Log Loss](#proper-scoring-rules-and-the-log-loss)
  - [10.10 Momentum and Adam](#1010-momentum-and-adam)
  - [10.11 Convolutional Networks](#1011-convolutional-networks)
  - [10.12 A Short History](#1012-a-short-history)
  - [Key Takeaways](#key-takeaways)

## Objectives

1. Explain why RL needs features that are learned rather than hand-made.
2. Compute with perceptrons, and prove that a single neuron can't represent XOR.
3. Explain why activations must be nonlinear, and count a network's parameters.
4. Use gradients, Hessians and Taylor expansions to pick a gradient-descent step size.
5. Explain mini-batch SGD, softmax outputs, the log loss and Adam.
6. Explain how convolutional networks build in shift equivariance.

---

## 10.1 Why Learn the Features

- Linear function approximation (Chapter 9) needs hand-designed features $x(s)$.
- **The catch**: to know which features matter for a game, you already have to understand how to play it. An agent can never be better than the features a person chose for it.
- **Wish**: learn the features from data while learning the values. A **neural network** does this: its hidden layers compute features, and its last layer combines them linearly.
- For the next sections, treat this as plain machine learning (inputs → outputs, minimize a loss). Chapter 11 brings it back to RL.

---

## 10.2 The Perceptron

- A **perceptron** (artificial neuron) maps inputs $x = (x_1, \dots, x_n)$ to one output:

$$
\text{output} = \sigma\big(w_1x_1 + \cdots + w_nx_n + b\big) = \sigma(w^\top x + b).
$$

- **Symbols**: $w$ = **weights**, $b$ = **bias**, both learned; $\sigma : \mathbb{R}\to\mathbb{R}$ = **activation function**.
- The original choice was the **step function** $\sigma(z) = \mathbb{1}[z > 0]$ (output 1 if $z > 0$, else 0).
- Geometrically, the neuron fires on one side of the hyperplane $w^\top x + b = 0$. A single neuron is a **linear classifier**.

### Worked Example: AND and OR

Inputs $x_1, x_2 \in \{0, 1\}$, step activation, $w = (1, 1)$.

- **AND** with $b = -1.5$: $z = x_1 + x_2 - 1.5$ is positive only when both inputs are 1.
- **OR** with $b = -0.5$: $z$ is positive when at least one input is 1.
- **NAND** with $w = (-1,-1)$, $b = 1.5$: the negation of AND.

### Why One Neuron Can't Do XOR

XOR outputs 1 exactly when the inputs differ. Suppose weights $w_1, w_2, b$ worked. Then:

1. $(0,0) \mapsto 0$: $\ b \le 0$.
2. $(1,0) \mapsto 1$: $\ w_1 + b > 0$.
3. $(0,1) \mapsto 1$: $\ w_2 + b > 0$.
4. $(1,1) \mapsto 0$: $\ w_1 + w_2 + b \le 0$.

Add (2) and (3): $w_1 + w_2 + 2b > 0$, so $w_1 + w_2 + b > -b \ge 0$ by (1). That contradicts (4). $\blacksquare$

- Geometrically: no single line separates $\{(1,0),(0,1)\}$ from $\{(0,0),(1,1)\}$.
- **Two layers fix it**: $\text{XOR}(x_1, x_2) = \text{AND}\big(\text{OR}(x_1,x_2),\ \text{NAND}(x_1,x_2)\big)$. The hidden neurons compute new features in which the problem becomes linearly separable. That is exactly what we want networks to do.

![The four XOR points on a square with a line that fails to separate them, and a small network of OR, NAND and AND](figures/xor-and-network.svg)

*Left: the dashed line is one failed attempt. Right: OR and NAND are the two hidden features, and AND combines them.*

---

## 10.3 Activation Functions

- The step function has zero derivative almost everywhere, so gradients can't train it. Smooth or piecewise-linear choices are used instead:
  - **Sigmoid**: $\sigma(z) = \dfrac{1}{1 + e^{-z}}$, a smooth step from 0 to 1. Derivative $\sigma'(z) = \sigma(z)\big(1 - \sigma(z)\big)$, at most $1/4$.
  - **ReLU**: $\sigma(z) = \max(z, 0)$. Cheap, and its derivative is 1 for $z > 0$, so gradients don't shrink through many layers. The modern default.
  - **tanh**: $\tanh(z)$, a sigmoid rescaled to $(-1, 1)$.
- **Why the activation must be nonlinear**: if $\sigma(z) = z$, then two layers give $W_2(W_1x + b_1) + b_2 = (W_2W_1)x + (W_2b_1 + b_2)$, which is again a single linear map. Any depth of linear layers collapses to one layer and can't compute XOR.

---

## 10.4 Feedforward Networks

- A **feedforward network** with $L$ layers computes, starting from $h^{(0)} = x$,

$$
h^{(\ell)} = \sigma\big(W^{(\ell)}h^{(\ell-1)} + b^{(\ell)}\big), \quad \ell = 1, \dots, L-1, \qquad \text{output} = W^{(L)}h^{(L-1)} + b^{(L)}.
$$

- **Symbols**: $W^{(\ell)}$ is a matrix of shape (units in layer $\ell$) × (units in layer $\ell-1$); $b^{(\ell)}$ is a vector; $\sigma$ is applied entrywise; $h^{(\ell)}$ are the **hidden features**. The last layer is often linear (no $\sigma$), so it can output any real number, such as a value estimate.
- **Forward pass** = computing the output layer by layer.
- **Counting parameters**, e.g. a network 4 → 8 → 8 → 2:
  - layer 1: $4\cdot 8$ weights + 8 biases = 40;
  - layer 2: $8\cdot 8 + 8$ = 72;
  - layer 3: $8\cdot 2 + 2$ = 18;
  - total **130**.
- **Why depth helps**: recognition is naturally compositional. Edges combine into parts (eyes, wheels), parts into objects (faces, cars). Each layer builds features out of the previous layer's features.

---

## 10.5 Calculus Toolkit

Training means minimizing a loss $f(\theta)$ over millions of parameters. These are the tools.

- **Partial derivative** $\frac{\partial f}{\partial \theta_i}$: the rate of change of $f$ when only $\theta_i$ moves.
- **Gradient** $\nabla f(\theta) = \big(\frac{\partial f}{\partial \theta_1}, \dots, \frac{\partial f}{\partial \theta_d}\big)$: the vector of all partial derivatives.
- **First-order Taylor approximation**: for a small step $\Delta$,

$$
f(\theta + \Delta) \approx f(\theta) + \nabla f(\theta)^\top\Delta.
$$

- **Steepest direction**: among steps of fixed length $\|\Delta\|_2 = \epsilon$, the change $\nabla f^\top\Delta$ is largest when $\Delta$ points along $\nabla f$ (Cauchy–Schwarz: $\nabla f^\top\Delta \le \|\nabla f\|\,\|\Delta\|$, with equality when they are parallel). So $+\nabla f$ is the direction of steepest **ascent** and $-\nabla f$ of steepest **descent**. ("Steepest" depends on how the step length is measured. This is for the usual Euclidean length; with another norm the steepest direction changes.)
- **Hessian** $H(\theta)$: the matrix of second derivatives, $H_{ij} = \frac{\partial^2 f}{\partial\theta_i\partial\theta_j}$. It is symmetric and describes **curvature**:

$$
f(\theta + \Delta) \approx f(\theta) + \nabla f(\theta)^\top\Delta + \tfrac12\Delta^\top H(\theta)\Delta.
$$

- **Convexity**: $f$ is convex (bowl-shaped) if $H$ is positive semidefinite everywhere (all eigenvalues $\ge 0$). For convex $f$, any point with zero gradient is a global minimum.
- **Eigenvalues of $H$** give the curvature along its eigenvector directions: a large eigenvalue means a steep, narrow valley in that direction.
- **Chain rule**: if $f(\theta) = g(u(\theta))$ then $\nabla f = \big(\frac{\partial u}{\partial\theta}\big)^\top\nabla g(u)$. Networks are long compositions, so this is how all their gradients are computed.

---

## 10.6 Gradient Descent

**Gradient descent (GD)**: repeat

$$
\theta_{t+1} = \theta_t - \eta\,\nabla f(\theta_t),
$$

with step size (learning rate) $\eta > 0$.

### One Dimension: The Step-Size Rule

- Take $f(x) = \frac{L}{2}x^2$ with curvature $L > 0$, so $f'(x) = Lx$ and the minimum is at 0.
- GD gives $x_{t+1} = x_t - \eta Lx_t = (1 - \eta L)\,x_t$, so $x_t = (1-\eta L)^t x_0$.
- **Converges iff** $|1 - \eta L| < 1$, i.e. $0 < \eta < 2/L$.
  - $\eta = 1/L$: lands exactly on the minimum in one step.
  - $\eta < 1/L$: creeps toward 0 from one side.
  - $1/L < \eta < 2/L$: overshoots and oscillates, but shrinks.
  - $\eta > 2/L$: oscillates and **blows up**.
- **Example**: $f(x) = \frac12(x - 3)^2$ ($L = 1$), $\eta = 0.5$. Then $x_{t+1} - 3 = 0.5(x_t - 3)$, so the distance halves and $f$ drops by a factor $1/4$ per step. This geometric decrease is called a **linear rate** in optimization, even though it is exponential in $t$.

### Many Dimensions: Curvature and Zig-Zags

- Take $f(x, y) = \frac12(x^2 + 10y^2)$. The Hessian is diagonal with eigenvalues 1 and 10.
- GD acts separately on each coordinate: $x_{t+1} = (1 - \eta)x_t$, $y_{t+1} = (1 - 10\eta)y_t$.
  - Stability needs $\eta < 2/10 = 0.2$: **the largest curvature limits the step size.**
  - With $\eta = 0.1$, $y$ is solved in one step but $x$ shrinks only by $0.9$ per step: **the smallest curvature sets the speed.**
- The ratio $\kappa = \lambda_{\max}/\lambda_{\min}$ (**condition number**) measures how hard the problem is. Large $\kappa$ means long, narrow valleys.
- **Zig-zag**: the gradient is perpendicular to the contour lines, so on stretched ellipses it doesn't point at the minimum. GD bounces across the valley while slowly moving along it. On circular contours ($\kappa = 1$) it goes straight to the minimum. Newton's method (using $H^{-1}$) effectively turns ellipses into circles, but it is too expensive for large networks.
- **Non-convex losses** (all real networks) can have many local minima and saddle points. Where you start matters, and a good local minimum is usually good enough.
- **Rule of thumb**: if the loss decreases steadily but slowly, increase $\eta$; if it oscillates or explodes, decrease it; or decay $\eta$ over time.

![Gradient descent paths on stretched elliptical contours and on circular contours](figures/gd-zigzag.svg)

*Both start from the same point. Left is $f = \tfrac12(x^2 + 10y^2)$ with $\eta = 0.18$, just under the limit $0.2$. Right is $f = \tfrac12(x^2 + y^2)$ with $\eta = 0.5$.*

---

## 10.7 Backpropagation

- We need $\nabla_\theta f$ for every weight. Computing each partial derivative separately would cost one forward pass per parameter.
- **Backpropagation** applies the chain rule from the output backwards. It reuses intermediate results so that **all** gradients cost about as much as one or two forward passes.
- Libraries such as PyTorch and JAX do this automatically ("autograd").

---

## 10.8 Stochastic Gradient Descent

- A typical loss is an average over $n$ training examples: $f(\theta) = \frac1n\sum_{i=1}^n\ell_i(\theta)$. One full gradient costs $n$ example-gradients. Too expensive when $n$ is in the millions.
- **Idea**: estimate the average from a sample.
  - Pick one index $\hat i$ uniformly at random: $\mathbb{E}[\nabla\ell_{\hat i}(\theta)] = \nabla f(\theta)$, so the estimate is **unbiased**.
  - Average a **mini-batch** $B$ of $b$ random indices: still unbiased, with variance divided by $b$. (If each gradient is bounded by $M$ in size, the variance is at most $M^2/b$.)
- **SGD with mini-batches**:

$$
\theta_{t+1} = \theta_t - \alpha_t\,\frac1b\sum_{i\in B_t}\nabla\ell_i(\theta_t).
$$

- **Same move as TD**: replace an expensive expectation with a cheap sample. Policy evaluation → TD is the RL version of GD → SGD.
- **Noise doesn't vanish at the optimum**: the stochastic gradient is not zero there, so a constant step keeps bouncing around. Hence **decaying** step sizes; in practice a short warm-up, then constant, then decay.
- **Batch size**: larger batches mean less noise but more compute per step. Use the largest batch the hardware handles efficiently.

---

## 10.9 Outputs and Losses

### Softmax

- For classification into $K$ classes, the network outputs a vector of real **logits** $z \in \mathbb{R}^K$. Turn them into probabilities with the **softmax**:

$$
\mathrm{softmax}(z)_i = \frac{e^{z_i}}{\sum_{j=1}^K e^{z_j}}.
$$

- Outputs are positive and sum to 1. The largest logit gets the largest probability (a "soft" argmax). Every output depends on **all** logits.
- **Shift invariance**: adding the same constant $c$ to every logit changes nothing, since $e^c$ cancels. (Libraries subtract $\max_j z_j$ for numerical stability.)
- The true label is written **one-hot**: a vector with 1 at the correct class and 0 elsewhere.

### Proper Scoring Rules and the Log Loss

- **Question**: which loss makes the network report its honest probabilities?
- A **scoring rule** gives a reward $S(q, y)$ for reporting distribution $q$ when outcome $y$ happens. It is **proper** if, when outcomes really follow $p$, reporting $q = p$ maximizes the expected score.
- **The linear score is not proper.** Take $S(q, y) = q_y$ (score = probability assigned to what happened). Two outcomes, true belief $p = (0.7, 0.3)$:
  - Report the truth: $\ 0.7\cdot 0.7 + 0.3\cdot 0.3 = 0.58$.
  - Report $(1, 0)$: $\ 0.7\cdot 1 + 0.3\cdot 0 = 0.70$. **Exaggerating pays.**
- **The log score is proper.** $S(q, y) = \log q_y$. Expected score $\sum_y p_y\log q_y$ is maximized at $q = p$ (Gibbs' inequality). Check with the same belief:
  - truth $(0.7, 0.3)$: $\ 0.7\ln 0.7 + 0.3\ln 0.3 \approx -0.611$;
  - exaggerated $(0.9, 0.1)$: $\ 0.7\ln 0.9 + 0.3\ln 0.1 \approx -0.765$. Worse.
- The **log loss** (cross-entropy) is $-\log q_y$, the negative log score. With softmax outputs it is the standard classification loss.
- **Watch out**: assigning $q_y = 0$ to an outcome that can happen gives infinite loss.
- Not every common loss is proper: the hinge loss (SVMs) isn't, and gives no calibrated confidence. The squared (Brier) score is proper.

---

## 10.10 Momentum and Adam

- **Noise is the enemy**: most training tricks reduce the variance of the update or adapt the step size per parameter.
- **Momentum**: keep a running average of gradients,

$$
m_t = \beta\,m_{t-1} + (1-\beta)\,g_t, \qquad \theta_{t+1} = \theta_t - \alpha\,m_t,
$$

  where $g_t$ is the current stochastic gradient. It is an **exponential moving average** with a memory of roughly $1/(1-\beta)$ steps (10 steps for $\beta = 0.9$). It damps zig-zags across a valley and builds speed along it. *Theory note*: proven speedups from momentum need exact gradients; with noisy gradients the worst-case theory shows no gain, yet it helps in practice.
- **Bias correction**: with $m_0 = 0$ the weights sum to $1 - \beta^t$, so early averages are biased toward 0. Use $\hat m_t = m_t/(1 - \beta^t)$. This matters only in the first few steps.
- **Adam** (Kingma & Ba, 2015) = momentum + a per-coordinate step size:

$$
\begin{aligned}
m_t &= \beta_1 m_{t-1} + (1-\beta_1)\,g_t, & \hat m_t &= m_t/(1-\beta_1^t),\\
s_t &= \beta_2 s_{t-1} + (1-\beta_2)\,g_t^2, & \hat s_t &= s_t/(1-\beta_2^t),\\
\theta_{t+1} &= \theta_t - \alpha\,\frac{\hat m_t}{\sqrt{\hat s_t} + \epsilon}. & &
\end{aligned}
$$

  - $g_t^2$ and the division are **entrywise**: each weight gets its own effective step, small where its gradients are large or noisy.
  - Typical defaults: $\beta_1 = 0.9$, $\beta_2 = 0.999$, $\epsilon = 10^{-8}$.
  - This is not layer normalization: layer norm rescales activations in the forward pass; Adam rescales updates.

---

## 10.11 Convolutional Networks

- **Prior knowledge as architecture**: a shifted "3" is still a 3. Instead of hoping a network learns this, build it in.
- **Convolution**: slide one small filter (e.g. $3\times 3$ weights) across the image, computing a weighted sum at every position. The **same weights** are reused everywhere (weight sharing).
- **Equivariance**: shifting the input shifts the output map the same way, $f(\text{shift}(x)) = \text{shift}(f(x))$ (ignoring borders). A fully connected layer has no such property.
- **Invariance**: $f(\text{shift}(x)) = f(x)$. **Max pooling** (taking the max over small windows) gives approximate local invariance. Pooling over the whole image would throw away where things are, which is too much.
- **Parameter savings**: mapping a $28\times 28$ image to a $28\times 28$ feature map costs $784^2 \approx 615{,}000$ weights fully connected, but only $9 + 1 = 10$ for one $3\times 3$ convolution filter.
- Handwritten-digit recognition (MNIST: 60,000 training images of $28\times 28$ pixels) reached about 99% accuracy with convolutional networks by the late 1990s.

---

## 10.12 A Short History

- **1958**: Rosenblatt's perceptron, a trainable linear threshold unit.
- **1969**: Minsky and Papert analyse the limits of single-layer perceptrons (XOR among them). Interest in neural networks fades.
- **1986**: Rumelhart, Hinton and Williams popularize backpropagation for multi-layer networks.
- **1998**: LeCun and colleagues' convolutional network (LeNet) reads handwritten digits.
- **2012**: AlexNet wins the ImageNet competition by a wide margin, using GPUs. Deep learning takes off. Networks needed enough **data**, **size** and **compute** to beat other methods, and all three only came together around then.
- **2013–2015**: deep networks meet RL in DQN (Chapter 11).

---

## Key Takeaways

- Networks **learn features**: hidden layers compute features, the last layer combines them linearly.
- One neuron is a linear classifier and **can't do XOR**; two layers can. Activations must be **nonlinear**, or depth collapses.
- GD on curvature $L$ needs $\eta < 2/L$. In many dimensions the **largest** eigenvalue limits the step and the **smallest** sets the speed; a large condition number means zig-zags.
- **SGD**: unbiased mini-batch gradients, variance $\propto 1/b$, decaying steps. It is the same idea as TD.
- **Softmax + log loss**: the log score is **proper**, so it rewards honest probabilities.
- **Adam** = momentum + bias correction + per-coordinate scaling.
- **CNNs** build in shift equivariance through weight sharing, and approximate invariance through pooling.
