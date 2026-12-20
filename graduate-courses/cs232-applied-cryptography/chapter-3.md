---
status: "published"
---

# Chapter 3: Perfect Secrecy and the One-Time Pad

## Table of Contents

- [Why this chapter exists](#why-this-chapter-exists)
- [3.1 Setting up the probability](#31-setting-up-the-probability)
- [3.2 The definition](#32-the-definition)
  - [An equivalent form](#an-equivalent-form)
- [3.3 The same idea as a game](#33-the-same-idea-as-a-game)
- [3.4 The one-time pad](#34-the-one-time-pad)
  - [Worked example](#worked-example)
  - [Proof of perfect secrecy (direct definitional argument)](#proof-of-perfect-secrecy-direct-definitional-argument)
- [3.5 Counting keys: when is a scheme perfect?](#35-counting-keys-when-is-a-scheme-perfect)
- [3.6 The price: keys as long as messages](#36-the-price-keys-as-long-as-messages)
- [3.7 Break a hypothesis, break the scheme](#37-break-a-hypothesis-break-the-scheme)
  - [Drop "used once": the two-time pad](#drop-used-once-the-two-time-pad)
  - [Drop "uniform": the book cipher](#drop-uniform-the-book-cipher)
  - [Real history](#real-history)
- [3.8 Where this goes next](#38-where-this-goes-next)
- [Key takeaways](#key-takeaways)

## Why this chapter exists

Chapter 2 ended with a demand: stop judging ciphers by how scrambled they look, and write down what security *means*. This chapter does that for the simplest attacker, someone who sees one ciphertext and has unlimited computing power. We get a clean definition, a cipher that meets it perfectly, and a theorem saying why that cipher is impractical. Every later chapter is a reaction to that theorem.

---

## 3.1 Setting up the probability

We model everything as random variables:

- $M$: the message. It has some distribution, the attacker's **prior** belief about which messages are likely. We make no assumption about it. It can be anything.
- $K$: the key, output by $\text{Gen}$, **independent of $M$**.
- $C = \text{Enc}_K(M)$: the ciphertext, which is random because $K$ and $M$ are.

**Prior**: $\Pr[M = m]$, what the attacker believes before seeing $c$.

**Posterior**: $\Pr[M = m \mid C = c]$, what the attacker believes after seeing $c$. This only makes sense when $\Pr[C = c] > 0$.

---

## 3.2 The definition

**Perfect secrecy** (Shannon, 1949): an encryption scheme is perfectly secret if, for every distribution of $M$, every message $m$ and every ciphertext $c$ with $\Pr[C = c] > 0$,

$$
\Pr[M = m \mid C = c] = \Pr[M = m].
$$

In words: **seeing the ciphertext doesn't change the attacker's beliefs at all.**

### An equivalent form

Often easier to check: the scheme is perfectly secret if and only if, for all messages $m_0, m_1$ and every ciphertext $c$,

$$
\Pr[\text{Enc}_K(m_0) = c] = \Pr[\text{Enc}_K(m_1) = c].
$$

In words: **every message produces every ciphertext with the same probability**, so the ciphertext carries no hint about which message went in.

*Why they're equivalent (direct definitional argument, sketch).* By Bayes' rule,

$$
\Pr[M = m \mid C = c] = \frac{\Pr[C = c \mid M = m] \cdot \Pr[M = m]}{\Pr[C = c]},
$$

which needs $\Pr[C = c] > 0$. Because $K$ is independent of $M$, $\Pr[C = c \mid M = m] = \Pr[\text{Enc}_K(m) = c]$. If that number is the same value $p_c$ for every $m$, the law of total probability gives $\Pr[C = c] = \sum_{m'} p_c \Pr[M = m'] = p_c$. The fraction then equals $\Pr[M = m]$. The other direction needs a little more care. It's done carefully in Katz & Lindell, 2nd ed., Section 2.1.

---

## 3.3 The same idea as a game

Cryptographers like to phrase definitions as games between a **challenger** and an **adversary** $\mathcal{A}$, because games extend naturally to computational security later.

**The eavesdropping game** $\text{PrivK}^{\text{eav}}$:

1. $\mathcal{A}$ picks two messages $m_0, m_1$ (of the same length).
2. The challenger picks a fresh key $k$ and a random bit $b \in \lbrace 0, 1 \rbrace$, and gives $\mathcal{A}$ the ciphertext $c = \text{Enc}_k(m_b)$.
3. $\mathcal{A}$ outputs a guess $b'$. It **wins** if $b' = b$.

**Perfect indistinguishability**: for *every* adversary, $\Pr[\mathcal{A} \text{ wins}] = \tfrac{1}{2}$ exactly.

Guessing blindly already wins half the time, so this says the ciphertext gives *zero* advantage. It is equivalent to perfect secrecy.

![The adversary sends two messages, gets back the encryption of one, and guesses which](figures/eavesdropping-game.svg)

*The eavesdropping game. Perfect secrecy says the adversary can't do better than a coin flip.*

---

## 3.4 The one-time pad

**One-time pad (OTP)**, also called the Vernam cipher:

| Part | |
|---|---|
| **Construction** | Messages, keys and ciphertexts are $n$-bit strings. $\text{Gen}$ picks $k$ uniformly from $\lbrace 0,1 \rbrace^n$. $\text{Enc}_k(m) = m \oplus k$, and $\text{Dec}_k(c) = c \oplus k$. |
| **Attack model** | Eavesdropper sees **one** ciphertext; unlimited computing power. |
| **Security goal** | Perfect secrecy. |
| **Assumption** | None computational. It needs a truly uniform key, used once, kept secret. |

**Correctness**: $(m \oplus k) \oplus k = m \oplus (k \oplus k) = m \oplus 0 = m$.

### Worked example

Message `1011`, key `0110`:

$$
1011 \oplus 0110 = 1101.
$$

Bob computes $1101 \oplus 0110 = 1011$ ✓.

### Proof of perfect secrecy (direct definitional argument)

Fix any message $m$ and ciphertext $c$, both $n$ bits. Then

$$
\Pr[\text{Enc}_K(m) = c] = \Pr[m \oplus K = c] = \Pr[K = m \oplus c] = 2^{-n}.
$$

The second step works because $m \oplus K = c$ holds exactly when $K = m \oplus c$ (XOR both sides with $m$). The last step holds because $K$ is uniform over $2^n$ values. The answer $2^{-n}$ doesn't depend on $m$, so by the equivalent form in 3.2 the OTP is perfectly secret. ∎

**Intuition**: for the ciphertext `1101`, the message could be `1011` (key `0110`), or `0000` (key `1101`), or `1111` (key `0010`), and so on. Every message has exactly one key that explains it, and every key was equally likely.

---

## 3.5 Counting keys: when is a scheme perfect?

The proof above suggests a general rule. This is a **counting argument**: we count keys.

For a message $m$ and ciphertext $c$, let $\text{Keys}(m, c) = \lbrace k \in \mathcal{K} : \text{Enc}_k(m) = c \rbrace$ be the set of keys that send $m$ to $c$.

With a uniform key, $\Pr[\text{Enc}_K(m) = c] = |\text{Keys}(m, c)| / |\mathcal{K}|$. So a scheme with a uniform key is perfectly secret exactly when, for each ciphertext $c$, **every message has the same number of keys leading to $c$**.

**Shannon's theorem**: if $|\mathcal{M}| = |\mathcal{K}| = |\mathcal{C}|$, the scheme is perfectly secret if and only if (1) every key is chosen with probability $1/|\mathcal{K}|$, and (2) for every $m$ and $c$ there is *exactly one* key with $\text{Enc}_k(m) = c$. (Katz & Lindell, 2nd ed., Theorem 2.11; the key-length bound below is their Theorem 2.10.)

The OTP fits perfectly: the unique key is $m \oplus c$.

---

## 3.6 The price: keys as long as messages

**Theorem**: if a scheme is perfectly secret, then $|\mathcal{K}| \ge |\mathcal{M}|$.

For bit strings this means the key must be at least as long as the message.

*Proof (counting argument).* Suppose, for contradiction, that $|\mathcal{K}| < |\mathcal{M}|$. Take $M$ uniform over $\mathcal{M}$, and fix any ciphertext $c$ with $\Pr[C = c] > 0$. Define the set of messages $c$ could decrypt to:

$$
\mathcal{M}(c) = \lbrace \text{Dec}_k(c) : k \in \mathcal{K} \rbrace.
$$

Each key gives at most one message, so $|\mathcal{M}(c)| \le |\mathcal{K}| < |\mathcal{M}|$. So some message $m^\ast$ is **not** in $\mathcal{M}(c)$. No key decrypts $c$ to $m^\ast$, so by correctness $m^\ast$ could not have produced $c$, and

$$
\Pr[M = m^\ast \mid C = c] = 0 \ne \frac{1}{|\mathcal{M}|} = \Pr[M = m^\ast].
$$

That contradicts perfect secrecy. ∎

**Intuition**: if there are fewer keys than messages, then seeing $c$ rules some messages out, and ruling out a message is information.

---

## 3.7 Break a hypothesis, break the scheme

The OTP proof used three hypotheses: the key is **uniform**, **independent of the message**, and used for **one** message. Drop any one and the proof fails at a specific line.

### Drop "used once": the two-time pad

Encrypt $m_1$ and $m_2$ with the same key $k$. The attacker XORs the ciphertexts:

$$
c_1 \oplus c_2 = (m_1 \oplus k) \oplus (m_2 \oplus k) = m_1 \oplus m_2.
$$

The key vanishes.

**Worked example.** $m_1 = 1011$, $m_2 = 0011$, key $0110$: $c_1 = 1101$, $c_2 = 0101$, and $c_1 \oplus c_2 = 1000 = m_1 \oplus m_2$.

For real text, $m_1 \oplus m_2$ is very revealing. Guess a common word in one message ("the "), XOR it in, and see if readable text pops out of the other. This is **crib dragging**. The proof fails because there are now two ciphertexts but only $2^n$ keys for $2^{2n}$ message pairs. That is the counting theorem of 3.6 in action.

### Drop "uniform": the book cipher

If the "pad" is taken from a book or other natural text, the key bytes follow language statistics. Then $\Pr[K = m \oplus c]$ is no longer the same for every $m$, and the proof's last step fails. Frequency methods from Chapter 2 come back into play.

### Real history

During the Cold War, Soviet agencies reused some one-time pad pages under wartime pressure. American analysts exploited the reuse in the **Venona project** to read thousands of messages.

---

## 3.8 Where this goes next

The OTP is used directly only where keys can be delivered in advance, such as diplomatic links. Its ideas come back throughout the course:

- **Stream ciphers** (Chapter 4) replace the truly random pad with a pseudorandom one generated from a short key. The "never reuse" rule survives unchanged, and WEP broke by violating it.
- **Computational security** (Chapter 4) keeps the game of 3.3 but limits the adversary's time and allows a tiny advantage, which is how we escape the key-length theorem.
- **CTR mode**, **Shamir secret sharing** (Chapter 9) and even **zero-knowledge simulators** (Chapter 10) all reuse the trick "a uniform mask makes every outcome equally likely".

---

## Key takeaways

- **Perfect secrecy**: posterior = prior; equivalently, every message gives every ciphertext with the same probability; equivalently, no adversary beats ½ in the eavesdropping game.
- **OTP**: $c = m \oplus k$ with a uniform key, used once. It is perfectly secret, by a three-line proof.
- **Shannon's limit**: perfect secrecy forces $|\mathcal{K}| \ge |\mathcal{M}|$, proved by counting.
- **Two-time pad**: $c_1 \oplus c_2 = m_1 \oplus m_2$. Key reuse is fatal.
