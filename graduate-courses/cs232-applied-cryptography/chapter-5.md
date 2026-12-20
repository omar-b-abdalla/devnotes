---
status: "published"
---

# Chapter 5: Hash Functions, MACs and What They're Used For

## Table of Contents

- [Why this chapter exists](#why-this-chapter-exists)
- [5.1 What a hash function is](#51-what-a-hash-function-is)
- [5.2 Three security properties](#52-three-security-properties)
  - [A subtle point: why the formal definition uses keys](#a-subtle-point-why-the-formal-definition-uses-keys)
- [5.3 The birthday attack](#53-the-birthday-attack)
  - [Worked example](#worked-example)
- [5.4 How hash functions are built: Merkle–Damgård](#54-how-hash-functions-are-built-merkledamgård)
  - [Length extension](#length-extension)
  - [The hash families you'll meet](#the-hash-families-youll-meet)
- [5.5 Message authentication codes](#55-message-authentication-codes)
  - [Why the obvious designs fail](#why-the-obvious-designs-fail)
  - [HMAC](#hmac)
  - [Encrypt *and* authenticate](#encrypt-and-authenticate)
- [5.6 Commitments: coin toss by email](#56-commitments-coin-toss-by-email)
- [5.7 Hash chains and one-time passwords](#57-hash-chains-and-one-time-passwords)
  - [S/Key one-time passwords](#skey-one-time-passwords)
  - [Worked example: a chain of length 4](#worked-example-a-chain-of-length-4)
- [5.8 Lamport one-time signatures](#58-lamport-one-time-signatures)
  - [Worked example: signing 2-bit messages](#worked-example-signing-2-bit-messages)
- [5.9 Merkle trees](#59-merkle-trees)
  - [Worked example (four leaves, toy hash)](#worked-example-four-leaves-toy-hash)
- [5.10 MACs vs signatures](#510-macs-vs-signatures)
- [Key takeaways](#key-takeaways)

## Why this chapter exists

Encryption hides a message but doesn't stop anyone from changing it. Chapter 4 showed bit flips going straight through stream ciphers and CBC. This chapter builds the tools for **integrity**: hash functions (public fingerprints) and message authentication codes (keyed fingerprints). It then shows how far a good hash function goes on its own: commitments, one-time passwords, signatures and Merkle trees, all built from hashing alone.

---

## 5.1 What a hash function is

**Hash function**: an efficient public function $H$ that maps inputs of any length to a fixed-length output, called the **digest** or **hash**, for example 256 bits.

Since infinitely many inputs map to finitely many outputs, **collisions** ($x \ne x'$ with $H(x) = H(x')$) must exist. The goal is that nobody can *find* one.

For hand-checkable examples, these notes use a **toy hash**: $H(s)$ = the first 4 hex digits of SHA-256 of the text $s$. For example, $H(\texttt{seed}) = \texttt{19b2}$. A 16-bit hash like this is far too short for real use. That's the point of 5.3.

---

## 5.2 Three security properties

From weakest to strongest:

**Preimage resistance** (one-wayness): given a digest $y$, it's hard to find any $x$ with $H(x) = y$.

**Second-preimage resistance**: given an input $x$, it's hard to find a *different* $x'$ with $H(x') = H(x)$.

**Collision resistance**: it's hard to find *any* pair $x \ne x'$ with $H(x) = H(x')$.

**Relationship**: collision resistance ⇒ second-preimage resistance. If you could find a second preimage for a given $x$, you'd have a collision $(x, x')$. For a hash that shrinks its input a lot, second-preimage resistance also implies preimage resistance. Given a preimage-finder, hash a random long $x$ and ask it for a preimage of $H(x)$. Most digests have many preimages, so it almost always returns some $x' \ne x$, which is a second preimage.

### A subtle point: why the formal definition uses keys

For one fixed function like SHA-256, a colliding pair exists. So the trivial algorithm "print that pair" exists too, even though nobody knows which pair to print. To make "hard to find" a meaningful mathematical statement, the formal definition considers a **family** $H^s$, indexed by a public random key $s$ chosen *after* the adversary is fixed. In practice we treat SHA-256 as if it were a random member of such a family. (Katz & Lindell, 2nd ed., Section 5.1.1, which makes the same point about hard-coded collisions.)

---

## 5.3 The birthday attack

**Birthday paradox**: in a room of 23 people, the chance that two share a birthday is over 50%, even though there are 365 days.

**Why it matters**: hash $q$ random inputs into $N$ possible digests. The number of pairs grows like $q^2/2$, and each pair collides with probability $1/N$. So

$$
\Pr[\text{some collision}] \approx 1 - e^{-q^2 / (2N)}.
$$

This reaches 50% at $q \approx 1.18\sqrt{N}$.

**Consequence**: for an $n$-bit hash, a generic collision search costs about $2^{n/2}$ hash evaluations, not $2^n$. For 128-bit security against collisions, you need a **256-bit** hash.

### Worked example

With the 16-bit toy hash, $N = 2^{16} = 65{,}536$, so we expect a collision after roughly $1.18 \times 256 \approx 300$ tries. Hashing the strings `"0"`, `"1"`, `"2"`, ... in turn, the first collision appears at the 252nd input: `"157"` and `"251"` both hash to `c75d`.

![Collision probability against the number of inputs hashed, for a 16-bit hash](figures/birthday-collision-curve.svg)

*The curve is $1 - e^{-q^2/2N}$ for $N = 65{,}536$. The dash-dot line marks where the toy hash actually collided.*

---

## 5.4 How hash functions are built: Merkle–Damgård

**Why anyone would want this**: designing a function on arbitrary-length inputs is hard. Designing one on a *fixed* input size is easier. Merkle–Damgård turns the fixed-size one into the general one.

**Compression function** $h$: takes a chaining value (say 256 bits) and a message block (say 512 bits), and outputs a new 256-bit chaining value.

**Merkle–Damgård construction**:

1. **Pad** the message: append a 1 bit, then zeros, then the message's length as a 64-bit number, so the total is a whole number of blocks. Including the length is called **MD strengthening**.
2. Split into blocks $m_1, \dots, m_L$.
3. Start from a fixed initial value: $z_0 = IV$, then $z_i = h(z_{i-1}, m_i)$.
4. Output $H(m) = z_L$.

![A chain of compression functions, each taking the previous output and the next message block](figures/merkle-damgard-chain.svg)

*Each $h$ takes the running value and one block. The last block carries the padding and the message length.*

**Theorem**: if $h$ is collision resistant, so is $H$.

*Proof idea (reduction).* Given a collision $H(m) = H(m')$, walk backwards through both chains. If the lengths differ, the final blocks (which contain the lengths) differ, so the last call to $h$ already collides. If the lengths are equal, find the last step where the inputs to $h$ differ but the outputs agree. That step is a collision in $h$. ∎

### Length extension

MD has a structural quirk: the digest *is* the internal state. Given $H(m)$ and the length of $m$, anyone can compute $H(m \,\|\, \text{pad} \,\|\, m'')$ for any extra $m''$, without knowing $m$. Just keep running the chain. This matters for MACs (5.6).

### The hash families you'll meet

| Hash | Design | Status |
|---|---|---|
| MD5 (128-bit) | MD | collisions found in seconds; broken |
| SHA-1 (160-bit) | MD | first public collision 2017 ("SHAttered"); deprecated |
| SHA-2 (SHA-256, SHA-512) | MD | secure; has length extension |
| SHA-3 | **sponge** | secure; no length extension |

---

## 5.5 Message authentication codes

**MAC**: a triple $(\text{Gen}, \text{Mac}, \text{Vrfy})$. With a shared secret key $k$, the sender computes a **tag** $t = \text{Mac}_k(m)$ and sends $(m, t)$. The receiver accepts if $\text{Vrfy}_k(m, t) = 1$, typically by recomputing the tag and comparing.

**Security (existential unforgeability under chosen-message attack)**: the adversary may ask for tags on any messages it likes. It wins if it outputs a valid pair $(m^\ast, t^\ast)$ for a message $m^\ast$ it never asked about. Secure means every efficient adversary wins with only negligible probability.

### Why the obvious designs fail

- **$\text{Mac}_k(m) = H(m)$**: no key, so anyone can compute it.
- **$\text{Mac}_k(m) = H(k \,\|\, m)$ with an MD hash**: length extension lets an attacker turn a tag on $m$ into a valid tag on $m \,\|\, \text{pad} \,\|\, m''$. Broken.

### HMAC

**HMAC**:

$$
\text{HMAC}_k(m) = H\big( (k \oplus \text{opad}) \,\|\, H\big( (k \oplus \text{ipad}) \,\|\, m \big) \big)
$$

where $\text{ipad} = $ `0x36` repeated and $\text{opad} = $ `0x5c` repeated, to one block length.

Read it as: derive two keys $k_{\text{in}} = k \oplus \text{ipad}$ and $k_{\text{out}} = k \oplus \text{opad}$; hash the message under $k_{\text{in}}$; then hash *that* digest under $k_{\text{out}}$. The outer hash hides the inner chaining state, so length extension no longer works.

| Part | HMAC |
|---|---|
| **Construction** | as above, with an MD hash such as SHA-256 |
| **Attack model** | Chosen-message: attacker sees tags on messages of its choice |
| **Security goal** | Existential unforgeability |
| **Assumption** | The hash's compression function is a pseudorandom function when its chaining input is used as the key. Bellare (2006) proved HMAC secure from this, plus a mild condition on how the two keys are derived, without needing collision resistance |

### Encrypt *and* authenticate

To get both confidentiality and integrity, the safe generic recipe is **encrypt-then-MAC**: $c = \text{Enc}_{k_1}(m)$, $t = \text{Mac}_{k_2}(c)$, with independent keys. The receiver checks the tag *before* decrypting, which kills padding-oracle attacks. Modern **authenticated encryption** modes (AES-GCM, ChaCha20-Poly1305) do this in one step.

---

## 5.6 Commitments: coin toss by email

**The problem**: Alice and Bob want to flip a fair coin over email. If Alice announces her call first, Bob can cheat. If Bob announces the result first, Alice can cheat.

**Commitment scheme**: a way to lock in a value now and reveal it later, with two properties:

- **Hiding**: the commitment reveals nothing about the value.
- **Binding**: the committer can't later open it to a different value.

**Hash-based commitment**: to commit to bit $b$, pick a long random string $r$ and send $C = H(r \,\|\, b)$. To open, reveal $(r, b)$ and let the other side recompute.

**Protocol**: Alice sends $C = H(r \,\|\, b_A)$. Bob replies with his bit $b_B$ in the clear. Alice opens. The coin is $b_A \oplus b_B$.

- Bob can't bias the coin, because $C$ hides $b_A$. The random $r$ matters: without it, Bob just hashes 0 and 1 and compares.
- Alice can't bias it, because $C$ binds her to $b_A$. Changing it would need a collision.

---

## 5.7 Hash chains and one-time passwords

**Hash chain**: apply $H$ repeatedly: $x, H(x), H(H(x)), \dots, H^n(x)$.

**Why anyone would want this**: computing forward is easy, but going backward means inverting $H$. So each value proves you know the one *before* it, and revealing it doesn't help anyone go further back.

### S/Key one-time passwords

The user picks a secret seed $x$ and gives the server only $H^n(x)$. To log in for the first time, the user sends $H^{n-1}(x)$. The server checks that hashing it gives the stored value, then stores the new value for next time. Each password is used once, so a thief who records it learns nothing useful: the next password is one step *further back* in the chain.

### Worked example: a chain of length 4

Chain: `seed` → `19b2` → `071f` → `3c4e` → `9fa0`.

1. Server stores `9fa0`.
2. Login 1: user sends `3c4e`. Server checks $H(\texttt{3c4e}) = \texttt{9fa0}$ ✓ and stores `3c4e`.
3. Login 2: user sends `071f`. Server checks $H(\texttt{071f}) = \texttt{3c4e}$ ✓.

| Part | S/Key |
|---|---|
| **Construction** | as above |
| **Attack model** | Eavesdropper who sees every login and may read the server's database |
| **Security goal** | Can't log in with a password not yet used |
| **Assumption** | Preimage resistance (one-wayness) of $H$. Collision resistance isn't needed |

---

## 5.8 Lamport one-time signatures

**Digital signature**: like a MAC, but with a key pair. The signer uses a **secret key** and anyone verifies with the matching **public key**. This gives non-repudiation (Chapter 1), which MACs can't, since with a MAC either key holder could have made the tag.

**Lamport signature** for $\ell$-bit messages:

- **Key generation**: pick $2\ell$ random strings $x_{i,0}, x_{i,1}$ for $i = 1, \dots, \ell$. The secret key is all of them. The public key is all their hashes $y_{i,b} = H(x_{i,b})$.
- **Sign** $m = m_1 \dots m_\ell$: reveal $x_{1,m_1}, x_{2,m_2}, \dots, x_{\ell,m_\ell}$, one secret per bit, chosen by that bit.
- **Verify**: hash each revealed value and compare with $y_{i,m_i}$.

![A two by two table of secrets with one entry per column highlighted](figures/lamport-table.svg)

*For the message `10`: bit 1 is 1, so reveal the bottom entry of column 1. Bit 2 is 0, so reveal the top entry of column 2.*

### Worked example: signing 2-bit messages

To sign `10`, reveal $x_{1,1}$ and $x_{2,0}$. The verifier checks $H(x_{1,1}) = y_{1,1}$ and $H(x_{2,0}) = y_{2,0}$.

**Why only once**: after signing `10` and then `01`, all four secrets are public, so anyone can sign `00` or `11`.

| Part | Lamport |
|---|---|
| **Construction** | as above |
| **Attack model** | Adversary sees the public key and **one** signature on a message of its choice |
| **Security goal** | Can't forge a signature on any other message |
| **Assumption** | $H$ is one-way |

*Why it's secure (reduction, idea).* Any other message differs in some bit $i$. A forgery must reveal a preimage of $y_{i,1-m_i}$, which was never revealed. A reduction plants the one-wayness challenge at a random position and succeeds with probability about $1/(2\ell)$ times the forger's success. (Boneh & Shoup, Section 14.1, and Theorem 14.2 for the general framework.)

---

## 5.9 Merkle trees

**Why anyone would want this**: Lamport keys are single-use. Publishing a fresh public key for every signature is unwieldy. More generally, we often want one short value that vouches for a huge list.

**Merkle tree**: hash every item to get the leaves. Then repeatedly hash pairs of child digests to get parents, until a single **root** remains.

### Worked example (four leaves, toy hash)

- Leaves: $H(a) = \texttt{ca97}$, $H(b) = \texttt{3e23}$, $H(c) = \texttt{2e7d}$, $H(d) = \texttt{18ac}$
- Level 1: $H(\texttt{ca97}\,\texttt{3e23}) = \texttt{7f70}$, $H(\texttt{2e7d}\,\texttt{18ac}) = \texttt{3ba3}$
- Root: $H(\texttt{7f70}\,\texttt{3ba3}) = \texttt{b559}$

![A Merkle tree over four items with the path from item c to the root highlighted](figures/merkle-tree-proof.svg)

*To prove `c` is in the tree, send only `18ac` and `7f70`. The verifier recomputes `2e7d`, `3ba3` and the root.*

**Membership proof**: to prove $c$ is in the list, give its **siblings along the path**: `18ac` and `7f70`. The verifier computes $H(c) \to$ `3ba3` $\to$ root, and compares with the trusted root. The proof has size $\log_2 n$.

**Merkle signatures**: generate many Lamport key pairs, put their public keys at the leaves, and publish only the root. Each signature includes one Lamport signature plus the path to the root. The signer must remember which leaves are used, so the scheme is **stateful**. XMSS and LMS are standardized versions, and SPHINCS+ (standardized as SLH-DSA) removes the state. These matter because they rely only on hash functions, which quantum computers don't break.

**Where else**: Git (commits name trees of file hashes), Bitcoin (transactions in a block), certificate transparency logs, and file-sharing integrity checks.

---

## 5.10 MACs vs signatures

| | MAC | Signature |
|---|---|---|
| Keys | one shared secret | secret key + public key |
| Who can verify | key holders only | anyone |
| Non-repudiation | no | yes |
| Speed | very fast | slower |
| Examples | HMAC, Poly1305 | Lamport, RSA, ECDSA, Schnorr |

---

## Key takeaways

- Hash properties: **preimage $\subset$ second-preimage $\subset$ collision** resistance (strength increasing).
- **Birthday bound**: collisions after about $2^{n/2}$ tries, so use 256-bit hashes.
- **Merkle–Damgård** preserves collision resistance but allows **length extension**, so never MAC as $H(k \,\|\, m)$.
- **HMAC** = hash with an inner key, then hash again with an outer key.
- **Commitments** need hiding (randomness) and binding (collision resistance).
- Hash chains (S/Key) and Lamport need only **one-wayness**. Merkle trees compress many keys or items into one root with $\log n$ proofs.
