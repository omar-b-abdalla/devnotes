---
subject: "Discrete mathematics"
topic: "Mathematics and statistics"
course: "KFUPM ICS 253"
order: 3
summary: "Logic, proofs, sets, functions, sequences, induction, counting, probability and recurrences: the mathematics under computer science."
---

# Discrete mathematics

My notes for KFUPM ICS 253 (Discrete Structures), term 242. The course used a zyBook; the chapters below follow the course's catalog description from start to end.

| Chapter | Topics |
| --- | --- |
| [1. Logic](chapter-1.md) | propositions, truth tables, conditionals, equivalence, quantifiers, rules of inference |
| [2. Proofs](chapter-2.md) | definitions, direct proof, contrapositive, contradiction, cases |
| [3. Sets](chapter-3.md) | subsets, power sets, set operations and identities, Cartesian products, partitions |
| [4. Functions](chapter-4.md) | domain and range, floor and ceiling, one-to-one, onto, inverses, composition, logarithms |
| [5. Sequences and summations](chapter-5.md) | arithmetic and geometric sequences, recurrences, summation rules and closed forms |
| [6. Induction and recursion](chapter-6.md) | induction, strong induction, well-ordering, recursive definitions, structural induction |
| [7. Counting](chapter-7.md) | sum and product rules, permutations, combinations, pigeonhole, binomial theorem |
| [8. Discrete probability](chapter-8.md) | sample spaces, conditional probability, Bayes, random variables, binomial distribution, expectation |
| [9. Advanced counting](chapter-9.md) | solving recurrences, divide and conquer, generating functions, inclusion–exclusion |

## About the course

Catalog description: Propositional Logic, Propositional Equivalence, Predicates and Quantifiers, Nested Quantifiers, Rules of Inference, Introduction to Proofs; Sets, Set Operations, Functions, Sequences and Summations; Mathematical Induction, Strong Induction, Recursive Definitions and Structural Induction; The Basics of Counting, The Pigeonhole Principle, Permutations and Combinations, Binomial Coefficients, Discrete Probability, Probability Theory; Recurrence Relations, Solving Linear Recurrence Relations, Generating Functions, Inclusion-Exclusion.

Prerequisite: ICS 104 (Introduction to Programming using Python and C).

**Why "discrete"?** Discrete objects can be counted one by one: the integers have a next element (1 comes right after 0), while the real numbers between 0 and 1 have no "next" one. A digital clock shows time discretely (8:01 comes right after 8:00); an analog clock shows it continuously. Computers store everything as discrete bits, which is why this is the mathematics of computer science.

The figures are drawn by [`figures/make_figures.py`](figures/make_figures.py).
