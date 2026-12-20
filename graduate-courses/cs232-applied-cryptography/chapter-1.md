---
status: "published"
---

# Chapter 1: What Cryptography Is For

## Table of Contents

- [Why this chapter exists](#why-this-chapter-exists)
- [1.1 The setting](#11-the-setting)
- [1.2 Security goals](#12-security-goals)
  - [Worked example: which goal is it?](#worked-example-which-goal-is-it)
- [1.3 Kerckhoffs' principle](#13-kerckhoffs-principle)
- [1.4 Definitions, assumptions, proofs](#14-definitions-assumptions-proofs)
- [1.5 Attack models for encryption](#15-attack-models-for-encryption)
  - [Worked example: one cipher on the ladder](#worked-example-one-cipher-on-the-ladder)
- [1.6 Aside: proof of work](#16-aside-proof-of-work)
- [Key takeaways](#key-takeaways)

## Why this chapter exists

Before learning any cipher, you need two things: a list of what we're trying to protect, and a way to describe who we're protecting it from. Without both, the word "secure" means nothing. This chapter sets up that vocabulary. Every later chapter uses it.

---

## 1.1 The setting

**Cryptography**: the study of techniques for communicating and computing safely when some of the parties or channels are controlled by an adversary.

**Adversary** (also *attacker*): whoever is trying to break the protection. We never assume they are stupid or lazy, only that their computing time is limited (from Chapter 4 on).

The standard cast:

- **Alice** and **Bob**: two honest parties who want to communicate.
- **Eve**: an eavesdropper who can read everything on the channel.
- **Mallory**: an active attacker who can also change, drop, replay or inject messages.

![Alice and Bob joined by a public channel, with Eve reading and Mallory reading and changing](figures/alice-bob-channel.svg)

*Alice and Bob only have a public channel. Eve can read it. Mallory can also change what passes.*

---

## 1.2 Security goals

A goal is a property we want to hold *even when the adversary acts*. The main ones:

**Confidentiality**: only the intended recipients can learn the content of a message.

**Integrity**: any change to a message is detected.

**Authenticity** (data-origin authentication): the recipient can confirm who sent the message.

**Non-repudiation**: the sender cannot later deny having sent it. A third party can check this too, which is stronger than authenticity.

**Availability**: the service keeps working for honest users even under attack, for example a flood of junk requests.

Security courses often group confidentiality, integrity and availability as the **CIA triad**. Cryptography mostly delivers confidentiality, integrity and authenticity. Availability needs other tools as well.

### Worked example: which goal is it?

| Situation | Goal that failed |
|---|---|
| A café Wi-Fi user reads your unencrypted chat | Confidentiality |
| Someone changes "transfer \$10" to "transfer \$1000" in transit | Integrity |
| An email claims to be from your bank but isn't | Authenticity |
| You sign a contract digitally, then claim you never did | Non-repudiation (it should stop you) |
| A server is flooded with fake logins until real users can't connect | Availability |

Notice that the goals are independent. Encryption alone gives confidentiality but *not* integrity. Chapter 5 shows an attacker flipping bits in an encrypted message without reading it.

---

## 1.3 Kerckhoffs' principle

**Kerckhoffs' principle**: a cryptosystem should stay secure even if everything about it except the key is public.

Three reasons this is the right rule:

1. **Keys are easier to protect.** A key is a short random string. An algorithm is a design that lives in documents, code and people's heads.
2. **Keys are easier to replace.** If a key leaks, you generate a new one. If a secret algorithm leaks, you redesign the whole system.
3. **Public designs get tested.** A design that thousands of experts have attacked in the open is far more trustworthy than one only its inventors have seen.

The opposite approach is called **security through obscurity**. It fails again and again. The DVD encryption scheme (CSS) and the GSM phone ciphers (A5/1 and A5/2) were both kept secret, both were reverse-engineered in 1999, and both were broken soon after.

**Takeaway for implementers**: never rely on "nobody will figure out how my code works".

---

## 1.4 Definitions, assumptions, proofs

Modern cryptography rests on three principles. They are the most important idea in this whole set of notes, so it's worth getting them straight now.

**Principle 1: precise definition.** Before building anything, write down exactly what the adversary is allowed to do and what counts as the adversary "winning". A scheme is secure if no allowed adversary wins (or wins only with negligible probability).

**Principle 2: precise assumptions.** Most schemes can't be proven secure from nothing. Their security rests on an unproven assumption, such as "factoring large numbers is hard". That assumption must be stated explicitly, so others can study it, and so we know exactly what breaks if it fails.

**Principle 3: proof of security.** Give a mathematical argument that, under the assumption, the scheme meets the definition. The usual form is a **reduction**: "if you could break my scheme, I could use you to break the assumption". (Reductions appear properly in Chapter 4.)

From now on, every scheme in these notes gets a **scheme card** with four parts:

| Part | Question it answers |
|---|---|
| **Construction** | What are the algorithms? |
| **Attack model** | What can the adversary see and do? |
| **Security goal** | What must the adversary be unable to achieve? |
| **Assumption** | What unproven hardness claim does this rest on? |

When a scheme is broken, ask *which of the four failed*. Usually it is one of these: the attack model was too weak (real attackers could do more than assumed), the assumption was false, or the construction didn't match what was proven, often because of an implementation bug.

---

## 1.5 Attack models for encryption

An **attack model** says what the adversary has access to. For encryption there's a standard ladder, from weakest attacker to strongest:

**Ciphertext-only attack (COA)**: the adversary sees ciphertexts only.

**Known-plaintext attack (KPA)**: the adversary also knows some plaintext–ciphertext pairs, for example because emails start with "Dear".

**Chosen-plaintext attack (CPA)**: the adversary can get encryptions of plaintexts *of its choice*. This is realistic. Anyone can make your browser encrypt data by getting you to visit a web page, and anyone can encrypt to you under your public key.

**Chosen-ciphertext attack (CCA)**: the adversary can also get decryptions of ciphertexts of its choice (except the one it's trying to break). Also realistic: servers that report "bad padding" errors act as partial decryption services.

A scheme secure in a higher model is secure in all lower ones. Modern standards aim for CCA security.

### Worked example: one cipher on the ladder

Take the Caesar cipher (shift each letter by a secret $k \in \lbrace 0, \dots, 25 \rbrace$), covered properly in Chapter 2.

- **COA**: try all 26 shifts and pick the one that gives readable text. Broken.
- **KPA**: one known pair is enough. If `A` encrypts to `F`, then $k = 5$.
- **CPA**: ask for the encryption of `A` and read off $k$ directly.
- **CCA**: ask for the decryption of `A` and read off $26 - k$.

The Caesar cipher fails at every level. The point of the ladder is that a modern cipher must survive the *top* rung.

---

## 1.6 Aside: proof of work

Not every cryptographic tool protects secrets. **Proof of work** is a puzzle that takes noticeable computation to solve but is instant to check, for example: find a number $n$ such that $\text{Hash}(\text{message} \,\|\, n)$ starts with 20 zero bits.

**Why anyone would want this**: to make sending something *cost* a little effort. That defends availability against spam and denial-of-service floods. One request is cheap for an honest user, but a million requests are expensive for an attacker. Hashcash (1997) proposed it for email. Bitcoin later used it to decide who adds the next block to its ledger.

The expected work for $d$ leading zero bits is about $2^d$ hash evaluations, because each try succeeds with probability $2^{-d}$ (assuming the hash behaves like a random function).

---

## Key takeaways

- Security means nothing until you name the **goal** and the **attacker**.
- **Kerckhoffs**: the design is public; only the key is secret.
- **Definitions, assumptions, proofs** are the three pillars. Every scheme gets a four-part card.
- The encryption attack ladder: **COA < KPA < CPA < CCA**. Aim for the top.
