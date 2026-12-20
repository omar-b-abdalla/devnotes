---
status: "published"
---

# Chapter 1: Logic

## Table of Contents

- [Chapter 1: Logic](#chapter-1-logic)
  - [Table of Contents](#table-of-contents)
  - [Objectives](#objectives)
    - [1.1 Propositions and Logical Operations](#11-propositions-and-logical-operations)
      - [Compound Propositions](#compound-propositions)
    - [1.2 Evaluating Compound Propositions](#12-evaluating-compound-propositions)
      - [Example](#example)
    - [1.3 Conditional Statements](#13-conditional-statements)
      - [Important Terms](#important-terms)
      - [The Biconditional Operation](#the-biconditional-operation)
    - [1.4 Logical Equivalence](#14-logical-equivalence)
      - [De Morgan's Laws](#de-morgans-laws)
    - [1.5 Laws of Propositional Logic](#15-laws-of-propositional-logic)
    - [1.6 Predicates and Quantifiers](#16-predicates-and-quantifiers)
    - [1.7 Quantified Statements](#17-quantified-statements)
    - [1.8 De Morgan's law for quantified statements](#18-de-morgans-law-for-quantified-statements)
    - [1.9 Nested Quantifiers](#19-nested-quantifiers)
    - [1.10: More Nested Quantified Statements](#110-more-nested-quantified-statements)
      - [Using logic to express 'everyone else'](#using-logic-to-express-everyone-else)
      - [Expressing uniqueness](#expressing-uniqueness)
      - [Moving quantifiers in logical statements](#moving-quantifiers-in-logical-statements)
    - [1.11: Logical Reasoning](#111-logical-reasoning)
    - [1.12: Rules of inference with propositions](#112-rules-of-inference-with-propositions)
    - [1.13 Rules of Inference with Quantifiers](#113-rules-of-inference-with-quantifiers)
  - [Key Takeaways](#key-takeaways)

## Objectives

1. Tell propositions from other sentences and build compound propositions with $\lnot$, $\land$, $\lor$, $\oplus$, $\to$ and $\leftrightarrow$.
2. Evaluate compound propositions with truth tables.
3. Show two propositions are logically equivalent, by truth table or by the laws of logic.
4. Translate between English and predicate logic with quantifiers, including nested ones, and negate quantified statements.
5. Check an argument with the rules of inference.

---

### 1.1 Propositions and Logical Operations

- Logic is a set of rules in which we can analyze something. Formally, it is the study of formal reasoning.
- A proposition is a *statement* that is *either true or false*. It is the most basic element of logic.
- *All humans have two eyes.*: an example of a false proposition (exceptions exist)
- All questions, commands, requests, and exclamations are NOT propositions.
- Even if you don't know the exact truth value, the proposition is still a proposition.
  - e.g.: *Monday will be cloudy.* (unknown)
  - e.g.: *The movie was funny.* (matter of opinion)
- We denote propositions with variables, e.g., $p$, $q$, or $r$ to make it simpler to represent.
- A **truth table** shows the truth value of all the possible combinations of the variables. Every row is a single combination. The total number of combinations is $2^n$, where $n$ is the number of variables.

#### Compound Propositions

1. **Conjunction**
   - *logical operation*: $\land$
   - *example*: $p \land q$ read as “$p$ and $q$”
   - *explanation*: Only true when all operands are true.
2. **Disjunction (Inclusive Or)**
   - *logical operation*: $\lor$
   - *example*: $p \lor q$ read as “$p$ or $q$”
   - *explanation*: Only false when all operands are false.
3. **Exclusive Or (XOR)**
   - *logical operation*: $\oplus$
   - *example*: $p \oplus q$ read as either “$p$ or $q$”
   - *explanation*: Only true when an odd number of operands is true.
4. **Negation**
   - *logical operation*: $\neg$
   - *example*: $\neg\:p$ read as "not $p$”
   - *explanation*: Flips the truth value of the variable after it.

---

### 1.2 Evaluating Compound Propositions

- Order of operations: NAO (not, and, then or)
- This section is mostly calculations, and could be easily checked from outside sources. Below, there is an easy example. If I find harder examples in the future, I will hopefully include them.

#### Example

Evaluate $(p \land q) \lor (\neg p \land r)$, where:

- $p = \text{True}$
- $q = \text{False}$
- $r = \text{True}$

Steps:

1. $p \land q = \text{False}$ (since $q = \text{False}$)
2. $\neg p = \text{False}$ (since $p = \text{True}$)
3. $\neg p \land r = \text{False}$
4. $\text{False} \lor \text{False} = \text{False}$

Result:
$(p \land q) \lor (\neg p \land r) = \text{False}$

---

### 1.3 Conditional Statements

- The **conditional operation** is written as $\rightarrow$.
- $p \rightarrow q$ is read "if $p$, then $q$”
- It is only false if $p$ is true and $q$ is false.
- A compound proposition that uses a conditional operation is a **conditional proposition**
- $p$ is the **hypothesis** and $q$ is the **conclusion**.
- Truth Table:

<div align="center">

|    $p$    |    $q$    | $p \rightarrow q$ |
| :----------: | :----------: | :-----------------: |
| $\text{T}$ | $\text{T}$ |    $\text{T}$    |
| $\text{T}$ | $\text{F}$ |    $\text{F}$    |
| $\text{F}$ | $\text{T}$ |    $\text{T}$    |
| $\text{F}$ | $\text{F}$ |    $\text{T}$    |

</div>

- A tricky thing might be is that conditional statements are ALWAYS true when the hypothesis is false.

- Think of it as a promise: *"If you finish the report, I will pay you."* The only way the promise is broken is if you finish the report ($p$ is T) and you don't get paid ($q$ is F). If you don't finish it, nothing was promised, so the statement is T no matter what happens.

- The following are different ways to express conditional operations:
  - If $p$, then $q$.
  - If $p$, $q$
  - $q$ if $p$
  - $p$ implies $q$
  - $q$ whenever $p$
  - $p$ only if $q$ (if conclusion is false, the hypothesis cannot be true, otherwise the conditional statement would be false)
  - $p$ is sufficient for $q$
  - $q$ is necessary for $p$

#### Important Terms

- **Converse**: Just flip it.
- **Contrapositive**: Flip and Negate
- **Inverse**: Just negate it.

#### The Biconditional Operation

- $p \leftrightarrow q$ is read as $p$ if only and only if $q$
- Truth Table:

<div align="center">

|    $p$    |    $q$    | $p \leftrightarrow q$ |
| :----------: | :----------: | :---------------------: |
| $\text{T}$ | $\text{T}$ |      $\text{T}$      |
| $\text{T}$ | $\text{F}$ |      $\text{F}$      |
| $\text{F}$ | $\text{T}$ |      $\text{F}$      |
| $\text{F}$ | $\text{F}$ |      $\text{T}$      |

</div>

- It is only true when both the hypothesis and conclusion have the same values.
- $p$ is necessary and sufficient for $q$
- **iff**

### 1.4 Logical Equivalence

- **Tautology**: when a compound proposition is always true, regardless of the truth value of the propositions within.
- **Contradiction**: when a compound proposition is always false, regardless of the truth value of the propositions within.
- Simply, one example is enough to counter the claim that a proposition is a tautology or a contradiction, hence it is referred to as the *counterexample*.
- Two compound propositions are **logically equivalent** if they have the same truth value regardless of the truth value of their propositions within. (denoted as $\equiv$)

#### De Morgan's Laws

- logical equivalences showing how to correctly distribute negation operations on a parenthesized expression.

1. $\neg (p \lor q) \ \ \equiv\ \  (\neg p \land \neg q)$
2. $\neg (p \land q) \ \ \equiv\ \  (\neg p \lor \neg q)$

---

### 1.5 Laws of Propositional Logic

The following table contains all the major laws. Be sure to know them

<div align="center">

| Law | Using $\lor$ | Using $\land$ |
| --- | --- | --- |
| Idempotent | $p \lor p \equiv p$ | $p \land p \equiv p$ |
| Associative | $(p \lor q) \lor r \equiv p \lor (q \lor r)$ | $(p \land q) \land r \equiv p \land (q \land r)$ |
| Commutative | $p \lor q \equiv q \lor p$ | $p \land q \equiv q \land p$ |
| Distributive | $p \lor (q \land r) \equiv (p \lor q) \land (p \lor r)$ | $p \land (q \lor r) \equiv (p \land q) \lor (p \land r)$ |
| Identity | $p \lor \text{F} \equiv p$ | $p \land \text{T} \equiv p$ |
| Domination | $p \lor \text{T} \equiv \text{T}$ | $p \land \text{F} \equiv \text{F}$ |
| Double negation | $\neg \neg p \equiv p$ | |
| Complement | $p \lor \neg p \equiv \text{T}$, $\ \neg \text{F} \equiv \text{T}$ | $p \land \neg p \equiv \text{F}$, $\ \neg \text{T} \equiv \text{F}$ |
| De Morgan's | $\neg (p \lor q) \equiv \neg p \land \neg q$ | $\neg (p \land q) \equiv \neg p \lor \neg q$ |
| Absorption | $p \lor (p \land q) \equiv p$ | $p \land (p \lor q) \equiv p$ |
| Conditional | $p \rightarrow q \equiv \neg p \lor q$ | $p \leftrightarrow q \equiv (p \rightarrow q) \land (q \rightarrow p)$ |

</div>

### 1.6 Predicates and Quantifiers

- **Predicate**: a logical statement with a truth value that is a function of one or more variables

Examples:

$$
    Q(x, y): x^{2} = y
  \\
    R(x, y, z): x + y = z
$$

- When we substitute the variables with values, the predicate becomes a proposition.
- The **domain** of a variable in a predicate is the set of all possible values for the variable.
- Even if it has a truth value, as long as it contains a variable, it is still a predicate.
- Another way to change a predicate into a proposition is to use quantifiers.
- $\forall$ is a **universal quantifier**, and $\forall x\, P(x)$ is a **universally quantified statement**.

$$
\forall x\, P(x) \equiv P(a_{1}) \land P(a_{2}) \land \cdots \land P(a_k)
$$

- A **counterexample** for a universally quantified statement is an element in the domain for which the predicate is false.
- A $\exists$ is an **existential quantifier**, and $\exists x\, P(x)$ is an **existentially quantified statement**.
- *Both the exists and the forall are propositions.*

$$
\exists x\, P(x) \equiv P(a_{1}) \lor P(a_{2}) \lor \cdots \lor P(a_k)
$$

- An **example** for an existentially quantified statement is an element in the domain for which the predicate is true.
- If the domain is empty, the exists is false and the forall is true.

### 1.7 Quantified Statements

- Universally and existentially quantified statements could consist logical operations.
- $\exists x\, (P(x) \land O(x))$ → There exists an $x$ where $P(x)$ and $O(x)$ are both true.
- Be aware of the parenthesis' placement after the quantifiers.
- $P(x)$ → **free variable** bcz variable can take any value in the domain
- $\forall x\, P(x)$ → **bound variable** bcz variable is bound to quantifier
- A statement with no free variables is a proposition since we can determine its truth value.

### 1.8 De Morgan's law for quantified statements

$$
\begin{gathered}
\text{Domain} = \{a_1, a_2, \ldots, a_n\} \\
\neg \forall x\, P(x) \equiv \exists x\, \neg P(x) \\
\neg \big(P(a_1) \land P(a_2) \land \cdots \land P(a_n)\big) \equiv \neg P(a_1) \lor \neg P(a_2) \lor \cdots \lor \neg P(a_n)
\end{gathered}
$$

- For both quantified statements, you enter the negation inside and switch the quantifier symbol.

---

### 1.9 Nested Quantifiers

- If the predicate has more than one variable, each variable must be bound in order for it to be a proposition.
- A logical expression with more than one quantifier that binds different variables in the same predicate has **nested quantifiers**.
- Nesting could be of the same type ($\forall \forall$, $\exists \exists$) or could be alternating ($\forall \exists$, $\exists \forall$)

- A nice way to think about nested quantifiers is a game between two players:
  - The **$\exists$ player** picks the values of the variables bound by $\exists$ and wants the statement to be true.
  - The **$\forall$ player** picks the values of the variables bound by $\forall$ and wants the statement to be false.
  - They pick in the order the quantifiers appear. The statement is true if the $\exists$ player can always win.
  - e.g. $\forall x \exists y\, (x + y = 0)$ over the integers is true: whatever $x$ the $\forall$ player picks, the $\exists$ player answers with $y = -x$.

- De Morgan's law works the same way with nested quantifiers: push the negation in one quantifier at a time and flip each one.

$$
\begin{aligned}
\neg \forall x \forall y\, P(x, y) &\equiv \exists x \exists y\, \neg P(x, y) \\
\neg \forall x \exists y\, P(x, y) &\equiv \exists x \forall y\, \neg P(x, y) \\
\neg \exists x \forall y\, P(x, y) &\equiv \forall x \exists y\, \neg P(x, y) \\
\neg \exists x \exists y\, P(x, y) &\equiv \forall x \forall y\, \neg P(x, y)
\end{aligned}
$$

---

### 1.10: More Nested Quantified Statements

#### Using logic to express 'everyone else'

- Let $M(x, y)$ mean “$x$ sent an email to $y$”, where the domain is the people in a team.
- "Everyone sent an email to everyone else" is $\forall x \forall y\, ((x \neq y) \rightarrow M(x, y))$.
- Without the $(x \neq y)$ part, $\forall x \forall y\, M(x, y)$ would also need everyone to email themselves, so it can be false even when the first one is true.

#### Expressing uniqueness

$\exists x\, (L(x) \land \forall y\, ((x \neq y) \to \neg L(y)))$

#### Moving quantifiers in logical statements

You can move a quantifier to the beginning as long as it does not pass another quantifier.

For example, $\forall x\, (A(x) \rightarrow \exists y\, M(x, y))$ is logically equivalent to $\forall x \exists y\, (A(x) \rightarrow M(x, y))$

---

### 1.11: Logical Reasoning

An **argument** is a sequence of propositions, called **hypotheses**, followed by a final proposition, called **conclusion**.

A **valid** argument is one where conclusion is true for every truth assignment to variables that cause the hypotheses to be true, otherwise it is **invalid**.

$$
\begin{array}{l}
h_1 \\
h_2 \\
\vdots \\
h_n \\
\hline
\therefore c
\end{array}
$$

This is valid whenever $(h_1 \land h_2 \land \cdots \land h_n) \rightarrow c$ is a tautology.

To use a truth table to establish the validity of an argument, a truth table is constructed for all the hypotheses and the conclusion. Each row in which all the hypotheses are true is examined.
If the conclusion is true in each of the examined rows, then the argument is valid.
If there is any row in which all the hypotheses are true but the conclusion is false, then the argument is invalid.

*If the propositions are all never true, then the argument is valid.*

We can change English arguments into an argument **form** to prove validity of an argument.

### 1.12: Rules of inference with propositions

<div align="center">

| Rule of inference | Name |
| --- | --- |
| $p,\ \ p \rightarrow q \ \ \therefore q$ | Modus ponens |
| $\neg q,\ \ p \rightarrow q \ \ \therefore \neg p$ | Modus tollens |
| $p \ \ \therefore p \lor q$ | Addition |
| $p \land q \ \ \therefore p$ | Simplification |
| $p,\ \ q \ \ \therefore p \land q$ | Conjunction |
| $p \rightarrow q,\ \ q \rightarrow r \ \ \therefore p \rightarrow r$ | Hypothetical syllogism |
| $p \lor q,\ \ \neg p \ \ \therefore q$ | Disjunctive syllogism |
| $p \lor q,\ \ \neg p \lor r \ \ \therefore q \lor r$ | Resolution |

</div>

The validity of an argument could be established by applying the rules of inference and laws of propositional logic in a **logical proof**.
If proposition is a hypothesis, the justification is 'Hypothesis'.
The proposition in the last step should be conclusion.

The only way to master these questions is to practice more. There is no shortcut or tricks.

### 1.13 Rules of Inference with Quantifiers

To apply the inference rules to quantified expressions, the quantifier must be removed by plugging in a value from the domain to replace the variable.

A value that can be plugged in for the variable is an **element**. It can also be introduced with a generic name in a proof.

There are two types of named elements in logical proofs:

- **arbitrary**: No special properties other those shared among all
- **particular**: may have properties that are not shared by all elements

Every domain element introduced must be defined on a separate line of proof.
If element is defined in hypothesis, it is always a particular and definition is labeled 'Hypothesis'.
If introduced for first time in proof, the definition is labeled 'Element definition' and must specify whether arbitrary or particular.

**Existential Instantiation** and **Universal Instantiation** replace a quantified variable with an element of the domain.

**Existential Generalization** and **Universal Generalization** replace an element of the domain with a quantified variable.

<div align="center">

| Rule | From | Conclude |
| --- | --- | --- |
| Universal instantiation | $\forall x\, P(x)$, and $c$ is any element | $P(c)$ |
| Universal generalization | $P(c)$ for an **arbitrary** element $c$ | $\forall x\, P(x)$ |
| Existential instantiation | $\exists x\, P(x)$ | $P(c)$ for a **new** particular element $c$ |
| Existential generalization | $P(c)$ for some element $c$ | $\exists x\, P(x)$ |

</div>

- Every time you use existential instantiation, give the element a new name. You don't know anything else about it, so it can't be an element you already used.

Be aware of mistakes in proofs.
You should not assume that two variables introduced in the proof are the same unless there is a valid reason.

To show that an argument is invalid, we need a value where the hypotheses are true but conclusion is false.

---

## Key Takeaways

- A proposition is a statement that is true or false. A truth table with $n$ variables has $2^n$ rows.
- $p \to q$ is false only when $p$ is true and $q$ is false; it is equivalent to its contrapositive $\lnot q \to \lnot p$, not to its converse.
- The laws of logic (De Morgan's, distributive, and so on) prove equivalences one step at a time.
- $\lnot \forall x\, P(x) \equiv \exists x\, \lnot P(x)$ and $\lnot \exists x\, P(x) \equiv \forall x\, \lnot P(x)$. The order of nested quantifiers of different kinds matters.
- A valid argument follows from the rules of inference; one counterexample shows an argument form is invalid.
