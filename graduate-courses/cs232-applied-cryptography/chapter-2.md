---
status: "published"
---

# Chapter 2: Classical Ciphers and How They Break

## Table of Contents

- [Why this chapter exists](#why-this-chapter-exists)
- [2.1 What a cipher is](#21-what-a-cipher-is)
- [2.2 The shift (Caesar) cipher](#22-the-shift-caesar-cipher)
  - [Worked example](#worked-example)
  - [How it breaks](#how-it-breaks)
- [2.3 The substitution cipher](#23-the-substitution-cipher)
  - [How it breaks: frequency analysis](#how-it-breaks-frequency-analysis)
- [2.4 The transposition cipher](#24-the-transposition-cipher)
  - [Worked example](#worked-example-1)
  - [How it breaks](#how-it-breaks-1)
- [2.5 The Vigenère cipher](#25-the-vigenère-cipher)
  - [Worked example](#worked-example-2)
- [2.6 Breaking Vigenère](#26-breaking-vigenère)
  - [Step 1a: the Kasiski test](#step-1a-the-kasiski-test)
  - [Step 1b: the index of coincidence](#step-1b-the-index-of-coincidence)
  - [Step 2: each pile is a Caesar cipher](#step-2-each-pile-is-a-caesar-cipher)
- [2.7 Repeating-key XOR](#27-repeating-key-xor)
  - [Worked example](#worked-example-3)
  - [How it breaks](#how-it-breaks-2)
- [2.8 What we learned](#28-what-we-learned)
- [Key takeaways](#key-takeaways)

## Why this chapter exists

For about two thousand years people designed ciphers by intuition: scramble the text until it looks unreadable. This chapter walks through the best of those designs and shows how each one was broken. The goal isn't to learn ciphers you'll use. It's to see, concretely, why "looks scrambled" is not a security argument. That failure is what pushed the field toward the precise definitions of Chapter 3.

---

## 2.1 What a cipher is

**Symmetric cipher**: a triple of algorithms $(\text{Gen}, \text{Enc}, \text{Dec})$ over a **message space** $\mathcal{M}$, a **key space** $\mathcal{K}$ and a **ciphertext space** $\mathcal{C}$:

- $\text{Gen}$ outputs a key $k \in \mathcal{K}$, usually chosen uniformly at random.
- $\text{Enc}_k(m)$ turns a message $m \in \mathcal{M}$ into a ciphertext $c \in \mathcal{C}$.
- $\text{Dec}_k(c)$ turns a ciphertext back into a message.

**Correctness**: for every key $k$ and message $m$, $\text{Dec}_k(\text{Enc}_k(m)) = m$.

"Symmetric" means the same key encrypts and decrypts. Throughout this chapter, letters are numbers $A = 0, B = 1, \dots, Z = 25$, and arithmetic wraps around at 26 ("mod 26", like a 26-hour clock).

---

## 2.2 The shift (Caesar) cipher

**Shift cipher**: the key is a number $k \in \lbrace 0, \dots, 25 \rbrace$; encrypt each letter as $c_i = (m_i + k) \bmod 26$ and decrypt as $m_i = (c_i - k) \bmod 26$.

### Worked example

Key $k = 7$, message `MEETATNOON`:

- M (12) → 19 = T
- E (4) → 11 = L
- ...

Ciphertext: `TLLAHAUVVU`.

### How it breaks

**Brute force** (also *exhaustive key search*): try every key. With 26 keys, at most one will produce readable text.

**Lesson 1**: the key space must be too large to search. Today that means at least $2^{128}$ keys.

---

## 2.3 The substitution cipher

**Substitution cipher**: the key is a permutation of the alphabet (A → Q, B → W, ...), applied letter by letter.

There are $26! \approx 4 \times 10^{26} \approx 2^{88}$ keys, far too many to try. Yet it's easy to break.

### How it breaks: frequency analysis

**Frequency analysis**: count how often each ciphertext letter appears and match the counts to known letter frequencies of the language.

In English, E is about 12.7% of letters and T about 9.1%, followed by A, O, I and N. A substitution cipher moves the letters around but keeps their *counts*. The most common ciphertext letter is probably E, the most common three-letter pattern is probably THE, and so on.

**Lesson 2**: a huge key space is necessary but not sufficient. If the ciphertext keeps the plaintext's statistics, it leaks.

---

## 2.4 The transposition cipher

**Transposition cipher**: keep the letters but rearrange their positions.

### Worked example

Write `ATTACKATDAWN` in rows of 4, then read down the columns:

```
A T T A
C K A T
D A W N
```

Ciphertext: `ACD TKA TAW ATN` → `ACDTKATAWATN`.

![ATTACKATDAWN written in a 3 by 4 grid and read off column by column](figures/transposition-grid.svg)

*The letters stay the same. Only their order changes.*

### How it breaks

The letter frequencies are *exactly* English, which tells the attacker it's a transposition. They then try grid widths and look for anagrams of common words. Transposition is still useful as one ingredient: modern block ciphers mix substitution and permutation steps (Chapter 4).

---

## 2.5 The Vigenère cipher

The problem with substitution was that each plaintext letter always maps to the same ciphertext letter. Vigenère fixes this by using *several* shifts in turn.

**Vigenère cipher**: the key is a word $k_0 k_1 \dots k_{L-1}$ of length $L$; encrypt letter $i$ as $c_i = (m_i + k_{i \bmod L}) \bmod 26$.

### Worked example

Key `LOCK` (shifts 11, 14, 2, 10), message `SENDMOREMONEY`:

```
message:  S E N D M O R E M O N E Y
key:      L O C K L O C K L O C K L
cipher:   D S P N X C T O X C P O J
```

The three E's (positions 1, 7, 11) became S, O, O. The same plaintext letter now has up to $L = 4$ different images, so single-letter counts get flattened.

But look at the two E's that both became O. They sit at positions 7 and 11, which differ by 4, the key length. Both lined up with key letter K. The same thing happened to the M's (positions 4 and 8 → X, X) and the O's (5 and 9 → C, C). That leak is exactly what the attack below exploits.

---

## 2.6 Breaking Vigenère

The attack has two steps: find the key length $L$, then find each key letter.

### Step 1a: the Kasiski test

If the same plaintext fragment (say THE) appears twice, *and* the distance between the two copies is a multiple of $L$, both copies get encrypted with the same key letters. The ciphertext then shows a repeated fragment.

**Kasiski test**: find repeated fragments in the ciphertext, list the distances between them, and take their common factors as candidates for $L$.

For example, repeats at distances 24, 36 and 60 point to $L$ dividing $\gcd(24, 36, 60) = 12$: so $L \in \lbrace 2, 3, 4, 6, 12 \rbrace$.

### Step 1b: the index of coincidence

**Index of coincidence (IC)**: the probability that two letters drawn at random (without replacement) from a text are equal:

$$
IC = \frac{\sum_{i} f_i (f_i - 1)}{n(n-1)}
$$

where $n$ is the text length and $f_i$ is how many times letter $i$ appears.

**Worked example.** `MISSISSIPPI` has $n = 11$, with M:1, I:4, S:4, P:2:

$$
IC = \frac{0 + 12 + 12 + 2}{11 \cdot 10} = \frac{26}{110} \approx 0.236
$$

Very high, because the word is made of very few letters.

Two reference values:

- English text: $IC \approx 0.066$ (uneven letter use).
- Uniformly random letters: $IC = 1/26 \approx 0.038$.

**Why this finds $L$**: guess a length $L'$ and deal the ciphertext into $L'$ piles: letters $0, L', 2L', \dots$ in pile 0, and so on. If $L' = L$, each pile was shifted by one single amount. A shift doesn't change counts, so each pile has English-like $IC \approx 0.066$. If $L'$ is wrong, each pile mixes several shifts and looks flatter, closer to $0.038$. Try $L' = 1, 2, 3, \dots$ and pick the first one where the average IC jumps up.

![Bar chart of the average index of coincidence for guessed key lengths 1 to 12](figures/ic-finds-key-length.svg)

*A 560-letter English text encrypted with the 4-letter key LOCK. The average IC stays near random for wrong guesses and jumps to the English value at 4, 8 and 12.*

### Step 2: each pile is a Caesar cipher

Once $L$ is known, pile $j$ is a shift cipher with shift $k_j$. Try all 26 shifts and keep the one whose letter counts best match English, for example the one that makes the most common letter E.

**Lesson 3**: hiding single-letter frequencies isn't enough. Structure that repeats with the key period still leaks.

---

## 2.7 Repeating-key XOR

The modern version of Vigenère works on bytes instead of letters, with XOR instead of addition.

**XOR** ($\oplus$): bitwise exclusive-or. A bit of the result is 1 when the two input bits differ. Key facts: $a \oplus a = 0$, $a \oplus 0 = a$, and XOR is its own inverse, so $(m \oplus k) \oplus k = m$.

**Repeating-key XOR**: $c_i = m_i \oplus k_{i \bmod L}$, byte by byte.

### Worked example

Message `HI HI` (bytes `48 49 20 48 49` in hex), key `0f f0`:

```
48 ⊕ 0f = 47
49 ⊕ f0 = b9
20 ⊕ 0f = 2f
48 ⊕ f0 = b8
49 ⊕ 0f = 46
```

Ciphertext: `47 b9 2f b8 46`.

### How it breaks

Exactly like Vigenère. Find $L$ (for example by measuring how often bytes repeat in each pile), then attack each pile as a single-byte XOR: try all 256 key bytes and keep the one that makes the pile look like English text. Printable characters dominate, the space byte `0x20` is the most common, and so on.

This attack still matters. "Encryption" with a short fixed XOR key turns up in malware, games and old firmware, and it falls to exactly this method.

---

## 2.8 What we learned

| Cipher | Why it seemed safe | Why it broke |
|---|---|---|
| Shift | text is unreadable | only 26 keys |
| Substitution | $2^{88}$ keys | letter frequencies survive |
| Transposition | letters scattered | frequencies identical to English |
| Vigenère / repeating XOR | frequencies flattened | key period leaks through repeats and IC |

The common thread: each designer stopped at "I can't see how to break it". What's missing is a **definition** of security and a **proof**. Chapter 3 supplies both.

---

## Key takeaways

- A cipher is $(\text{Gen}, \text{Enc}, \text{Dec})$ with $\text{Dec}_k(\text{Enc}_k(m)) = m$.
- A big key space is **necessary, not sufficient**.
- Frequency analysis beats substitution. Kasiski and the **index of coincidence** find Vigenère's key length, then each pile is a Caesar cipher.
- Repeating-key XOR is Vigenère on bytes and falls the same way.
