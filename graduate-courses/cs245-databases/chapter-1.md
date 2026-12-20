---
status: "published"
---

# Chapter 1: Why Database Systems Exist

## Table of Contents

- [Objectives](#objectives)
- [1.1 The problem with files](#11-the-problem-with-files)
- [1.2 Schemas and instances](#12-schemas-and-instances)
  - [Example 1.1: schema versus instance](#example-11-schema-versus-instance)
- [1.3 Levels of abstraction and data independence](#13-levels-of-abstraction-and-data-independence)
- [1.4 Transactions and ACID](#14-transactions-and-acid)
  - [Example 1.2: why isolation matters (the lost update)](#example-12-why-isolation-matters-the-lost-update)
- [1.5 How isolation is achieved: locking](#15-how-isolation-is-achieved-locking)
- [1.6 How atomicity and durability are achieved: the log](#16-how-atomicity-and-durability-are-achieved-the-log)
- [1.7 Inside a DBMS](#17-inside-a-dbms)
- [1.8 Ways to spread a DBMS over hardware](#18-ways-to-spread-a-dbms-over-hardware)
- [1.9 Who uses this, and where](#19-who-uses-this-and-where)
- [Key ideas](#key-ideas)

## Objectives

- Explain what problems a database management system solves that plain files don't
- Define schema, instance, and the two kinds of data independence
- State the ACID properties and what each one protects against
- Sketch how locking and write-ahead logging deliver isolation and durability
- Describe the main layers inside a DBMS

## 1.1 The problem with files

Suppose a clinic keeps patient visits in CSV files, one per doctor. Soon it runs into trouble:

1. **Redundancy and inconsistency.** A patient's phone number lives in three files. One gets updated and the other two don't.
2. **Hard questions.** "Which patients saw two different doctors last month?" needs a custom program.
3. **Concurrent access.** Two receptionists edit the same file and one overwrites the other's work.
4. **Crashes.** The power fails halfway through saving a file. Half of it is new and half is old.
5. **Security.** Anyone who can open the file can read everything in it.

A **database** is a collection of related data. A **database management system (DBMS)** is software that stores, queries and protects a database for many users and programs at once. Every problem on the list above becomes the DBMS's job rather than each application's.

## 1.2 Schemas and instances

A **schema** is the description of the data: which tables exist, which columns they have, their types and their constraints. An **instance** is the actual data stored at one moment.

The schema changes rarely and the instance changes all the time. It is like the difference between a form template and the filled-in forms.

### Example 1.1: schema versus instance

Schema:

```
Patient(patient_id INTEGER, name TEXT, phone TEXT)
```

One instance:

| patient_id | name  | phone    |
|-----------:|-------|----------|
| 1          | Laila | 555-0101 |
| 2          | Sami  | 555-0102 |

Inserting a third patient changes the instance. The schema stays the same.

## 1.3 Levels of abstraction and data independence

A DBMS describes data at three levels:

- **External level (views):** what one group of users sees, for example only names and phones, hiding medical details.
- **Conceptual level (logical schema):** all tables, columns and constraints.
- **Physical level (physical schema):** files, pages, indexes and sort orders on disk.

**Physical data independence** means the physical level can change (add an index, reorganize files) without changing the logical schema or the programs.

**Logical data independence** means the logical schema can change (split a table in two, add a column) without breaking programs that use views, as long as the views are redefined to give the same answer.

![Three stacked levels: views on top, the conceptual level in the middle, the physical level below](figures/three-levels.svg)

*The views here are for a clinic: the front desk, the doctors and billing each see a different slice of the same tables.*

Physical independence is the one systems deliver almost for free. Logical independence is harder, because some schema changes cannot be hidden behind a view.

## 1.4 Transactions and ACID

A **transaction** is a sequence of reads and writes that the DBMS treats as one logical unit of work, such as "move 100 riyals from account A to account B".

Transactions guarantee four properties, known as **ACID**:

- **Atomicity:** either all of the transaction's changes happen or none do. No half-transfers.
- **Consistency:** if the database satisfies its constraints before the transaction, it satisfies them after. The DBMS enforces declared constraints, and the programmer is responsible for the rest of the business logic.
- **Isolation:** the result of running transactions concurrently is the same as running them in some serial order.
- **Durability:** once a transaction **commits**, its effects survive any later crash.

### Example 1.2: why isolation matters (the lost update)

Two transactions each add 10 to a balance that starts at 100.

| Step | T1                | T2                | Balance on disk |
|-----:|-------------------|-------------------|----------------:|
| 1    | read balance=100  |                   | 100 |
| 2    |                   | read balance=100  | 100 |
| 3    | write 110         |                   | 110 |
| 4    |                   | write 110         | 110 |

Both ran, but the final balance is 110 instead of 120. Run one after the other, they would give 120. This interleaving is not equivalent to any serial order, so it violates isolation.

## 1.5 How isolation is achieved: locking

The classic mechanism is **locking**. Before reading an item a transaction takes a **shared (S) lock**. Before writing it takes an **exclusive (X) lock**. Many transactions can hold S locks on the same item, but an X lock excludes every other lock.

**Strict two-phase locking (Strict 2PL)** adds two rules:

1. A transaction takes locks as it goes and never takes a new lock after releasing one.
2. It holds all its exclusive locks until it commits or aborts.

Strict 2PL guarantees that every concurrent execution is equivalent to a serial one, and that no transaction ever reads uncommitted data.

In Example 1.2, if T1 takes an X lock before its first read (because it knows it will write), T2's read in step 2 must wait until T1 commits, and then T2 reads 110. If both first take S locks, each later needs an X lock that the other's S lock blocks, so they deadlock and the DBMS aborts one of them. Either way the lost update cannot happen.

Locks can cause **deadlock**: T1 waits for T2's lock while T2 waits for T1's. The DBMS detects the cycle and aborts one transaction.

## 1.6 How atomicity and durability are achieved: the log

The DBMS keeps a **log**, an append-only file recording every change: which transaction, which item, the old value and the new value.

The key rule is **write-ahead logging (WAL)**:

> A change's log record must reach stable storage before the changed data page does, and all of a transaction's log records must be on stable storage before it is reported as committed.

After a crash, recovery reads the log:

- **Redo** the changes of committed transactions whose pages may not have reached disk (durability).
- **Undo** the changes of uncommitted transactions whose pages did reach disk (atomicity).

Writing the log is cheap because it is sequential. Data pages can then be written lazily, whenever convenient.

## 1.7 Inside a DBMS

![The layers of a DBMS from the SQL query down to the disk, with the transaction manager on the side](figures/dbms-layers.svg)

*The blue layers are the ones Chapters 5 and 6 are about. The transaction manager works with the middle layers.*

- The **query processor** parses SQL, the **optimizer** chooses a plan, and the **executor** runs it (Chapter 7).
- **Access methods** provide files and indexes (Chapters 5 and 6).
- The **buffer manager** caches pages in memory (Chapter 5).
- The **transaction manager** handles locking and logging.

## 1.8 Ways to spread a DBMS over hardware

When one machine is not enough, there are three classic designs:

- **Shared memory:** many CPUs share one memory and one set of disks. Simple, but it stops scaling once memory bandwidth runs out.
- **Shared disk:** each node has its own memory, but all nodes see the same storage. Cloud warehouses often look like this, with compute separated from shared storage.
- **Shared nothing:** each node has its own CPU, memory and disk, and data is partitioned across nodes. It scales furthest, but queries that need data from many nodes must send it over the network.

Chapter 11 returns to distribution in depth.

## 1.9 Who uses this, and where

- **Banking, retail, airlines:** transactional systems where ACID is non-negotiable.
- **Analytics and BI:** warehouses that answer questions over years of data (Chapter 4).
- **Web and mobile backends:** often a relational database plus caches and NoSQL stores (Chapter 11).
- **Embedded:** SQLite ships inside phones, browsers and cars, so a DBMS doesn't need to be a server.

## Key ideas

- A DBMS takes over sharing, safety, querying and scale from individual applications.
- Separating the schema levels gives **data independence**: storage can change and programs keep working.
- **ACID** transactions make concurrent, crash-prone execution look serial and all-or-nothing.
- **Locking** gives isolation, and the **write-ahead log** gives atomicity and durability.
