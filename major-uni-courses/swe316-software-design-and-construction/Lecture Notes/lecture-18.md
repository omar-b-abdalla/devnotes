---
status: "published"
---

# Lecture 18: Software Construction

## Table of Contents

- [Lecture 18: Software Construction](#lecture-18-software-construction)
  - [Table of Contents](#table-of-contents)
  - [Software Construction](#software-construction)
  - [Coding Standards](#coding-standards)
  - [Snapshot Diagrams](#snapshot-diagrams)
    - [Primitive Values](#primitive-values)
    - [Object Values](#object-values)
    - [Immutable and Mutable Values](#immutable-and-mutable-values)
    - [Immutable References (Constants)](#immutable-references-constants)
  - [Specifications](#specifications)
    - [Behavioral Equivalence](#behavioral-equivalence)
  - [Specification Structure](#specification-structure)
    - [Java Specifications](#java-specifications)
    - [Mutating Methods](#mutating-methods)
    - [Non-mutating Method](#non-mutating-method)

## Software Construction

As we discussed before, class diagrams are the most important and useful diagram in design. In the design phase, our output was diagrams.

After the design phase, we now shift focus to construction, which is the detailed creation of working software through a combination of coding (programming), debugging, testing, and integration. The output in this phase is code.

<div align="center">

| Software design | Software construction |
| --- | --- |
| Architecture and how components relate | The details of the code |
| Abstract, high-level | Concrete, low-level |
| Answers "what" and "how" for the whole system | Answers "how" for each piece of code |
| Produces models, diagrams and specifications | Produces working code |
| Often technology-agnostic | Technology-specific |

</div>

The smoothness of this phase depends on the design phase.
In order to maintain efficiency, the code should be written in the same way by all the developer team, hence the next point of coding standards and conventions.

## Coding Standards

They are rules and guidelines for writing code.

It includes formatting, naming conventions, architectural practices, and documentation.

The goal of these standards is consistency through code, readability, onboarding (helping new developers adapt), quality (prevent errors), efficiency (reduce time spent on formatting), and knowledge sharing (common vocab and patterns).

For example, in Java, it is convention to use CamelCase for class names, camelCase for method and variable names, and ALL_CAPS for constants, with a 100-character line length limit.

In Python, CamelCase for class names, snake_case for functions and variables, with a max line length of 79 characters. Also, avoid global variables and excessive comments.

## Snapshot Diagrams

They represent the internal state of a program at runtime.
We use them to illustrate concepts and share ideas.

### Primitive Values

- A primitive value is drawn as the bare value, with an arrow from the variable that holds it: `3`, `5.0`, `'c'`, `null`.

```mermaid
flowchart LR
    i[int i] --> v1(3)
    d[double d] --> v2(5.0)
    c[char c] --> v3("'c'")
    p[Point p] --> v4(null)
```

### Object Values

- An object is drawn as a circle with its type, and its fields inside, each with an arrow to its value. You can add the field types if they matter.

```mermaid
flowchart LR
    pt[pt] --> obj(("Point<br/>x, y"))
    obj -- x --> x(5)
    obj -- y --> y("-3")
```

### Immutable and Mutable Values

These diagrams allow us to visualize reassignment and immutable values.
The diagram below shows how strings are immutable.

```mermaid
flowchart LR
    s[s] -. old arrow, crossed out .-> a[["String 'a'"]]
    s --> ab[["String 'ab'"]]
```

- `String s = "a"; s = s + "b";` doesn't change the `"a"` object. It makes a new `"ab"` object and moves the arrow.

As shown above, immutable objects are denoted in a snapshot diagram by a double border.
A StringBuilder object in Java represents a mutable string to allow for better and more efficient memory management.

```mermaid
flowchart LR
    sb[sb] --> obj(("StringBuilder<br/>'a' changed to 'ab'"))
```

- Here the arrow stays and the object itself changes.

```java
StringBuilder sb = new StringBuilder("a");
sb.append("b");
```

### Immutable References (Constants)

```java
final int n =5;
```

It is denoted by a double arrow.

```mermaid
flowchart LR
    p[p] --> obj(("Person<br/>id, age"))
    obj == "id (final)" ==> id(9208484)
    obj -- age --> age(19)
```

- `id` is `final`, so its arrow is drawn double (thick here) and can never point anywhere else. `age` can change.

## Specifications

It makes communication easier for anyone using the functions or code components created.

See for yourself how a specification is easier to read than the code behind it.

The specification of `BigInteger.add` in the Java API docs:

```java
/**
 * Returns a BigInteger whose value is (this + val).
 * @param val value to be added to this BigInteger.
 * @return this + val
 */
public BigInteger add(BigInteger val)
```

Its implementation, on the other hand, is about fifteen lines of sign checks, magnitude comparisons and subtractions. You need none of them to use the method.

Also, the one who wrote the method could change the implementation as long as it follows the same specification.

The specifications act as a firewall between the client (the one using the code) and the implementor (the one who wrote the code).
This allows the code unit and client code to be **decoupled** or separated, as long as the changes respect the specification.

### Behavioral Equivalence

```java

static int findFirst(int[] arr, int val) {
    for (int i = 0; i < arr.length; i++) {
        if (arr[i] == val) return i;
    }
    return arr.length;
}

static int findLast(int [arr], int val) {
    for (int i = arr.length - 1; i >= 0; i--) {
        if (arr[i] == val) return i;
    }
    return -1;
}
```

Can you substitute one implementation for another?
Not only the code is different, nut also they return different things. When the val is missing, findFirst returns the length and findLast returns -1;
When val appears twice, findFirst returns the lower index and findLast returns the higher.

If clients only use the methods to find a single val within an array, then both implementations are exactly the same.

## Specification Structure

In order to know if methods are behaviorally equivalent, a specification is needed to state exactly how each one behaves.

In our case, the specification could be:

```text
static int find(int[] arr, int val)
  requires: val occurs exactly once in arr
  effects:  returns index i such that arr[i] = val
```

A specification consists of a *requires* keyword indicating a precondition and an *effects* keyword indicating a postcondition.

```mermaid
flowchart LR
    client["Client<br/>input satisfies the precondition"] -- input --> impl["Implementor<br/>computation"]
    impl -- output satisfies the postcondition --> client
```

- The specification sits between the two like a firewall: the client only has to meet the precondition, and the implementor only has to deliver the postcondition.

The precondition is an obligation on the client (the caller of the method).
The postcondition is an obligation on the implementer of the method.

If the precondition does NOT hold when the method is called, the implementation is NOT bound by the postcondition. It is free to do anything.

- If the input breaks the precondition, the output is unconstrained: the method may return anything, throw, or loop.

### Java Specifications

Convention: @param for parameters, @return for return, and @throws.
The preconditions are in @param and the postconditions into @return and @throws.

```java
/**
 * Find a value in an array.
 * @param arr array to search, requires that val occurs exactly once in arr
 * @param val value to search for
 * @return index i such that arr[i] = val
 */
static int find(int[] arr, int val)
```

Which is shown as this

```text
static int find(int[] arr, int val)
  requires: val occurs exactly once in arr
  effects:  returns index i such that arr[i] = val
```

Below are a couple of examples:

### Mutating Methods

```text
static boolean addAll(List<T> list1, List<T> list2)
  requires: list1 != list2
  effects:  modifies list1 by adding the elements of list2 to the end of it,
            and returns true if list1 changed as a result of the call
```

```text
static void sort(List<String> lst)
  requires: nothing
  effects:  puts lst in sorted order, i.e. lst[i] <= lst[j] for all 0 <= i < j < lst.size()
```

### Non-mutating Method

```text
static List<String> toLowerCase(List<String> lst)
  requires: nothing
  effects:  returns a new list t where t[i] = lst[i].toLowerCase()
```