---
status: "published"
---

# Chapter 9: Computing Together in Secret: Secret Sharing and Multiparty Computation

## Table of Contents

- [Why this chapter exists](#why-this-chapter-exists)
- [9.1 What "secure" means here](#91-what-secure-means-here)
- [9.2 Additive secret sharing](#92-additive-secret-sharing)
  - [Worked example: average salary](#worked-example-average-salary)
- [9.3 Shamir secret sharing](#93-shamir-secret-sharing)
  - [Worked example: 2-out-of-3 sharing mod 13](#worked-example-2-out-of-3-sharing-mod-13)
  - [Computing on shares](#computing-on-shares)
- [9.4 Oblivious transfer](#94-oblivious-transfer)
  - [OT from Diffie–Hellman](#ot-from-diffiehellman)
  - [Worked example: OT mod 23](#worked-example-ot-mod-23)
- [9.5 Oblivious PRFs](#95-oblivious-prfs)
  - [Worked example](#worked-example)
- [9.6 The millionaires' problem](#96-the-millionaires-problem)
  - [Worked example (3-bit numbers)](#worked-example-3-bit-numbers)
- [9.7 Private set intersection](#97-private-set-intersection)
  - [DH-based PSI](#dh-based-psi)
  - [Worked example (group mod 23)](#worked-example-group-mod-23)
- [9.8 The toolbox at a glance](#98-the-toolbox-at-a-glance)
- [Key takeaways](#key-takeaways)

## Why this chapter exists

Until now the enemy sat *outside*: an eavesdropper on the wire. This chapter handles a different situation, where the parties themselves don't fully trust each other. Several people want to compute something from their private inputs (an average salary, the winner of an auction, the contacts they share) without anyone revealing their input. It sounds impossible. It isn't. The tools are secret sharing, oblivious transfer and oblivious PRFs, and together they can compute *any* function.

From earlier chapters we need: modular arithmetic (Chapter 6), Diffie–Hellman and its assumptions (Chapter 8), and the "uniform mask hides everything" idea from the one-time pad (Chapter 3).

---

## 9.1 What "secure" means here

**Secure multiparty computation (MPC)**: $n$ parties with private inputs $x_1, \dots, x_n$ jointly compute $f(x_1, \dots, x_n)$ so that each learns the output and nothing more.

"Nothing more" needs a careful definition, because the output itself leaks something. If the average of two salaries is 60 and you know yours is 50, you now know the other is 70. That leak is unavoidable, so it's allowed.

**Ideal world**: a perfectly trusted third party collects the inputs, computes $f$, and hands out only the output.

**Real world**: no trusted party; just the parties running a protocol.

**Security (ideal/real paradigm)**: a protocol is secure if anything an adversary can learn or do in the real world, it could also learn or do in the ideal world. Formally: for every real adversary there is a **simulator** that, playing in the ideal world with only the corrupted parties' inputs and outputs, produces a view indistinguishable from the real one.

![Ideal world with a trusted party next to the real world with only protocol messages](figures/ideal-vs-real-world.svg)

*The ideal world is the specification. The protocol is secure if whatever an attacker can do in the real world, it could also do in the ideal one.*

**Adversary types**:

- **Semi-honest** (honest-but-curious): follows the protocol exactly but tries to learn extra from what it sees.
- **Malicious**: may deviate arbitrarily: send wrong values, abort, lie about inputs.

Protocols also specify how many parties may be corrupted, for example "secure if fewer than half are corrupt".

---

## 9.2 Additive secret sharing

**Secret sharing**: splitting a secret into **shares** given to different parties, so that authorised groups can rebuild it and unauthorised groups learn nothing.

**Additive sharing** mod $M$: to share $s$ among $n$ parties, pick $n - 1$ random shares and set the last one so that all $n$ add up to $s$ mod $M$. Any $n - 1$ shares are uniformly random and reveal nothing (one-time-pad argument). All $n$ together give $s$.

### Worked example: average salary

Three colleagues, A, B and C, with salaries 50, 70 and 90 (in thousands), work mod $M = 1000$. Each splits their salary into three shares and gives one share to each person (keeping one):

| Owner | share to A | share to B | share to C | sum mod 1000 |
|---|---|---|---|---|
| A (50) | 312 | 905 | 833 | 50 |
| B (70) | 118 | 640 | 312 | 70 |
| C (90) | 777 | 450 | 863 | 90 |

Each person adds up the column they received and announces only that sum:

- A: $312 + 118 + 777 = 1207 \equiv 207$
- B: $905 + 640 + 450 = 1995 \equiv 995$
- C: $833 + 312 + 863 = 2008 \equiv 8$

Total: $207 + 995 + 8 = 1210 \equiv 210$. The average is 70, and nobody's salary was revealed.

| Part | Additive-sharing sum |
|---|---|
| **Construction** | as above |
| **Attack model** | Semi-honest; up to $n - 1$ parties may collude (but they then learn the others' total from the output, as in the ideal world) |
| **Security goal** | Learn only the sum |
| **Assumption** | None computational (private channels between pairs) |

---

## 9.3 Shamir secret sharing

**Why anyone would want this**: additive sharing needs *all* $n$ shares, so one lost share destroys the secret. Often we want **threshold** behaviour, where any $t$ of $n$ can recover the secret. This matters for backing up a master key across 5 servers so any 3 can restore it.

**Key fact**: $t$ points determine a unique polynomial of degree $t - 1$. Two points fix a line, three fix a parabola. But $t - 1$ points fit *every* possible value at $x = 0$ equally well.

**Shamir's $(t, n)$ scheme** over $\mathbb{Z}_p$ (with prime $p > n$):

- **Share** $s$: pick a random polynomial $f(x) = s + a_1 x + \dots + a_{t-1} x^{t-1}$. Party $i$ gets the point $(i, f(i))$.
- **Reconstruct**: any $t$ parties interpolate $f$ and read off $f(0) = s$.

**Lagrange interpolation at 0**: with share points $x_1, \dots, x_t$,

$$
s = \sum_{i} y_i \, \lambda_i, \qquad \lambda_i = \prod_{j \ne i} \frac{0 - x_j}{x_i - x_j} \pmod p.
$$

The weights $\lambda_i$ depend only on *which* parties showed up, not on the shares.

### Worked example: 2-out-of-3 sharing mod 13

Secret $s = 7$, random line $f(x) = 7 + 4x$. Shares: $(1, 11)$, $(2, 2)$, $(3, 6)$.

Reconstruct from parties 1 and 3:

- $\lambda_1 = \dfrac{0 - 3}{1 - 3} = \dfrac{3}{2} = 3 \cdot 2^{-1} = 3 \cdot 7 = 21 \equiv 8$
- $\lambda_3 = \dfrac{0 - 1}{3 - 1} = -\dfrac{1}{2} \equiv -7 \equiv 6$
- $s = 11 \cdot 8 + 6 \cdot 6 = 124 \equiv 7$ ✓

Note that the weights use the party *numbers* $x_i$, not the share values.

![The line 7 + 4x with the three shares on it and other lines through the first share](figures/shamir-line.svg)

*The picture is drawn before reducing mod 13, so the shares 2 and 6 appear as 15 and 19. Through share 1 alone there's a line for every possible secret.*

**Privacy (counting argument)**: one share $(1, 11)$ lies on exactly one line $s' + a x$ for each possible secret $s' \in \mathbb{Z}_{13}$: take $a = 11 - s'$. With $a$ uniform, all secrets are equally likely. So a single share reveals nothing: **perfect secrecy**, as in Chapter 3.

### Computing on shares

**Addition is free**: if everyone adds their shares of $s$ and of $s'$, the results are shares of $s + s'$, because adding two lines gives a line.

*Example*: share $s' = 5$ with $g(x) = 5 + 2x$: $(1, 7), (2, 9), (3, 11)$. Adding pointwise gives $(1, 5), (2, 11), (3, 4)$. From parties 1 and 2 the line through $(1,5), (2,11)$ has slope 6 and intercept $5 - 6 \equiv 12 = 7 + 5$ ✓.

**Multiplication needs interaction**: if each party multiplies its two shares, the results are points on the product polynomial $fg$. Its constant term is the product of the secrets, but two things go wrong:

1. **Degree**: $fg$ has degree $2(t-1)$, so $2t - 1$ shares are now needed to recover it, not $t$.
2. **Distribution**: $fg$ is not a uniformly random polynomial, so its shares can leak information.

*Example*: with $f = 7 + 4x$ and $g = 5 + 2x$, the products of the shares are $(1, 12), (2, 5), (3, 1)$. These lie on $fg = 9 + 8x + 8x^2 \pmod{13}$, whose constant term is $7 \cdot 5 = 35 \equiv 9$ ✓. Using only parties 1 and 2 with the line weights $\lambda_1 = 2, \lambda_2 = -1$ gives $2 \cdot 12 - 5 = 19 \equiv 6$ ✗. All three, with weights $3, -3, 1$, give $36 - 15 + 1 = 22 \equiv 9$ ✓.

The fix (BGW, 1988) is a round of interaction in which the parties re-share and re-randomise the product so it is back on a fresh random polynomial of degree $t - 1$. With addition for free and multiplication by interaction, you can evaluate any arithmetic circuit, and that means any function. The cost is one round per layer of multiplications, and BGW needs an honest majority.

| Part | Shamir $(t, n)$ |
|---|---|
| **Construction** | random degree-$(t-1)$ polynomial with $f(0) = s$; shares $f(1), \dots, f(n)$ |
| **Attack model** | Up to $t - 1$ colluding share holders (honest dealer) |
| **Security goal** | Perfect secrecy of $s$; any $t$ recover it |
| **Assumption** | None computational |

**In practice**: splitting root keys and backup keys (HashiCorp Vault's unseal keys, hardware security module backups), threshold signatures for cryptocurrency custody, and MPC frameworks.

---

## 9.4 Oblivious transfer

**1-out-of-2 oblivious transfer (OT)**: a **sender** holds two messages $m_0, m_1$; a **receiver** holds a choice bit $\sigma$.

- The receiver learns $m_\sigma$ and nothing about $m_{1 - \sigma}$ (**sender privacy**).
- The sender learns nothing about $\sigma$ (**receiver privacy**).

**Why anyone would want this**: OT is **complete**. Kilian (1988) showed any two-party computation can be built from OT alone. In Yao's garbled circuits, for instance, OT is how the evaluator gets the keys for its own input bits without revealing them.

**The general shape**: the sender locks $m_0$ under key $k_0$ and $m_1$ under key $k_1$, and sends both. The protocol is arranged so that the receiver can compute exactly one key, and the sender can't tell which.

**A tempting but broken attempt**: the receiver sends two public keys, claiming to know the secret key of only one. A malicious receiver simply generates both key pairs honestly and reads both messages. We need algebra that makes knowing both keys impossible.

### OT from Diffie–Hellman

(This follows the "simplest OT" idea of Chou and Orlandi.)

1. Sender picks secret $a$ and sends $A = g^a$.
2. Receiver picks secret $b$ and sends $B = g^b$ if $\sigma = 0$, or $B = A \cdot g^b$ if $\sigma = 1$.
3. Sender computes two keys, $k_0 = H(B^a)$ and $k_1 = H\big((B / A)^a\big)$. It sends $m_0$ encrypted under $k_0$ and $m_1$ under $k_1$.
4. Receiver computes $k_\sigma = H(A^b)$ and decrypts its message.

**Why the receiver gets its message**: if $\sigma = 0$, $B^a = g^{ab} = A^b$. If $\sigma = 1$, $(B/A)^a = (g^b)^a = A^b$.

**Why it can't get the other**: the other key is $g^{ab - a^2}$ (if $\sigma = 0$) or $g^{ab + a^2}$ (if $\sigma = 1$). Either way the receiver would need $g^{a^2}$ from $A = g^a$ alone, which is a CDH-type problem.

**Why the sender can't tell**: $B$ is a uniformly random group element in both cases.

### Worked example: OT mod 23

We use $p = 23$, $g = 5$, and skip the hash so the keys are visible. Sender: $a = 6$, $A = 5^6 \bmod 23 = 8$.

- **Choice $\sigma = 0$**, receiver $b = 4$: $B = 5^4 = 4$. Sender keys: $k_0 = 4^6 = 2$ and $k_1 = (4 \cdot 8^{-1})^6 = 9$. Receiver: $A^b = 8^4 = 2 = k_0$ ✓.
- **Choice $\sigma = 1$**, same $b$: $B = 8 \cdot 4 = 9$. Sender keys: $k_0 = 9^6 = 3$ and $k_1 = (9 \cdot 8^{-1})^6 = 2$. Receiver: $A^b = 2 = k_1$ ✓.

| Part | DH-based OT |
|---|---|
| **Construction** | as above |
| **Attack model** | Semi-honest. The original paper claimed more, but later analysis (Genç, Iovino and Rial, 2017) showed its stronger, malicious-setting claim does not hold as stated |
| **Security goal** | Sender privacy and receiver privacy |
| **Assumption** | CDH/DDH in the group; $H$ modelled as a random oracle |

An older OT from RSA (Even–Goldreich–Lempel) follows the same shape. The sender offers two random values, the receiver hides its choice behind $k^e$, and only the chosen key can be unwrapped. Real systems use **OT extension**: a few public-key OTs bootstrap millions of cheap ones using only symmetric crypto.

---

## 9.5 Oblivious PRFs

**Pseudorandom function (PRF)** $F_k(x)$: a keyed function that looks random to anyone without $k$.

**Oblivious PRF (OPRF)**: a server holds $k$, a client holds $x$. The client learns $F_k(x)$; the server learns nothing about $x$; the client learns nothing else about $k$.

**DH-based OPRF**: $F_k(x) = H'(H(x)^k)$, where $H$ hashes into a prime-order group.

1. Client picks random $r$ and sends the **blinded** value $u = H(x)^r$.
2. Server returns $v = u^k$.
3. Client **unblinds**: $v^{1/r} = H(x)^k$, with $1/r$ computed mod the group order (two-clocks rule).

### Worked example

Use the subgroup of order 11 in $\mathbb{Z}_{23}^\ast$ (the QRs: $\lbrace 1, 2, 3, 4, 6, 8, 9, 12, 13, 16, 18 \rbrace$). Say $H(x) = 9$, server key $k = 3$, client blind $r = 4$.

- Client sends $9^4 \bmod 23 = 6$.
- Server returns $6^3 \bmod 23 = 9$.
- Client: $r^{-1} \bmod 11 = 3$, and $9^3 \bmod 23 = 16$.
- Check: $H(x)^k = 9^3 \bmod 23 = 16$ ✓.

**In practice**: the OPAQUE password protocol (the server never sees your password, even at registration), Privacy Pass tokens, and private set intersection.

---

## 9.6 The millionaires' problem

**Yao's millionaires' problem** (1982): Alice has $x$, Bob has $y$. They want to learn whether $x > y$ and nothing else.

One clean approach turns comparison into a **set-intersection** question using prefix encodings of the binary representations.

**1-encoding** $S_1(x)$: for every position where $x$ has a 1-bit, the prefix of $x$ up to and including that bit.

**0-encoding** $S_0(y)$: for every position where $y$ has a 0-bit, the prefix of $y$ before that bit followed by a 1.

**Fact**: $x > y$ exactly when $S_1(x) \cap S_0(y) \ne \emptyset$. A shared string marks the first bit where $x$ has 1 and $y$ has 0, with all earlier bits equal.

### Worked example (3-bit numbers)

- $x = 6 = 110$: $S_1(6) = \lbrace 1, 11 \rbrace$. $y = 5 = 101$: $S_0(5) = \lbrace 11 \rbrace$. They share `11`, so $6 > 5$ ✓.
- $x = 5$, $y = 6$: $S_1(5) = \lbrace 1, 101 \rbrace$ and $S_0(6) = \lbrace 111 \rbrace$. Disjoint, so $5 \not> 6$ ✓.
- $x = y = 5$: $S_1(5) = \lbrace 1, 101 \rbrace$ and $S_0(5) = \lbrace 11 \rbrace$. Disjoint, so not greater ✓.

The parties must then test "is the intersection empty?" without showing each other their sets. The **Lin–Tzeng protocol** does this with ElGamal (Chapter 8), using two of its properties:

- **Multiplicative homomorphism**: multiplying ciphertexts multiplies plaintexts, so $E(1) \cdot E(1) = E(1)$.
- **Scalar blinding**: raising $E(m)$ to a random power $k$ gives $E(m^k)$. That keeps a 1 as 1 but turns anything else into a random-looking value.

The protocol in three steps:

1. **Alice builds a table** with two rows (bit value 0 or 1) and one column per bit position. In column $i$, the cell for her actual bit $x_i$ holds $E(1)$, and the other cell holds an encryption of a random number. She sends the table.
2. **Bob tests each string $t \in S_0(y)$**: he multiplies together the cells that $t$'s bits pick out, one per position $t$ covers. The product is $E(1)$ exactly when every bit of $t$ matches Alice's prefix, i.e. when $t \in S_1(x)$. He blinds each product with a fresh random power, pads the list with random ciphertexts up to $n$ entries, shuffles, and sends it back.
3. **Alice decrypts**: if any entry is 1, then $x > y$.

*Example* with $x = 6 = 110$, $y = 5 = 101$: Bob's only string is `11`, which picks the bit-1 cells in the top two positions. Both are $E(1)$ in Alice's table, so the product is $E(1)$. After blinding and shuffling, Alice finds a 1 among her decryptions and learns $6 > 5$.

Bob sees only encryptions, so he learns nothing about $x$. Thanks to the blinding, padding and shuffling, Alice learns only whether *some* entry was 1. The protocol is designed for semi-honest parties.

---

## 9.7 Private set intersection

**Private set intersection (PSI)**: Alice has set $X$, Bob has set $Y$. Alice learns $X \cap Y$ and nothing else about $Y$. Bob learns nothing, or just the size.

**Why the naive approach fails**: exchanging hashes $H(x)$ leaks everything when the domain is small. There are only about $10^{10}$ phone numbers, so Bob hashes them all and inverts Alice's list (a dictionary attack).

### DH-based PSI

The idea: exponentiation **commutes**, $(H(x)^a)^b = (H(x)^b)^a$, but a single exponent hides $H(x)$.

1. Alice sends $H(x)^a$ for each $x \in X$.
2. Bob raises each to $b$ and sends back $H(x)^{ab}$, in the same order, so Alice knows which is which. He also sends $H(y)^b$ for each $y \in Y$, shuffled.
3. Alice raises Bob's values to $a$, getting $H(y)^{ba}$, and checks which match her $H(x)^{ab}$.

### Worked example (group mod 23)

Suppose the toy hash values are ali → 9, sara → 13, noor → 3, lina → 16. Alice has $\lbrace$ali, sara, noor$\rbrace$ with $a = 3$. Bob has $\lbrace$sara, lina, noor$\rbrace$ with $b = 7$.

- Alice sends: ali 16, sara 12, noor 4.
- Bob returns the double encryptions: ali 18, sara 16, noor 8.
- Bob's own, after Alice applies $a$: sara 16, lina 13, noor 8.
- Matches: 16 (sara) and 8 (noor). Intersection = $\lbrace$sara, noor$\rbrace$ ✓.

| Part | DH-based PSI |
|---|---|
| **Construction** | as above |
| **Attack model** | Semi-honest |
| **Security goal** | Alice learns only $X \cap Y$; Bob learns only $\lvert X \rvert$ |
| **Assumption** | DDH; $H$ modelled as a random oracle |

**In practice**: private contact discovery in messaging apps, Google's Private Join and Compute (a variant that also sums values over the intersection) for ad-conversion measurement, and password breach alerting (Thomas et al., 2019), which tests your password against a leak list without sending it.

---

## 9.8 The toolbox at a glance

| Tool | One-line job | Assumption |
|---|---|---|
| Additive sharing | split into random pieces that sum to the secret | none |
| Shamir sharing | any $t$ of $n$ recover; fewer learn nothing; add for free | none |
| Oblivious transfer | receiver gets one of two; sender doesn't learn which | CDH/RSA, random oracle |
| OPRF | evaluate someone's keyed function on your hidden input | DDH-type, random oracle |
| Millionaires | compare without revealing, via prefix sets | depends on the private intersection test |
| PSI | find common items, nothing else | DDH, random oracle |

---

## Key takeaways

- MPC security = **ideal/real paradigm**: a simulator can fake the adversary's view from the allowed output alone.
- **Semi-honest** adversaries follow the protocol; **malicious** ones don't.
- **Shamir**: hide $s$ as $f(0)$ of a random degree-$(t-1)$ polynomial. Lagrange weights use party numbers. Fewer than $t$ shares give perfect secrecy.
- **OT is complete** for two-party computation. DH-based OT hides the choice in a random-looking $B$.
- **OPRF**: blind, exponentiate, unblind (inverse mod the group order).
- **PSI** from commuting exponents; **millionaires** reduces to set intersection.
