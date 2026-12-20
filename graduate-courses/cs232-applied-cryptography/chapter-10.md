---
status: "published"
---

# Chapter 10: Zero-Knowledge Proofs and SNARKs

## Table of Contents

- [Why this chapter exists](#why-this-chapter-exists)
- [10.1 Proofs between two parties](#101-proofs-between-two-parties)
- [10.2 The three properties](#102-the-three-properties)
- [10.3 The cave](#103-the-cave)
- [10.4 Making "learns nothing" precise: the simulator](#104-making-learns-nothing-precise-the-simulator)
- [10.5 Example: graph isomorphism](#105-example-graph-isomorphism)
- [10.6 Schnorr's protocol](#106-schnorrs-protocol)
  - [Worked example](#worked-example)
  - [Soundness: two answers reveal the secret](#soundness-two-answers-reveal-the-secret)
  - [Zero-knowledge (honest verifier)](#zero-knowledge-honest-verifier)
- [10.7 Fiat–Shamir: removing the verifier](#107-fiatshamir-removing-the-verifier)
- [10.8 SNARKs](#108-snarks)
  - [Setup](#setup)
  - [The core idea: check polynomials at a random point](#the-core-idea-check-polynomials-at-a-random-point)
- [Key takeaways](#key-takeaways)

## Why this chapter exists

Normally, to convince someone a statement is true, you show them why: the proof, the password, the solution. Often that reveals far too much. You want to prove you know your password without sending it, or that a transaction is valid without showing the amounts. **Zero-knowledge proofs** do exactly that: they convince, and they reveal nothing beyond the truth of the statement. This chapter builds the idea from a story, makes it precise with the notion of a *simulator*, shows the standard discrete-log protocol (Schnorr), and ends with SNARKs: tiny proofs for enormous computations.

From earlier chapters: discrete logs and the two-clocks rule (Chapters 6, 8), hash functions as random oracles (Chapters 5, 7), and the simulator idea first met in Chapter 9.

---

## 10.1 Proofs between two parties

**Statement**: a claim such as "I know $x$ with $g^x = h$" or "these two graphs are the same graph with relabelled vertices".

**Witness**: the secret that makes the statement easy to check: the $x$, or the relabelling.

**Prover** $P$: knows the witness and wants to convince the **verifier** $V$.

**Interactive proof**: $P$ and $V$ exchange messages; at the end, $V$ accepts or rejects.

---

## 10.2 The three properties

| Property | What it says | Who might be cheating |
|---|---|---|
| **Completeness** | If the statement is true and both are honest, $V$ accepts | nobody |
| **Soundness** | If the statement is false, $V$ rejects except with tiny probability | the **prover** |
| **Zero-knowledge** | $V$ learns nothing except that the statement is true | the **verifier** |

A stronger form of soundness, **proof of knowledge**, says that any prover who convinces $V$ must actually *know* a witness. Formally, a witness can be extracted from it.

---

## 10.3 The cave

![A ring-shaped cave with an entrance at the bottom and a locked door at the top](figures/ring-cave.svg)

*Peggy walks in by A or B. Victor then names a side. Without the door's secret she can only come back the way she went in.*

Peggy claims she knows the password to the door. Victor waits at the entrance while Peggy walks down a random side. Victor then walks in and shouts "come out on side A" or "side B", at random.

- **Completeness**: if Peggy knows the password, she can always come out the requested side, opening the door if needed.
- **Soundness**: if she doesn't, she can only obey when she happened to pick the requested side, which is a 1/2 chance. After $k$ rounds a bluffer survives with probability $2^{-k}$. For 20 rounds that's about one in a million.
- **Zero-knowledge**: Victor only ever sees Peggy appear from the side he named. He learns nothing about the password.

(This story comes from Quisquater et al., "How to Explain Zero-Knowledge Protocols to Your Children", 1989.)

---

## 10.4 Making "learns nothing" precise: the simulator

Suppose Victor films the whole session. Does the film convince a third person? **No.** Someone *without* the password could make an identical-looking film: guess a side, ask Victor's call, and simply cut every take where the guess was wrong. The edited film is indistinguishable from a real one.

**Simulator**: an efficient algorithm that, *without the witness*, produces transcripts indistinguishable from real conversations between the honest prover and the verifier.

**Zero-knowledge (formal)**: for every (possibly cheating) efficient verifier, a simulator exists. The logic: if the transcript could have been faked without the secret, then seeing it can't have taught the verifier anything about the secret.

**Honest-verifier zero-knowledge (HVZK)**: the weaker version where the simulator only needs to work for a verifier that picks its challenges honestly at random.

The simulator usually works by **rewinding**: it guesses the challenge in advance, and if the verifier asks something else, it rewinds and tries again. That's the film editing above.

---

## 10.5 Example: graph isomorphism

**Graph isomorphism**: graphs $G_0$ and $G_1$ are isomorphic if some relabelling $\pi$ of the vertices turns $G_0$ into exactly $G_1$.

Small example on vertices $\lbrace 1, 2, 3 \rbrace$: $G_0$ has edges $\lbrace 1\text{–}2, 2\text{–}3 \rbrace$ and $G_1$ has edges $\lbrace 1\text{–}3, 3\text{–}2 \rbrace$. The relabelling $\pi = (1 \mapsto 1, 2 \mapsto 3, 3 \mapsto 2)$ maps one to the other. Real instances use graphs large enough that finding $\pi$ is hard.

**Protocol** (one round; repeat $k$ times):

1. $P$ picks a random relabelling $\sigma$ and sends $H = \sigma(G_1)$, a scrambled copy.
2. $V$ sends a random bit $b$.
3. If $b = 1$, $P$ reveals $\sigma$ (which maps $G_1$ to $H$). If $b = 0$, $P$ reveals $\sigma \circ \pi$ (which maps $G_0$ to $H$).
4. $V$ checks that the revealed map really sends $G_b$ to $H$.

- **Completeness**: the honest prover can answer both challenges.
- **Soundness**: if $G_0 \not\cong G_1$, then $H$ is isomorphic to at most one of them, so a cheater fails with probability 1/2 per round.
- **Zero-knowledge (simulator)**: guess $b'$, send $H = \sigma(G_{b'})$ for a random $\sigma$. If $V$ asks for $b = b'$, reveal $\sigma$; otherwise rewind. Each answer is just a uniformly random relabelling, exactly as in the real protocol.

---

## 10.6 Schnorr's protocol

**Why anyone would want this**: to prove you own a public key $h = g^x$, which means knowing the secret $x$, without revealing $x$. This is identification ("log in with your key"), and with one more trick (10.7) it becomes a signature scheme.

Setting: a group of prime order $q$ with generator $g$ (Chapter 8). Remember the two clocks: group elements live mod $p$, while exponents ($r$, $c$, $x$, $z$) live mod $q$.

| Step | Prover (knows $x$) | | Verifier (knows $h = g^x$) |
|---|---|---|---|
| 1. Commit | pick random $r$; $t = g^r$ | $\xrightarrow{\;t\;}$ | |
| 2. Challenge | | $\xleftarrow{\;c\;}$ | pick random $c$ |
| 3. Response | $z = r + c\,x \bmod q$ | $\xrightarrow{\;z\;}$ | |
| 4. Check | | | accept if $g^z = t \cdot h^c$ |

**Completeness**: $g^z = g^{r + cx} = g^r (g^x)^c = t \cdot h^c$.

### Worked example

$p = 23$, $q = 11$, $g = 2$ (2 has order 11 mod 23). Secret $x = 7$, public $h = 2^7 \bmod 23 = 13$.

1. $r = 5$, so $t = 2^5 \bmod 23 = 9$.
2. $c = 3$.
3. $z = 5 + 3 \cdot 7 = 26 \equiv 4 \pmod{11}$.
4. Check: $g^z = 2^4 = 16$; $t \cdot h^c = 9 \cdot 13^3 \bmod 23 = 9 \cdot 12 = 108 \equiv 16$ ✓.

### Soundness: two answers reveal the secret

**Special soundness**: from two accepting transcripts with the same $t$ but different challenges, $x$ can be computed:

$$
z - z' = (c - c')\,x \pmod q \quad\Longrightarrow\quad x = \frac{z - z'}{c - c'} \bmod q.
$$

So a prover who can answer two different challenges must know $x$ (proof of knowledge).

**Worked example**: reuse $r = 5$ with a second challenge $c' = 8$: $z' = 5 + 56 = 61 \equiv 6$. Then $x = (4 - 6)/(3 - 8) = (-2)/(-5) = 2 \cdot 5^{-1} = 2 \cdot 9 = 18 \equiv 7 \pmod{11}$ ✓.

**The practical warning**: this is exactly why **the random $r$ must never be reused**. Reusing it across two signatures hands out $x$. The PlayStation 3 ECDSA break (Chapter 8) is the same algebra.

### Zero-knowledge (honest verifier)

Simulator: pick $c$ and $z$ at random *first*, then set $t = g^z h^{-c}$. The triple $(t, c, z)$ passes the check and has exactly the same distribution as a real transcript, and no $x$ was used. So Schnorr's protocol is HVZK.

| Part | Schnorr identification |
|---|---|
| **Construction** | commit $g^r$, challenge $c$, response $r + cx$ |
| **Attack model** | Cheating prover (soundness); honest-but-curious verifier (HVZK) |
| **Security goal** | Proof of knowledge of $x$; honest-verifier zero-knowledge |
| **Assumption** | DLOG is hard in the group (so that knowing $h$ alone doesn't give $x$) |

---

## 10.7 Fiat–Shamir: removing the verifier

**Why anyone would want this**: interaction is a nuisance. You'd like a proof you can post once that anyone can check later.

**Fiat–Shamir transform**: replace the verifier's random challenge with a hash of everything so far:

$$
c = H(t \,\|\, \text{statement} \,\|\, \text{message}).
$$

The prover can't choose $t$ to fit a challenge, because the challenge depends on $t$.

Applied to Schnorr with a message included, this gives the **Schnorr signature**: $\sigma = (t, z)$ or, in compact form, $(c, z)$. It is used in Bitcoin's Taproot upgrade (BIP 340), and Ed25519 is a close relative.

**Assumption**: the security proof models $H$ as a random oracle. Real hash functions aren't random oracles, but no practical break of this use is known.

---

## 10.8 SNARKs

**SNARK**: Succinct Non-interactive ARgument of Knowledge.

- **Succinct**: the proof is tiny (hundreds of bytes) and quick to verify, even if the computation behind it took hours.
- **Non-interactive**: one message, like Fiat–Shamir.
- **Argument of knowledge**: soundness holds against *efficient* provers, and a convincing prover must know a witness.

**zk-SNARK**: a SNARK that is also zero-knowledge. Zero-knowledge is **optional**; many SNARKs are used only for succinctness.

### Setup

- **Trusted setup**: public parameters are generated from secret randomness that must be destroyed afterwards (the so-called "toxic waste"). Whoever keeps it can forge proofs of false statements. Large "ceremonies" spread trust among many participants.
- **Transparent setup**: only public randomness is needed (e.g. STARKs), usually at the cost of bigger proofs.

### The core idea: check polynomials at a random point

1. **Arithmetize**: turn "this computation was done correctly" into "these polynomials satisfy this identity".
2. **Test at a random point**: two *different* polynomials of degree $d$ agree on at most $d$ points (the **Schwartz–Zippel lemma**, in one variable). Pick a random point $s$ from a field of size $|\mathbb{F}|$. If the identity is false, it fails at $s$ with probability at least $1 - d/|\mathbb{F}|$, which is overwhelming for a large field.

**Worked example** (mod 101): claim $(x-2)(x+3) = x^2 + x - 6$. Test at $s = 7$: the left side is $5 \cdot 10 = 50$, the right side is $49 + 7 - 6 = 50$ ✓. A wrong claim such as $x^2 + x - 5$ gives 51 at $s = 7$ and is caught. One evaluation stands in for comparing every coefficient.

3. **Commit and open**: the prover commits to its polynomials, then reveals their values at the verifier's random point, which Fiat–Shamir turns into a hash. A **polynomial commitment** is a short commitment to a whole polynomial that can later be opened at any single point with a short proof. Hashing all the coefficients would also commit, but opening it would mean sending every coefficient.

Almost every modern SNARK combines two ingredients:

- a **functional commitment** (usually a polynomial commitment). This is the cryptographic part.
- an **interactive oracle proof (IOP)**, the probabilistic recipe of which points to check and what identities must hold. This part is information-theoretic.

Fiat–Shamir then makes the combination non-interactive. Common polynomial commitments include KZG (pairings, short proofs, trusted setup) and FRI (hashes only, transparent, longer proofs, plausibly post-quantum).

![Pipeline from program to constraints to polynomials to commitment to a short proof](figures/snark-pipeline.svg)

*Each box turns the claim into something easier to check. The last step is what makes the proof short.*

**In practice**: Zcash (private payments proving balance without amounts), zk-rollups on Ethereum (thousands of transactions verified by one proof), and verifiable computation more broadly.

---

## Key takeaways

- **Completeness** (honest parties succeed), **soundness** (a lying prover fails), **zero-knowledge** (a curious verifier learns nothing).
- ZK means a **simulator** can fake transcripts without the witness, usually by guessing the challenge and rewinding.
- **Schnorr**: $t = g^r$, $z = r + cx \bmod q$, check $g^z = t h^c$. Two challenges on one $r$ reveal $x$, so **never reuse $r$**.
- **Fiat–Shamir**: challenge = hash of the transcript, giving non-interactive proofs and signatures (random-oracle model).
- **SNARKs**: succinct, non-interactive, knowledge-sound; ZK optional; trusted or transparent setup; polynomial checks at a random point.
