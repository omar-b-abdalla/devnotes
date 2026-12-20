---
status: "published"
---

# Chapter 9: Advanced Counting

## Table of Contents

- [Chapter 9: Advanced Counting](#chapter-9-advanced-counting)
  - [Table of Contents](#table-of-contents)
  - [Objectives](#objectives)
  - [9.1 Modelling with Recurrence Relations](#91-modelling-with-recurrence-relations)
  - [9.2 Solving Linear Homogeneous Recurrences](#92-solving-linear-homogeneous-recurrences)
    - [Distinct roots](#distinct-roots)
    - [A repeated root](#a-repeated-root)
  - [9.3 Linear Non-homogeneous Recurrences](#93-linear-non-homogeneous-recurrences)
  - [9.4 Divide-and-Conquer Recurrences](#94-divide-and-conquer-recurrences)
  - [9.5 Generating Functions](#95-generating-functions)
    - [Counting with generating functions](#counting-with-generating-functions)
    - [Solving a recurrence with a generating function](#solving-a-recurrence-with-a-generating-function)
  - [9.6 Inclusion–Exclusion](#96-inclusionexclusion)
    - [Applications](#applications)
  - [Key Takeaways](#key-takeaways)

## Objectives

1. Model a counting problem with a recurrence relation and its initial conditions.
2. Solve linear homogeneous recurrences with constant coefficients by the characteristic equation.
3. Solve a linear non-homogeneous recurrence by adding a particular solution.
4. Read off the growth of a divide-and-conquer recurrence.
5. Use generating functions to count and to solve recurrences.
6. Count unions with the principle of inclusion–exclusion.

---

## 9.1 Modelling with Recurrence Relations

Many counts are easiest to describe by how the answer for $n$ depends on smaller answers. Chapter 5 defined recurrences; here they are built from problems and then solved.

**Example (bit strings with no two consecutive 0's).** Let $a_n$ be the number of such strings of length $n$. Split by the last bit:
- ends in 1: the first $n - 1$ bits are any valid string, so $a_{n-1}$ ways;
- ends in 0: the bit before must be 1, and the first $n - 2$ bits are any valid string, so $a_{n-2}$ ways.

So $a_n = a_{n-1} + a_{n-2}$ for $n \ge 3$, with $a_1 = 2$ (`0`, `1`) and $a_2 = 3$ (`01`, `10`, `11`). This is Fibonacci, shifted: $a_n = f_{n+2}$.

**Example (Tower of Hanoi).** Move $n$ discs from one peg to another, one disc at a time, never a larger disc on a smaller one. To move $n$ discs: move the top $n - 1$ to the spare peg, move the largest, move the $n - 1$ back on top. So $H_n = 2H_{n-1} + 1$ with $H_1 = 1$. The solution (9.3) is $H_n = 2^n - 1$.

**Example (compound interest).** A deposit of 1000 at 5% a year: $P_n = 1.05\,P_{n-1}$, $P_0 = 1000$, so $P_n = 1000 \cdot 1.05^n$.

---

## 9.2 Solving Linear Homogeneous Recurrences

A **linear homogeneous recurrence of degree $k$ with constant coefficients** has the form

$$
a_n = c_1 a_{n-1} + c_2 a_{n-2} + \cdots + c_k a_{n-k}
$$

- **linear**: each earlier term appears to the first power, with no products of terms;
- **homogeneous**: no extra term that doesn't involve the $a$'s;
- **degree $k$**: it looks back $k$ steps, so it needs $k$ initial values.

The idea: try $a_n = r^n$. Substituting and dividing by $r^{n-k}$ gives the **characteristic equation**

$$
r^k - c_1 r^{k-1} - c_2 r^{k-2} - \cdots - c_k = 0
$$

whose roots are the **characteristic roots**.

### Distinct roots

For degree 2: if $r^2 - c_1 r - c_2 = 0$ has two different roots $r_1$ and $r_2$, every solution is

$$
a_n = \alpha_1 r_1^n + \alpha_2 r_2^n
$$

and the two initial values fix $\alpha_1$ and $\alpha_2$.

**Example.** $a_n = a_{n-1} + 2a_{n-2}$, $a_0 = 2$, $a_1 = 7$.
1. Characteristic equation: $r^2 - r - 2 = 0$, so $(r - 2)(r + 1) = 0$ and $r = 2, -1$.
2. General solution: $a_n = \alpha_1 2^n + \alpha_2 (-1)^n$.
3. Initial values: $a_0 = \alpha_1 + \alpha_2 = 2$ and $a_1 = 2\alpha_1 - \alpha_2 = 7$. Adding: $3\alpha_1 = 9$, so $\alpha_1 = 3$, $\alpha_2 = -1$.
4. Answer: $a_n = 3 \cdot 2^n - (-1)^n$. Check: $a_2 = a_1 + 2a_0 = 11$, and $3 \cdot 4 - 1 = 11$. ✓

**Example (Fibonacci).** $f_n = f_{n-1} + f_{n-2}$, $f_0 = 0$, $f_1 = 1$. The roots of $r^2 - r - 1 = 0$ are $\frac{1 \pm \sqrt5}{2}$, and solving for the constants gives

$$
f_n = \frac{1}{\sqrt5}\left(\frac{1+\sqrt5}{2}\right)^n - \frac{1}{\sqrt5}\left(\frac{1-\sqrt5}{2}\right)^n
$$

So $f_n$ grows like $1.618^n$, the golden ratio to the power $n$.

### A repeated root

If $r^2 - c_1 r - c_2 = 0$ has a single root $r_0$ (counted twice), the general solution is

$$
a_n = \alpha_1 r_0^n + \alpha_2\, n\, r_0^n
$$

**Example.** $a_n = 6a_{n-1} - 9a_{n-2}$, $a_0 = 1$, $a_1 = 6$. Then $r^2 - 6r + 9 = (r - 3)^2$, so $r_0 = 3$ and $a_n = \alpha_1 3^n + \alpha_2 n 3^n$. From $a_0 = \alpha_1 = 1$ and $a_1 = 3\alpha_1 + 3\alpha_2 = 6$: $\alpha_2 = 1$. So $a_n = 3^n + n3^n = (n + 1)3^n$.

The same pattern extends to higher degree: each root $r$ with multiplicity $m$ contributes $\left(\alpha_0 + \alpha_1 n + \cdots + \alpha_{m-1} n^{m-1}\right) r^n$.

---

## 9.3 Linear Non-homogeneous Recurrences

Now there is an extra term $F(n)$:

$$
a_n = c_1 a_{n-1} + \cdots + c_k a_{n-k} + F(n)
$$

**Every solution = one particular solution + the general solution of the homogeneous part** (the same recurrence without $F(n)$).

Steps:
1. Solve the associated homogeneous recurrence: $a_n^{(h)}$.
2. Guess a particular solution $a_n^{(p)}$ of the same shape as $F(n)$:

| $F(n)$ | Try |
| --- | --- |
| a constant $c$ | a constant $A$ |
| a polynomial of degree $d$ in $n$ | a polynomial of degree $d$ |
| $c \cdot s^n$ | $A s^n$ |

   If the guess already solves the homogeneous part (for example, $s$ is a characteristic root), multiply the guess by $n$.
3. Add: $a_n = a_n^{(h)} + a_n^{(p)}$, then use the initial values to fix the constants. Fix them **after** adding.

**Example (Tower of Hanoi).** $H_n = 2H_{n-1} + 1$, $H_1 = 1$.
1. Homogeneous: $H_n = 2H_{n-1}$ gives $\alpha 2^n$.
2. $F(n) = 1$ is a constant, so try $H_n = A$: $A = 2A + 1$, so $A = -1$.
3. $H_n = \alpha 2^n - 1$. From $H_1 = 2\alpha - 1 = 1$: $\alpha = 1$. So $H_n = 2^n - 1$.

64 discs would take $2^{64} - 1 \approx 1.8 \times 10^{19}$ moves.

**Example.** $a_n = 3a_{n-1} + 2n$, $a_0 = 1$ (this is the sequence $g_n$ proved by induction in Chapter 6).
1. Homogeneous: $\alpha 3^n$.
2. $F(n) = 2n$ is linear, so try $An + B$: $An + B = 3(A(n-1) + B) + 2n$. Matching the $n$ terms: $A = 3A + 2$, so $A = -1$. Matching constants: $B = -3A + 3B$, so $B = -\tfrac32$.
3. $a_n = \alpha 3^n - n - \tfrac32$. From $a_0 = \alpha - \tfrac32 = 1$: $\alpha = \tfrac52$.

So $a_n = \tfrac52 \cdot 3^n - n - \tfrac32$, the formula that Chapter 6 only verified. Now we know where it came from.

---

## 9.4 Divide-and-Conquer Recurrences

An algorithm that splits a problem of size $n$ into $a$ pieces of size $n/b$ and spends $g(n)$ to split and combine has running time

$$
T(n) = a\,T(n/b) + g(n)
$$

- **Binary search**: one half, constant extra work: $T(n) = T(n/2) + c$, so $T(n)$ grows like $\log_2 n$.
- **Merge sort**: two halves, linear work to merge: $T(n) = 2T(n/2) + cn$, so $T(n)$ grows like $n \log_2 n$.

**Master theorem** (for $g(n)$ that grows like $n^d$, $a \ge 1$, $b > 1$):

$$
T(n) \text{ grows like } \begin{cases} n^d & \text{if } a < b^d \\ n^d \log n & \text{if } a = b^d \\ n^{\log_b a} & \text{if } a > b^d \end{cases}
$$

Check: merge sort has $a = 2$, $b = 2$, $d = 1$, so $a = b^d$ and $T(n)$ grows like $n \log n$. ✓

---

## 9.5 Generating Functions

The **generating function** of a sequence $a_0, a_1, a_2, \ldots$ is the power series

$$
G(x) = \sum_{k=0}^{\infty} a_k x^k = a_0 + a_1 x + a_2 x^2 + \cdots
$$

The sequence is stored in the coefficients; $x$ is just a placeholder. Treat $G(x)$ as a formal series: we don't plug numbers into $x$.

| Sequence | Generating function |
| --- | --- |
| $1, 1, 1, 1, \ldots$ | $\dfrac{1}{1 - x}$ |
| $1, a, a^2, a^3, \ldots$ | $\dfrac{1}{1 - ax}$ |
| $\binom{n}{0}, \binom{n}{1}, \ldots, \binom{n}{n}$ | $(1 + x)^n$ |
| $1, 2, 3, 4, \ldots$ | $\dfrac{1}{(1 - x)^2}$ |
| $\binom{k+n-1}{k}$ for $k = 0, 1, \ldots$ | $\dfrac{1}{(1 - x)^n}$ |

The first row is the infinite geometric series of Chapter 5. The rule that makes counting work: **multiplying generating functions convolves the sequences**. The coefficient of $x^k$ in $A(x)B(x)$ is $\sum_{j=0}^{k} a_j b_{k-j}$.

### Counting with generating functions

Each factor stands for one choice; the exponent records how many items that choice contributes.

**Example.** How many ways to pick 8 fruit from 3 apples, 4 bananas and 5 cherries, where fruit of one kind are identical?

$$
(1 + x + x^2 + x^3)(1 + x + \cdots + x^4)(1 + x + \cdots + x^5)
$$

The answer is the coefficient of $x^8$, which is $14$. Each way of taking $x^i$, $x^j$ and $x^k$ from the three factors with $i + j + k = 8$ is one selection.

**Example.** The number of solutions of $x_1 + x_2 + x_3 = 11$ with each $x_i \ge 0$ is the coefficient of $x^{11}$ in $\frac{1}{(1 - x)^3}$, which is $\binom{11 + 2}{11} = 78$: stars and bars again (Chapter 7).

### Solving a recurrence with a generating function

**Example.** $a_k = 3a_{k-1}$ for $k \ge 1$, $a_0 = 2$. Let $G(x) = \sum_{k \ge 0} a_k x^k$. Multiply the recurrence by $x^k$ and sum over $k \ge 1$:

$$
G(x) - a_0 = 3x\,G(x) \quad\Rightarrow\quad G(x) = \frac{2}{1 - 3x} = \sum_{k \ge 0} 2 \cdot 3^k x^k
$$

so $a_k = 2 \cdot 3^k$. For harder recurrences the same steps end with partial fractions.

---

## 9.6 Inclusion–Exclusion

For two sets (Chapter 3): $|A \cup B| = |A| + |B| - |A \cap B|$.

For three sets:

$$
|A \cup B \cup C| = |A| + |B| + |C| - |A \cap B| - |A \cap C| - |B \cap C| + |A \cap B \cap C|
$$

![Venn diagram of three sets with each region labelled by how many times the three-set formula counts it: once in every region](figures/inclusion-exclusion.svg)

Why the signs alternate: an element in all three sets is added 3 times, subtracted 3 times, and added back once, so it is counted once. An element in exactly two sets is added twice and subtracted once.

**General form.** For finite sets $A_1, \ldots, A_n$:

$$
\begin{aligned}
\Big|\bigcup_{i=1}^{n} A_i\Big| &= \sum_{i} |A_i| - \sum_{i<j} |A_i \cap A_j| + \sum_{i<j<k} |A_i \cap A_j \cap A_k| \\
&\quad - \cdots + (-1)^{n+1} |A_1 \cap \cdots \cap A_n|
\end{aligned}
$$

### Applications

**Example.** Integers from 1 to 1000 divisible by 3, 5 or 7. With $A_d$ = multiples of $d$, $|A_d| = \lfloor 1000/d \rfloor$:

$$
333 + 200 + 142 - 66 - 47 - 28 + 9 = 543
$$

(The pairwise intersections are multiples of 15, 21 and 35; the triple is multiples of 105.)

**Counting what is in none of the sets.** $|\overline{A_1} \cap \cdots \cap \overline{A_n}| = |U| - |A_1 \cup \cdots \cup A_n|$. So 1000 - 543 = 457 of the numbers from 1 to 1000 are divisible by none of 3, 5, 7.

**Example (onto functions).** The number of onto functions from a 6-element set to a 3-element set. All functions: $3^6$. Subtract those that miss at least one of the 3 targets, by inclusion–exclusion:

$$
3^6 - \binom31 2^6 + \binom32 1^6 - \binom33 0^6 = 729 - 192 + 3 - 0 = 540
$$

**Example (derangements).** A **derangement** is a permutation in which nothing stays in its place. By inclusion–exclusion over the events "element $i$ is fixed", the number of derangements of $n$ objects is

$$
D_n = n!\left(1 - \frac{1}{1!} + \frac{1}{2!} - \cdots + (-1)^n \frac{1}{n!}\right)
$$

$D_4 = 24\left(1 - 1 + \frac12 - \frac16 + \frac{1}{24}\right) = 9$. As $n$ grows, $D_n / n! \to 1/e \approx 0.368$: in the hat-check problem of Chapter 8, nobody gets their own hat back about 37% of the time.

---

## Key Takeaways

- Build a recurrence by splitting on the last step (or the first), and don't forget the initial values.
- Linear homogeneous, constant coefficients: solve the characteristic equation; distinct roots give $\alpha_1 r_1^n + \alpha_2 r_2^n$, a repeated root gives $(\alpha_1 + \alpha_2 n) r_0^n$.
- Non-homogeneous: homogeneous solution plus one particular solution shaped like $F(n)$; fix constants at the end.
- $T(n) = aT(n/b) + n^d$: compare $a$ with $b^d$.
- A generating function stores a sequence in its coefficients; multiplying them combines choices.
- Inclusion–exclusion alternates signs over intersections, and gives counts of "none of these" by subtraction from the whole.
