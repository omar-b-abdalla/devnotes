---
status: "published"
---

# Chapter 7: Factoring-Based Cryptography: RSA and Goldwasser–Micali

## Table of Contents

- [Why this chapter exists](#why-this-chapter-exists)
- [7.1 The public-key idea](#71-the-public-key-idea)
- [7.2 Textbook RSA](#72-textbook-rsa)
  - [Worked example](#worked-example)
  - [Faster decryption with the CRT](#faster-decryption-with-the-crt)
- [7.3 How RSA relates to factoring](#73-how-rsa-relates-to-factoring)
- [7.4 Why textbook RSA is insecure](#74-why-textbook-rsa-is-insecure)
- [7.5 Fixing RSA encryption: padding](#75-fixing-rsa-encryption-padding)
  - [PKCS#1 v1.5 padding](#pkcs1-v15-padding)
  - [OAEP](#oaep)
- [7.6 RSA signatures](#76-rsa-signatures)
  - [Textbook signatures are forgeable](#textbook-signatures-are-forgeable)
  - [Hash-and-sign](#hash-and-sign)
- [7.7 Goldwasser–Micali: encrypting one bit at a time](#77-goldwassermicali-encrypting-one-bit-at-a-time)
  - [Worked example](#worked-example-1)
  - [Properties](#properties)
- [7.8 RSA in practice](#78-rsa-in-practice)
- [Key takeaways](#key-takeaways)

## Why this chapter exists

Symmetric cryptography needs a shared key, and sharing keys with millions of strangers doesn't scale. **Public-key cryptography** splits the key in two: a public key anyone can use to encrypt or verify, and a private key only its owner holds. This chapter builds public-key encryption and signatures from one assumption, that multiplying primes is easy and splitting the product is hard. It also shows why the "textbook" version is dangerously insecure, and what has to be added to fix it.

The number theory from Chapter 6 is used throughout: inverses, $\varphi$, the two-clocks rule, the CRT and quadratic residues.

---

## 7.1 The public-key idea

**Public-key encryption scheme**: three algorithms.

- $\text{Gen}$ outputs a key pair $(pk, sk)$.
- $\text{Enc}_{pk}(m)$ can be run by anyone.
- $\text{Dec}_{sk}(c)$ can be run only by the key owner.

**Trapdoor one-way function**: a function easy to compute, hard to invert, *except* for someone holding a secret trapdoor.

Security goals are the same games as before (Chapters 3–4), with one twist. The adversary is always given $pk$, so it can encrypt anything it likes. **Chosen-plaintext access is automatic** in the public-key world. A deterministic public-key scheme therefore can't be secure, for the reason given in Chapter 4.

---

## 7.2 Textbook RSA

| Part | Textbook RSA |
|---|---|
| **Construction** | **Gen**: pick large distinct primes $p, q$; set $N = pq$ and $\varphi(N) = (p-1)(q-1)$. Pick $e$ with $\gcd(e, \varphi(N)) = 1$, and compute $d = e^{-1} \bmod \varphi(N)$. Public key $(N, e)$; secret key $d$. **Enc**: $c = m^e \bmod N$. **Dec**: $m = c^d \bmod N$. |
| **Attack model** | Anyone holding $pk$ |
| **Security goal** | Only one-wayness: hard to recover a *random* $m$ from $c$. It is **not** CPA-secure (see 7.4) |
| **Assumption** | The RSA problem: computing $e$-th roots mod $N$ without the factorization is hard |

**Correctness (two-clocks argument)**: $c^d = m^{ed}$. Since $ed \equiv 1 \pmod{\varphi(N)}$, Euler's theorem gives $m^{ed} \equiv m$ when $\gcd(m, N) = 1$. The case where $m$ shares a factor with $N$ also works, via the CRT applied separately mod $p$ and mod $q$. (Boneh & Shoup, Theorem 10.1, proves it this way for every $x$.)

### Worked example

- $p = 13$, $q = 19$, so $N = 247$ and $\varphi(N) = 12 \cdot 18 = 216$.
- $e = 5$ (and $\gcd(5, 216) = 1$ ✓), $d = 5^{-1} \bmod 216 = 173$ (check: $5 \cdot 173 = 865 = 4 \cdot 216 + 1$ ✓).
- Encrypt $m = 10$: $c = 10^5 \bmod 247 = 212$.
- Decrypt: $212^{173} \bmod 247 = 10$ ✓.

### Faster decryption with the CRT

Compute $m_p = c^{d \bmod (p-1)} \bmod p$ and $m_q = c^{d \bmod (q-1)} \bmod q$, then combine them with the CRT. In the example both are 10. Each exponentiation is on half-size numbers with half-size exponents, which is about 4× faster overall.

---

## 7.3 How RSA relates to factoring

- **Factoring ⇒ breaking RSA**: knowing $p, q$ gives $\varphi(N)$, and then $d$.
- **Knowing $d$ ⇒ factoring**: given $d$, there's an efficient randomized algorithm that factors $N$. So recovering the secret key is exactly as hard as factoring.
- **Is decrypting without $d$ as hard as factoring?** Unknown. The RSA *problem* might be easier than factoring. That is why it is stated as its own assumption.

Practical consequence: **never share a modulus** between users. Anyone who knows one $(e, d)$ pair for $N$ can factor it.

---

## 7.4 Why textbook RSA is insecure

Each attack below uses only the public key, or a little more.

**1. It's deterministic.** The same $m$ always gives the same $c$. If the message is "yes" or "no", an attacker encrypts both and compares. That fails CPA security immediately.

**2. It's malleable.** Multiplying ciphertexts multiplies plaintexts:

$$
(m_1^e)(m_2^e) = (m_1 m_2)^e.
$$

*Example*: from $c = 212$ (encrypting 10), the attacker forms $c' = 212 \cdot 2^5 \bmod 247$, which decrypts to $20$, without ever learning 10. That breaks any protocol where the message is a price or an amount.

**3. Small messages with small $e$.** If $e = 3$ and $m^3 < N$, the "mod $N$” never wraps around. The attacker takes an ordinary integer cube root: $c = 64$ gives $m = 4$.

**4. The same message to several recipients.** With $e = 3$ and three recipients, the CRT combines the three ciphertexts into $m^3$ over the integers (Håstad's attack).

**5. Weak key generation.** If two keys accidentally share a prime, $\gcd(N_1, N_2)$ reveals it instantly. A 2012 internet-wide scan ("Mining Your Ps and Qs", Heninger et al.) recovered the private keys of about 64,000 TLS hosts (0.5%) this way, mostly embedded devices with poor randomness at boot.

**6. Implementation leaks.** Decryption time depends on the bits of $d$ (Chapter 6, square-and-multiply). Kocher's timing attack (1996) recovers $d$ from timing measurements.

---

## 7.5 Fixing RSA encryption: padding

**Padding**: a randomized encoding of $m$ before exponentiation. It makes encryption probabilistic and destroys the algebraic structure.

### PKCS#1 v1.5 padding

Encrypt the block

$$
\texttt{00}\;\texttt{02}\;\underbrace{r_1 \dots r_k}_{\text{random non-zero bytes}}\;\texttt{00}\;m.
$$

This adds randomness, but **Bleichenbacher's attack** (1998) showed that a server revealing whether decrypted padding starts `00 02` acts as an oracle. About a million queries then decrypt any ciphertext. It's a chosen-ciphertext attack, and variants keep reappearing in TLS implementations ("ROBOT", 2017).

### OAEP

**OAEP** (optimal asymmetric encryption padding) mixes $m$ with randomness through two hash-based masks before exponentiating. Any change to the ciphertext scrambles the whole decoded block, so malleability disappears.

| Part | RSA-OAEP |
|---|---|
| **Construction** | $c = \text{OAEP}(m; r)^e \bmod N$ with fresh random $r$ |
| **Attack model** | Chosen-ciphertext |
| **Security goal** | CCA security |
| **Assumption** | The RSA problem, plus the hashes modelled as **random oracles** (idealised random functions) |

![OAEP as two Feistel-like rounds using hashes G and H before the RSA exponentiation](figures/oaep-padding.svg)

*The random $r$ masks the message through $G$, then the masked message masks $r$ through $H$. Only then does RSA see anything.*

---

## 7.6 RSA signatures

Run RSA backwards: the owner of $d$ computes $\sigma = m^d \bmod N$, and anyone checks $\sigma^e \equiv m \pmod N$.

**Worked example** (same key): sign $m = 42$: $\sigma = 42^{173} \bmod 247 = 35$. Verify: $35^5 \bmod 247 = 42$ ✓.

### Textbook signatures are forgeable

- **Existential forgery**: pick any $\sigma$, say $\sigma = 2$, and compute $m = 2^5 = 32$. Then $(32, 2)$ verifies, though the signer never signed 32. The forger can't choose $m$, but forging *anything* already fails the security definition.
- **Multiplicative forgery**: signatures on $m_1$ and $m_2$ multiply into a signature on $m_1 m_2$.

### Hash-and-sign

Sign $H(m)$ instead of $m$: $\sigma = H(m)^d \bmod N$. A forger who picks $\sigma$ first gets $\sigma^e$ but must then find a message hashing to it, which is a preimage. **RSA-FDH** (full-domain hash) and the randomized **RSA-PSS** are the standard versions. Their proofs use the random-oracle model.

| Part | RSA-FDH signature |
|---|---|
| **Construction** | $\sigma = H(m)^d \bmod N$; verify $\sigma^e = H(m)$ |
| **Attack model** | Chosen-message: attacker sees signatures on messages of its choice |
| **Security goal** | Existential unforgeability |
| **Assumption** | The RSA problem; $H$ a random oracle |

Hashing also handles long messages: you sign a 256-bit digest, not a megabyte file.

---

## 7.7 Goldwasser–Micali: encrypting one bit at a time

**Why anyone would want this**: in 1982 Goldwasser and Micali wanted an encryption scheme that leaks *nothing at all*, not even one bit, about the message. They defined **semantic security** (equivalent to indistinguishability) and built the first scheme to meet it. Its key ideas are randomness in every encryption and a decisional hardness assumption.

Recall from Chapter 6: mod $N = pq$, a number with Jacobi symbol $+1$ is either a true square, or a non-square mod *both* $p$ and $q$ (a **pseudo-square**). Without the factors, nobody knows how to tell which.

| Part | Goldwasser–Micali |
|---|---|
| **Construction** | **Gen**: $N = pq$ and a pseudo-square $y$. Public key $(N, y)$; secret key $(p, q)$. **Enc** bit $b$: pick random $r \in \mathbb{Z}_N^\ast$, output $c = y^b r^2 \bmod N$ (a square if $b = 0$, a pseudo-square if $b = 1$). **Dec**: check whether $c$ is a QR mod $p$ with Euler's criterion. |
| **Attack model** | Chosen-plaintext (automatic with a public key) |
| **Security goal** | CPA security / semantic security |
| **Assumption** | Quadratic residuosity: squares and pseudo-squares mod $N$ look the same |

### Worked example

$p = 7$, $q = 11$, $N = 77$. Take $y = 6$: $6^3 \equiv -1 \pmod 7$ and $6^5 \equiv -1 \pmod{11}$, so it's a non-residue mod both, a pseudo-square ✓.

- Encrypt $b = 0$ with $r = 4$: $c = 16$.
- Encrypt $b = 1$ with $r = 4$: $c = 6 \cdot 16 = 96 \equiv 19$.

Decrypt with Euler's criterion mod 7:

- $16 \equiv 2$, and $2^3 = 8 \equiv 1$, so it's a QR → $b = 0$ ✓.
- $19 \equiv 5$, and $5^3 = 125 \equiv 6 \equiv -1$, so it's not a QR → $b = 1$ ✓.

### Properties

- **Probabilistic**: each bit has many encryptions, one per $r$.
- **Homomorphic for XOR**: $c_1 c_2$ encrypts $b_1 \oplus b_2$. Example: $16 \cdot 19 \equiv 73$, which is a non-residue mod 7, so it decrypts to $0 \oplus 1 = 1$ ✓.
- **Expensive**: each *bit* becomes a full $\log_2 N$-bit number (2048× expansion). It's a landmark idea, not a practical scheme.

---

## 7.8 RSA in practice

- Moduli of at least **2048 bits**; 3072 for long-term security.
- $e = 65537$ is standard. Small enough to be fast, large enough to avoid small-$e$ pitfalls, as long as padding is used.
- Encrypt with **OAEP**, sign with **PSS**.
- For key exchange, RSA has largely given way to (EC)Diffie–Hellman (Chapter 8), which gives forward secrecy. RSA signatures remain common in certificates.
- Libraries: Python `cryptography` (`rsa.generate_private_key`, `padding.OAEP`, `padding.PSS`). Never write `pow(m, e, N)` for real data.

---

## Key takeaways

- **RSA**: $c = m^e$, $m = c^d$ with $ed \equiv 1 \pmod{\varphi(N)}$. The trapdoor is the factorization.
- Recovering $d$ ⇔ factoring. Inverting RSA without $d$ is the separate **RSA assumption**.
- **Textbook RSA** is deterministic and malleable, and fails for small messages. Never use it.
- Fixes: **OAEP** for encryption (CCA-secure), **hash-and-sign / PSS** for signatures.
- **Goldwasser–Micali**: first semantically secure scheme. Bits are hidden as squares vs pseudo-squares, it is XOR-homomorphic, and it rests on the **QR assumption**.
