---
status: "published"
---

# Chapter 11: Secure Group Communication

## Table of Contents

- [Why this chapter exists](#why-this-chapter-exists)
- [11.1 The setting](#111-the-setting)
- [11.2 Security goals](#112-security-goals)
- [11.3 Joins are easy](#113-joins-are-easy)
- [11.4 The naive scheme: STAR](#114-the-naive-scheme-star)
  - [Worked example](#worked-example)
- [11.5 Key trees: LKH](#115-key-trees-lkh)
  - [Leave: replace the leaver's path](#leave-replace-the-leavers-path)
  - [Join: same path, in the other direction](#join-same-path-in-the-other-direction)
  - [Why it's secure](#why-its-secure)
- [11.6 STAR vs LKH](#116-star-vs-lkh)
- [11.7 Other designs, briefly](#117-other-designs-briefly)
- [Key takeaways](#key-takeaways)

## Why this chapter exists

Everything so far was about two parties, or a few parties computing once. Many real systems have **groups whose membership keeps changing**: a pay-TV channel with subscribers joining and cancelling, a video call, a company chat, a fleet of sensors. The whole group shares one encryption key, and the hard part isn't encrypting. It's **changing the key every time someone joins or leaves**, cheaply enough that it works with a million members. This chapter shows the naive approach, why it doesn't scale, and the key-tree idea that fixes it.

From earlier chapters we only need symmetric encryption (Chapter 4), used as a black box.

---

## 11.1 The setting

**Group controller** (or *key server*): a trusted party that manages membership and distributes keys.

**Traffic encryption key (TEK)**: the key the whole group uses to encrypt actual content.

**Key encryption key (KEK)**: a key used only to deliver *other* keys securely during rekeying.

**Individual key**: a key each member shares with the controller alone, set up when they register.

**Rekeying**: replacing the TEK (and possibly KEKs) after a membership change.

![A group controller connected to eight members who all hold the TEK](figures/group-controller.svg)

*Each member shares an individual key with the controller. The TEK is the one key they all hold.*

---

## 11.2 Security goals

**Forward confidentiality**: a member who **leaves** cannot read messages sent **after** they left.

**Backward confidentiality**: a member who **joins** cannot read messages sent **before** they joined.

**Collusion resistance**: several departed members pooling their old keys still can't compute the current TEK.

Memory hook: the *leaver* must not see the *future*, and the *joiner* must not see the *past*.

**Naming warning**: some texts call these *forward* and *backward secrecy*. In key exchange (Chapter 8), "forward secrecy" means something different: stolen long-term keys don't expose past sessions. "Confidentiality" avoids the clash, so these notes use it.

Both goals force the same action: **change the TEK on every membership change.**

---

## 11.3 Joins are easy

When $u$ joins, the controller picks a new TEK $K'$ and sends:

1. $\text{Enc}_{K}(K')$ to the existing group, under the old TEK $K$. This is one multicast message.
2. $\text{Enc}_{k_u}(K')$ to the new member, under their individual key $k_u$.

The newcomer never saw $K$, so they can't read past traffic. That's backward confidentiality, at the cost of **2 messages** regardless of group size.

(The simplest scheme, STAR, doesn't bother with this trick. It sends the new TEK to every member one by one, so a join costs as much as a leave. See 11.4.)

**Leaves are the hard case**: the old TEK is now known to someone who must be shut out, so it can't be used to deliver the new one.

---

## 11.4 The naive scheme: STAR

**STAR** (a flat, star-shaped scheme): each member holds only its individual key and the TEK.

**Join**: the controller picks a new TEK and sends it to *every member*, the newcomer included, one by one under their individual keys.

**Leave**: the controller picks a new TEK and sends it to *each remaining member* separately, encrypted under that member's individual key.

**Cost for a group of $n$**:

| Quantity | STAR |
|---|---|
| Keys per member | 2 (individual + TEK) |
| Keys at the controller | $n + 1$ |
| Messages per join | $n$ (or 2 with the old-TEK trick of 11.3) |
| Messages per leave | $n - 1$ |

### Worked example

With 8 members, one leave costs $8 - 1 = 7$ messages. With 1,000,000 members it costs 999,999 messages per leave. If members leave every few seconds, the controller drowns.

---

## 11.5 Key trees: LKH

**Why anyone would want this**: in STAR, the controller can only talk to members one at a time or all at once. If it also shared keys with *subgroups*, one message could reach many remaining members at once.

**Logical Key Hierarchy (LKH)** (Wong–Gouda–Lam and Wallner et al., late 1990s):

- Arrange members as the **leaves of a balanced tree**. These notes use a binary tree; nodes can also have more children (three is common in examples), which makes the tree shorter.
- Every node of the tree has a key. A leaf's key is that member's individual key; internal nodes hold KEKs; the **root key is the TEK**.
- **Each member knows every key on the path from its leaf to the root**, and no others.

![A binary key tree over eight members with member u1's path to the root highlighted](figures/lkh-key-tree.svg)

*u1 holds $k_1$, $K_{12}$, $K_{1\text{–}4}$ and $K_{1\text{–}8}$. When u1 leaves, the three keys above $k_1$ must change.*

With $n$ members a member holds $\log_2 n + 1$ keys: 4 keys for $n = 8$.

### Leave: replace the leaver's path

When $u_1$ leaves, every key it knew (except its own individual key, which simply gets discarded) must change. That's the keys on its path: $K_{12}$, $K_{1\text{–}4}$ and $K_{1\text{–}8}$.

The controller rebuilds from the bottom up. Each new key is encrypted under the keys of its children, which the leaver doesn't know:

1. New $K_{12}'$ → encrypted under $k_2$ (only $u_2$ needs it): **1 message**.
2. New $K_{1\text{–}4}'$ → encrypted under $K_{12}'$ (for $u_2$) and under $K_{34}$ (for $u_3, u_4$): **2 messages**.
3. New $K_{1\text{–}8}'$ (the TEK) → encrypted under $K_{1\text{–}4}'$ and under $K_{5\text{–}8}$: **2 messages**.

Total: **5 encrypted keys** instead of STAR's 7. In general a leave costs about $2\log_2 n - 1$ encrypted keys in a binary tree. The work grows with the height of the tree, $\Theta(\log n)$.

How many *messages* that becomes depends on how the controller packages the encrypted keys:

- **User-oriented**: one message per member, holding every key that member needs. Fewer messages, each longer.
- **Key-oriented**: one message per new key. More messages, each shorter.
- **Group-oriented**: a single multicast message holding everything. One very large message.

For one million members, $\log_2 n \approx 20$, so about 39 encrypted keys instead of 999,999.

### Join: same path, in the other direction

The new member is placed at a free leaf. The keys on its path are replaced, so it can't read the past. Each new key can be sent to existing members under the corresponding *old* key, and to the newcomer under its individual key.

### Why it's secure

The leaver knew only the old keys on its own path. Every new key is encrypted under a key that is either brand-new or was never on the leaver's path. So the leaver can't decrypt any rekey message (forward confidentiality). This holds by induction from the bottom of the path upward.

| Part | LKH |
|---|---|
| **Construction** | binary key tree; members hold their path; rekey the path on joins and leaves |
| **Attack model** | Outsiders, departed members, newly joined members, and coalitions of these |
| **Security goal** | Forward and backward confidentiality; collusion resistance |
| **Assumption** | The symmetric encryption used for rekey messages is CPA-secure; keys are fresh and random; the controller is trusted |

**Where LKH sits**: group schemes are classified along two separate axes.

- **Flat vs non-flat.** A *flat* scheme uses one traffic key for the whole group: sending is cheap, and rekeying is the expensive part. A *non-flat* scheme splits the group into layers or subgroups, each with its own key. Sending costs more, because traffic is re-encrypted between subgroups, but a membership change stays local.
- **Who manages keys.** *Centralized* (one controller), *decentralized* (several subgroup managers) or *fully distributed* (the members themselves).

LKH is drawn as a tree, but everyone shares a single TEK, so it is **flat** and **centralized**, like STAR. The tree only organizes the KEKs.

---

## 11.6 STAR vs LKH

| | STAR | LKH (binary) |
|---|---|---|
| Keys per member | 2 | $\log_2 n + 1$ |
| Keys at controller | $n + 1$ | $2n - 1$ |
| Messages per join | $n$ (2 with the old-TEK trick) | about $2\log_2 n$ |
| Messages per leave | $n - 1$ | about $2\log_2 n - 1$ |
| Example, $n = 8$, one leave | 7 | 5 |
| Example, $n = 10^6$, one leave | 999,999 | about 39 |

The trade: members store a few more keys, and in exchange rekeying cost drops from linear to logarithmic.

---

## 11.7 Other designs, briefly

- **Non-flat, decentralized schemes** (e.g. Iolus): split the group into subgroups, each with its own local key and manager, so a change in one subgroup doesn't disturb the others. The cost is re-encrypting traffic at subgroup boundaries.
- **Fully distributed key agreement** (Burmester–Desmedt, group Diffie–Hellman): no controller at all; members combine their DH contributions.
- **Messaging Layer Security (MLS, RFC 9420)**: the modern IETF standard for group messaging. Its key agreement, a version of TreeKEM, arranges members in a binary tree, so updates cost about $\log n$. It also provides forward secrecy in the key-exchange sense, plus post-compromise security.

---

## Key takeaways

- One shared **TEK** encrypts traffic. **KEKs** and individual keys deliver new TEKs.
- **Forward confidentiality**: leavers can't read the future. **Backward confidentiality**: joiners can't read the past. Both require rekeying.
- **STAR**: simple, but a leave costs **$n - 1$** messages.
- **LKH**: members hold their leaf-to-root path; a leave replaces only that path, at about **$2\log_2 n - 1$** messages.
- LKH is **flat and centralized**: one TEK, one controller. Non-flat schemes like Iolus split the traffic keys.
- If a text says "forward secrecy" for groups, don't confuse it with the key-exchange meaning.
