---
status: "published"
---

# Applied Cryptography as One Story

A plain-language walk through the whole subject, from the first question to the last idea, for a reader who has never studied it. The chapters go deeper. This file just keeps the thread unbroken.

## Table of Contents

- [The problem](#the-problem)
- [Rule zero: the method is public](#rule-zero-the-method-is-public)
- [First attempts, and why they failed](#first-attempts-and-why-they-failed)
- [A perfect answer with a terrible price](#a-perfect-answer-with-a-terrible-price)
- [Good enough: security against real attackers](#good-enough-security-against-real-attackers)
- [Secret is not the same as untouched](#secret-is-not-the-same-as-untouched)
- [The key problem](#the-key-problem)
- [Two strangers agree on a secret](#two-strangers-agree-on-a-secret)
- [A lock anyone can close](#a-lock-anyone-can-close)
- [Smaller keys from curves](#smaller-keys-from-curves)
- [Computing together without showing your cards](#computing-together-without-showing-your-cards)
- [Proving you know without telling](#proving-you-know-without-telling)
- [When the conversation is a crowd](#when-the-conversation-is-a-crowd)
- [The thread through all of it](#the-thread-through-all-of-it)

---

## The problem

Two people want to talk. Call them Alice and Bob. The only channel between them is one that other people can see: a radio link, a Wi-Fi network, the internet. Anyone along the way can read what passes. Some of them can also change it, delete it, or send fake messages in Alice's name.

![Alice and Bob joined by a public channel, with Eve reading and Mallory reading and changing](figures/alice-bob-channel.svg)

*By tradition the listener is called Eve, and the one who also tampers is called Mallory.*

Cryptography is the study of how to talk safely anyway. "Safely" turns out to mean several separate things:

- **Confidentiality**: an eavesdropper learns nothing about the message.
- **Integrity**: if someone changes the message, Bob notices.
- **Authenticity**: Bob can be sure the message really came from Alice.

Most of the subject is about delivering these three, one tool at a time. Near the end it grows into stranger goals, like computing on secrets nobody reveals, or proving a fact without explaining why it is true.

## Rule zero: the method is public

The first idea is a rule about where secrecy should live. You might think the safest plan is to keep your encryption method secret. It isn't. Methods leak. Software gets reverse-engineered, and employees leave. Once a secret method is out, you have to redesign everything.

**Kerckhoffs' principle** says to assume the enemy knows the method. All the secrecy should sit in a short **key**, which is easy to change if it leaks.

Think of a door lock. The design of the lock can be printed in a catalogue. Only the key in your pocket needs to stay private.

This is why the encryption standard used almost everywhere today, AES, is completely public. Thousands of experts have attacked it in the open for over twenty years, and that public scrutiny is the reason people trust it.

## First attempts, and why they failed

The oldest ciphers replace letters with other letters. The **Caesar cipher** shifts each letter a fixed number of places. With a shift of 3, `HELLO` becomes `KHOOR`.

There are only 26 possible shifts, so an attacker simply tries them all. That's the first lesson: **the set of possible keys must be too large to search**.

A cleverer version, the **Vigenère cipher**, uses a keyword and shifts each letter by a different amount. With keyword `KEY`, the message `ATTACKATDAWN` becomes `KXRKGIKXBKAL`. Notice that the two T's in `ATTACK` turned into different letters, X and R. That looked unbreakable for three centuries.

It wasn't. Language has fingerprints. In English, E is far more common than Z. If you can guess the keyword's length, you can split the ciphertext into groups that were each shifted by a single amount. Inside each group, the frequency fingerprint shows through again. A measure called the **index of coincidence** (the chance that two randomly picked letters match) even tells you which length is right.

The real lesson goes deeper than "use a bigger key". Every one of these ciphers looked scrambled, and every one was broken. **Looking random is not a security guarantee.** We need a precise definition of what "secure" means, and a proof that a scheme meets it.

## A perfect answer with a terrible price

In 1949 Claude Shannon wrote down such a definition. A cipher has **perfect secrecy** if seeing the ciphertext changes nothing about what the attacker believes the message is. Whatever odds they gave each possible message before, they give the same odds after.

One cipher meets this exactly: the **one-time pad**. Write the message as bits. Pick a key of random bits, just as long. Combine them with XOR (exclusive-or: 1 when the two bits differ, 0 when they match).

Message `1011`, key `0110`, ciphertext `1101`.

Why is this perfect? For any ciphertext and any candidate message, exactly one key links them. If the key was chosen at random, every message is equally consistent with what the attacker saw.

The price is steep, and Shannon proved it can't be avoided. For perfect secrecy, **the key must be at least as long as the message**, and it can never be reused. Use the same key twice and XOR the two ciphertexts: the key cancels out, and you get the XOR of the two messages. That is plenty to break both. Soviet reuse of one-time pad pages let American analysts read some of their traffic in the Venona project.

The one-time pad is still used where key distribution can be done in advance by courier. Its bigger legacy is as a template: almost every modern cipher tries to imitate it.

## Good enough: security against real attackers

Since perfection is too expensive, modern cryptography relaxes the goal in two ways. First, the attacker is a real computer with limited time. Second, they may succeed, but only with a chance so tiny it doesn't matter, like guessing a 128-bit key on the first try.

This is **computational security**. It lets us cheat the one-time pad's price. A **pseudorandom generator** stretches a short random key into a long stream of bits that no efficient program can tell apart from true randomness. Then you XOR the message with that stream. This is a **stream cipher**: a one-time pad with a fake but convincing pad.

The old rule still applies: never reuse the stream. Wi-Fi's first security standard, WEP, learned this the hard way. It used the RC4 stream cipher with a 24-bit counter, called an IV, to make each packet's stream different. Twenty-four bits gives only about 16 million values, and on a busy network a repeated IV shows up after roughly five thousand packets. The repeats were a two-time pad. Later attacks recovered the key itself within minutes, and WEP was replaced.

The other workhorse is the **block cipher**, a keyed scrambler for fixed-size blocks. AES takes 128 bits in and gives 128 bits out. Messages are longer than one block, so a **mode of operation** says how to chain blocks together. The naive mode, ECB, encrypts each block separately. Identical blocks then give identical ciphertext, so patterns leak straight through. Better modes, CBC and CTR, mix in a fresh random starting value so the same message encrypts differently each time.

![A simple picture, the same picture encrypted with AES in ECB mode, and with AES in CTR mode](figures/ecb-vs-ctr.svg)

*A picture encrypted with real AES. ECB hides the pixels but not the face.*

AES in a good mode protects your disk, your phone's storage, and the bulk of every HTTPS connection.

## Secret is not the same as untouched

Encryption hides a message. It does not stop someone changing it. Flip a bit of a stream-cipher ciphertext and the same bit flips in the decrypted message. The attacker doesn't know what the message says, but they can still turn "pay 100" into "pay 900" if they know where the digits sit.

The first tool for integrity is the **hash function**: a public function that squeezes any input into a short, fixed-size fingerprint. The key property is **collision resistance**: nobody can find two different inputs with the same fingerprint. There's a famous catch called the **birthday paradox**. With a 16-bit fingerprint (65,536 possible values) you'd expect to need tens of thousands of tries to hit a given value. Yet you find *some* matching pair after only about 300 random tries. So fingerprints need to be long, at least 256 bits today.

![Animation: random values land on a 16 by 16 board until two land on the same square](figures/birthday-collision.gif)

*A smaller version you can watch: 256 possible values, and in this run the first repeat comes at input 21.*

![Collision probability against the number of inputs hashed, for a 16-bit hash](figures/birthday-collision-curve.svg)

*For the 16-bit fingerprint the odds pass one half at about 300 inputs.*

A hash alone isn't enough, because anyone can recompute it after tampering. A **message authentication code (MAC)** mixes a secret key into the fingerprint, so only key holders can produce a valid tag. The standard design, **HMAC**, hashes twice with the key, which avoids a subtle weakness of hashing the key once. TLS, the protocol behind HTTPS, authenticates every record it sends, and cloud APIs use HMAC to sign requests.

Hashes turned out to be useful far beyond fingerprints:

- A **Merkle tree** hashes pairs of fingerprints up to a single root, so one short value vouches for millions of items. Git, Bitcoin and certificate transparency logs are built on this.
- A **Lamport signature** builds a digital signature out of nothing but hashes. Modern post-quantum signature standards grew out of this idea.

## The key problem

Everything so far assumed Alice and Bob already share a secret key. Where does it come from? Before the 1970s the answer was couriers and code books. That doesn't work for millions of strangers buying things online.

The fix needed a new kind of tool: a **one-way function with a trapdoor**, easy to compute forward, hard to undo, unless you hold a special secret. Such functions come from **number theory**, the arithmetic of whole numbers, especially **modular arithmetic**, which is arithmetic on a clock. On a 17-hour clock, $3^{13}$ lands on 12.

You can find that quickly by repeated squaring. Even with 600-digit numbers it takes milliseconds. Going backwards means asking "3 to *what* power gives 12?". That is the **discrete logarithm problem**, and for big enough clocks nobody knows a fast way to do it.

## Two strangers agree on a secret

In 1976 Diffie and Hellman showed how two strangers can agree on a key over a public line. Everyone agrees on a clock size $p$ and a starting number $g$. Alice picks a secret $a$ and announces $g^a$. Bob picks a secret $b$ and announces $g^b$. Each raises the other's announcement to their own secret, and both land on $g^{ab}$.

With $p = 29$, $g = 2$, $a = 7$, $b = 11$: Alice announces 12, Bob announces 18, and both compute the shared key 17. An eavesdropper sees 12 and 18 but would need a discrete log to get the key.

![Alice and Bob exchange g to the a and g to the b and both compute g to the ab](figures/diffie-hellman-exchange.svg)

*Only the two announcements cross the public line.*

Diffie–Hellman runs at the start of nearly every secure connection today. A close cousin, **ElGamal**, turns the same trick into public-key encryption.

There's a catch: plain Diffie–Hellman doesn't say *who* you agreed with. An attacker in the middle can run one exchange with Alice and another with Bob. Solving that needs signatures, which come next.

## A lock anyone can close

**RSA** (1977) uses a different hard problem: multiplying two large primes is easy, and splitting the product back apart is hard. The public key is the product $N$ and an exponent $e$. Anyone can encrypt by computing $m^e$ on an $N$-hour clock. Only someone who knows the two primes can compute the matching secret exponent $d$ that undoes it.

With primes 13 and 19, $N = 247$, $e = 5$, and $d = 173$. The message 10 encrypts to 212, and $212^{173}$ on a 247-hour clock gives back 10.

The bare version, "textbook RSA", is dangerously weak. It is deterministic, so the same message always gives the same ciphertext and an attacker can test guesses. It is also malleable: multiply a ciphertext by $2^e$ and it decrypts to twice the message. Real RSA adds randomized padding (OAEP) before encrypting.

Run backwards, RSA gives a **digital signature**: only the private-key holder can produce a value that the public key verifies. Signatures on certificates are how your browser knows it's talking to your bank and not a man in the middle.

## Smaller keys from curves

The discrete log trick works in any **group**, meaning any set with a well-behaved way to combine elements. The points on an **elliptic curve**, such as $y^2 = x^3 + x + 6$ with arithmetic on a 13-hour clock, form such a group. Two points add by a rule that draws a line through them. For curves, the best known attacks are much slower than for plain modular numbers. A 256-bit curve key gives roughly the security of a 3,072-bit RSA key.

![The curve y squared equals x cubed minus x plus 1 with the chord through P and Q](figures/elliptic-curve-chord.svg)

*The adding rule, drawn over ordinary numbers so the curve is visible. On a clock the same formulas apply, but the points look scattered.*

That size advantage is why elliptic curves now dominate: X25519 in TLS and Signal, and secp256k1 in Bitcoin.

## Computing together without showing your cards

So far the goal was to protect messages. Now the goal changes: several people want to compute something from their private inputs without revealing those inputs. Who earns more? What's the average salary in the room? Which contacts do we share?

The starting tool is **secret sharing**. To split a secret number among three people so that any two can recover it but one alone learns nothing, Shamir's idea is to hide it as the height where a random line crosses the vertical axis. Hide 7 on the line $7 + 4x$, working on a 13-hour clock, and hand out the points at $x = 1, 2, 3$: heights 11, 2 and 6. Two points fix a line, but one point fits every possible line. Better still, if everyone adds their shares of two secrets, they get shares of the sum, so parties can compute on secrets nobody sees.

![The line 7 + 4x with the three shares on it and other lines through the first share](figures/shamir-line.svg)

*Drawn before wrapping around the clock, so heights 2 and 6 show as 15 and 19.*

Another tool is **oblivious transfer**: a sender offers two messages, the receiver gets exactly one, and the sender never learns which. It sounds like a party trick, but it is enough on its own to build *any* secure two-party computation. Tools like it lead to **private set intersection**, which finds the items two parties share and nothing more. Messaging apps use it for contact discovery, Google uses a variant to measure ad conversions, and password-breach alerts use it so your password never leaves your device.

The security notion here is new too. A protocol is secure if whatever an attacker learns, they could have learned in an imaginary world where a trusted friend took everyone's inputs and handed back only the answer.

## Proving you know without telling

A **zero-knowledge proof** convinces someone that a statement is true while revealing nothing else. Picture a ring-shaped cave with a locked door at the back. You claim to know the password. The verifier waits outside while you walk down one side. Then they shout which side to come out of. If you know the password you can always obey. If you don't, you're caught half the time, and after 20 rounds a bluffer survives with odds of about one in a million.

![A ring-shaped cave with an entrance at the bottom and a locked door at the top](figures/ring-cave.svg)

*The cave from above.*

Yet a video of the session proves nothing to anyone else, because it could have been staged by editing out the failures. That "could have been faked" idea, called a **simulator**, is the precise definition of zero knowledge.

**Schnorr's protocol** does this with discrete logs, proving you know $x$ behind a public $g^x$. The **Fiat–Shamir** trick replaces the verifier's random question with a hash, which turns the conversation into a one-shot signature. **SNARKs** push the idea to its limit: a proof a few hundred bytes long that a huge computation was done correctly. Zcash uses them for private payments, and Ethereum "rollups" use them to compress thousands of transactions into one check.

## When the conversation is a crowd

The last setting is a group: a video call, a pay-TV channel, a team chat. The group shares one key. When someone leaves, they must not read future messages. That property is called **forward confidentiality**. Some texts say forward secrecy, which means something different for key exchange. When someone joins, they must not read past messages, which is **backward confidentiality**. Either way, the key has to change.

The obvious method is to send the new key to every remaining member separately, which costs $n - 1$ messages. In a group of a million, every departure is expensive. The fix is a **key tree**. Members sit at the leaves, and each knows every key on the path up to the root. When one leaves, only the keys on their path change, which is about $\log_2 n$ keys. For a group of 8 that's 5 messages instead of 7. For a million it's about 40 instead of a million.

![A binary key tree over eight members with member u1's path to the root highlighted](figures/lkh-key-tree.svg)

*A key tree for 8 members. The highlighted keys are the ones u1 knows.*

The modern group messaging standard, MLS (RFC 9420), uses a binary tree of keys in the same spirit, so updates there also cost about $\log n$.

## The thread through all of it

Look back and the same three steps repeat for every scheme in the subject:

1. **Say exactly what the attacker can do and what counts as winning.** That is the definition.
2. **State the hard problem you rely on**: factoring, discrete log, a good block cipher. That is the assumption.
3. **Prove that breaking the scheme would mean solving the hard problem.** That is the reduction.

When something breaks, one of those three was wrong. The definition missed an attack, as when textbook RSA leaked equal messages. The assumption failed, as with SHA-1 collisions. Or the implementation never matched the math, as with WEP's tiny IV.

That's also why the field's oldest advice is **don't roll your own crypto**. The math is subtle and the implementation even more so: timing, padding, randomness. Use well-studied libraries such as libsodium or Python's `cryptography` package, and keep your own toy versions for learning.
