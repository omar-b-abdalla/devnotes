---
status: "published"
---

# Chapter 7: Counting

## Table of Contents

- [Chapter 7: Counting](#chapter-7-counting)
  - [Table of Contents](#table-of-contents)
  - [Objectives](#objectives)
  - [7.1 The Sum and Product Rules](#71-the-sum-and-product-rules)
    - [The sum rule](#the-sum-rule)
    - [The product rule](#the-product-rule)
    - [Using both](#using-both)
  - [7.2 The Bijection Rule](#72-the-bijection-rule)
  - [7.3 The Generalized Product Rule](#73-the-generalized-product-rule)
  - [7.4 Permutations](#74-permutations)
  - [7.5 Combinations](#75-combinations)
  - [7.6 The Pigeonhole Principle](#76-the-pigeonhole-principle)
  - [7.7 Binomial Coefficients and Identities](#77-binomial-coefficients-and-identities)
    - [The binomial theorem](#the-binomial-theorem)
    - [Pascal's identity](#pascals-identity)
  - [7.8 Counting with Repetition](#78-counting-with-repetition)
  - [Key Takeaways](#key-takeaways)

## Objectives

1. Count with the sum rule, the product rule and the bijection rule, and tell which one a problem needs.
2. Count ordered selections (permutations) and unordered ones (combinations).
3. Apply the pigeonhole principle, including its general form.
4. Expand $(x + y)^n$ with the binomial theorem and use Pascal's identity.
5. Count selections where repetition is allowed (stars and bars).

---

## 7.1 The Sum and Product Rules

### The sum rule

- If a task can be done in **one** of several **non-overlapping** ways, add the counts.
- In set terms: if $A_1, \ldots, A_n$ are pairwise disjoint finite sets, then $|A_1 \cup \cdots \cup A_n| = |A_1| + \cdots + |A_n|$.

**Example.** A student picks one elective from 5 math courses or 7 CS courses (no course is in both lists): $5 + 7 = 12$ choices.

### The product rule

- If a task is a **sequence** of steps, and step $i$ can be done in $n_i$ ways no matter how the earlier steps went, multiply: $n_1 \cdot n_2 \cdots n_k$.
- In set terms: $|A_1 \times \cdots \times A_k| = |A_1| \cdots |A_k|$.

**Examples.**
- Binary strings of length $n$: each of the $n$ positions has 2 choices, so $2^n$.
- A set with $n$ elements has $2^n$ subsets: for each element, choose "in" or "out". (This is the count promised in Chapter 3.)
- Functions from a set of size $m$ to a set of size $n$: each of the $m$ inputs picks one of $n$ images, so $n^m$.

### Using both

Split into cases with the sum rule, count each case with the product rule.

**Example.** Passwords of 6 to 8 characters, each a lowercase letter or a digit (36 symbols), with at least one digit. For each length $n$, count all strings and subtract those with no digit: $36^n - 26^n$. Then add the three lengths:

$$
(36^6 - 26^6) + (36^7 - 26^7) + (36^8 - 26^8) = 2{,}684{,}483{,}063{,}360
$$

**Example.** Positive integers up to 500 that are divisible by 6: $\lfloor 500 / 6 \rfloor = 83$. Divisible by both 6 and 10 means divisible by $\operatorname{lcm}(6, 10) = 30$: $\lfloor 500 / 30 \rfloor = 16$. Divisible by 6 but not 10: $83 - 16 = 67$. (Subtracting what to leave out is often easier than counting directly.)

---

## 7.2 The Bijection Rule

- If there is a bijection between $A$ and $B$, then $|A| = |B|$.
- Use it to count a set by matching it with a set that is easier to count.

**Example.** Subsets of $\lbrace 1, \ldots, n\rbrace$ correspond to binary strings of length $n$: bit $i$ is 1 exactly when $i$ is in the subset. ($\lbrace 1, 3\rbrace \subseteq \lbrace 1, 2, 3, 4\rbrace$ ↔ `1010`.) That matching is a bijection, so there are $2^n$ subsets.

**The $k$-to-1 rule.** If a function from $A$ to $B$ sends exactly $k$ elements of $A$ to each element of $B$, then $|B| = |A| / k$. Example: 6 people around a round table, where only who sits next to whom matters (rotations are the same seating). Each seating corresponds to 6 rotations of a line-up, so there are $6!/6 = 120$ seatings.

---

## 7.3 The Generalized Product Rule

- The product rule still works when the **set** of choices at a step depends on earlier steps, as long as the **number** of choices doesn't.

**Example.** Ways to choose a president, a vice-president and a secretary (three different people) from a club of 10: $10 \cdot 9 \cdot 8 = 720$. Who is available for vice-president depends on who became president, but there are always 9 people left.

**Example.** 4-digit numbers (1000 to 9999) whose digits are all different: the first digit is $1$–$9$ (9 ways); the second is any digit except the first, including 0 (9 ways); then 8, then 7. So $9 \cdot 9 \cdot 8 \cdot 7 = 4536$. Note the order of choosing matters for the count: starting with the first digit makes every step's number of choices fixed.

---

## 7.4 Permutations

- A **permutation** of a set is an ordering of all its elements. A set of $n$ elements has $n!$ permutations (generalized product rule: $n$ choices for the first place, $n - 1$ for the second, and so on).
- An **$r$-permutation** is an ordered selection of $r$ distinct elements out of $n$:

$$
P(n, r) = n (n-1) \cdots (n - r + 1) = \frac{n!}{(n - r)!}
$$

- $P(n, n) = n!$ and $P(n, 0) = 1$.

**Example.** Gold, silver and bronze among 8 runners: $P(8, 3) = 8 \cdot 7 \cdot 6 = 336$.

**Example.** Orderings of the letters `ABCDEFGH` that contain `ABC` together, in that order: glue `ABC` into one block. Now there are 6 objects (the block, D, E, F, G, H), so $6! = 720$.

---

## 7.5 Combinations

- An **$r$-combination** (or $r$-subset) is an **unordered** selection of $r$ distinct elements out of $n$. The number is

$$
C(n, r) = \binom{n}{r} = \frac{n!}{r!\,(n - r)!}
$$

  read "$n$ choose $r$".
- Why: each $r$-subset can be ordered in $r!$ ways, giving the $r$-permutations. So $P(n, r) = C(n, r) \cdot r!$ (the $k$-to-1 rule with $k = r!$).
- $\binom{n}{r} = \binom{n}{n - r}$: choosing the $r$ to take is the same as choosing the $n - r$ to leave.
- $\binom{n}{0} = \binom{n}{n} = 1$ and $\binom{n}{1} = n$.

**Does order matter?** That is the question to ask every time.

| | Order matters | Order doesn't matter |
| --- | --- | --- |
| No repetition | $P(n, r) = \dfrac{n!}{(n-r)!}$ | $\binom{n}{r} = \dfrac{n!}{r!(n-r)!}$ |
| Repetition allowed | $n^r$ | $\binom{n + r - 1}{r}$ (section 7.8) |

**Examples.**
- A committee of 3 from 10 people: $\binom{10}{3} = 120$. (Compare 720 for three named roles.)
- 5-card hands from a 52-card deck: $\binom{52}{5} = 2{,}598{,}960$.
- Binary strings of length 10 with exactly four 1's: choose the 4 positions of the 1's, $\binom{10}{4} = 210$.
- Committees of 3 men and 2 women from 7 men and 5 women: $\binom{7}{3} \binom{5}{2} = 35 \cdot 10 = 350$.

**Permutations with repeated letters.** Distinct orderings of `BANANA`: 6 letters, but the three A's and the two N's can be swapped among themselves without change, so $\frac{6!}{3!\,2!\,1!} = 60$.

---

## 7.6 The Pigeonhole Principle

- **Pigeonhole principle.** If $n + 1$ or more objects are put into $n$ boxes, some box gets at least two objects.
- In function terms: a function from a set of size $n + 1$ to a set of size $n$ can't be one-to-one.
- **Generalized form.** If $N$ objects go into $k$ boxes, some box gets at least $\lceil N / k \rceil$ objects.
- It tells you a crowded box **exists**, not which one.

**Examples.**
- Among any 13 people, two were born in the same month ($13 > 12$).
- In any group of 367 people, two share a birthday (366 possible birthdays, counting 29 February).
- Among 100 people, at least $\lceil 100 / 12 \rceil = 9$ share a birth month.
- How many cards must be drawn to be sure of three of the same suit? With $N$ cards in 4 suits we need $\lceil N/4 \rceil \ge 3$, so $N \ge 9$. With 8 cards you could have exactly two of each suit.

The trick in harder problems is choosing what the "boxes" are. Example: among any five integers from $1$ to $8$, two add up to $9$. The boxes are the pairs $\lbrace 1, 8\rbrace$, $\lbrace 2, 7\rbrace$, $\lbrace 3, 6\rbrace$, $\lbrace 4, 5\rbrace$: four boxes, five numbers, so two numbers fall in the same pair.

---

## 7.7 Binomial Coefficients and Identities

### The binomial theorem

$$
(x + y)^n = \sum_{k=0}^{n} \binom{n}{k} x^{n-k} y^{k}
$$

- Why: expand $(x+y)(x+y)\cdots(x+y)$. Each term picks $x$ or $y$ from each of the $n$ factors. The term $x^{n-k}y^k$ appears once for every way to choose which $k$ factors give a $y$: $\binom{n}{k}$ times.
- Example: $(x + y)^4 = x^4 + 4x^3y + 6x^2y^2 + 4xy^3 + y^4$.
- Example: the coefficient of $x^5 y^8$ in $(x + y)^{13}$ is $\binom{13}{8} = 1287$. In $(2x - 3y)^{13}$ it is $\binom{13}{8}\, 2^5\, (-3)^8 = 1287 \cdot 32 \cdot 6561$.

Consequences, by plugging in numbers:
- $x = y = 1$: $\displaystyle\sum_{k=0}^{n} \binom{n}{k} = 2^n$ (every subset has some size $k$).
- $x = 1$, $y = -1$: $\displaystyle\sum_{k=0}^{n} (-1)^k \binom{n}{k} = 0$ for $n \ge 1$ (as many even-sized subsets as odd-sized ones).

### Pascal's identity

$$
\binom{n+1}{k} = \binom{n}{k-1} + \binom{n}{k} \qquad (1 \le k \le n)
$$

- Why (a counting argument): to choose $k$ elements from $n + 1$, fix one element $a$. Either $a$ is chosen and the other $k - 1$ come from the remaining $n$, or $a$ is not chosen and all $k$ come from the remaining $n$.
- Arranging $\binom{n}{k}$ in rows gives **Pascal's triangle**; each entry is the sum of the two above it.

![Pascal's triangle for rows 0 to 6, with one entry shown as the sum of the two above it](figures/pascal-triangle.svg)

A proof like the one above, which counts the same set in two ways, is a **combinatorial proof**. It is often shorter than algebra with factorials.

---

## 7.8 Counting with Repetition

- **Ordered, with repetition**: $n^r$ (product rule). Example: 4-digit PINs, $10^4$.
- **Unordered, with repetition**: the number of ways to choose $r$ items from $n$ kinds, where each kind can be taken any number of times, is

$$
\binom{n + r - 1}{r} = \binom{n + r - 1}{n - 1}
$$

- Why (**stars and bars**): write the selection as $r$ stars, split into $n$ groups by $n - 1$ bars. Choosing 5 donuts from 3 flavours, with 2 of the first, 0 of the second and 3 of the third, is `★★||★★★`. Every arrangement of 5 stars and 2 bars is one selection, and there are $\binom{7}{2} = 21$ of them.
- The same count answers "how many non-negative integer solutions does $x_1 + \cdots + x_n = r$ have?": $\binom{n + r - 1}{r}$. Example: $x_1 + x_2 + x_3 = 11$ has $\binom{13}{2} = 78$ non-negative solutions. If each $x_i \ge 1$, first give each variable 1, then distribute the remaining 8: $\binom{10}{2} = 45$.

---

## Key Takeaways

- Sum rule for "or" between disjoint cases; product rule for "then" between steps. Most problems use both.
- First ask: does order matter, and is repetition allowed? Then pick $n^r$, $P(n, r)$, $\binom{n}{r}$ or $\binom{n+r-1}{r}$.
- $P(n, r) = n!/(n-r)!$ and $\binom{n}{r} = n!/(r!(n-r)!)$; the second is the first divided by the $r!$ orderings.
- Pigeonhole: $N$ objects in $k$ boxes put at least $\lceil N/k \rceil$ in some box.
- $(x+y)^n = \sum_k \binom{n}{k} x^{n-k}y^k$, and $\binom{n+1}{k} = \binom{n}{k-1} + \binom{n}{k}$.
- Counting the same set two ways proves identities.
