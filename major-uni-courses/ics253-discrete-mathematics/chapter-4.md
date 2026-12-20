---
status: "published"
---

# Chapter 4: Functions

## Table of Contents

- [Chapter 4: Functions](#chapter-4-functions)
  - [Table of Contents](#table-of-contents)
  - [Objectives](#objectives)
  - [4.1 Definition of Functions](#41-definition-of-functions)
    - [Equal functions](#equal-functions)
  - [4.2 Floor and Ceiling Functions](#42-floor-and-ceiling-functions)
  - [4.3 Properties of Functions](#43-properties-of-functions)
    - [One-to-one](#one-to-one)
    - [Onto](#onto)
    - [Bijections](#bijections)
  - [4.4 The Inverse of a Function](#44-the-inverse-of-a-function)
  - [4.5 Composition of Functions](#45-composition-of-functions)
  - [4.6 Logarithms and Exponents](#46-logarithms-and-exponents)
  - [Key Takeaways](#key-takeaways)

## Objectives

1. State the definition of a function and find its domain, codomain and range.
2. Evaluate floor and ceiling.
3. Decide whether a function is one-to-one, onto or a bijection, and prove it.
4. Find the inverse of a bijection and compose functions.
5. Use the rules of logarithms and exponents.

---

## 4.1 Definition of Functions

- A **function** $f$ from a set $X$ to a set $Y$, written $f : X \to Y$, assigns to **each** element of $X$ **exactly one** element of $Y$.
- $X$ is the **domain**, $Y$ is the **codomain**.
- If $f(x) = y$, then $y$ is the **image** of $x$, and $x$ is a **preimage** of $y$.
- The **range** of $f$ is the set of images actually reached: $\lbrace y \in Y : f(x) = y \text{ for some } x \in X\rbrace$. The range is a subset of the codomain, and can be smaller.
- Two things can break a function:
  - some $x \in X$ has no image (not defined everywhere), or
  - some $x$ has two images (not well defined).
- An **arrow diagram** draws $X$ and $Y$ side by side with an arrow from each $x$ to $f(x)$. It is a function when every element of $X$ has exactly one arrow leaving it.

**Examples.**
- $f : \mathbb{Z} \to \mathbb{Z}$, $f(x) = x^2$. Domain and codomain $\mathbb{Z}$; range $\lbrace 0, 1, 4, 9, \ldots\rbrace$.
- $h : \mathbb{Z} \to \mathbb{Z}$, $h(n) = n \bmod 5$ (the remainder when $n$ is divided by 5). Range $\lbrace 0, 1, 2, 3, 4\rbrace$, much smaller than the codomain.
- $g(x) = 1/x$ is **not** a function from $\mathbb{R}$ to $\mathbb{R}$: $g(0)$ is undefined. It is a function from $\mathbb{R} - \lbrace 0\rbrace$ to $\mathbb{R}$.

### Equal functions

$f$ and $g$ are **equal** if they have the same domain, the same codomain, and $f(x) = g(x)$ for every $x$ in the domain. So $f(x) = x^2$ on $\mathbb{Z}$ and $g(x) = |x|^2$ on $\mathbb{Z}$ are equal, even though the formulas look different.

---

## 4.2 Floor and Ceiling Functions

- **Floor**: $\lfloor x \rfloor$ is the largest integer $\le x$. It rounds down.
- **Ceiling**: $\lceil x \rceil$ is the smallest integer $\ge x$. It rounds up.
- Both are functions from $\mathbb{R}$ to $\mathbb{Z}$.

| $x$ | $2.7$ | $-1.2$ | $3$ | $-0.5$ |
| --- | --- | --- | --- | --- |
| $\lfloor x \rfloor$ | $2$ | $-2$ | $3$ | $-1$ |
| $\lceil x \rceil$ | $3$ | $-1$ | $3$ | $0$ |

Useful facts, for real $x$ and integer $n$:
- $\lfloor x \rfloor = n \iff n \le x < n + 1$, and $\lceil x \rceil = n \iff n - 1 < x \le n$.
- $\lfloor x + n \rfloor = \lfloor x \rfloor + n$ and $\lceil x + n \rceil = \lceil x \rceil + n$.
- $\lfloor -x \rfloor = -\lceil x \rceil$.
- Where they come up: $n$ items in boxes of 12 need $\lceil n / 12 \rceil$ boxes; integer division $n \text{ div } d = \lfloor n / d \rfloor$.

---

## 4.3 Properties of Functions

![Three arrow diagrams: a one-to-one function that is not onto, an onto function that is not one-to-one, and a bijection](figures/function-types.svg)

### One-to-one

- $f : X \to Y$ is **one-to-one** (**injective**) if different inputs give different outputs:

$$
\forall x_1, x_2 \in X\,\big(x_1 \ne x_2 \to f(x_1) \ne f(x_2)\big)
$$

- Same statement by contrapositive, which is how it is usually proved: if $f(x_1) = f(x_2)$, then $x_1 = x_2$.
- In an arrow diagram: no element of $Y$ has two arrows coming in.

**Prove one-to-one.** $f : \mathbb{R} \to \mathbb{R}$, $f(x) = 3x + 7$. Suppose $f(x_1) = f(x_2)$. Then $3x_1 + 7 = 3x_2 + 7$, so $x_1 = x_2$. $\blacksquare$

**Disprove one-to-one.** $f : \mathbb{Z} \to \mathbb{Z}$, $f(x) = x^2$: $f(-2) = f(2) = 4$ with $-2 \ne 2$.

### Onto

- $f : X \to Y$ is **onto** (**surjective**) if every element of $Y$ is the image of something:

$$
\forall y \in Y\ \exists x \in X\ \big(f(x) = y\big)
$$

- Equivalently: the range equals the codomain.
- In an arrow diagram: every element of $Y$ has at least one arrow coming in.

**Prove onto.** $f : \mathbb{R} \to \mathbb{R}$, $f(x) = 3x + 7$. Take any $y \in \mathbb{R}$ and let $x = (y - 7)/3$, which is a real number. Then $f(x) = 3 \cdot \frac{y - 7}{3} + 7 = y$. $\blacksquare$

**Disprove onto.** The same formula $f(x) = 3x + 7$ as a function $\mathbb{Z} \to \mathbb{Z}$ is not onto: $y = 0$ would need $x = -7/3 \notin \mathbb{Z}$. The domain and codomain matter, not just the formula.

### Bijections

- A **bijection** (**one-to-one correspondence**) is a function that is both one-to-one and onto.
- Every element of $Y$ has **exactly one** arrow coming in, so $X$ and $Y$ are paired off perfectly.
- For finite sets, a bijection $X \to Y$ exists only if $|X| = |Y|$. For a function between two finite sets of the same size, one-to-one and onto are the same thing.

---

## 4.4 The Inverse of a Function

- If $f : X \to Y$ is a bijection, its **inverse** $f^{-1} : Y \to X$ sends each $y$ back to the unique $x$ with $f(x) = y$:

$$
f^{-1}(y) = x \iff f(x) = y
$$

- Only bijections have inverses. If $f$ is not one-to-one, some $y$ would go back to two $x$'s; if it is not onto, some $y$ would go back to nothing.
- To find it: write $y = f(x)$ and solve for $x$.

**Example.** $f(x) = 3x + 7$ on $\mathbb{R}$ is a bijection. From $y = 3x + 7$: $x = (y - 7)/3$, so $f^{-1}(y) = \frac{y - 7}{3}$.

Note: $f^{-1}(y)$ is not $1/f(y)$.

---

## 4.5 Composition of Functions

- For $f : X \to Y$ and $g : Y \to Z$, the **composition** $g \circ f : X \to Z$ is

$$
(g \circ f)(x) = g\big(f(x)\big)
$$

  Apply $f$ first, then $g$. The codomain of $f$ must be the domain of $g$.
- Order matters: in general $g \circ f \ne f \circ g$.

**Example.** $f(x) = x + 1$ and $g(x) = x^2$ on $\mathbb{Z}$:
- $(g \circ f)(x) = (x + 1)^2$
- $(f \circ g)(x) = x^2 + 1$
- At $x = 2$: $9$ and $5$.

Facts:
- If $f$ and $g$ are both one-to-one, so is $g \circ f$. If both are onto, so is $g \circ f$. So a composition of bijections is a bijection.
- For a bijection $f$: $f^{-1} \circ f$ is the **identity function** on $X$ ($x \mapsto x$), and $f \circ f^{-1}$ is the identity on $Y$.

---

## 4.6 Logarithms and Exponents

- For $b > 0$, $b \ne 1$: the **exponential function** $x \mapsto b^x$ is a bijection from $\mathbb{R}$ to $\mathbb{R}^{+}$, and its inverse is the **logarithm** base $b$:

$$
\log_b y = x \iff b^x = y
$$

- In computer science the base is usually 2: $\log_2 1024 = 10$.

Rules, for $b, c > 0$ with $b, c \ne 1$, and $x, y > 0$:

| Exponents | Logarithms |
| --- | --- |
| $b^{x} b^{y} = b^{x+y}$ | $\log_b (xy) = \log_b x + \log_b y$ |
| $b^{x} / b^{y} = b^{x-y}$ | $\log_b (x/y) = \log_b x - \log_b y$ |
| $(b^{x})^{y} = b^{xy}$ | $\log_b (x^{y}) = y \log_b x$ |
| $b^{0} = 1$ | $\log_b 1 = 0$ |
| | Change of base: $\log_c x = \dfrac{\log_b x}{\log_b c}$ |

Why it matters: halving a list of $n$ items until one is left takes about $\log_2 n$ steps. Binary search on a million items takes about 20 steps, since $2^{20} \approx 10^6$.

---

## Key Takeaways

- A function gives every element of its domain exactly one image. The range can be smaller than the codomain.
- One-to-one: equal outputs force equal inputs. Onto: every element of the codomain is hit. Bijection: both.
- Whether a formula is one-to-one or onto depends on the domain and codomain, not only on the formula.
- Only bijections have inverses; find one by solving $y = f(x)$ for $x$.
- $(g \circ f)(x) = g(f(x))$: apply $f$ first.
- $\log_b$ is the inverse of $b^x$; logs turn products into sums.
