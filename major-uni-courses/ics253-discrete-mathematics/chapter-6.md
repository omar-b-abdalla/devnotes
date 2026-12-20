---
status: "published"
---

# Chapter 6: Induction and Recursion

## Table of Contents

- [Chapter 6: Induction and Recursion](#chapter-6-induction-and-recursion)
  - [Table of Contents](#table-of-contents)
  - [Objectives](#objectives)
  - [6.1: Mathematical Induction](#61-mathematical-induction)
    - [Components of an Inductive Proof](#components-of-an-inductive-proof)
    - [The Idea](#the-idea)
  - [6.2: More Inductive Proofs](#62-more-inductive-proofs)
  - [6.3 Strong Induction and Well-ordering](#63-strong-induction-and-well-ordering)
    - [Strong Induction](#strong-induction)
      - [Example](#example)
      - [The Principle](#the-principle)
    - [Well-Ordering](#well-ordering)
      - [The Principle](#the-principle-1)
  - [6.4: Recursive Definitions](#64-recursive-definitions)
    - [Recursively Defined Sets](#recursively-defined-sets)
    - [Example](#example-1)
    - [Binary String](#binary-string)
    - [Recursive Definition of Length of Binary String](#recursive-definition-of-length-of-binary-string)
    - [Recursive Definition for the Set of Perfect Binary Trees](#recursive-definition-for-the-set-of-perfect-binary-trees)
  - [6.5 Structural Induction](#65-structural-induction)
  - [6.6 Recursive Algorithms](#66-recursive-algorithms)
  - [Key Takeaways](#key-takeaways)

## Objectives

1. Write a proof by induction with a clear base case, inductive hypothesis and inductive step.
2. Use strong induction when a step needs more than the previous case.
3. Use the well-ordering principle.
4. Give recursive definitions of sequences, functions and sets.
5. Prove facts about recursively defined sets by structural induction.
6. Read a recursive algorithm and prove it correct by induction.

## 6.1: Mathematical Induction

A proof technique that is useful for proving statements about elements in a sequence.

### Components of an Inductive Proof

- **Base case**: show the statement is true for the first value.
- **Inductive step**: show that *if* it is true for $k$, then it is also true for $k + 1$.
- Think of dominoes: the base case knocks over the first one, and the inductive step makes sure every domino knocks over the next.

### The Idea

If the base case and inductive step are true, then the theorem holds for all positive integers.

Let $S(n)$ be a statement about a positive integer $n$. If

1. $S(1)$ is true (base case), and
2. for every positive integer $k$, $S(k)$ implies $S(k + 1)$ (inductive step),

then $S(n)$ is true for every positive integer $n$.

The inductive step implies that it holds till infinity. Supposing that S(k) as true is called the **inductive hypothesis**.

The base case is not necessarily 1 and could be different.

## 6.2: More Inductive Proofs

Induction is well-suited to prove facts about sequences defined by recurrence relations.

**Example.** Let $g_0 = 1$ and $g_n = 3 g_{n-1} + 2n$ for $n \ge 1$. Then for every $n \ge 0$:

$$
g_n = \frac{5}{2} \cdot 3^{n} - n - \frac{3}{2}
$$

*Proof* (by induction on $n$).

- **Base case** ($n = 0$): $\frac{5}{2} \cdot 3^{0} - 0 - \frac{3}{2} = 1 = g_0$. ✓
- **Inductive step**: assume $g_k = \frac{5}{2} \cdot 3^{k} - k - \frac{3}{2}$ for some $k \ge 0$. We show the formula for $k + 1$:

$$
\begin{aligned}
g_{k+1} &= 3 g_k + 2(k+1) && \text{by definition} \\
&= 3\left(\frac{5}{2} \cdot 3^{k} - k - \frac{3}{2}\right) + 2k + 2 && \text{by the inductive hypothesis} \\
&= \frac{5}{2} \cdot 3^{k+1} - k - \frac{5}{2} \\
&= \frac{5}{2} \cdot 3^{k+1} - (k+1) - \frac{3}{2} && \text{by algebra}
\end{aligned}
$$

So the formula holds for $k + 1$. $\blacksquare$

Other use cases:

- Sums of arithmetic and geometric sequences
- Set Operations

## 6.3 Strong Induction and Well-ordering

In strong induction, we assume that the fact to be proven holds for all values less than or equal to $k$ not just equal.

### Strong Induction

#### Example

**Example.** For the Fibonacci numbers ($f_0 = 0$, $f_1 = 1$, $f_n = f_{n-1} + f_{n-2}$), $f_n \le 2^{n}$ for every $n \ge 0$.

*Proof* (by strong induction on $n$).

- **Base cases**: $f_0 = 0 \le 2^0$ and $f_1 = 1 \le 2^1$. We need two because the recurrence looks two steps back.
- **Inductive step**: for $k \ge 1$, assume $f_j \le 2^{j}$ for **every** $j$ from $0$ to $k$. Since $k$ and $k - 1$ are both in that range:

$$
f_{k+1} = f_k + f_{k-1} \le 2^{k} + 2^{k-1} \le 2^{k} + 2^{k} = 2^{k+1} \quad \blacksquare
$$

Plain induction would only let us assume $f_k \le 2^k$, which isn't enough here because $f_{k+1}$ also needs $f_{k-1}$.

#### The Principle

Let $S(n)$ be a statement about an integer $n$, and let $a \le b$ be integers. If

1. $S(a), S(a+1), \ldots, S(b)$ are all true (base cases), and
2. for every $k \ge b$, if $S(a), S(a+1), \ldots, S(k)$ are all true then $S(k+1)$ is true (inductive step),

then $S(n)$ is true for every $n \ge a$.

### Well-Ordering

#### The Principle

- Every nonempty set of nonnegative integers has a smallest element.
- It sounds obvious, but it is equivalent to induction, and it is what makes "take the smallest counterexample" arguments work.

## 6.4: Recursive Definitions

In such a definition, the value of the function is defined in terms of the output value of the function on smaller input values.

**Recursion** is the process of computing the value of a function using the result of the function on smaller input values.

A recurrence relation is a recursive definition of a sequence.
There can also be definitions for functions or sets. 
By the way, a sequence is a special kind of function in which the domain is a consecutive set of integers.

### Recursively Defined Sets

A recursive definition of a set has three parts:

- **Basis**: says which elements are in the set to begin with.
- **Recursive rule(s)**: say how to build new elements from elements already in the set.
- **Exclusion statement**: nothing else is in the set, only what the basis gives or the rules can build.

### Example

The set of properly nested parentheses:

- **Basis**: `()` is properly nested.
- **Recursive rules**: if $u$ and $v$ are properly nested, then so are $(u)$ and $uv$.
- **Exclusion**: nothing else is properly nested.

e.g. `(())()` is built as: `()` → `(())` by the first rule, then `(())` and `()` joined by the second rule.

### Binary String

- $\{0,1\}^k$ is the set of binary strings of length $k$, and $\{0,1\}^*$ is the set of all binary strings of any length.
- The **empty string** $\lambda$ is the only string of length $0$.
- Recursive definition of $\{0,1\}^*$:
  - **Basis**: $\lambda \in \{0,1\}^*$.
  - **Recursive rule**: if $x \in \{0,1\}^*$, then $x0 \in \{0,1\}^*$ and $x1 \in \{0,1\}^*$.
- e.g. `101` is built as $\lambda \to 1 \to 10 \to 101$, adding one bit to the end each time.

### Recursive Definition of Length of Binary String

- **Basis**: $|\lambda| = 0$.
- **Recursive rule**: if $x \in \{0,1\}^*$, then $|x0| = |x| + 1$ and $|x1| = |x| + 1$.

### Recursive Definition for the Set of Perfect Binary Trees

- **Basis**: a single vertex with no edges is a perfect binary tree, and that vertex is its root.
- **Recursive rule**: if $T$ is a perfect binary tree, take two copies of $T$ and a new vertex $v$, and add an edge from $v$ to the root of each copy. The result is a perfect binary tree with root $v$.
- So every level is completely full: a perfect binary tree of height $h$ has $2^{h+1} - 1$ vertices.

## 6.5 Structural Induction

Induction on the integers walks up $1, 2, 3, \ldots$ For a recursively defined set, **structural induction** walks up the way the set was built.

To prove that every element of a recursively defined set $S$ has a property $P$:

1. **Base case**: show every element in the basis has $P$.
2. **Inductive step**: for each recursive rule, show that if the elements it starts from have $P$, the new element it builds has $P$ too.

The exclusion statement says every element is reached this way, so every element has $P$.

**Example.** Every properly nested string of parentheses has as many `(` as `)`.

*Proof* (structural induction). Let $L(w)$ and $R(w)$ count the left and right parentheses in $w$.
- **Base case**: `()` has $L = R = 1$. ✓
- **Rule 1**: if $L(u) = R(u)$, then $(u)$ adds one of each, so $L((u)) = L(u) + 1 = R(u) + 1 = R((u))$.
- **Rule 2**: if $L(u) = R(u)$ and $L(v) = R(v)$, then $L(uv) = L(u) + L(v) = R(u) + R(v) = R(uv)$.

$\blacksquare$

**Example.** A perfect binary tree of height $h$ has $2^{h+1} - 1$ vertices.

*Proof* (structural induction on the definition in 6.4).
- **Base case**: a single vertex has height 0 and $1 = 2^{1} - 1$ vertex. ✓
- **Recursive rule**: if $T$ has height $h$ and $2^{h+1} - 1$ vertices, the new tree has two copies of $T$ plus a root, so height $h + 1$ and $2(2^{h+1} - 1) + 1 = 2^{h+2} - 1$ vertices. ✓

$\blacksquare$

## 6.6 Recursive Algorithms

- A **recursive algorithm** solves a problem by calling itself on a smaller input, and stops at a **base case** that it solves directly.
- Its correctness is proved by induction on the input size: show the base case is right, then assume the calls on smaller inputs are right and show the whole call is right.

```python
def factorial(n):
    # n! for an integer n >= 0
    if n == 0:                     # base case: 0! = 1
        return 1
    return n * factorial(n - 1)    # recursive case: n! = n * (n-1)!
```

*Why it is correct.* For $n = 0$ it returns $1 = 0!$. If `factorial(n - 1)` returns $(n-1)!$, then `factorial(n)` returns $n \cdot (n-1)! = n!$. By induction it is right for every $n \ge 0$.

The number of operations a recursive algorithm does is itself given by a recurrence. `factorial` does one multiplication per call, so $T(0) = 0$ and $T(n) = T(n-1) + 1$, which gives $T(n) = n$. Chapter 9 solves harder ones.

## Key Takeaways

- Induction: prove the base case, then prove "if true for $k$, then true for $k + 1$". Say clearly where the inductive hypothesis is used.
- Strong induction assumes every case up to $k$; use it when the step looks back more than one place, and give enough base cases.
- Well-ordering (every non-empty set of naturals has a least element) is equivalent to induction.
- A recursive definition has a basis, rules and an exclusion statement; structural induction proves a property for every element by following the rules.
- A recursive algorithm is proved correct by induction on the size of its input.
