---
status: "published"
---

# Chapter 6: Number Theory for Cryptography

## Table of Contents

- [Why this chapter exists](#why-this-chapter-exists)
- [6.1 Divisibility and the gcd](#61-divisibility-and-the-gcd)
  - [Euclid's algorithm](#euclids-algorithm)
  - [Extended Euclid](#extended-euclid)
- [6.2 Modular arithmetic](#62-modular-arithmetic)
- [6.3 Inverses](#63-inverses)
- [6.4 Fast exponentiation](#64-fast-exponentiation)
- [6.5 Fermat, Euler and the two clocks](#65-fermat-euler-and-the-two-clocks)
- [6.6 Groups, order and generators](#66-groups-order-and-generators)
  - [Worked example: the multiplicative group mod 11](#worked-example-the-multiplicative-group-mod-11)
- [6.7 Taking roots](#67-taking-roots)
- [6.8 Square roots and quadratic residues](#68-square-roots-and-quadratic-residues)
- [6.9 The Chinese remainder theorem](#69-the-chinese-remainder-theorem)
- [6.10 The hard problems](#610-the-hard-problems)
- [6.11 A first construction: a hash from discrete log](#611-a-first-construction-a-hash-from-discrete-log)
- [Key takeaways](#key-takeaways)

## Why this chapter exists

Everything up to Chapter 5 assumed Alice and Bob already share a secret key. To get rid of that assumption, we need functions that are **easy to compute but hard to undo**, ideally with a secret "trapdoor" that makes undoing easy for one person. The best-studied candidates come from the arithmetic of whole numbers on a clock. This chapter builds that arithmetic from scratch, one tool at a time, and ends with the hard problems that Chapters 7–10 rest on.

---

## 6.1 Divisibility and the gcd

**Divides**: $a \mid b$ means $b = a \cdot c$ for some integer $c$.

**Prime**: an integer $p > 1$ whose only positive divisors are 1 and $p$.

**Greatest common divisor** $\gcd(a, b)$: the largest integer dividing both $a$ and $b$. If $\gcd(a, b) = 1$, then $a$ and $b$ are **coprime**.

### Euclid's algorithm

**Key fact**: $\gcd(a, b) = \gcd(b, a \bmod b)$, because anything dividing $a$ and $b$ also divides the remainder $a - qb$, and vice versa.

**Worked example**: $\gcd(240, 46)$

$$
\begin{aligned}
240 &= 5 \cdot 46 + 10 \\
46 &= 4 \cdot 10 + 6 \\
10 &= 1 \cdot 6 + 4 \\
6 &= 1 \cdot 4 + 2 \\
4 &= 2 \cdot 2 + 0
\end{aligned}
$$

The last non-zero remainder is $\gcd(240, 46) = 2$. The number of steps grows only with the number of *digits*, so this is fast even for 600-digit numbers.

### Extended Euclid

**Bézout's identity**: there are always integers $x, y$ with $ax + by = \gcd(a, b)$.

Running Euclid backwards finds them. For the example, $(-9) \cdot 240 + 47 \cdot 46 = -2160 + 2162 = 2$.

---

## 6.2 Modular arithmetic

**Congruence**: $a \equiv b \pmod N$ means $N \mid (a - b)$, i.e. $a$ and $b$ leave the same remainder when divided by $N$.

**$\mathbb{Z}_N$**: the set $\lbrace 0, 1, \dots, N-1 \rbrace$ with addition and multiplication done "mod $N$": compute normally, then take the remainder.

Think of a clock with $N$ hours: $9 + 5$ on a 12-hour clock is $2$.

Addition, subtraction and multiplication behave as usual, and you may reduce mod $N$ at any point. Division is the tricky one.

---

## 6.3 Inverses

**Multiplicative inverse** of $a$ mod $N$: a number $a^{-1}$ with $a \cdot a^{-1} \equiv 1 \pmod N$.

**When it exists**: exactly when $\gcd(a, N) = 1$. Why: if $ax + Ny = 1$ (Bézout), then $ax \equiv 1$, so $x$ is the inverse. If $\gcd(a, N) = d > 1$, every multiple of $a$ mod $N$ is a multiple of $d$, so it can never be 1.

**Worked example**: $7^{-1} \bmod 26$.

Extended Euclid gives $3 \cdot 26 + (-11) \cdot 7 = 1$. So $7^{-1} \equiv -11 \equiv 15$.

Check: $7 \cdot 15 = 105 = 4 \cdot 26 + 1$ ✓.

**$\mathbb{Z}_N^\ast$**: the set of elements of $\mathbb{Z}_N$ that have inverses (those coprime to $N$).

**Euler's phi function** $\varphi(N) = |\mathbb{Z}_N^\ast|$. Useful values:

- $\varphi(p) = p - 1$ for a prime $p$, since everything except 0 is invertible.
- $\varphi(pq) = (p-1)(q-1)$ for distinct primes $p, q$.

Example: $\varphi(15) = 2 \cdot 4 = 8$. The elements are $\lbrace 1, 2, 4, 7, 8, 11, 13, 14 \rbrace$.

---

## 6.4 Fast exponentiation

We'll constantly compute $a^e \bmod N$ with huge $e$. Multiplying $a$ by itself $e$ times is hopeless for 2048-bit $e$.

**Square-and-multiply**: write $e$ in binary, compute $a, a^2, a^4, a^8, \dots$ by repeated squaring, and multiply together the powers matching 1-bits.

**Worked example**: $3^{13} \bmod 17$, with $13 = 1101_2 = 8 + 4 + 1$.

- $3^1 = 3$
- $3^2 = 9$
- $3^4 = 81 \equiv 13$
- $3^8 = 169 \equiv 16$

So $3^{13} = 3^8 \cdot 3^4 \cdot 3^1 \equiv 16 \cdot 13 \cdot 3 = 624 \equiv 12 \pmod{17}$.

**Cost**: about $2 \log_2 e$ multiplications. For a 2048-bit exponent that's around 4,000 multiplications, which takes milliseconds.

**Implementation warning**: the plain algorithm does an extra multiply only on 1-bits. Its timing therefore leaks the bits of a secret exponent. Real libraries use constant-time variants such as the Montgomery ladder.

---

## 6.5 Fermat, Euler and the two clocks

**Fermat's little theorem**: if $p$ is prime and $p \nmid a$, then $a^{p-1} \equiv 1 \pmod p$.

**Euler's theorem** (the general version): if $\gcd(a, N) = 1$, then $a^{\varphi(N)} \equiv 1 \pmod N$.

*Proof idea (counting argument).* Multiplying every element of $\mathbb{Z}_N^\ast$ by $a$ just shuffles them, because multiplication by an invertible $a$ is a bijection. So the product of all elements equals $a^{\varphi(N)}$ times the same product. Cancel the product, and $a^{\varphi(N)} = 1$.

**Why this matters: exponents live on a different clock.** Since $a^{\varphi(N)} = 1$, exponents can be reduced mod $\varphi(N)$:

$$
a^e \equiv a^{e \bmod \varphi(N)} \pmod N.
$$

**Worked example**: $3^{100} \bmod 17$. Here $\varphi(17) = 16$ and $100 \bmod 16 = 4$, so $3^{100} \equiv 3^4 \equiv 13$.

![A 16-position clock for exponents and a 17-position clock for values](figures/two-clocks.svg)

*The exponent 100 wraps around the small clock to 4, so $3^{100}$ and $3^4$ land on the same value, 13.*

**The rule to remember**: the numbers live mod $N$; the exponents live mod $\varphi(N)$. Mixing them up is the most common mistake in RSA and Diffie–Hellman calculations.

---

## 6.6 Groups, order and generators

**Group**: a set with an operation that is associative, has an identity, and gives every element an inverse. $\mathbb{Z}_N^\ast$ under multiplication is one. Chapter 8 uses a very different-looking group, the points of an elliptic curve.

**Order of an element** $g$: the smallest $k > 0$ with $g^k = 1$. It always divides the size of the group (Lagrange's theorem).

**Generator** (also *primitive root*): an element whose powers hit every element of the group. A group with a generator is **cyclic**. $\mathbb{Z}_p^\ast$ is cyclic for every prime $p$.

### Worked example: the multiplicative group mod 11

Powers of 2 mod 11: $1, 2, 4, 8, 5, 10, 9, 7, 3, 6$, then back to 1. All ten elements appear, so 2 is a generator.

Powers of 3 mod 11: $1, 3, 9, 5, 4$, then back to 1. That's only 5 elements, so the order of 3 is 5 and 3 is not a generator.

The generators of $\mathbb{Z}_{11}^\ast$ are 2, 6, 7 and 8.

**Generator test**: $g$ generates $\mathbb{Z}_p^\ast$ exactly when $g^{(p-1)/q} \ne 1$ for every prime $q$ dividing $p - 1$.

For $p = 11$, $p - 1 = 10 = 2 \cdot 5$:

- $2^{5} = 32 \equiv 10 \ne 1$ and $2^{2} = 4 \ne 1$, so 2 is a generator ✓.
- $3^{5} = 243 \equiv 1$, so 3 fails.

---

## 6.7 Taking roots

**$e$-th root** of $y$ mod $p$: an $x$ with $x^e \equiv y$.

**Theorem**: if $\gcd(e, p - 1) = 1$, every $y \in \mathbb{Z}_p^\ast$ has exactly one $e$-th root, namely

$$
x = y^{d} \quad\text{where } d = e^{-1} \bmod (p - 1).
$$

*Why*: $x^e = y^{de}$. Since $de \equiv 1 \pmod{p-1}$, the exponent clock gives $y^{de} = y^1 = y$.

**Worked example**: cube root of 5 mod 11. $\gcd(3, 10) = 1$ and $3 \cdot 7 = 21 \equiv 1 \pmod{10}$, so $d = 7$. Then $x = 5^7 \equiv 3$. Check: $3^3 = 27 \equiv 5$ ✓.

Note that $d$ is the inverse mod $p - 1$ (the exponent clock), not mod $p$.

**The same idea mod $N = pq$**: take $d = e^{-1} \bmod \varphi(N)$. But computing $\varphi(N)$ requires knowing $p$ and $q$. That asymmetry is exactly RSA (Chapter 7).

---

## 6.8 Square roots and quadratic residues

**Quadratic residue (QR)** mod $p$: a number $a \in \mathbb{Z}_p^\ast$ that is a square, i.e. $a \equiv x^2$ for some $x$.

**Worked example**: squares mod 11 of $1, \dots, 10$ give $\lbrace 1, 3, 4, 5, 9 \rbrace$. Exactly half of $\mathbb{Z}_{11}^\ast$, because $x$ and $-x$ have the same square.

**Euler's criterion**: for an odd prime $p$, $a^{(p-1)/2} \equiv +1$ if $a$ is a QR and $\equiv -1$ if not.

- $3^5 = 243 \equiv 1 \pmod{11}$, so 3 is a QR ✓ ($5^2 = 25 \equiv 3$).
- $2^5 \equiv 10 \equiv -1$, so 2 is not a QR.

**Legendre symbol** $\left(\frac{a}{p}\right)$: shorthand for that $\pm 1$.

**Finding square roots when $p \equiv 3 \pmod 4$**: $x = a^{(p+1)/4}$. For $a = 5$, $p = 11$: $x = 5^3 = 125 \equiv 4$, and $4^2 = 16 \equiv 5$ ✓.

**Modulo $N = pq$**: $a$ is a QR mod $N$ exactly when it is a QR mod $p$ **and** mod $q$. The **Jacobi symbol** $\left(\frac{a}{N}\right) = \left(\frac{a}{p}\right)\left(\frac{a}{q}\right)$ can be computed *without* knowing $p, q$. But a value of $+1$ doesn't tell you whether $a$ is a QR, because $(-1)(-1) = +1$ too. That gap powers the Goldwasser–Micali scheme (Chapter 7).

---

## 6.9 The Chinese remainder theorem

**Chinese remainder theorem (CRT)**: if $N = pq$ with $\gcd(p, q) = 1$, then knowing $x \bmod p$ and $x \bmod q$ determines $x \bmod N$ uniquely. Formally, $\mathbb{Z}_N \cong \mathbb{Z}_p \times \mathbb{Z}_q$.

**Worked example**: $x \equiv 2 \pmod 3$ and $x \equiv 3 \pmod 5$ give $x = 8 \pmod{15}$.

**Use**: computations mod $N$ can be split into two half-size computations mod $p$ and mod $q$, about 4× faster. RSA decryption does this. It also explains why QR mod $N$ means QR mod both primes.

---

## 6.10 The hard problems

These are the **assumptions** of public-key cryptography. None is proven hard. We believe them because decades of serious attempts have failed.

| Problem | Given | Find | Used by |
|---|---|---|---|
| **Factoring** | $N = pq$ | $p, q$ | RSA, GM (indirectly) |
| **RSA problem** | $N, e, y$ | $x$ with $x^e \equiv y \pmod N$ | RSA |
| **Quadratic residuosity** | $N$, $a$ with Jacobi $+1$ | is $a$ a QR? | Goldwasser–Micali |
| **Discrete log (DLOG)** | $g, h$ in a cyclic group | $x$ with $g^x = h$ | Schnorr, DLOG hash |
| **Computational DH (CDH)** | $g^a, g^b$ | $g^{ab}$ | Diffie–Hellman |
| **Decisional DH (DDH)** | $g^a, g^b, z$ | is $z = g^{ab}$ or random? | ElGamal |

Toy DLOG: $2^x \equiv 9 \pmod{11}$ has $x = 6$, found by trying all powers. For a 2048-bit prime (or a 256-bit elliptic curve), no known algorithm finishes in any reasonable time.

**Scale of factoring today**: RSA-250 (829 bits) stood as the record from 2020 until September 2026, when RSA-260 (862 bits) was factored, with a reported RSA-896 (896 bits) following weeks later (as of December 2026). Even that is far from 2048 bits, which is why 2048-bit moduli are the current minimum.

**Quantum caveat**: Shor's algorithm would solve factoring and discrete log efficiently on a large quantum computer. That is why post-quantum schemes (lattices, hash-based signatures) are being standardized.

---

## 6.11 A first construction: a hash from discrete log

To see an assumption doing work, here is a collision-resistant hash built from DLOG.

| Part | DLOG-based hash |
|---|---|
| **Construction** | Public: a group of prime order $q$ with generator $g$, and a random element $h$. $H(x_1, x_2) = g^{x_1} h^{x_2}$ for $x_1, x_2 \in \mathbb{Z}_q$. |
| **Attack model** | Anyone; all parameters are public |
| **Security goal** | Collision resistance |
| **Assumption** | DLOG is hard in the group |

**Reduction**: suppose someone finds a collision $(x_1, x_2) \ne (x_1', x_2')$ with $g^{x_1} h^{x_2} = g^{x_1'} h^{x_2'}$. Then $g^{x_1 - x_1'} = h^{x_2' - x_2}$. Here $x_2 \ne x_2'$, since otherwise $x_1 = x_1'$ too. Since $q$ is prime, $x_2' - x_2$ is invertible mod $q$, and

$$
\log_g h = \frac{x_1 - x_1'}{x_2' - x_2} \bmod q.
$$

So a collision finder becomes a DLOG solver.

**Worked example**: in $\mathbb{Z}_{23}^\ast$, $g = 2$ has order $q = 11$. Take $h = 13$. The inputs $(1, 1)$ and $(8, 0)$ collide: $2 \cdot 13 = 26 \equiv 3$ and $2^8 = 256 \equiv 3$. The reduction outputs $\log_2 13 = (1 - 8)/(0 - 1) = 7$, and indeed $2^7 = 128 \equiv 13 \pmod{23}$ ✓.

---

## Key takeaways

- **Euclid** finds gcds fast. **Extended Euclid** finds inverses, which exist iff $\gcd(a, N) = 1$.
- **Square-and-multiply** computes $a^e \bmod N$ in $O(\log e)$ steps. Make it constant-time for secrets.
- **Two clocks**: values mod $N$, exponents mod $\varphi(N)$ (or mod the group order).
- **$e$-th roots** mod $p$ exist uniquely when $\gcd(e, p-1) = 1$: use $d = e^{-1} \bmod (p-1)$.
- **QRs** are half of $\mathbb{Z}_p^\ast$, detected by Euler's criterion. Mod $N = pq$ the Jacobi symbol isn't enough.
- **Assumptions**: factoring, RSA, QR, DLOG, CDH, DDH. All are believed hard; none is proven.
