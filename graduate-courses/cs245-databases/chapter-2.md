---
status: "published"
---

# Chapter 2: The Relational Model and Relational Algebra

## Table of Contents

- [Objectives](#objectives)
- [2.1 Relations](#21-relations)
- [2.2 Keys](#22-keys)
  - [Example 2.1: finding keys](#example-21-finding-keys)
- [2.3 NULL](#23-null)
- [2.4 Foreign keys and referential integrity](#24-foreign-keys-and-referential-integrity)
  - [Example 2.2: choosing actions](#example-22-choosing-actions)
- [2.5 What constraints cannot say](#25-what-constraints-cannot-say)
- [2.6 Relational algebra: the six basic operators](#26-relational-algebra-the-six-basic-operators)
- [2.7 Derived operators](#27-derived-operators)
  - [Example 2.3: division](#example-23-division)
- [2.8 Result sizes: the bounds](#28-result-sizes-the-bounds)
  - [Example 2.4: checking the union bounds](#example-24-checking-the-union-bounds)
- [2.9 Standard idioms](#29-standard-idioms)
  - [Idiom 1: the maximum via difference](#idiom-1-the-maximum-via-difference)
  - [Idiom 2: "for all" via division](#idiom-2-for-all-via-division)
  - [Idiom 3: "at least two" via self-join](#idiom-3-at-least-two-via-self-join)
  - [Idiom 4: "none" via difference](#idiom-4-none-via-difference)
- [2.10 Algebraic identities](#210-algebraic-identities)
  - [Example 2.5: projection does not distribute over difference](#example-25-projection-does-not-distribute-over-difference)
  - [Example 2.6: difference is not associative](#example-26-difference-is-not-associative)
- [2.11 What relational algebra cannot express](#211-what-relational-algebra-cannot-express)
- [Key ideas](#key-ideas)

## Objectives

- Define relations, tuples, attributes, schemas and domains precisely
- Distinguish superkeys, candidate keys, primary keys and foreign keys
- Explain how NULLs and referential actions interact with constraints
- Use the six basic relational algebra operators and the derived ones
- Compute minimum and maximum result sizes for every operator
- Write the standard idioms: maximum via difference, "for all" via division
- Decide which algebraic rewrites are valid, with counterexamples for the ones that aren't
- State what relational algebra cannot express

## 2.1 Relations

A **domain** is a set of allowed atomic values, such as all integers or all strings of length at most 50. **Atomic** means the DBMS treats the value as indivisible: no lists or nested tables inside a cell. This requirement is called **first normal form (1NF)**.

A **relation schema** $R(A_1, \dots, A_n)$ is a relation name together with a list of **attributes**, each with a domain. The number of attributes $n$ is the **degree** (or arity).

A **tuple** is one row: a value for each attribute. A **relation instance** is a finite *set* of tuples. The number of tuples is its **cardinality**, written $|R|$.

Three consequences of "set" are worth stating:

1. **No duplicate tuples.** (SQL relaxes this. See Chapter 3.)
2. **No order of tuples.** There is no "first row".
3. **Attributes are referred to by name**, so column order doesn't matter either.

## 2.2 Keys

Constraints are rules that every legal instance must satisfy. The most important are keys.

- A **superkey** is a set of attributes whose values are different in every tuple of every legal instance.
- A **candidate key** is a minimal superkey: remove any attribute and it stops being a superkey.
- The **primary key** is the candidate key the designer picks as the main identifier. Its attributes may not be NULL.

### Example 2.1: finding keys

`Student(id, email, name, dob)`, where both `id` and `email` are unique.

- Superkeys include $\lbrace \text{id} \rbrace$, $\lbrace \text{email} \rbrace$, $\lbrace \text{id}, \text{name} \rbrace$, $\lbrace \text{id}, \text{email}, \text{name}, \text{dob} \rbrace$, and many more.
- Candidate keys: $\lbrace \text{id} \rbrace$ and $\lbrace \text{email} \rbrace$. $\lbrace \text{id}, \text{name} \rbrace$ is not a candidate key because $\lbrace \text{id} \rbrace$ alone already works.
- We might choose `id` as the primary key and declare `email` `UNIQUE`.

Every relation has at least one superkey, namely all of its attributes, because a set has no duplicates.

A key is a statement about **all legal instances**, not about the data you happen to see. If today's instance has no two students with the same name, that does not make `name` a key.

## 2.3 NULL

**NULL** is a special marker meaning "value unknown or not applicable". It is not a value of any domain, and it is not zero or the empty string.

- `NOT NULL` forbids NULL in a column. It is declared per column. There is no single constraint that says "at least one of these two columns is non-NULL", though a `CHECK` constraint can say that.
- `UNIQUE` allows several NULLs in most systems, because NULL is not considered equal to NULL. Not in all of them: SQL Server allows only one. SQL:2023 lets you choose, and PostgreSQL 15 and later accept `UNIQUE NULLS NOT DISTINCT` to treat NULLs as equal.
- `PRIMARY KEY` means `UNIQUE` plus `NOT NULL`.

## 2.4 Foreign keys and referential integrity

A **foreign key** is a set of attributes in one relation (the **referencing** relation) whose values must appear as the values of a key in another relation (the **referenced** relation). The referenced attributes must be declared `PRIMARY KEY` or `UNIQUE`.

**Referential integrity** means there are no dangling references. Two kinds of change can break it:

1. Inserting or updating a referencing tuple so that it points to nothing. The DBMS simply rejects this.
2. Deleting or updating a referenced tuple that others point to. Here the designer chooses a **referential action**:

| Action      | What happens to the referencing tuples |
|-------------|----------------------------------------|
| `CASCADE`   | they are deleted (or updated) too |
| `SET NULL`  | their foreign key becomes NULL |
| `SET DEFAULT` | their foreign key becomes the column default, which must itself exist in the referenced table |
| `RESTRICT`  | the delete is rejected immediately |
| `NO ACTION` | the delete is rejected if references still dangle when the check runs, at the end of the statement or, if the constraint is deferred, at commit |

The difference between `RESTRICT` and `NO ACTION` is only *when* the check happens. With `NO ACTION`, a later step in the same statement or transaction can repair the reference before the check runs.

A foreign key column may be NULL. A NULL foreign key points nowhere and is allowed (under the default matching rule, `MATCH SIMPLE`, a composite foreign key with any NULL part is not checked at all).

### Example 2.2: choosing actions

`Enrolled(student_id → Student.id, course_id → Course.id)`.

- Deleting a student should remove their enrollments: `ON DELETE CASCADE` on `student_id`.
- Deleting a course that still has students should be blocked: `ON DELETE RESTRICT` on `course_id`.

## 2.5 What constraints cannot say

Keys, foreign keys, `NOT NULL` and `CHECK` cover a lot, but not everything. A standard `CHECK` only sees one row, so "every department has at most 20 employees" or "a student's total credits stay under 18" cannot be declared directly. These need **assertions** (in the SQL standard but almost never implemented), **triggers**, or application code.

## 2.6 Relational algebra: the six basic operators

Relational algebra is a set of operators that take relations as input and produce a relation as output. Because the output is a relation, operators can be composed. This property is **closure**.

The six basic operators:

| Operator | Notation | Meaning |
|----------|----------|---------|
| selection | $\sigma_{c}(R)$ | tuples of $R$ satisfying condition $c$ |
| projection | $\pi_{L}(R)$ | keep only attributes in list $L$, removing duplicates |
| union | $R \cup S$ | tuples in either |
| set difference | $R - S$ | tuples in $R$ but not in $S$ |
| Cartesian product | $R \times S$ | every pairing of a tuple of $R$ with a tuple of $S$ |
| renaming | $\rho_{S(B_1,\dots,B_n)}(R)$ | same tuples, new relation and attribute names |

Union and difference require the two relations to be **union-compatible**: the same number of attributes with matching domains.

## 2.7 Derived operators

These can all be written using the basic six, but they are so common that they get their own symbols.

**Intersection:**

$$
R \cap S = R - (R - S)
$$

**Theta join** (join with condition $\theta$):

$$
R \bowtie_{\theta} S = \sigma_{\theta}(R \times S)
$$

**Natural join** $R \bowtie S$: an equijoin on all attributes with the same name, keeping one copy of each shared attribute.

**Division** $R \div S$, where $R(A, B)$ and $S(B)$: the $A$-values that are paired in $R$ with *every* $B$-value in $S$.

$$
R \div S = \pi_A(R) - \pi_A\big((\pi_A(R) \times S) - R\big)
$$

Read the formula from the inside out. $\pi_A(R) \times S$ lists every pairing that *would* be needed. Subtracting $R$ leaves the needed pairs that are missing. Projecting onto $A$ gives the $A$-values that miss something. Subtracting those from all $A$-values leaves the ones that miss nothing.

### Example 2.3: division

`Took(student, course)`:

| student | course |
|---------|--------|
| Ali     | DB     |
| Ali     | OS     |
| Ali     | ML     |
| Mona    | DB     |
| Mona    | ML     |
| Omar    | DB     |

`Core(course)` = {DB, ML}.

- $\pi_{\text{student}}(\text{Took}) \times \text{Core}$ = {(Ali,DB), (Ali,ML), (Mona,DB), (Mona,ML), (Omar,DB), (Omar,ML)}
- minus `Took` leaves {(Omar, ML)}
- projected onto student: {Omar}
- all students minus {Omar} = **{Ali, Mona}**

Ali and Mona took every core course. Ali also took OS, which doesn't matter.

## 2.8 Result sizes: the bounds

Let $|R| = m$ and $|S| = n$ (set semantics). These bounds follow directly from the definitions.

| Expression | Minimum | Maximum |
|------------|---------|---------|
| $\sigma_c(R)$ | $0$ | $m$ |
| $\pi_L(R)$ | $\min(1, m)$ | $m$ |
| $R \cup S$ | $\max(m, n)$ | $m + n$ |
| $R \cap S$ | $0$ | $\min(m, n)$ |
| $R - S$ | $\max(0, m - n)$ | $m$ |
| $R \times S$ | $m \cdot n$ | $m \cdot n$ |
| $R \bowtie S$ | $0$ | $m \cdot n$ |
| $R \div S$ ($n \ge 1$) | $0$ | $\lfloor m / n \rfloor$ |

Some explanations:

- **Projection** can collapse all $m$ tuples into one (if they agree on $L$), but it cannot produce zero from a non-empty input.
- **Union** is smallest when one relation contains the other, and largest when they are disjoint.
- **Difference** removes at most $n$ tuples, and only if all of $S$ lies inside $R$.
- **Natural join** with no shared attributes *is* the product, so the maximum $m \cdot n$ is reached. With shared attributes, it is reached when every tuple has the same value on them.
- **Division**: each answer value $a$ needs $n$ distinct tuples $(a, b)$ in $R$, so there are at most $\lfloor m/n \rfloor$ answers.

**Degenerate cases.** If $S$ is empty, then $R \times S$ and $R \bowtie_\theta S$ are empty, $R - S = R$, and $R \div S = \pi_A(R)$. Division by an empty set returns every $A$-value, because "paired with every element of the empty set" is vacuously true. Dividing by an empty table returns *everyone*, which surprises most people the first time.

### Example 2.4: checking the union bounds

$|R| = 4$, $|S| = 3$. The union has between $\max(4,3) = 4$ tuples (when $S \subseteq R$) and $4 + 3 = 7$ (when they are disjoint). The difference $R - S$ has between $\max(0, 4-3) = 1$ and $4$ tuples.

## 2.9 Standard idioms

Relational algebra has no `MAX`, `COUNT` or `FOR ALL`. They are built from difference.

### Idiom 1: the maximum via difference

To find the tuple with the largest value, first find every tuple that is *beaten* by some other tuple, then subtract.

`Player(name, height)`:

| name | height |
|------|-------:|
| Amal | 180 |
| Badr | 192 |
| Dana | 192 |
| Eyad | 175 |

Make two copies, $P_1 = \rho_{P_1}(\text{Player})$ and $P_2 = \rho_{P_2}(\text{Player})$, and find the players who are shorter than someone:

$$
\text{Beaten} = \pi_{P_1.\text{name}}\big(P_1 \bowtie_{P_1.\text{height} < P_2.\text{height}} P_2\big) = \lbrace \text{Amal}, \text{Eyad} \rbrace
$$

$$
\text{Tallest} = \pi_{\text{name}}(\text{Player}) - \text{Beaten} = \lbrace \text{Badr}, \text{Dana} \rbrace
$$

Ties come out naturally: both 192 cm players survive, because neither is strictly shorter than the other. Writing $\le$ instead of $<$ is a classic mistake. Every player would "beat" themselves, and the answer would be empty.

### Idiom 2: "for all" via division

"Students who took **every** core course" is $\text{Took} \div \text{Core}$ (Example 2.3). Whenever a question says *every* or *all*, think division, or the double difference it stands for.

### Idiom 3: "at least two" via self-join

"Students who took at least two courses":

$$
\pi_{T_1.\text{student}}\big(T_1 \bowtie_{T_1.\text{student} = T_2.\text{student} \,\wedge\, T_1.\text{course} \ne T_2.\text{course}} T_2\big)
$$

This works for any *fixed* number $k$ (a self-join of $k$ copies with pairwise $\ne$). "Exactly two" is "at least two" minus "at least three".

### Idiom 4: "none" via difference

"Students who took no course in ML" = all students $-$ students who took an ML course.

## 2.10 Algebraic identities

Optimizers rewrite expressions into cheaper equivalent ones. Some rewrites are always valid:

$$
\sigma_{c_1 \wedge c_2}(R) = \sigma_{c_1}(\sigma_{c_2}(R))
$$

$$
\sigma_c(R \times S) = \sigma_c(R) \times S \quad \text{if } c \text{ mentions only attributes of } R
$$

$$
\sigma_c(R \cup S) = \sigma_c(R) \cup \sigma_c(S), \qquad \sigma_c(R - S) = \sigma_c(R) - S
$$

$$
\pi_L(R \cup S) = \pi_L(R) \cup \pi_L(S)
$$

$$
(R \bowtie S) \bowtie T = R \bowtie (S \bowtie T), \qquad R \bowtie S = S \bowtie R
$$

The second line is **selection pushdown**, the most useful rewrite of all: filter early and the join has less work to do.

Some rewrites *look* valid but are not.

### Example 2.5: projection does not distribute over difference

Claim: $\pi_A(R - S) = \pi_A(R) - \pi_A(S)$.

Counterexample: $R(A,B) = \lbrace (1, x) \rbrace$ and $S(A,B) = \lbrace (1, y) \rbrace$.

- Left: $R - S = \lbrace (1, x) \rbrace$, so $\pi_A = \lbrace 1 \rbrace$.
- Right: $\pi_A(R) = \lbrace 1 \rbrace$ and $\pi_A(S) = \lbrace 1 \rbrace$, so the difference is $\lbrace  \rbrace$.

The two sides differ, so the claim is false. The same instance shows that projection does not distribute over intersection either: $\pi_A(R \cap S) = \lbrace  \rbrace$ but $\pi_A(R) \cap \pi_A(S) = \lbrace 1 \rbrace$.

What *is* true is containment: $\pi_A(R) - \pi_A(S) \subseteq \pi_A(R - S)$.

### Example 2.6: difference is not associative

$(R - S) - T = R - (S - T)$? Take $R = S = T = \lbrace 1 \rbrace$. The left side is $\lbrace  \rbrace - \lbrace 1 \rbrace = \lbrace  \rbrace$. The right side is $\lbrace 1 \rbrace - \lbrace  \rbrace = \lbrace 1 \rbrace$. Not equal.

## 2.11 What relational algebra cannot express

A query language that can express everything relational algebra can is called **relationally complete**, and SQL is (and more). But the algebra itself has limits: there are reasonable queries it cannot write.

1. **Transitive closure.** Given `Flight(from, to)`, "all cities reachable from Riyadh" needs any number of joins. A fixed expression has a fixed number of joins, so it can only follow paths up to a fixed length. Adding **recursion** (SQL's `WITH RECURSIVE`) fixes this.
2. **Aggregation over unbounded counts.** "Students with more courses than the average" needs `COUNT` and `AVG`. The algebra is extended with a grouping operator $\gamma$ to do this.
3. **Ordering.** Relations are sets, so "the top three" or "sorted by" needs an extension (the sort operator $\tau$).

Counting up to a *fixed* number (Idiom 3) is fine. It is the unbounded versions that are out of reach.

## Key ideas

- A relation is a **set** of tuples with named attributes. Keys are claims about all legal instances.
- Foreign keys and their **referential actions** decide what happens when referenced data changes.
- Six basic operators, closed under composition, express a wide class of queries.
- Know the **min/max size** of every operator, including empty inputs.
- **Max**, **for all** and **none** are all built from **difference**.
- Selection pushes down freely. Projection does **not** distribute over difference or intersection.
- The algebra cannot do **recursion**, **aggregation** or **ordering** without extensions.
