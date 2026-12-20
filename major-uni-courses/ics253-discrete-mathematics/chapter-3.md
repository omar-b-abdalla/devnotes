---
status: "published"
---

# Chapter 3: Sets

## Table of Contents

- [Chapter 3: Sets](#chapter-3-sets)
  - [Table of Contents](#table-of-contents)
  - [Objectives](#objectives)
  - [3.1 Sets and Subsets](#31-sets-and-subsets)
    - [Set-builder notation](#set-builder-notation)
    - [Subsets](#subsets)
    - [Venn diagrams](#venn-diagrams)
  - [3.2 Sets of Sets](#32-sets-of-sets)
    - [The power set](#the-power-set)
  - [3.3 Union and Intersection](#33-union-and-intersection)
  - [3.4 More Set Operations](#34-more-set-operations)
  - [3.5 Set Identities](#35-set-identities)
    - [Proving a set identity](#proving-a-set-identity)
  - [3.6 Cartesian Products](#36-cartesian-products)
    - [Strings](#strings)
  - [3.7 Partitions](#37-partitions)
  - [Key Takeaways](#key-takeaways)

## Objectives

1. Describe a set in roster notation and in set-builder notation, and read both.
2. Decide whether one set is a subset of another, and prove it.
3. Compute unions, intersections, differences, complements, power sets and Cartesian products.
4. Use the set identities, and prove a new identity by showing each side is a subset of the other.
5. Check whether a collection of subsets is a partition.

---

## 3.1 Sets and Subsets

- A **set** is a collection of objects. Each object is an **element** of the set.
- A set can hold elements of different kinds: $\lbrace 2, \text{apple}, \lbrace 1 \rbrace \rbrace$ is a set.
- Listing the elements between braces is **roster notation**. Order and repetition mean nothing: $\lbrace 1, 2, 3\rbrace = \lbrace 3, 1, 2, 2\rbrace$.
- $x \in A$ means $x$ is an element of $A$; $x \notin A$ means it is not.
- Capital letters name sets, lowercase letters name elements.
- The **empty set** has no elements. It is written $\emptyset$ or $\lbrace\, \rbrace$ (also called the null set).
- A **finite set** is empty or has elements that can be numbered $1$ through $n$ for some positive integer $n$. An **infinite set** is one that is not finite.
- The **cardinality** of a finite set $A$, written $|A|$, is the number of distinct elements in $A$. Example: $|\lbrace a, b, b, c\rbrace| = 3$, and $|\emptyset| = 0$.

Sets of numbers that come up all the time:

| Symbol | Set |
| --- | --- |
| $\mathbb{N}$ | natural numbers $\lbrace 0, 1, 2, \ldots\rbrace$ (the zyBook starts at 0) |
| $\mathbb{Z}$ | integers $\lbrace \ldots, -2, -1, 0, 1, 2, \ldots\rbrace$ |
| $\mathbb{Q}$ | rational numbers $a/b$ with $a, b \in \mathbb{Z}$, $b \ne 0$ |
| $\mathbb{R}$ | real numbers |
| $\mathbb{Z}^{+}$, $\mathbb{R}^{+}$ | the positive ones of each |

### Set-builder notation

- Instead of listing elements, describe the property they share: $A = \lbrace x \in S : P(x)\rbrace$, read "the set of $x$ in $S$ such that $P(x)$".
- Example: $\lbrace x \in \mathbb{Z} : 0 < x < 5\rbrace = \lbrace 1, 2, 3, 4\rbrace$.
- Example: $\lbrace 2k : k \in \mathbb{Z}\rbrace$ is the set of even integers.
- The **universal set** $U$ is the set of everything under discussion. It is usually clear from context.

### Subsets

- $A$ is a **subset** of $B$, written $A \subseteq B$, if every element of $A$ is also in $B$:

$$
A \subseteq B \iff \forall x\,(x \in A \to x \in B)
$$

- $A$ is a **proper subset** of $B$, written $A \subset B$, if $A \subseteq B$ and $A \ne B$ (some element of $B$ is missing from $A$).
- Two sets are **equal** when each is a subset of the other: $A = B \iff A \subseteq B \land B \subseteq A$. This is how equality of sets is proved.
- For every set $A$: $\emptyset \subseteq A$ (there is no element of $\emptyset$ that could fail), and $A \subseteq A$.
- To show $A \not\subseteq B$, one counterexample is enough: an element of $A$ that is not in $B$.

**Example.** $A = \lbrace x \in \mathbb{Z} : x \text{ is a multiple of } 6\rbrace$, $B = \lbrace x \in \mathbb{Z} : x \text{ is even}\rbrace$. Then $A \subseteq B$: if $x = 6k$, then $x = 2(3k)$ is even. And $A \ne B$ since $2 \in B$ but $2 \notin A$. So $A \subset B$.

### Venn diagrams

- A **Venn diagram** draws $U$ as a rectangle and each set as a region inside it. Overlaps show shared elements.
- Venn diagrams help to see an identity. They do not prove it.

![Four Venn diagrams shading A intersect B, A union B, A minus B, and the symmetric difference of A and B](figures/set-operations.svg)

---

## 3.2 Sets of Sets

- Elements can themselves be sets. $\lbrace \lbrace 1, 2\rbrace, \lbrace 3\rbrace\rbrace$ has two elements, both sets.
- Be careful with $\in$ and $\subseteq$. For $A = \lbrace 1, \lbrace 1\rbrace\rbrace$:
  - $1 \in A$ and $\lbrace 1\rbrace \in A$ (both are elements).
  - $\lbrace 1\rbrace \subseteq A$ (its one element, $1$, is in $A$).
  - $\lbrace \lbrace 1\rbrace\rbrace \subseteq A$ too.
- $\emptyset$ and $\lbrace \emptyset\rbrace$ are different: the first has $0$ elements, the second has $1$.

### The power set

- The **power set** of $A$, written $P(A)$, is the set of all subsets of $A$.
- Example: $P(\lbrace a, b\rbrace) = \lbrace \emptyset, \lbrace a\rbrace, \lbrace b\rbrace, \lbrace a, b\rbrace\rbrace$.
- If $|A| = n$, then $|P(A)| = 2^n$. Each subset is a sequence of $n$ yes/no choices, one per element (Chapter 7 makes this counting argument precise).
- $P(\emptyset) = \lbrace \emptyset\rbrace$, which has $2^0 = 1$ element.

---

## 3.3 Union and Intersection

| Operation | Notation | Definition |
| --- | --- | --- |
| Intersection | $A \cap B$ | $\lbrace x : x \in A \land x \in B\rbrace$ |
| Union | $A \cup B$ | $\lbrace x : x \in A \lor x \in B\rbrace$ |

- The set operations mirror the logical operations of Chapter 1: $\cap$ is $\land$, $\cup$ is $\lor$, and (next section) complement is $\lnot$.
- $A$ and $B$ are **disjoint** if $A \cap B = \emptyset$.
- Several sets: $\bigcap_{i=1}^{n} A_i = A_1 \cap A_2 \cap \cdots \cap A_n$, and the same for $\bigcup$.
- For finite sets, $|A \cup B| = |A| + |B| - |A \cap B|$. Elements in both sets are counted twice by $|A| + |B|$, so they are subtracted once. (This is the two-set case of inclusion–exclusion, Chapter 9.)

**Example.** $A = \lbrace 1, 2, 3, 4\rbrace$, $B = \lbrace 3, 4, 5\rbrace$. Then $A \cap B = \lbrace 3, 4\rbrace$, $A \cup B = \lbrace 1, 2, 3, 4, 5\rbrace$, and $5 = 4 + 3 - 2$. ✓

---

## 3.4 More Set Operations

| Operation | Notation | Definition |
| --- | --- | --- |
| Difference | $A - B$ | $\lbrace x : x \in A \land x \notin B\rbrace$ |
| Symmetric difference | $A \oplus B$ | $\lbrace x : x \in A \oplus x \in B\rbrace$ (in exactly one of them) |
| Complement | $\overline{A}$ | $\lbrace x \in U : x \notin A\rbrace = U - A$ |

- $A \oplus B = (A - B) \cup (B - A) = (A \cup B) - (A \cap B)$. It is the set version of XOR.
- The complement depends on $U$. With $U = \mathbb{Z}$, the complement of the even integers is the odd integers.

**Example.** $U = \lbrace 1, \ldots, 8\rbrace$, $A = \lbrace 1, 2, 3, 4\rbrace$, $B = \lbrace 3, 4, 5\rbrace$:
- $A - B = \lbrace 1, 2\rbrace$ and $B - A = \lbrace 5\rbrace$
- $A \oplus B = \lbrace 1, 2, 5\rbrace$
- $\overline{A} = \lbrace 5, 6, 7, 8\rbrace$

---

## 3.5 Set Identities

Each identity comes from a law of propositional logic (Chapter 1, section 1.5) applied to the statements "$x \in A$", "$x \in B$".

| Name | Union form | Intersection form |
| --- | --- | --- |
| Idempotent | $A \cup A = A$ | $A \cap A = A$ |
| Associative | $(A \cup B) \cup C = A \cup (B \cup C)$ | $(A \cap B) \cap C = A \cap (B \cap C)$ |
| Commutative | $A \cup B = B \cup A$ | $A \cap B = B \cap A$ |
| Distributive | $A \cup (B \cap C) = (A \cup B) \cap (A \cup C)$ | $A \cap (B \cup C) = (A \cap B) \cup (A \cap C)$ |
| Identity | $A \cup \emptyset = A$ | $A \cap U = A$ |
| Domination | $A \cup U = U$ | $A \cap \emptyset = \emptyset$ |
| Double complement | $\overline{\overline{A}} = A$ | |
| Complement | $A \cup \overline{A} = U$ | $A \cap \overline{A} = \emptyset$ |
| De Morgan's | $\overline{A \cup B} = \overline{A} \cap \overline{B}$ | $\overline{A \cap B} = \overline{A} \cup \overline{B}$ |
| Absorption | $A \cup (A \cap B) = A$ | $A \cap (A \cup B) = A$ |

### Proving a set identity

Two ways.

**1. Show each side is a subset of the other** (element argument).

*Claim.* $\overline{A \cup B} = \overline{A} \cap \overline{B}$.

*Proof.*
- ($\subseteq$) Let $x \in \overline{A \cup B}$. Then $x \notin A \cup B$, so $x$ is in neither $A$ nor $B$: $x \notin A$ and $x \notin B$. So $x \in \overline{A}$ and $x \in \overline{B}$, that is, $x \in \overline{A} \cap \overline{B}$.
- ($\supseteq$) Let $x \in \overline{A} \cap \overline{B}$. Then $x \notin A$ and $x \notin B$, so $x$ is not in $A \cup B$, which means $x \in \overline{A \cup B}$.

Both inclusions hold, so the sets are equal. $\blacksquare$

**2. Chain known identities**, one law per step, the same way as logical equivalences.

*Claim.* $A - (A \cap B) = A - B$.

$$
\begin{aligned}
A - (A \cap B) &= A \cap \overline{A \cap B} && \text{definition of difference} \\
&= A \cap (\overline{A} \cup \overline{B}) && \text{De Morgan's} \\
&= (A \cap \overline{A}) \cup (A \cap \overline{B}) && \text{distributive} \\
&= \emptyset \cup (A \cap \overline{B}) && \text{complement} \\
&= A \cap \overline{B} = A - B && \text{identity, definition}
\end{aligned}
$$

$\blacksquare$

To show an "identity" is **false**, give one counterexample. $A - (B - C) = (A - B) - C$ fails for $A = \lbrace 1\rbrace$, $B = \lbrace 1\rbrace$, $C = \lbrace 1\rbrace$: the left side is $\lbrace 1\rbrace - \emptyset = \lbrace 1\rbrace$, the right side is $\emptyset$.

---

## 3.6 Cartesian Products

- An **ordered pair** $(a, b)$ cares about order: $(a, b) = (c, d)$ only when $a = c$ and $b = d$. So $(1, 2) \ne (2, 1)$, unlike $\lbrace 1, 2\rbrace = \lbrace 2, 1\rbrace$.
- An **ordered $n$-tuple** $(a_1, \ldots, a_n)$ extends this to $n$ entries.
- The **Cartesian product** of $A$ and $B$:

$$
A \times B = \lbrace (a, b) : a \in A, b \in B\rbrace
$$

- Example: $\lbrace 1, 2\rbrace \times \lbrace x, y\rbrace = \lbrace (1, x), (1, y), (2, x), (2, y)\rbrace$.
- $|A \times B| = |A| \cdot |B|$, and $A \times B \ne B \times A$ in general.
- $A_1 \times \cdots \times A_n$ is the set of $n$-tuples, and $A^n = A \times A \times \cdots \times A$ ($n$ times). $\mathbb{R}^2$ is the plane.

### Strings

- An **alphabet** is a finite set of symbols. A **string** over it is a finite sequence of symbols, so a string of length $n$ is an element of $A^n$.
- **Binary strings** use the alphabet $\lbrace 0, 1\rbrace$; there are $2^n$ of length $n$.
- The **empty string** $\lambda$ has length 0.
- **Concatenation** joins two strings: if $s = 01$ and $t = 110$, then $st = 01110$.

---

## 3.7 Partitions

A **partition** of a non-empty set $A$ is a collection of non-empty subsets $A_1, A_2, \ldots$ such that

1. every element of $A$ is in some $A_i$ (together they cover $A$), and
2. the $A_i$ are **pairwise disjoint**: $A_i \cap A_j = \emptyset$ whenever $i \ne j$.

So every element of $A$ lands in exactly one part.

**Examples.**
- $\lbrace \text{even integers}\rbrace$ and $\lbrace \text{odd integers}\rbrace$ partition $\mathbb{Z}$.
- $\lbrace 1, 2\rbrace, \lbrace 3\rbrace, \lbrace 4, 5, 6\rbrace$ partition $\lbrace 1, \ldots, 6\rbrace$.
- $\lbrace 1, 2\rbrace, \lbrace 2, 3\rbrace$ is **not** a partition of $\lbrace 1, 2, 3\rbrace$: the parts overlap at 2.
- $\lbrace 1\rbrace, \lbrace 3\rbrace$ is **not** a partition of $\lbrace 1, 2, 3\rbrace$: 2 is missed.

Partitions are what makes counting by cases work: if $A_1, \ldots, A_n$ partition a finite $A$, then $|A| = |A_1| + \cdots + |A_n|$ (the sum rule, Chapter 7).

---

## Key Takeaways

- A set is determined by its elements only; order and repetition don't matter. $\in$ relates an element to a set, $\subseteq$ relates two sets.
- $A = B$ is proved by showing $A \subseteq B$ and $B \subseteq A$.
- $\cap$, $\cup$ and complement behave like $\land$, $\lor$ and $\lnot$, so every law of logic gives a set identity.
- $|P(A)| = 2^{|A|}$, $|A \times B| = |A| \cdot |B|$, and $|A \cup B| = |A| + |B| - |A \cap B|$.
- A partition splits a set into non-empty, non-overlapping parts that cover it.
