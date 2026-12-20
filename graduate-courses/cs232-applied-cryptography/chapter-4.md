---
status: "published"
---

# Chapter 4: Symmetric Encryption in Practice

## Table of Contents

- [Why this chapter exists](#why-this-chapter-exists)
- [4.1 Computational security](#41-computational-security)
  - [The eavesdropping game, computational version](#the-eavesdropping-game-computational-version)
- [4.2 Pseudorandom generators and stream ciphers](#42-pseudorandom-generators-and-stream-ciphers)
  - [Why it's secure (reduction)](#why-its-secure-reduction)
- [4.3 RC4](#43-rc4)
  - [Worked example: toy RC4 with N = 8](#worked-example-toy-rc4-with-n--8)
  - [Why RC4 is retired](#why-rc4-is-retired)
- [4.4 Case study: how WEP broke](#44-case-study-how-wep-broke)
  - [Attack 1: IV collisions (construction)](#attack-1-iv-collisions-construction)
  - [Attack 2: bit-flipping with a fixable checksum (assumption)](#attack-2-bit-flipping-with-a-fixable-checksum-assumption)
  - [Attack 3: keystream recovery and injection (attack model)](#attack-3-keystream-recovery-and-injection-attack-model)
  - [Attack 4: recovering the key itself (assumption)](#attack-4-recovering-the-key-itself-assumption)
- [4.5 Security against chosen-plaintext attacks](#45-security-against-chosen-plaintext-attacks)
- [4.6 Block ciphers](#46-block-ciphers)
  - [What makes a block cipher strong](#what-makes-a-block-cipher-strong)
- [4.7 Feistel networks and DES](#47-feistel-networks-and-des)
  - [The Feistel idea](#the-feistel-idea)
  - [Worked example: a 2-round toy Feistel cipher](#worked-example-a-2-round-toy-feistel-cipher)
  - [DES, round by round](#des-round-by-round)
  - [Weak and semi-weak keys](#weak-and-semi-weak-keys)
  - [Attacking DES](#attacking-des)
  - [Double DES and the meet-in-the-middle attack](#double-des-and-the-meet-in-the-middle-attack)
  - [Triple DES](#triple-des)
- [4.8 Inside AES](#48-inside-aes)
- [4.9 Modes of operation](#49-modes-of-operation)
  - [ECB: electronic codebook](#ecb-electronic-codebook)
  - [CBC: cipher block chaining](#cbc-cipher-block-chaining)
  - [OFB: output feedback](#ofb-output-feedback)
  - [CFB: cipher feedback](#cfb-cipher-feedback)
  - [CTR: counter mode](#ctr-counter-mode)
  - [Summary](#summary)
  - [Scheme card: CTR mode](#scheme-card-ctr-mode)
- [4.10 A modern stream cipher: ChaCha20](#410-a-modern-stream-cipher-chacha20)
- [4.11 What to use in practice](#411-what-to-use-in-practice)
- [Key takeaways](#key-takeaways)

## Why this chapter exists

The one-time pad is perfect but needs a key as long as all the data you'll ever send. This chapter shows how real systems escape that limit: by giving up on *unlimited* attackers and defending only against attackers with realistic computing power. That one change lets a 128-bit key protect gigabytes. We meet the two families of ciphers it enables (stream ciphers and block ciphers), see one real-world disaster (WEP), and learn the modes that turn a block cipher into a usable encryption scheme.

---

## 4.1 Computational security

**Efficient adversary**: one whose running time is bounded by a polynomial in the **security parameter** $n$ (roughly, the key length in bits).

**Negligible function**: a function $\varepsilon(n)$ that shrinks faster than $1/n^c$ for every constant $c$, for example $2^{-n}$.

**Computational security** relaxes perfect secrecy in two ways:

1. Only **efficient** adversaries are considered.
2. They may succeed with **negligible** probability.

Concretely: a 128-bit key means an attacker who tries a billion keys per second on a billion machines still needs about $2^{128} / 2^{60} = 2^{68}$ seconds, roughly 700 times the age of the universe.

### The eavesdropping game, computational version

The game is the same as in Chapter 3. The adversary picks $m_0, m_1$, gets $\text{Enc}_k(m_b)$ and guesses $b$. The goal changes to:

$$
\Pr[\mathcal{A} \text{ wins}] \le \tfrac{1}{2} + \varepsilon(n)
$$

for every efficient $\mathcal{A}$, with $\varepsilon$ negligible. The difference from ½ is called the adversary's **advantage**.

---

## 4.2 Pseudorandom generators and stream ciphers

**Pseudorandom generator (PRG)**: an efficient deterministic function $G$ that stretches an $n$-bit **seed** into a longer output $G(s)$ of $\ell(n) > n$ bits, such that no efficient algorithm can tell $G(s)$ (for random $s$) apart from a truly uniform $\ell$-bit string, except with negligible advantage.

**Why anyone would want this**: a PRG output can stand in for the one-time pad's random key.

| Part | Stream cipher from a PRG |
|---|---|
| **Construction** | Key $k$ is an $n$-bit seed. $\text{Enc}_k(m) = m \oplus G(k)$, and $\text{Dec}_k(c) = c \oplus G(k)$. |
| **Attack model** | Eavesdropper sees one ciphertext; efficient. |
| **Security goal** | Computational indistinguishability (the game above). |
| **Assumption** | $G$ is a secure PRG. |

### Why it's secure (reduction)

This is our first **reduction**. Suppose an efficient adversary $\mathcal{A}$ wins the eavesdropping game with advantage $\varepsilon$. We build a distinguisher $D$ for the PRG:

- $D$ is given a string $w$ that is either $G(s)$ or truly random. It doesn't know which.
- $D$ **simulates** the game for $\mathcal{A}$. It takes $\mathcal{A}$'s two messages, picks $b$ itself, and **forwards** $c = m_b \oplus w$ to $\mathcal{A}$.
- If $\mathcal{A}$ guesses $b$ correctly, $D$ says "pseudorandom". Otherwise it says "random".

If $w$ was random, $\mathcal{A}$ faced a one-time pad and wins with probability exactly ½. If $w = G(s)$, $\mathcal{A}$ faced the real stream cipher and wins with probability $\tfrac12 + \varepsilon$. So $D$ tells the two cases apart with advantage $\varepsilon$. A secure PRG makes $\varepsilon$ negligible. ∎

**The rule that never goes away**: like the OTP, a stream cipher must never encrypt two messages with the same keystream. Real stream ciphers therefore take a **nonce** or **IV** (a fresh per-message value) alongside the key.

---

## 4.3 RC4

**RC4** (Rivest, 1987) was the most widely used stream cipher for two decades: in SSL/TLS, WEP and WPA. It keeps a permutation $S$ of $\lbrace 0, \dots, N-1 \rbrace$ (with $N = 256$ in practice) and two indices.

**Key-scheduling algorithm (KSA)**: mixes the key into $S$.

```
S = [0, 1, ..., N-1]
j = 0
for i in 0..N-1:
    j = (j + S[i] + key[i mod len(key)]) mod N
    swap S[i], S[j]
```

**Pseudo-random generation algorithm (PRGA)**: produces one output per step.

```
i = j = 0
repeat:
    i = (i + 1) mod N
    j = (j + S[i]) mod N
    swap S[i], S[j]
    output S[(S[i] + S[j]) mod N]
```

### Worked example: toy RC4 with N = 8

Key $[1, 2, 3]$. After the KSA, $S = [2, 0, 1, 3, 7, 5, 6, 4]$. The first five keystream values are $1, 3, 2, 3, 1$.

As a check against the real cipher: with $N = 256$ and key `Key` (ASCII), the first keystream bytes are `eb 9f 77 81 b7 34 ca 72`, matching the published test vector.

### Why RC4 is retired

Its output isn't quite uniform. The second output byte is 0 with probability about $2/256$ instead of $1/256$ (Mantin–Shamir, 2001), and the early bytes carry information about the key. Those biases add up across many encryptions of the same data, which enabled practical attacks on RC4 in TLS. RFC 7465 (2015) banned RC4 from TLS.

---

## 4.4 Case study: how WEP broke

**WEP** (Wired Equivalent Privacy, 1997) was the first Wi-Fi security standard.

| Part | WEP |
|---|---|
| **Construction** | A shared key $K$ (40 or 104 bits). For each packet, a 24-bit $IV$ is chosen and sent in the clear. The packet key is $IV \mathbin{\Vert} K$. Ciphertext: $(m \mathbin{\Vert} \text{CRC32}(m)) \oplus \text{RC4}(IV \mathbin{\Vert} K)$. |
| **Attack model** (intended) | An eavesdropper on the radio link. |
| **Security goal** (intended) | Confidentiality and integrity, "equivalent to a wire". |
| **Assumption** | RC4 is a good PRG, and the CRC protects integrity. |

Each of the attacks below breaks a specific part of the card.

### Attack 1: IV collisions (construction)

There are only $2^{24} \approx 16.7$ million IVs. By the birthday bound (Chapter 5), after about $\sqrt{2 \ln 2 \cdot 2^{24}} \approx 4{,}800$ packets there's a 50% chance that two packets share an IV. They then share a keystream, which is a two-time pad (Chapter 3).

### Attack 2: bit-flipping with a fixable checksum (assumption)

CRC32 is **affine** over XOR. For equal-length inputs,

$$
\text{CRC}(m \oplus \Delta) = \text{CRC}(m) \oplus \text{CRC}(\Delta) \oplus \text{CRC}(0^{|m|}),
$$

where $0^{|m|}$ is an all-zero string of the same length (easy to confirm with Python's `zlib.crc32`). So the change in the checksum depends only on $\Delta$, not on the unknown $m$. An attacker who wants to flip bits $\Delta$ in the plaintext XORs $\big(\Delta \,\|\, \text{CRC}(\Delta) \oplus \text{CRC}(0^{|m|})\big)$ into the ciphertext. The checksum still verifies. A CRC detects random noise, not an adversary. That needs a MAC (Chapter 5).

### Attack 3: keystream recovery and injection (attack model)

WEP's optional "shared-key authentication" sends a random challenge in the clear and receives its encryption. XORing the two gives the keystream for that IV, which can be reused to inject valid packets. There is also no replay protection, so old packets can be resent.

### Attack 4: recovering the key itself (assumption)

Because the IV is prepended to the key, the attacker sees many related RC4 keys with known first bytes. Fluhrer, Mantin and Shamir (2001) showed RC4's KSA leaks key bytes in exactly this setting. Later refinements recover a 104-bit WEP key from tens of thousands of packets in minutes.

![A WEP packet: a 24-bit IV in the clear, then payload and CRC32 XORed with the RC4 keystream](figures/wep-packet.svg)

*WEP sends the IV in the clear, and the keystream depends only on the IV and the fixed key. Repeat an IV and the keystream repeats.*

**Verdict**: the IV was too short, the integrity check was the wrong primitive, and the assumption about RC4 failed under related keys. WEP was replaced by WPA and then WPA2 (AES-based).

---

## 4.5 Security against chosen-plaintext attacks

Real attackers can often make you encrypt messages of their choice (Chapter 1). So we strengthen the game:

**CPA game**: same as the eavesdropping game, but $\mathcal{A}$ may ask for encryptions of any messages it likes, before and after receiving the challenge. Secure means advantage is still negligible.

**A key consequence**: a deterministic scheme (same message, same ciphertext every time) **cannot** be CPA-secure. The adversary just asks for encryptions of $m_0$ and $m_1$ and compares them with the challenge. Therefore:

**CPA-secure encryption must be randomized** (or stateful): the same message must encrypt differently each time, usually thanks to a random IV or a nonce.

---

## 4.6 Block ciphers

**Block cipher**: a keyed function $F_k : \lbrace 0,1 \rbrace^b \to \lbrace 0,1 \rbrace^b$ that is a permutation for each key, with an efficient inverse $F_k^{-1}$. Here $b$ is the **block size**.

**Pseudorandom permutation (PRP)**: a block cipher is a secure PRP if, for a random key, no efficient algorithm can tell $F_k$ apart from a truly random permutation, given the ability to query it.

This is the assumption we make about AES. Note that a block cipher alone is *not* an encryption scheme. It is deterministic and handles only one block. Modes (4.9) fix both problems.

### What makes a block cipher strong

Four parameters matter:

- **Block size**: larger blocks make patterns rarer. With 64-bit blocks, repeats show up after about $2^{32}$ blocks (birthday bound, Chapter 5).
- **Key size**: this sets the cost of brute force.
- **Number of rounds**: each round is weak on its own. Strength comes from repeating it.
- **Mode of operation**: how the cipher is applied to long messages (4.9). A strong cipher in a weak mode is still weak.

The two standards you need to know:

- **DES** (1977): 64-bit blocks, 56-bit keys, 16 rounds, built as a Feistel network (4.7).
- **AES** (2001, the Rijndael design): 128-bit blocks, keys of 128, 192 or 256 bits, 10, 12 or 14 rounds, built as a substitution–permutation network (4.8).

---

## 4.7 Feistel networks and DES

### The Feistel idea

**Why anyone would want this**: a block cipher must be invertible, or decryption is impossible. Designing a complicated function that is *also* invertible is hard. Horst Feistel's trick (IBM, early 1970s) builds an invertible cipher out of round functions that **don't need to be invertible at all**.

**Feistel network**: split the $n$-bit block into a left half $L$ and a right half $R$, each $w = n/2$ bits. Pick round functions $f_1, \dots, f_d$, each mapping $w$ bits to $w$ bits (in a real cipher, $f_i$ uses round key $k_i$). One round is

$$
L_i = R_{i-1}, \qquad R_i = L_{i-1} \oplus f_i(R_{i-1}).
$$

**Decryption** runs the rounds backwards. From $(L_i, R_i)$:

$$
R_{i-1} = L_i, \qquad L_{i-1} = R_i \oplus f_i(L_i).
$$

This works because XOR undoes itself. We only ever *recompute* $f_i$ on a value we already know, and never invert it.

![Two Feistel rounds with the halves swapping after each round](figures/feistel-two-rounds.svg)

*Each round XORs $f$ of the right half into the left half, then the halves swap. To decrypt, run the same rounds with the keys in reverse order.*

### Worked example: a 2-round toy Feistel cipher

Use 8-bit blocks (two 4-bit halves) and the round function $f(R, k) = (R^2 + k) \bmod 16$. This $f$ is **not** invertible: $f(1, 0) = f(7, 0) = 1$. Round keys $k_1 = 3$, $k_2 = 10$, plaintext $(L_0, R_0) = (9, 4)$.

- Round 1: $f(4, 3) = 19 \bmod 16 = 3$, so $(L_1, R_1) = (4,\; 9 \oplus 3) = (4, \text{A})$.
- Round 2: $f(\text{A}, 10) = 110 \bmod 16 = 14 = \text{E}$, so $(L_2, R_2) = (\text{A},\; 4 \oplus \text{E}) = (\text{A}, \text{A})$.

Decrypt by using the keys in reverse order:

- Undo round 2: $R_1 = L_2 = \text{A}$, and $L_1 = R_2 \oplus f(\text{A}, 10) = \text{A} \oplus \text{E} = 4$.
- Undo round 1: $R_0 = L_1 = 4$, and $L_0 = R_1 \oplus f(4, 3) = \text{A} \oplus 3 = 9$ ✓.

So decryption is the same network with the round keys reversed. In hardware, one circuit does both jobs. DES, IDEA and RC5 are Feistel ciphers; AES is not.

### DES, round by round

| | DES |
|---|---|
| Block size | 64 bits (two 32-bit halves) |
| Key | 64 bits stored, but every 8th bit is a parity check, so **56** real key bits |
| Rounds | 16 Feistel rounds, each with its own 48-bit round key |
| Extras | a fixed bit permutation at the start, and its inverse at the end (no security value) |

**The round function $f(R, K_i)$** takes the 32-bit right half and a 48-bit round key:

1. **Expand** $R$ from 32 to 48 bits by repeating 16 of its bits.
2. **XOR** with the round key $K_i$.
3. Cut the 48 bits into eight 6-bit chunks and send each through its own **S-box**, a fixed table that outputs 4 bits. That gives 32 bits.
4. **Permute** the 32 bits with a fixed permutation $P$.

The S-boxes are the only non-linear part of DES. Everything else is XORs and bit shuffles.

**Reading an S-box**: for a 6-bit input $b_1 b_2 b_3 b_4 b_5 b_6$, the *outer* bits $b_1 b_6$ pick one of 4 rows, and the *inner* bits $b_2 b_3 b_4 b_5$ pick one of 16 columns.

*Example*: input `110010` to S-box $S_1$. Row = $b_1 b_6$ = `10` = 2; column = `1001` = 9. Row 2 of $S_1$ is

$$
4,\ 1,\ 14,\ 8,\ 13,\ 6,\ 2,\ 11,\ 15,\ 12,\ 9,\ 7,\ 3,\ 10,\ 5,\ 0,
$$

so column 9 gives $12$ = `1100`. (Row 0 of $S_1$ is the toy cipher used in 4.9.)

**Key schedule**: a fixed selection (PC-1) drops the 8 parity bits and splits the remaining 56 into two 28-bit halves. Before each round, both halves rotate left by 1 position (rounds 1, 2, 9, 16) or 2 positions (the others), and a second selection (PC-2) picks 48 of the 56 bits as $K_i$. Decryption uses the same algorithm with $K_{16}, \dots, K_1$.

### Weak and semi-weak keys

If the key-schedule halves are all zeros or all ones, every rotation gives the same thing, so **all 16 round keys are equal**. DES has 4 such **weak keys**. With equal round keys, "reverse the key order" changes nothing, so decryption equals encryption: $E_K(E_K(x)) = x$.

DES also has 6 pairs of **semi-weak keys** $(K, K')$ that produce only two distinct round keys, with $E_{K'}(E_K(x)) = x$.

That's 16 bad keys out of $2^{56}$. Key generation can simply reject them, so they're a curiosity, not a break.

### Attacking DES

| Attack | What the attacker needs | Cost |
|---|---|---|
| **Exhaustive search** (known plaintext) | one plaintext–ciphertext pair | $2^{55}$ trials on average |
| **Precomputed table** | a fixed plaintext the victim will encrypt | $2^{56}$ work and storage once, then one lookup per key |
| **Differential cryptanalysis** (Biham–Shamir) | $2^{47}$ *chosen* plaintexts | about $2^{47}$ |
| **Linear cryptanalysis** (Matsui, 1993) | $2^{43}$ *known* plaintexts | about $2^{43}$ |

**Differential cryptanalysis** studies how a chosen input difference $\Delta P = P_1 \oplus P_2$ tends to propagate to the output difference $\Delta C = C_1 \oplus C_2$. The bias leaks key bits. DES's S-boxes turned out to be designed against it, years before it was published. **Linear cryptanalysis** finds linear equations in plaintext, ciphertext and key bits that hold slightly more than half the time.

Both are important ideas, but collecting $2^{43}$ texts is impractical. The real weakness was always the **56-bit key**. Public brute-force challenges fell in 96 days (1997, thousands of volunteers), then 56 hours (1998, the EFF's \$250,000 "Deep Crack" machine), then about 22 hours (1999, Deep Crack plus distributed.net). These were the RSA DES Challenges of 1997–1999.

### Double DES and the meet-in-the-middle attack

**The tempting fix**: encrypt twice with two keys, $C = E_{K_2}(E_{K_1}(P))$. That's 112 key bits, so brute force should cost $2^{112}$.

**Meet-in-the-middle attack** (known plaintext pair $P, C$):

1. For every $K_1$, compute $E_{K_1}(P)$ and store it in a table: $2^{56}$ entries.
2. For every $K_2$, compute $D_{K_2}(C)$ and look it up in the table.
3. A match means $E_{K_1}(P) = D_{K_2}(C)$, so $(K_1, K_2)$ is a candidate. Confirm it on a second pair.

Total work is about $2 \cdot 2^{56} = 2^{57}$ operations (plus $2^{56}$ memory), not $2^{112}$. The attacker meets in the middle instead of going all the way through.

![Encrypting P forwards and decrypting C backwards to meet at a table of middle values](figures/meet-in-the-middle.svg)

*Two searches of $2^{56}$ steps each replace one search of $2^{112}$.*

### Triple DES

**3DES** (TDEA) uses encrypt–decrypt–encrypt:

$$
C = E_{K_3}\big(D_{K_2}(E_{K_1}(P))\big).
$$

- **Three independent keys**: 168 key bits, but meet-in-the-middle cuts the effective security to about 112 bits.
- **$K_3 = K_1$**: 112 key bits; NIST rates it at only 80 bits because of known-plaintext attacks.
- **All three equal**: the middle decryption cancels the first encryption, leaving plain DES. That's why the middle step is a *decryption*: 3DES hardware can still talk to old single-DES systems.

3DES was used for decades in payment systems, but its 64-bit block makes long-term use risky, and NIST has deprecated it in favour of AES.

| Part | DES |
|---|---|
| **Construction** | 16-round Feistel network, 64-bit block, 56-bit key |
| **Attack model** | Known or chosen plaintext |
| **Security goal** | Pseudorandom permutation |
| **Assumption** | No attack much better than brute force. This held up well, but brute force itself became feasible: the 56-bit key is what failed |

---

## 4.8 Inside AES

AES is a **substitution–permutation network**: each round substitutes small pieces, then spreads them around, then mixes in key material. The 16-byte state is arranged as a 4×4 grid of bytes.

Each round applies four steps:

1. **SubBytes**: replace each byte using a fixed lookup table, the **S-box**. This is the only non-linear step. It provides **confusion** (a complicated relation between key and ciphertext).
2. **ShiftRows**: rotate row $r$ of the grid left by $r$ positions.
3. **MixColumns**: mix the four bytes in each column with a fixed linear map. Together with ShiftRows this provides **diffusion**: one changed input bit affects about half the output bits after two rounds.
4. **AddRoundKey**: XOR in a round key derived from the main key by the **key schedule**.

(The last round skips MixColumns, and there is one extra AddRoundKey at the start.)

![The four steps of an AES round on a 4 by 4 grid of bytes](figures/aes-round.svg)

*The numbers are byte positions, so you can see where ShiftRows moves each byte. The colours mark the four rows.*

Behind the scenes, the S-box and MixColumns are defined with arithmetic in a finite field of 256 elements. The course treats AES at the level above, with the S-box as a lookup table and MixColumns as a fixed linear mix, and these notes do the same.

**In practice**: modern CPUs have AES instructions (AES-NI), which make AES fast and avoid timing leaks from table lookups.

---

## 4.9 Modes of operation

**Mode of operation**: a rule for using a block cipher to encrypt messages longer than one block.

To make examples checkable by hand, here is a **toy 4-bit block cipher**, just a fixed permutation $P$ of $\lbrace 0, \dots, 15 \rbrace$ (in hex):

| $x$ | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | A | B | C | D | E | F |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| $E(x)$ | E | 4 | D | 1 | 2 | F | B | 8 | 3 | A | 6 | C | 5 | 9 | 0 | 7 |

Message: three identical blocks `3 3 3`.

### ECB: electronic codebook

$$
c_i = E(m_i)
$$

Result: `1 1 1`.

Identical plaintext blocks give identical ciphertext blocks. ECB is deterministic, so not CPA-secure, and it leaks structure. The classic demonstration encrypts a bitmap image with ECB: the outline of the picture stays clearly visible.

![A simple picture, the same picture encrypted with AES in ECB mode, and with AES in CTR mode](figures/ecb-vs-ctr.svg)

*The same 256 by 256 picture encrypted with real AES under one key. In ECB the face is still there. In CTR it's noise.*

**Block replay**: since each block is encrypted on its own, an attacker can cut, copy and paste ciphertext blocks, and each still decrypts cleanly. Suppose a payroll file stores each record as two blocks, `[employee ID][monthly salary]`, all ECB-encrypted under one key. A clerk who can't decrypt anything copies the salary block from the manager's record into their own. The file still decrypts, and the clerk now earns the manager's salary. The attacker never learned a single plaintext value; the attack works purely through the format. That's an **integrity** failure, which ECB never claimed to prevent.

**Ciphertext stealing**: a technique that avoids padding by treating the last two blocks specially, so the ciphertext is no longer than the message. It works with ECB and CBC.

### CBC: cipher block chaining

Pick a random $IV$. Then

$$
c_0 = IV, \qquad c_i = E(m_i \oplus c_{i-1}).
$$

With $IV = 5$:

- $c_1 = E(3 \oplus 5) = E(6) = \text{B}$
- $c_2 = E(3 \oplus \text{B}) = E(8) = 3$
- $c_3 = E(3 \oplus 3) = E(0) = \text{E}$

Result: `IV=5, B 3 E`. Same blocks in, different blocks out.

Decryption: $m_i = E^{-1}(c_i) \oplus c_{i-1}$.

Properties:

- CPA-secure if $E$ is a PRP **and the IV is unpredictable**. A predictable IV enabled the BEAST attack on TLS 1.0.
- Encryption is sequential. Decryption can run in parallel.
- Messages must be **padded** to a whole number of blocks, for example with PKCS#7: append $p$ bytes each equal to $p$.
- A flipped bit in $c_{i-1}$ flips the same bit in $m_i$ and garbles $m_{i-1}$. So CBC gives no integrity.

### OFB: output feedback

**Why anyone would want this**: turn a block cipher into a stream cipher (4.2), so the expensive part can be done before the message even exists.

Pick a random $IV$ and run the block cipher on its own output to make a keystream:

$$
s_0 = IV, \qquad s_i = E(s_{i-1}), \qquad c_i = m_i \oplus s_i.
$$

With $IV = 5$: the keystream is $s_1 = E(5) = \text{F}$, $s_2 = E(\text{F}) = 7$, $s_3 = E(7) = 8$. The ciphertext is $3 \oplus \text{F} = \text{C}$, $3 \oplus 7 = 4$, $3 \oplus 8 = \text{B}$.

Result: `IV=5, C 4 B`.

Properties:

- The keystream doesn't depend on the message, so it can be **precomputed**. At send time only the XOR is left, and that step runs in parallel.
- **No error propagation**: a flipped ciphertext bit flips exactly the same plaintext bit and nothing else. Flipping the lowest bit of `C` decrypts to `2 3 3` instead of `3 3 3`. That's good on noisy links.
- That same property makes it **malleable**: the attacker controls exactly which bits flip (Chapter 5 is the fix).
- The IV must never repeat under one key, or the keystream repeats: a two-time pad.
- Sender and receiver must stay **synchronized**: a lost or extra bit shifts everything after it.

### CFB: cipher feedback

Like OFB, but the *ciphertext* is fed back instead of the keystream:

$$
c_0 = IV, \qquad c_i = m_i \oplus E(c_{i-1}).
$$

With $IV = 5$:

- $c_1 = 3 \oplus E(5) = 3 \oplus \text{F} = \text{C}$
- $c_2 = 3 \oplus E(\text{C}) = 3 \oplus 5 = 6$
- $c_3 = 3 \oplus E(6) = 3 \oplus \text{B} = 8$

Result: `IV=5, C 6 8`.

Decryption is $m_i = c_i \oplus E(c_{i-1})$. It uses $E$, never $E^{-1}$, and can run in parallel because all the $c_i$ are known. Encryption is sequential.

**Small-unit CFB**: instead of whole blocks, CFB can work $s$ bits at a time (say one byte). It keeps a shift register of the last ciphertext bits, encrypts it, and uses $s$ bits of the output. Each byte can be sent the moment it's typed, which suits terminals.

**Error behaviour**: a flipped ciphertext bit flips that bit in the current plaintext block *and* garbles the next block, which is decrypted with the corrupted block as input. Flipping the lowest bit of `C` decrypts to `2 F 3`. After that the stream recovers by itself: CFB is **self-synchronizing**.

### CTR: counter mode

Pick a nonce/IV. Then

$$
c_i = m_i \oplus E(IV + i - 1).
$$

This turns the block cipher into a stream cipher.

With $IV = 5$:

- $c_1 = 3 \oplus E(5) = 3 \oplus \text{F} = \text{C}$
- $c_2 = 3 \oplus E(6) = 3 \oplus \text{B} = 8$
- $c_3 = 3 \oplus E(7) = 3 \oplus 8 = \text{B}$

Result: `IV=5, C 8 B`.

Properties:

- CPA-secure if $E$ is a PRP and **counter values never repeat** under the same key.
- Fully parallel, needs no padding, and only ever uses $E$ (never $E^{-1}$).
- Reusing a nonce is a two-time pad.

### Summary

| Mode | Randomized? | Parallel encrypt? | Padding? | A flipped ciphertext bit... | Main danger |
|---|---|---|---|---|---|
| ECB | no | yes | yes | garbles its block | leaks equal blocks; block replay |
| CBC | yes (IV) | no | yes | garbles its block, flips that bit in the next | predictable IV; padding oracles |
| OFB | yes (IV) | precompute keystream | no | flips that bit only | IV reuse; malleable |
| CFB | yes (IV) | no (decrypt: yes) | no | flips that bit, garbles the next block | IV reuse |
| CTR | yes (nonce) | yes | no | flips that bit only | nonce reuse; malleable |

**Padding oracle** (a chosen-ciphertext attack): if a server reveals whether a CBC ciphertext's padding is valid, an attacker can decrypt any ciphertext byte by byte (Vaudenay, 2002). CPA security says nothing about this. It is why modern systems use **authenticated encryption** (Chapter 5).

### Scheme card: CTR mode

| Part | |
|---|---|
| **Construction** | $c_i = m_i \oplus F_k(\text{ctr}_i)$ with unique counters |
| **Attack model** | Chosen-plaintext |
| **Security goal** | CPA security (indistinguishability) |
| **Assumption** | $F$ is a pseudorandom permutation/function |

---

## 4.10 A modern stream cipher: ChaCha20

**ChaCha20** (Bernstein, 2008) is the modern alternative to AES-CTR. It builds a 512-bit block from the key, a counter and a nonce, then scrambles it using only 32-bit additions, rotations and XORs ("ARX"). With no table lookups it runs in constant time in plain software, which makes it popular on phones without AES hardware. TLS 1.3 offers ChaCha20-Poly1305.

---

## 4.11 What to use in practice

Don't implement any of this yourself for real data. Use an **authenticated encryption** mode from a vetted library:

- Python: `cryptography` (`AESGCM`, `ChaCha20Poly1305`), or PyNaCl/libsodium (`SecretBox`).
- C: libsodium (`crypto_aead_xchacha20poly1305_ietf_*`).

These handle nonces, constant-time code and integrity for you.

---

## Key takeaways

- **Computational security**: efficient attackers, negligible success. This lets short keys encrypt long data.
- **Stream cipher** = message $\oplus$ PRG(key, nonce). The security proof is a reduction to the PRG. **Never reuse** a keystream.
- **WEP** failed on all fronts: tiny IV (keystream reuse), linear CRC (no integrity), related-key weakness in RC4 (key recovery).
- **CPA security requires randomized encryption.**
- **Block cipher** = PRP. **Feistel** networks (DES) get invertibility for free; AES = SubBytes, ShiftRows, MixColumns, AddRoundKey.
- **DES** fell to its 56-bit key. **Double DES** falls to meet-in-the-middle ($\approx 2^{57}$); **3DES** is EDE.
- **Modes**: ECB leaks patterns and allows block replay; CBC needs an unpredictable IV; OFB, CFB and CTR are stream-like and need a fresh IV or nonce. None of them gives integrity.
