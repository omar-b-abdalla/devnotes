---
status: "published"
---

# Chapter 1: Probability

## Table of Contents

- [Chapter 1: Probability](#chapter-1-probability)
  - [Table of Contents](#table-of-contents)
  - [Objectives](#objectives)
  - [1.1 Why Probability](#11-why-probability)
  - [1.2 Sample Spaces and Events](#12-sample-spaces-and-events)
    - [Set operations](#set-operations)
  - [1.3 The Axioms of Probability](#13-the-axioms-of-probability)
    - [Consequences of the axioms](#consequences-of-the-axioms)
    - [Which subsets get a probability](#which-subsets-get-a-probability)
  - [1.4 Continuity of Probability](#14-continuity-of-probability)
  - [1.5 Equally Likely Outcomes and Counting](#15-equally-likely-outcomes-and-counting)
  - [1.6 Independent Events](#16-independent-events)
  - [1.7 Conditional Probability](#17-conditional-probability)
    - [The multiplication rule](#the-multiplication-rule)
    - [Law of total probability](#law-of-total-probability)
  - [1.8 Bayes' Theorem](#18-bayes-theorem)
  - [Key Takeaways](#key-takeaways)

## Objectives

1. Describe a random experiment with a sample space and events.
2. Use the three axioms to derive the basic rules of probability.
3. Compute probabilities by counting when outcomes are equally likely.
4. Tell independence from disjointness, and pairwise from mutual independence.
5. Compute conditional probabilities and update beliefs with Bayes' theorem.

---

## 1.1 Why Probability

Many processes are unpredictable one at a time but very regular in bulk. You cannot predict one coin flip, but you can predict that about half of a million flips land heads. Probability is the mathematics of that regularity.

It is the forward half of the subject: given a description of a random process, what should we expect to see? Statistics, later on, runs the other way.

---

## 1.2 Sample Spaces and Events

**Sample space**: the set $\Omega$ of all possible outcomes of an experiment. A single outcome is written $\omega$.

**Event**: a subset $A \subseteq \Omega$. We say $A$ **happens** if the outcome $\omega$ lands in $A$.

**Example.** Flip a coin three times.

$$
\Omega = \lbrace \text{HHH}, \text{HHT}, \text{HTH}, \text{THH}, \text{HTT}, \text{THT}, \text{TTH}, \text{TTT}\rbrace .
$$

The event "exactly two heads" is $A = \lbrace \text{HHT}, \text{HTH}, \text{THH}\rbrace$.

Sample spaces can be infinite. The time until a light bulb fails has $\Omega = [0, \infty)$.

### Set operations

| Words | Notation | Meaning |
| --- | --- | --- |
| not $A$ | $A^c$ | outcomes outside $A$ |
| $A$ or $B$ | $A \cup B$ | outcomes in at least one |
| $A$ and $B$ | $A \cap B$ (or $AB$) | outcomes in both |
| $A$ but not $B$ | $A \setminus B = A \cap B^c$ | in $A$, not in $B$ |
| $A$ implies $B$ | $A \subseteq B$ | every outcome of $A$ is in $B$ |

**Disjoint** (mutually exclusive) events: $A \cap B = \emptyset$. They cannot happen together.

**Partition**: disjoint events $A_1, A_2, \dots$ whose union is all of $\Omega$. Exactly one of them happens.

**De Morgan's laws**: $(A \cup B)^c = A^c \cap B^c$ and $(A \cap B)^c = A^c \cup B^c$. "Not (A or B)" means "neither".

---

## 1.3 The Axioms of Probability

A **probability** (probability measure) is a function $P$ that assigns a number to each event and satisfies:

1. **Nonnegativity**: $P(A) \ge 0$ for every event $A$.
2. **Normalization**: $P(\Omega) = 1$.
3. **Countable additivity**: if $A_1, A_2, \dots$ are disjoint, then

$$
P\Big(\bigcup_{i=1}^{\infty} A_i\Big) = \sum_{i=1}^{\infty} P(A_i).
$$

Two ways to read $P(A)$:

- **Frequency**: the long-run fraction of repetitions in which $A$ happens.
- **Degree of belief**: how strongly you believe $A$ is true.

The axioms do not care which reading you use. The math is the same.

### Consequences of the axioms

Each rule below comes from splitting an event into disjoint pieces and applying axiom 3.

- $P(\emptyset) = 0$.
- **Complement rule**: $P(A^c) = 1 - P(A)$, because $A$ and $A^c$ are disjoint and together make $\Omega$.
- **Monotonicity**: if $A \subseteq B$ then $P(A) \le P(B)$, because $B = A \cup (B \setminus A)$ and the second piece has nonnegative probability.
- $0 \le P(A) \le 1$.
- **Inclusion–exclusion**: $P(A \cup B) = P(A) + P(B) - P(A \cap B)$. Adding $P(A)$ and $P(B)$ counts the overlap twice, so subtract it once.
- **Union bound** (Boole's inequality): $P\big(\bigcup_i A_i\big) \le \sum_i P(A_i)$.

**Example.** On a website, 30% of visitors use mobile, 40% come from search, and 12% are both. The fraction that is mobile or from search is $0.30 + 0.40 - 0.12 = 0.58$.

### Which subsets get a probability

For finite or countable $\Omega$, every subset can be an event. For $\Omega = [0, 1]$ it can be proved that no probability can be assigned to *every* subset while keeping the axioms and "length" as probability. The fix is to only assign probabilities to a well-behaved collection of subsets, called a **$\sigma$-algebra** (closed under complements and countable unions). Every set you will meet in practice is in it, so in this course we can mostly ignore the issue.

---

## 1.4 Continuity of Probability

**Increasing sequence**: $A_1 \subseteq A_2 \subseteq \cdots$, with limit $A = \bigcup_n A_n$.

**Decreasing sequence**: $A_1 \supseteq A_2 \supseteq \cdots$, with limit $A = \bigcap_n A_n$.

**Theorem (continuity).** In both cases, $P(A_n) \to P(A)$.

**Idea of the proof (increasing case).** Peel the sequence into disjoint rings: $B_1 = A_1$, $B_2 = A_2 \setminus A_1$, $B_3 = A_3 \setminus A_2$, and so on. Then $A_n = B_1 \cup \cdots \cup B_n$ and $A = \bigcup_i B_i$. By countable additivity, $P(A) = \sum_i P(B_i)$, which is the limit of the partial sums $P(A_n)$. The decreasing case follows by taking complements.

**Example.** Let $X$ be a waiting time and $A_n = \lbrace X \le 10 - 1/n\rbrace$. These increase to $\lbrace X \lt 10\rbrace$, so $P(X \le 10 - 1/n) \to P(X \lt 10)$. This is the tool that later proves facts about CDFs, such as right-continuity.

---

## 1.5 Equally Likely Outcomes and Counting

If $\Omega$ is finite and every outcome is equally likely, then

$$
P(A) = \frac{|A|}{|\Omega|},
$$

where $|A|$ is the number of outcomes in $A$. Probability becomes counting.

**Counting rules.**

| Situation | Count |
| --- | --- |
| $k$ steps with $n_1, \dots, n_k$ choices each | $n_1 n_2 \cdots n_k$ |
| ordered arrangements of $n$ objects | $n!$ |
| ordered choice of $k$ from $n$, no repeats | $n(n-1)\cdots(n-k+1) = \dfrac{n!}{(n-k)!}$ |
| unordered choice of $k$ from $n$ | $\dbinom{n}{k} = \dfrac{n!}{k!\,(n-k)!}$ |
| ordered choice of $k$ from $n$, repeats allowed | $n^k$ |

**Example (the birthday problem).** In a room of 23 people (ignore leap years, assume all 365 birthdays equally likely), what is the probability that no two share a birthday?

Count ordered birthday lists. Without restriction there are $365^{23}$. With all birthdays different there are $365 \times 364 \times \cdots \times 343$. So

$$
P(\text{no match}) = \frac{365 \times 364 \times \cdots \times 343}{365^{23}} \approx 0.493.
$$

The chance of at least one shared birthday is slightly above $1/2$. The reason: there are $\binom{23}{2} = 253$ pairs of people, and each pair is a chance for a match.

![Curve of the probability of a shared birthday against group size, crossing one half at 23 people](figures/birthday-curve.svg)

*Chance of at least one shared birthday for groups of 1 to 60 people. It passes one half at 23.*

---

## 1.6 Independent Events

**Independent events**: $A$ and $B$ are independent if

$$
P(A \cap B) = P(A)\,P(B).
$$

Intuition: learning that $B$ happened does not change the chance of $A$ (made precise in 1.7).

Independence is either **assumed** (separate coin flips, unrelated users) or **checked** from the numbers.

**Careful: disjoint is not independent.** If $A$ and $B$ are disjoint and both have positive probability, then $P(A \cap B) = 0 \ne P(A)P(B)$. Disjoint events are strongly *dependent*: if one happens, the other cannot.

**Mutual independence**: a collection $A_1, \dots, A_n$ is independent if for *every* sub-collection $A_{i_1}, \dots, A_{i_k}$,

$$
P(A_{i_1} \cap \cdots \cap A_{i_k}) = P(A_{i_1}) \cdots P(A_{i_k}).
$$

**Pairwise independence is not enough.** Flip two fair coins. Let $A$ = "first is heads", $B$ = "second is heads", $C$ = "the two coins match".

- Each has probability $1/2$.
- $P(A \cap B) = P(HH) = 1/4$, and similarly $P(A \cap C) = P(B \cap C) = 1/4$. So every pair is independent.
- But $P(A \cap B \cap C) = P(HH) = 1/4 \ne 1/8$. Once you know $A$ and $B$, you know $C$ for sure.

**Useful fact.** If $A$ and $B$ are independent, so are $A$ and $B^c$, $A^c$ and $B$, and $A^c$ and $B^c$.

---

## 1.7 Conditional Probability

**Conditional probability**: if $P(B) \gt 0$, the probability of $A$ given $B$ is

$$
P(A \mid B) = \frac{P(A \cap B)}{P(B)}.
$$

Picture: once we know $B$ happened, $B$ becomes the new sample space. We keep only the part of $A$ inside $B$ and rescale so that $B$ has total probability 1.

**Example.** Roll two fair dice. Given that the sum is 8, what is the chance that the first die shows 3?

Sum 8 can happen as $(2,6), (3,5), (4,4), (5,3), (6,2)$, five equally likely outcomes. Only $(3,5)$ has a 3 first. So the answer is $1/5$, larger than the unconditional $1/6$.

Facts worth remembering:

- For fixed $B$, the map $A \mapsto P(A \mid B)$ is itself a probability. All rules from 1.3 hold for it.
- In general $P(A \mid B) \ne P(B \mid A)$. Confusing them is called the prosecutor's fallacy.
- If $P(B) \gt 0$, then $A$ and $B$ are independent exactly when $P(A \mid B) = P(A)$.

### The multiplication rule

Rearranging the definition: $P(A \cap B) = P(A \mid B)\,P(B)$. For more events, chain it:

$$
P(A_1 \cap A_2 \cap A_3) = P(A_1)\,P(A_2 \mid A_1)\,P(A_3 \mid A_1 \cap A_2).
$$

**Example.** Draw two cards without replacement. $P(\text{both aces}) = \frac{4}{52} \times \frac{3}{51} = \frac{1}{221}$.

### Law of total probability

If $A_1, \dots, A_k$ partition $\Omega$ and each has positive probability, then for any $B$

$$
P(B) = \sum_{i=1}^{k} P(B \mid A_i)\,P(A_i).
$$

Split $B$ into the pieces $B \cap A_i$, which are disjoint, and use the multiplication rule on each.

**Example.** A factory has two machines. Machine 1 makes 70% of the parts with a 2% defect rate. Machine 2 makes 30% with a 5% defect rate. The overall defect rate is

$$
0.02 \times 0.7 + 0.05 \times 0.3 = 0.014 + 0.015 = 0.029.
$$

---

## 1.8 Bayes' Theorem

**Bayes' theorem**: if $A_1, \dots, A_k$ partition $\Omega$, each $P(A_i) \gt 0$, and $P(B) \gt 0$, then

$$
P(A_i \mid B) = \frac{P(B \mid A_i)\,P(A_i)}{\sum_{j=1}^{k} P(B \mid A_j)\,P(A_j)}.
$$

Names for the pieces:

- **Prior** $P(A_i)$: belief before seeing $B$.
- **Likelihood** $P(B \mid A_i)$: how well $A_i$ explains the evidence.
- **Posterior** $P(A_i \mid B)$: belief after seeing $B$.

The numerator is "prior times likelihood". The denominator is just the sum of the numerators, so the posteriors add to 1.

**Example (spam filter).** 20% of emails are spam. The word "free" appears in 60% of spam and 5% of normal emails. Given that an email contains "free":

$$
P(\text{spam} \mid \text{free}) = \frac{0.6 \times 0.2}{0.6 \times 0.2 + 0.05 \times 0.8} = \frac{0.12}{0.16} = 0.75.
$$

One word moved the probability from 20% to 75%.

**Example (which machine?).** Back to the factory in 1.7: a part is defective. Which machine made it?

$$
P(\text{machine 2} \mid \text{defect}) = \frac{0.015}{0.029} \approx 0.517.
$$

Machine 2 makes only 30% of parts but more than half of the defects.

**Where it is used.** Spam filtering (naive Bayes), diagnosis, search-and-rescue, and Bayesian inference in general, where the "partition" is the set of possible parameter values.

---

## Key Takeaways

- Three axioms; everything else is "split into disjoint pieces and add".
- Equally likely outcomes turn probability into counting.
- Independence means probabilities multiply. Disjoint events are *not* independent. Pairwise independence does not give mutual independence.
- $P(A \mid B)$ restricts the world to $B$. It is usually different from $P(B \mid A)$.
- Bayes: posterior is proportional to likelihood times prior.
