---
status: "published"
---

# Chapter 8: Discrete Probability

## Table of Contents

- [Chapter 8: Discrete Probability](#chapter-8-discrete-probability)
  - [Table of Contents](#table-of-contents)
  - [Objectives](#objectives)
  - [8.1 Probability of an Event](#81-probability-of-an-event)
    - [Uniform distributions](#uniform-distributions)
    - [Non-uniform distributions](#non-uniform-distributions)
  - [8.2 Unions and Complements of Events](#82-unions-and-complements-of-events)
  - [8.3 Conditional Probability and Independence](#83-conditional-probability-and-independence)
    - [Independence](#independence)
    - [Bayes' theorem](#bayes-theorem)
  - [8.4 Random Variables](#84-random-variables)
  - [8.5 Bernoulli Trials and the Binomial Distribution](#85-bernoulli-trials-and-the-binomial-distribution)
  - [8.6 Expectation](#86-expectation)
    - [Linearity of expectation](#linearity-of-expectation)
  - [Key Takeaways](#key-takeaways)

## Objectives

1. Set up a sample space and compute probabilities by counting when outcomes are equally likely.
2. Use the complement and union rules.
3. Compute conditional probabilities, test independence, and apply Bayes' theorem.
4. Define a random variable and find its distribution.
5. Use the binomial distribution for repeated independent trials.
6. Compute an expected value, using linearity of expectation where it helps.

---

## 8.1 Probability of an Event

- An **experiment** is a process with an uncertain result, like rolling a die.
- The **sample space** $S$ is the set of all possible outcomes. Here $S$ is finite (or countable).
- An **event** $E$ is a subset of $S$. "The roll is even" is $E = \lbrace 2, 4, 6\rbrace$.
- A **probability distribution** assigns each outcome $s$ a number $p(s)$ with $0 \le p(s) \le 1$ and $\sum_{s \in S} p(s) = 1$.
- The probability of an event is the sum over its outcomes: $P(E) = \sum_{s \in E} p(s)$.

### Uniform distributions

- If all outcomes are equally likely, $p(s) = 1/|S|$ and

$$
P(E) = \frac{|E|}{|S|}
$$

- So probability on a uniform space is counting twice: count the event, count the sample space (Chapter 7).

**Examples.**
- Two fair dice: $|S| = 36$. Sum equal to 7: $\lbrace (1,6), (2,5), (3,4), (4,3), (5,2), (6,1)\rbrace$, so $P = 6/36 = 1/6$.
- A 5-card hand is a flush (all one suit, counting straight flushes): $\dfrac{4\binom{13}{5}}{\binom{52}{5}} = \dfrac{5148}{2{,}598{,}960} \approx 0.00198$.
- A random 8-bit string has exactly three 1's: $\binom{8}{3}/2^8 = 56/256 = 7/32$.

Choose $S$ so that its outcomes really are equally likely. For two dice, the 11 possible **sums** are not equally likely; the 36 ordered **pairs** are.

### Non-uniform distributions

A loaded die with $p(6) = 1/2$ and $p(1) = \cdots = p(5) = 1/10$: the probability of an even roll is $p(2) + p(4) + p(6) = 0.1 + 0.1 + 0.5 = 0.7$.

---

## 8.2 Unions and Complements of Events

- **Complement**: $\overline{E} = S - E$, and $P(\overline{E}) = 1 - P(E)$.
- **Union**: $P(E_1 \cup E_2) = P(E_1) + P(E_2) - P(E_1 \cap E_2)$, the same overlap correction as $|A \cup B|$ in Chapter 3.
- **Mutually exclusive** events ($E_1 \cap E_2 = \emptyset$) just add: $P(E_1 \cup E_2) = P(E_1) + P(E_2)$.

"At least one" is usually easiest through the complement, "none".

**Example.** Roll a die 4 times. $P(\text{at least one } 6) = 1 - P(\text{no } 6) = 1 - (5/6)^4 = 1 - 625/1296 = 671/1296 \approx 0.518$.

**Example (birthdays).** In a room of $n$ people (365 equally likely birthdays, ignoring leap years), the probability that no two share a birthday is $\dfrac{365 \cdot 364 \cdots (365 - n + 1)}{365^n}$. It drops below $1/2$ at $n = 23$, so with 23 people a shared birthday is more likely than not.

<div data-figure="birthday"></div>

**Example.** A card drawn from a deck is a heart or a face card (J, Q, K): $\dfrac{13}{52} + \dfrac{12}{52} - \dfrac{3}{52} = \dfrac{22}{52} = \dfrac{11}{26}$.

---

## 8.3 Conditional Probability and Independence

- The **conditional probability** of $E$ given $F$ (with $P(F) > 0$):

$$
P(E \mid F) = \frac{P(E \cap F)}{P(F)}
$$

- Meaning: once we know $F$ happened, $F$ becomes the new sample space, and we ask how much of it is also in $E$.
- Rearranged, it is the **multiplication rule**: $P(E \cap F) = P(F)\,P(E \mid F)$.

**Example.** A family has two children, each equally likely to be a boy or a girl. Given that at least one is a girl, what is the probability both are girls? $S = \lbrace BB, BG, GB, GG\rbrace$, $F = \lbrace BG, GB, GG\rbrace$, $E \cap F = \lbrace GG\rbrace$, so $P(E \mid F) = \frac{1/4}{3/4} = \frac13$, not $\frac12$.

### Independence

- $E$ and $F$ are **independent** if $P(E \cap F) = P(E)\,P(F)$. Equivalently (when $P(F) > 0$), $P(E \mid F) = P(E)$: knowing $F$ doesn't change the chance of $E$.
- Independent is not the same as mutually exclusive. Two mutually exclusive events with positive probabilities are **dependent**: if one happens, the other can't.

**Example.** Two fair coin flips. $E$ = first is heads, $F$ = second is heads. $P(E \cap F) = 1/4 = (1/2)(1/2)$, so independent.

**Example.** One die. $E$ = even $\lbrace 2,4,6\rbrace$, $F$ = at most 3 $\lbrace 1,2,3\rbrace$. $P(E \cap F) = P(\lbrace 2\rbrace) = 1/6$, but $P(E)P(F) = 1/4$. Dependent.

### Bayes' theorem

$$
P(F \mid E) = \frac{P(E \mid F)\,P(F)}{P(E \mid F)\,P(F) + P(E \mid \overline{F})\,P(\overline{F})}
$$

It turns around a conditional probability: from "how likely is the evidence if $F$ is true" to "how likely is $F$ given the evidence". The bottom is $P(E)$, split into the two cases $F$ and $\overline{F}$.

**Example.** A disease affects 1% of people. A test catches it 99% of the time ($P(+ \mid D) = 0.99$) and gives a false positive 5% of the time ($P(+ \mid \overline{D}) = 0.05$). After a positive test:

$$
P(D \mid +) = \frac{0.99 \cdot 0.01}{0.99 \cdot 0.01 + 0.05 \cdot 0.99} = \frac{0.0099}{0.0099 + 0.0495} = \frac{1}{6} \approx 0.167
$$

Most positives are false because healthy people vastly outnumber sick ones.

---

## 8.4 Random Variables

- A **random variable** $X$ is a function from the sample space to the real numbers: $X : S \to \mathbb{R}$. It is neither random nor a variable; it is a function, and the randomness comes from which outcome happens.
- Its **distribution** lists each value $r$ it can take with $P(X = r) = P(\lbrace s \in S : X(s) = r\rbrace)$.

**Example.** Flip a coin 3 times, $X$ = number of heads.

| $s$ | HHH | HHT | HTH | THH | HTT | THT | TTH | TTT |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| $X(s)$ | 3 | 2 | 2 | 2 | 1 | 1 | 1 | 0 |

| $r$ | 0 | 1 | 2 | 3 |
| --- | --- | --- | --- | --- |
| $P(X = r)$ | $1/8$ | $3/8$ | $3/8$ | $1/8$ |

---

## 8.5 Bernoulli Trials and the Binomial Distribution

- A **Bernoulli trial** is an experiment with two outcomes, success (probability $p$) and failure (probability $q = 1 - p$).
- In $n$ **independent** Bernoulli trials, the probability of exactly $k$ successes is

$$
b(k; n, p) = \binom{n}{k} p^k q^{\,n-k}
$$

<div data-figure="binomial"></div>

- Why: one particular sequence with $k$ successes and $n - k$ failures has probability $p^k q^{n-k}$ (independence lets us multiply), and there are $\binom{n}{k}$ such sequences (choose where the successes go).
- The number of successes $X$ has the **binomial distribution**. By the binomial theorem, $\sum_{k=0}^{n} \binom{n}{k}p^kq^{n-k} = (p + q)^n = 1$, as it must.

**Example.** A biased coin lands heads with probability $0.6$. In 5 flips, exactly 3 heads: $\binom{5}{3}(0.6)^3(0.4)^2 = 10 \cdot 0.216 \cdot 0.16 = 0.3456$.

**Example.** A bit is flipped in transmission with probability $0.01$, independently. A 10-bit message arrives with no errors with probability $0.99^{10} \approx 0.904$.

---

## 8.6 Expectation

- The **expected value** (mean) of $X$ is the average of its values weighted by their probabilities:

$$
E(X) = \sum_{s \in S} p(s)\,X(s) = \sum_{r} r \cdot P(X = r)
$$

- One fair die: $E(X) = \frac{1 + 2 + \cdots + 6}{6} = 3.5$. The expected value need not be a possible value.
- Three coin flips (table above): $E(X) = 0 \cdot \frac18 + 1 \cdot \frac38 + 2 \cdot \frac38 + 3 \cdot \frac18 = \frac{12}{8} = 1.5$.

### Linearity of expectation

$$
E(X + Y) = E(X) + E(Y), \qquad E(aX + b) = aE(X) + b
$$

- It holds **always**, even when $X$ and $Y$ are dependent. That makes it the main tool: break a complicated count into a sum of simple pieces.
- **Indicator trick**: if $X$ counts how many of several events happen, write $X = X_1 + \cdots + X_n$ with $X_i = 1$ if event $i$ happens and 0 otherwise. Then $E(X_i) = P(\text{event } i)$ and $E(X) = \sum P(\text{event } i)$.

**Example.** The binomial distribution: $X$ = successes in $n$ trials is a sum of $n$ indicators, each with mean $p$, so $E(X) = np$. No sum over $\binom{n}{k}$ is needed.

**Example (hat-check).** $n$ people's hats are handed back in a random order. The expected number of people who get their own hat back: person $i$ does with probability $1/n$, so the expectation is $n \cdot \frac1n = 1$, whatever $n$ is.

**Example.** Two dice: $E(\text{sum}) = 3.5 + 3.5 = 7$.

---

## Key Takeaways

- With equally likely outcomes, $P(E) = |E|/|S|$: probability becomes counting. Pick a sample space whose outcomes really are equally likely.
- $P(\overline{E}) = 1 - P(E)$, and "at least one" is usually $1 - P(\text{none})$.
- $P(E \mid F) = P(E \cap F)/P(F)$; independence means $P(E \cap F) = P(E)P(F)$; mutually exclusive events are not independent.
- Bayes' theorem reverses a conditional probability; a rare condition makes most positives false.
- $n$ independent trials: $P(k \text{ successes}) = \binom{n}{k}p^k(1-p)^{n-k}$, with mean $np$.
- Expectation is linear even for dependent variables; count with indicators.
