---
status: "published"
---

# Chapter 5: Sequences and Summations

## Table of Contents

- [Chapter 5: Sequences and Summations](#chapter-5-sequences-and-summations)
  - [Table of Contents](#table-of-contents)
  - [Objectives](#objectives)
  - [5.1 Sequences](#51-sequences)
    - [Increasing and decreasing](#increasing-and-decreasing)
    - [Geometric Sequences](#geometric-sequences)
    - [Arithmetic Sequences](#arithmetic-sequences)
  - [5.2 Recurrence Relations](#52-recurrence-relations)
  - [5.3 Summations](#53-summations)
    - [Vocab](#vocab)
    - [Notes](#notes)
  - [5.4 Rules and Closed Forms for Sums](#54-rules-and-closed-forms-for-sums)
    - [Rules](#rules)
    - [Closed forms to know](#closed-forms-to-know)
    - [Infinite geometric series](#infinite-geometric-series)
  - [5.5 Products and Factorials](#55-products-and-factorials)
  - [Key Takeaways](#key-takeaways)

## Objectives

1. Describe a sequence by an explicit formula and by a recurrence relation.
2. Recognise arithmetic and geometric sequences and write their formulas.
3. Read and expand summation notation, pull out terms and change the index.
4. Use the closed forms for the common sums.
5. Use product notation and factorials.

---

## 5.1 Sequences

**sequence**: special function in which domain is a set of consecutive integers

In a sequence, subscripts denote input (aka domain) like $g_k$. A value is called a **term**, and k is **index** of $g_k$.

If function name and indices are understood or not important, you can just list the numbers.

The entire sequence is denoted by $\{g_k\}$.

The first index is usually 0 or 1 but could be any other alternative as well.

**Finite Sequence**: sequence with a finite domain. It has an **initial index** $m$ and a **final index** $n$, where $n \ge m$. Then, $a_m$ is **initial term** and $a_n$ is **final term**.

**Infinite Sequence**: sequence with an infinite domain. Indices go to positive infinity. There is an initial index $m$, and the sequence is defined for all indices $k$ such that $k \ge m$.

A sequence can be specified by an **explicit formula** showing how the value of $a_k$ depends on $k$. For example, $\{d_k\} = 2, 4, 8, 16, \ldots$ can be represented as $d_k = 2^k, \text{for} \ k \ge 1$


### Increasing and decreasing

**Increasing**: For every 2 consecutive indices $k$ and $k + 1$, in the domain, $a_{k} < a_{k+1}$.

**Nondecreasing**: For every 2 consecutive indices $k$ and $k + 1$, in the domain, $a_{k} \le a_{k+1}$.

**An increasing is always nondecreasing.**

**Decreasing**: For every 2 consecutive indices $k$ and $k + 1$, in the domain, $a_{k} > a_{k+1}$.

**Nonincreasing**: For every 2 consecutive indices $k$ and $k + 1$, in the domain, $a_{k} \ge a_{k+1}$.

**A decreasing is always nonincreasing.**

### Geometric Sequences

- a sequence of real numbers where each term after the initial is found by multiplying the previous with a **common ratio**.
- It can be finite or infinite.
- If the starting index is 0, then the explicit formula is $s_{k} = a \cdot r^{k}$, for $k \ge 0$.

### Arithmetic Sequences

- a sequence of real numbers where each term after the initial is found by adding a **common difference** on the previous term.
- It can be finite or infinite.
- If the starting index is 0, then the explicit formula is $t_{n} = t_{0} + dn$, for $n \ge 0$.

## 5.2 Recurrence Relations

A rule that defines a term as a function of the previous terms in the sequence.

- **Arithmetic**: $a_0 = a$ (initial value), and $a_n = a_{n-1} + d$ for $n \ge 1$, where $d$ is the common difference.

- **Geometric**: $a_0 = a$ (initial value), and $a_n = r \cdot a_{n-1}$ for $n \ge 1$, where $r$ is the common ratio.

Fibonacci sequence is also an example of this: $f_0 = 0$, $f_1 = 1$, and $f_n = f_{n-1} + f_{n-2}$ for $n \ge 2$, giving $0, 1, 1, 2, 3, 5, 8, 13, \ldots$ It needs **two** initial values because each term looks two steps back.

A recurrence and an explicit formula can describe the same sequence. $a_0 = 1$, $a_n = 2a_{n-1}$ gives $1, 2, 4, 8, \ldots$, which is $a_n = 2^n$. Finding the explicit formula from the recurrence is called **solving** the recurrence (Chapter 9), and induction (Chapter 6) proves a guessed formula right.

A **dynamical system** is a system that changes over time.
The state is determined by well-defined rules that depend on the past states of the system.
In **discrete time dynamical systems**, the time is divided into discrete time intervals, and the state of the system stays fixed within each interval.

## 5.3 Summations

### Vocab

1. Summation Notation $\displaystyle \sum_{j=s}^t$
2. Index of summation (i, j, k, and l)
3. Lower Limit $s$
4. Upper Limit $t$
5. Expanded Form of the Summation
6. Closed Form for a Sum

### Notes

- Pulling out a final term from a summation is often useful.
- Change of variables in summations is also a technique to know.
- (New Lower Limit → New Upper Limit → Replace variable)

**Example (change of variable).** In $\displaystyle\sum_{k=1}^{n} (k - 1)^2$, let $j = k - 1$. When $k = 1$, $j = 0$; when $k = n$, $j = n - 1$. So the sum is $\displaystyle\sum_{j=0}^{n-1} j^2$.

**Example (pulling out a final term).** $\displaystyle\sum_{k=1}^{n+1} k^2 = \sum_{k=1}^{n} k^2 + (n+1)^2$. This is exactly the step used in induction proofs about sums.

--

**Sum of an arithmetic sequence.** For any integer $n \ge 1$:

$$
\sum_{k=0}^{n-1} (a + kd) = an + \frac{d(n-1)n}{2}
$$

(Each of the $n$ terms has an $a$, and the $d$'s add up to $d\big(0 + 1 + \cdots + (n-1)\big) = d\frac{(n-1)n}{2}$.)

--

**Sum of a geometric sequence.** For any real $r \neq 1$ and any integer $n \ge 1$:

$$
\sum_{k=0}^{n-1} a \cdot r^{k} = \frac{a(r^{n} - 1)}{r - 1}
$$

**Example.** $3 + 6 + 12 + \cdots + 3 \cdot 2^{9}$ has $a = 3$, $r = 2$, $n = 10$ terms, so it equals $\dfrac{3(2^{10} - 1)}{2 - 1} = 3069$.

---

## 5.4 Rules and Closed Forms for Sums

### Rules

For constants $c$ and sequences $\lbrace a_k\rbrace$, $\lbrace b_k\rbrace$:

- **Constant factor**: $\displaystyle\sum_{k=s}^{t} c\,a_k = c \sum_{k=s}^{t} a_k$
- **Sum of sums**: $\displaystyle\sum_{k=s}^{t} (a_k + b_k) = \sum_{k=s}^{t} a_k + \sum_{k=s}^{t} b_k$
- **Splitting the range**: $\displaystyle\sum_{k=s}^{t} a_k = \sum_{k=s}^{m} a_k + \sum_{k=m+1}^{t} a_k$ for $s \le m < t$
- **Constant term**: $\displaystyle\sum_{k=s}^{t} c = c\,(t - s + 1)$, since there are $t - s + 1$ terms.

There is **no** such rule for products: $\sum a_k b_k$ is not $\left(\sum a_k\right)\left(\sum b_k\right)$ in general.

### Closed forms to know

| Sum | Closed form |
| --- | --- |
| $\displaystyle\sum_{k=1}^{n} k$ | $\dfrac{n(n+1)}{2}$ |
| $\displaystyle\sum_{k=1}^{n} k^2$ | $\dfrac{n(n+1)(2n+1)}{6}$ |
| $\displaystyle\sum_{k=1}^{n} k^3$ | $\left(\dfrac{n(n+1)}{2}\right)^2$ |
| $\displaystyle\sum_{k=0}^{n} r^k$, $r \ne 1$ | $\dfrac{r^{n+1} - 1}{r - 1}$ |
| $\displaystyle\sum_{k=0}^{n} 2^k$ | $2^{n+1} - 1$ |

Where $\sum k = n(n+1)/2$ comes from: write the sum forwards and backwards and add the two lines term by term; each column adds to $n + 1$.

$$
\begin{aligned}
S &= 1 + 2 + \cdots + n \\
S &= n + (n-1) + \cdots + 1 \\
2S &= (n+1) + (n+1) + \cdots + (n+1)
\end{aligned}
$$

That is $n$ copies of $n + 1$, so $S = n(n+1)/2$.

**Example.** $\displaystyle\sum_{k=1}^{20} (3k + 2) = 3\sum_{k=1}^{20} k + \sum_{k=1}^{20} 2 = 3 \cdot \frac{20 \cdot 21}{2} + 2 \cdot 20 = 630 + 40 = 670$.

**Example.** $\displaystyle\sum_{k=11}^{20} k^2 = \sum_{k=1}^{20} k^2 - \sum_{k=1}^{10} k^2 = \frac{20 \cdot 21 \cdot 41}{6} - \frac{10 \cdot 11 \cdot 21}{6} = 2870 - 385 = 2485$.

### Infinite geometric series

If $|r| < 1$, the terms shrink fast enough that the sum settles to a finite value:

$$
\sum_{k=0}^{\infty} a r^k = \frac{a}{1 - r}
$$

It comes from the finite formula: $r^{n+1} \to 0$ as $n \to \infty$ when $|r| < 1$. Example: $1 + \frac{1}{2} + \frac{1}{4} + \cdots = \frac{1}{1 - 1/2} = 2$. If $|r| \ge 1$ (and $a \ne 0$) the sum has no finite value.

---

## 5.5 Products and Factorials

- **Product notation** multiplies the terms: $\displaystyle\prod_{k=s}^{t} a_k = a_s \cdot a_{s+1} \cdots a_t$.
- **Factorial**: $n! = \displaystyle\prod_{k=1}^{n} k = 1 \cdot 2 \cdots n$ for $n \ge 1$, and $0! = 1$ by definition (the empty product is 1, just as the empty sum is 0).
- Recursively: $0! = 1$ and $n! = n \cdot (n-1)!$.
- Factorials grow faster than any $b^n$: $10! = 3{,}628{,}800$ while $2^{10} = 1024$. They count orderings (Chapter 7).
- Like sums, products can be re-indexed and split: $\displaystyle\prod_{k=1}^{n+1} a_k = \left(\prod_{k=1}^{n} a_k\right) a_{n+1}$.

---

## Key Takeaways

- A sequence is a function on consecutive integers; it can be given by an explicit formula or by a recurrence with initial values.
- Arithmetic: add $d$ each step, $a_n = a_0 + dn$. Geometric: multiply by $r$, $a_n = a_0 r^n$.
- Sums can be scaled, added, split and re-indexed; products of sums cannot be split.
- Know $\sum k = n(n+1)/2$, $\sum k^2 = n(n+1)(2n+1)/6$, and the geometric sum $\frac{a(r^n - 1)}{r - 1}$ for $n$ terms.
- $n! = n(n-1)!$ with $0! = 1$.
