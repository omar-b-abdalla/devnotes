---
subject: "Applied cryptography"
topic: "Systems and data"
course: "KAUST CS 232, Fall 2026"
order: 2
summary: "What it means for a cipher to be secure, how the classical ones break, and how modern encryption, MACs, key exchange and signatures work."
---

# CS 232: Applied Cryptography

Notes from KAUST CS 232 (Fall 2026). Every worked example's numbers were checked by script.

Start with **[story.md](story.md)**: the whole subject as one story, for a reader who knows nothing about it. Then read the chapters in order. Each one assumes only the chapters before it.

| # | Chapter | Main ideas |
|---|---|---|
| 1 | [What Cryptography Is For](chapter-1.md) | security goals, Kerckhoffs' principle, definitions/assumptions/proofs, attack models |
| 2 | [Classical Ciphers and How They Break](chapter-2.md) | shift, substitution, transposition, Vigenère, index of coincidence, repeating-key XOR |
| 3 | [Perfect Secrecy and the One-Time Pad](chapter-3.md) | Shannon's definition, OTP, key-length bound, two-time pad |
| 4 | [Symmetric Encryption in Practice](chapter-4.md) | computational security, PRGs, RC4, WEP, CPA security, Feistel/DES, meet-in-the-middle, 3DES, AES, ECB/CBC/OFB/CFB/CTR |
| 5 | [Hash Functions, MACs and What They're Used For](chapter-5.md) | collision resistance, birthday bound, Merkle–Damgård, HMAC, commitments, S/Key, Lamport, Merkle trees |
| 6 | [Number Theory for Cryptography](chapter-6.md) | gcd, inverses, fast exponentiation, Fermat/Euler, generators, roots, QRs, CRT, hard problems |
| 7 | [Factoring-Based Cryptography](chapter-7.md) | RSA, attacks on textbook RSA, OAEP, signatures, Goldwasser–Micali |
| 8 | [Discrete-Log Cryptography](chapter-8.md) | Diffie–Hellman, MITM, ElGamal, elliptic curves, ECDH |
| 9 | [Computing Together in Secret](chapter-9.md) | additive and Shamir sharing, MPC, oblivious transfer, OPRF, millionaires, PSI |
| 10 | [Zero-Knowledge Proofs and SNARKs](chapter-10.md) | completeness/soundness/ZK, simulators, Schnorr, Fiat–Shamir, SNARKs |
| 11 | [Secure Group Communication](chapter-11.md) | forward/backward confidentiality, STAR, LKH key trees, flat vs non-flat |

**Conventions**

- Every scheme gets a four-part card: **construction**, **attack model**, **security goal**, **assumption**. When something breaks, one of the four failed.
- Proofs are labelled by shape: *direct definitional*, *counting*, or *reduction*.
- Every figure is drawn by code. The script is [figures/make_figures.py](figures/make_figures.py): run it to redraw them all.
- References are to Katz & Lindell, *Introduction to Modern Cryptography*, 2nd ed., and Boneh & Shoup, *A Graduate Course in Applied Cryptography*.
- Toy numbers are for understanding only. For real systems use vetted libraries (libsodium, Python's `cryptography`) and never roll your own crypto.
