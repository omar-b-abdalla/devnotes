---
status: "published"
---

# Chapter 8: Discrete-Log Cryptography: Diffie–Hellman, ElGamal and Elliptic Curves

## Table of Contents

- [Why this chapter exists](#why-this-chapter-exists)
- [8.1 The setting: a cyclic group](#81-the-setting-a-cyclic-group)
- [8.2 Diffie–Hellman key exchange](#82-diffiehellman-key-exchange)
  - [Worked example](#worked-example)
- [8.3 The man in the middle, and forward secrecy](#83-the-man-in-the-middle-and-forward-secrecy)
- [8.4 Why the group matters: a DDH failure](#84-why-the-group-matters-a-ddh-failure)
- [8.5 ElGamal encryption](#85-elgamal-encryption)
  - [Worked example](#worked-example-1)
  - [Properties](#properties)
- [8.6 Elliptic curves](#86-elliptic-curves)
  - [The group law](#the-group-law)
  - [Worked example: a curve with 13 points](#worked-example-a-curve-with-13-points)
- [8.7 Elliptic-curve Diffie–Hellman](#87-elliptic-curve-diffiehellman)
- [8.8 Why curves won](#88-why-curves-won)
- [8.9 What to use in practice](#89-what-to-use-in-practice)
- [Key takeaways](#key-takeaways)

## Why this chapter exists

RSA's trapdoor came from factoring. This chapter uses the other great hard problem, the **discrete logarithm**. It gives the most important protocol on the internet, Diffie–Hellman key exchange, which runs at the start of almost every secure connection. It also gives an encryption scheme (ElGamal), and through elliptic curves the same security with much shorter keys.

From Chapter 6 we need: groups, the order of an element, generators, and the two-clocks rule (exponents live mod the group order).

---

## 8.1 The setting: a cyclic group

**Cyclic group** $G$ of order $q$ with **generator** $g$: every element is $g^x$ for some $x \in \lbrace 0, \dots, q-1 \rbrace$.

**Discrete log**: for $h \in G$, $\log_g h$ is the $x$ with $g^x = h$.

Two families of groups are used in practice:

1. **Multiplicative groups mod a prime**, usually a large subgroup of prime order $q$ inside $\mathbb{Z}_p^\ast$.
2. **Elliptic curve groups** (8.6).

The three related assumptions (from Chapter 6):

- **DLOG**: given $g^x$, find $x$.
- **CDH**: given $g^a, g^b$, compute $g^{ab}$.
- **DDH**: given $g^a, g^b, z$, decide whether $z = g^{ab}$ or random.

Solving DLOG lets you solve CDH, and solving CDH lets you solve DDH. So DDH is the *strongest* assumption (the easiest problem), and it is the one encryption security needs.

---

## 8.2 Diffie–Hellman key exchange

**Why anyone would want this**: Alice and Bob have never met and share no secret, and everything they send is public. Can they still end up with a shared key? In 1976 Diffie and Hellman showed they can.

**Protocol**:

1. Public parameters: group $G$ and generator $g$.
2. Alice picks a secret $a$ at random and sends $A = g^a$.
3. Bob picks a secret $b$ at random and sends $B = g^b$.
4. Alice computes $B^a = g^{ab}$. Bob computes $A^b = g^{ab}$. That's the shared key.

![Alice and Bob exchange g to the a and g to the b and both compute g to the ab](figures/diffie-hellman-exchange.svg)

*Everything that crosses the dashed line is public. The secrets $a$ and $b$ never leave their owners.*

### Worked example

$p = 29$, $g = 2$ (a generator of $\mathbb{Z}_{29}^\ast$, order 28).

- Alice: $a = 7$, sends $A = 2^7 \bmod 29 = 12$.
- Bob: $b = 11$, sends $B = 2^{11} \bmod 29 = 18$.
- Alice: $18^7 \bmod 29 = 17$. Bob: $12^{11} \bmod 29 = 17$. Shared key 17 ✓.

| Part | Diffie–Hellman |
|---|---|
| **Construction** | as above; the key is usually hashed before use: $k = H(g^{ab})$ |
| **Attack model** | **Passive** eavesdropper who sees $g, A, B$ |
| **Security goal** | The key is indistinguishable from a random group element (or from random bits, after hashing) |
| **Assumption** | DDH in $G$ (CDH if you only need "can't compute the key") |

---

## 8.3 The man in the middle, and forward secrecy

**Man-in-the-middle (MITM) attack**: Mallory intercepts $A$ and sends Bob her own $g^{m}$, and does the same in the other direction. She now shares one key with Alice and another with Bob, and relays (and reads) everything.

Which part of the card failed? The **attack model**. Plain DH was only claimed secure against passive attackers. An active attacker is outside it.

**Fix: authenticated key exchange.** Each side signs its DH value, or the whole transcript, with a long-term signing key that the other side trusts, for example via a certificate. TLS 1.3 does exactly this.

**Forward secrecy** (in key exchange): if a long-term signing key is stolen *later*, past session keys stay safe. This holds when each session uses fresh, **ephemeral** $a, b$ that are deleted afterwards. The thief can impersonate you in the future, but can't decrypt recorded past traffic. (Chapter 11's group properties are called forward and backward *confidentiality*. Some texts call them forward/backward secrecy, which clashes with this meaning, so keep the two apart.)

---

## 8.4 Why the group matters: a DDH failure

DDH is **false** in the full group $\mathbb{Z}_p^\ast$, and the reason is quadratic residues (Chapter 6).

**Fact**: if $g$ generates $\mathbb{Z}_p^\ast$, then $g^x$ is a QR exactly when $x$ is even. Euler's criterion checks this publicly in one exponentiation.

**Distinguisher**: given $(g^a, g^b, z)$, compute the parities of $a$ and $b$ from Euler's criterion. The true key $g^{ab}$ is a QR exactly when $ab$ is even, which happens with probability $3/4$. A random $z$ is a QR with probability $1/2$. Predicting "QR iff $a$ or $b$ is even" and checking $z$ gives a clear advantage. (Counting all pairs in $\mathbb{Z}_{23}^\ast$ with $g = 5$ gives exactly 3/4.)

**Fix**: work in a subgroup of **prime order** $q$. A common choice is a safe prime $p = 2q + 1$, using only the QRs mod $p$. Then there's no small structure for this trick to exploit, and DDH is believed to hold.

---

## 8.5 ElGamal encryption

**Why anyone would want this**: DH gives a shared key, but sometimes you want to send an encrypted message to someone who isn't online. ElGamal turns DH into public-key encryption. The recipient's public key acts as their half of a DH exchange done in advance.

| Part | ElGamal |
|---|---|
| **Construction** | **Gen**: secret $x$, public $h = g^x$. **Enc** $m \in G$: pick random $r$; output $(c_1, c_2) = (g^r,\; m \cdot h^r)$. **Dec**: $m = c_2 \cdot (c_1^x)^{-1}$. |
| **Attack model** | Chosen-plaintext |
| **Security goal** | CPA security |
| **Assumption** | DDH in $G$ |

**Correctness**: $c_1^x = g^{rx} = h^r$, which is exactly the mask that was multiplied in.

**Intuition**: $h^r$ is a fresh DH key between the sender's one-time $r$ and the recipient's $x$. Under DDH it looks random, so it masks $m$ like a one-time pad (Chapter 3) in the group.

### Worked example

$p = 29$, $g = 2$, secret $x = 7$, public $h = 12$. Encrypt $m = 5$ with $r = 3$:

- $c_1 = 2^3 = 8$
- $c_2 = 5 \cdot 12^3 \bmod 29 = 5 \cdot 17 = 85 \equiv 27$

Decrypt: $c_1^x = 8^7 \bmod 29 = 17$, and $27 \cdot 17^{-1} \bmod 29 = 5$ ✓.

(This toy uses the full group $\mathbb{Z}_{29}^\ast$, which 8.4 says is not DDH-secure. It only illustrates the arithmetic.)

### Properties

- **Randomized**: fresh $r$ each time, as CPA security requires.
- **Ciphertext is twice as long** as the message.
- **Multiplicatively homomorphic / malleable**: $(c_1, 2c_2)$ decrypts to $2m$. So ElGamal is **not** CCA-secure as is. This same property is useful in voting and mix-nets.

---

## 8.6 Elliptic curves

**Why anyone would want this**: in $\mathbb{Z}_p^\ast$, discrete logs can be computed by sub-exponential "index calculus" algorithms, so the primes must be 2048+ bits. On well-chosen elliptic curves, the best known attacks are generic ones costing about $\sqrt{q}$. A 256-bit curve therefore gives about 128-bit security.

**Elliptic curve** over $\mathbb{F}_p$ (integers mod a prime $p > 3$): the set of points $(x, y)$ with

$$
y^2 = x^3 + ax + b \pmod p,
$$

where $4a^3 + 27b^2 \not\equiv 0$ (no cusps or self-crossings), together with an extra **point at infinity** $\mathcal{O}$, which acts as the identity (the "zero").

### The group law

Over the real numbers the rule is geometric. Draw the line through $P$ and $Q$. It meets the curve at a third point $R$. Reflect $R$ across the x-axis to get $P + Q$.

![The curve y squared equals x cubed minus x plus 1 with the chord through P and Q](figures/elliptic-curve-chord.svg)

*Here $P = (0, -1)$ and $Q = (1, 1)$. The line through them is $y = 2x - 1$, it meets the curve again at $R = (3, 5)$, and so $P + Q = (3, -5)$.*

Special cases:

- $P + (-P) = \mathcal{O}$, where $-P$ is the reflection $(x, -y)$. The line is vertical.
- $P + P$ (doubling) uses the tangent line at $P$.
- $P + \mathcal{O} = P$.

**Formulas** (all arithmetic mod $p$; division means multiplying by an inverse):

$$
\lambda = \begin{cases} \dfrac{y_Q - y_P}{x_Q - x_P} & P \ne Q \\ \dfrac{3x_P^2 + a}{2y_P} & P = Q \end{cases}
\qquad
x_{P+Q} = \lambda^2 - x_P - x_Q, \qquad y_{P+Q} = \lambda(x_P - x_{P+Q}) - y_P.
$$

### Worked example: a curve with 13 points

Take $y^2 = x^3 + x + 6$ over $\mathbb{F}_{13}$, so $a = 1$, $b = 6$. Check that it is non-singular: $4 \cdot 1 + 27 \cdot 36 = 976 \equiv 1 \ne 0$ ✓.

The curve has 12 affine points plus $\mathcal{O}$, so 13 points in total:

$(2,4)$, $(2,9)$, $(3,6)$, $(3,7)$, $(4,3)$, $(4,10)$, $(9,4)$, $(9,9)$, $(11,3)$, $(11,10)$, $(12,2)$, $(12,11)$.

**Doubling** $P = (2, 4)$: $\lambda = (3 \cdot 4 + 1)/(2 \cdot 4) = 13/8 \equiv 0$. So $x = 0 - 4 = -4 \equiv 9$ and $y = 0 - 4 \equiv 9$, giving $2P = (9, 9)$.

**Adding** $P = (2, 4)$ and $Q = (3, 6)$: $\lambda = (6 - 4)/(3 - 2) = 2$. So $x = 4 - 2 - 3 = -1 \equiv 12$ and $y = 2(2 - 12) - 4 = -24 \equiv 2$, giving $P + Q = (12, 2)$.

**Multiples of $P$**: $P, 2P, \dots$ run through $(2,4)$, $(9,9)$, $(11,10)$, $(12,11)$, $(3,7)$, $(4,3)$, $(4,10)$, $(3,6)$, $(12,2)$, $(11,3)$, $(9,4)$, $(2,9)$, then $13P = \mathcal{O}$. Since 13 is prime, every point except $\mathcal{O}$ generates the whole group.

**Scalar multiplication** $kP$ means adding $P$ to itself $k$ times. It is computed by **double-and-add**, the curve version of square-and-multiply (Chapter 6).

**Elliptic curve discrete log (ECDLP)**: given $P$ and $Q = kP$, find $k$.

---

## 8.7 Elliptic-curve Diffie–Hellman

Diffie–Hellman works unchanged, with “$g^a$” replaced by “$aP$”.

**Worked example** (curve above, $P = (2, 4)$):

- Alice: $a = 3$, sends $3P = (11, 10)$.
- Bob: $b = 5$, sends $5P = (3, 7)$.
- Both compute $15P = 2P = (9, 9)$, since $15 \equiv 2 \pmod{13}$. That's the two-clocks rule again: scalars live mod the group order.

---

## 8.8 Why curves won

| Security level | Symmetric key | RSA / DH modulus | Elliptic curve |
|---|---|---|---|
| 112-bit | 112 | 2048 | 224 |
| 128-bit | 128 | 3072 | 256 |
| 256-bit | 256 | 15360 | 512 |

(Values follow NIST SP 800-57 Part 1. The curve column gives the smallest size in each NIST range.)

Smaller keys mean less bandwidth, faster operations and smaller certificates. Curves you'll meet:

- **P-256** (NIST): TLS, government use.
- **Curve25519 / X25519** (key exchange) and **Ed25519** (signatures): TLS 1.3, Signal, SSH, WireGuard. Designed to be easy to implement in constant time.
- **secp256k1**: Bitcoin and Ethereum signatures.

**A warning about signatures**: ECDSA (elliptic-curve signatures) needs a fresh secret random number for every signature. Sony reused one in the PlayStation 3 (2010), and anyone could solve for the private key from two signatures. Chapter 10 shows the same algebra in Schnorr's protocol. Modern implementations derive the nonce deterministically from the key and message (RFC 6979, Ed25519).

---

## 8.9 What to use in practice

- Key exchange: **X25519** (or ECDHE with P-256), always authenticated, always ephemeral.
- Public-key encryption: **hybrid**. Do ECDH with an ephemeral key, hash the result into a symmetric key, then encrypt with an AEAD (the HPKE standard, RFC 9180, does this).
- Libraries: Python `cryptography` (`x25519`, `ed25519`), PyNaCl / libsodium (`Box`, `SealedBox`).

---

## Key takeaways

- **DLOG ⇒ CDH ⇒ DDH** in difficulty. Encryption relies on DDH, the strongest assumption.
- **Diffie–Hellman**: $g^a, g^b \to g^{ab}$. Secure against eavesdroppers, but needs **authentication** against a man in the middle. Ephemeral keys give **forward secrecy**.
- DDH fails in all of $\mathbb{Z}_p^\ast$ (QR parity leak), so use a **prime-order subgroup**.
- **ElGamal**: $(g^r, m h^r)$. CPA-secure under DDH, randomized, malleable.
- **Elliptic curves**: chord-and-tangent addition, double-and-add, ECDLP. A 256-bit curve $\approx$ 3072-bit RSA.
