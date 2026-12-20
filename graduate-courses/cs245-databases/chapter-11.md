---
status: "published"
---

# Chapter 11: Distributed and NoSQL Databases

## Table of Contents

- [Objectives](#objectives)
- [11.1 Why "NoSQL"](#111-why-nosql)
- [11.2 Data models](#112-data-models)
  - [Key-value stores](#key-value-stores)
  - [Document stores](#document-stores)
  - [Wide-column stores](#wide-column-stores)
- [11.3 Partitioning](#113-partitioning)
  - [Example 11.1: why mod n is a problem](#example-111-why-mod-n-is-a-problem)
  - [Consistent hashing](#consistent-hashing)
  - [Example 11.2: adding a node to the ring](#example-112-adding-a-node-to-the-ring)
- [11.4 Replication](#114-replication)
- [11.5 CAP and PACELC](#115-cap-and-pacelc)
- [11.6 The consistency spectrum](#116-the-consistency-spectrum)
- [11.7 Quorums](#117-quorums)
  - [Example 11.3: choosing R and W for N = 3](#example-113-choosing-r-and-w-for-n--3)
- [11.8 Detecting conflicts: vector clocks](#118-detecting-conflicts-vector-clocks)
  - [Example 11.4: a conflict](#example-114-a-conflict)
- [11.9 Consensus and Raft](#119-consensus-and-raft)
- [11.10 Cloud-native databases](#1110-cloud-native-databases)
- [11.11 Choosing a system](#1111-choosing-a-system)
- [Key ideas](#key-ideas)

## Objectives

- Explain why NoSQL systems appeared and what they gave up
- Compare key-value, document and wide-column data models
- Partition data by range, by hash and by consistent hashing
- Describe leader-based and leaderless replication
- State the CAP theorem and its refinement PACELC
- Place linearizability, causal and eventual consistency on a spectrum
- Use quorums to tune consistency, and vector clocks to detect conflicts
- Explain why consensus is needed and how Raft elects leaders and replicates logs
- Describe cloud-native designs that separate compute from storage

## 11.1 Why "NoSQL"

In the 2000s, web companies hit limits of single-server relational databases: more data and traffic than one machine could handle, schemas that changed weekly, and a need to stay up even when machines and networks failed. They built systems that **scale out** across many cheap machines and relax some relational guarantees:

- flexible or no schema,
- simple access by key instead of arbitrary joins,
- weaker consistency in exchange for availability and latency.

"NoSQL" came to mean **"not only SQL"**: a family of designs, not a rejection of SQL. Many of these systems later added SQL-like query languages and stronger transactions.

## 11.2 Data models

### Key-value stores

The simplest model: a map from keys to opaque values, with operations `get(k)`, `put(k, v)` and `delete(k)`. The store doesn't look inside the value. It is fast and easy to distribute, but any query other than "by key" is the application's problem. Examples: Redis, Amazon DynamoDB (in its basic form), Riak.

### Document stores

Values are **documents** (JSON or a binary form of it) that the store *does* understand, so it can index and query fields inside them. Example: MongoDB.

```json
{ "_id": 17, "name": "Laila",
  "orders": [ { "item": "lamp", "qty": 1 },
              { "item": "desk", "qty": 2 } ] }
```

The central design decision is **embedding versus referencing**:

- **Embed** related data in one document (orders inside the customer) when it is read together and owned by one parent. One read fetches everything, and updates to one document are atomic.
- **Reference** by ID (as a foreign key would) when the related data is shared, large, or grows without bound. You then need several queries or a join-like lookup.

"Think in documents" means designing around how the application reads the data, not around normalization.

### Wide-column stores

Data is organized into rows identified by a **row key**, and each row has a sparse, flexible set of columns grouped into **column families**. Rows are sorted by key and split into ranges across machines. Example designs: Google **Bigtable**, Apache HBase, Apache **Cassandra**.

Bigtable's model is a sparse, sorted, multi-dimensional map:

$$
(\text{row key},\ \text{column},\ \text{timestamp}) \mapsto \text{value}
$$

Despite the name, a wide-column store is **not** a column store in the sense of Chapter 10. Data is stored per column family per row, not one file per column.

Wide-column stores usually write through an **LSM tree** (Chapter 10), which is why their writes are fast.

## 11.3 Partitioning

**Partitioning** (or **sharding**) splits the data so that each machine stores and serves a part of it.

- **Range partitioning:** each machine gets a contiguous key range (A–F, G–M, …). Range scans are efficient, but popular ranges can create **hot spots**.
- **Hash partitioning:** machine $= h(k) \bmod n$. Load spreads evenly, but range scans have to ask every machine. Worse, changing $n$ moves almost every key.

### Example 11.1: why mod n is a problem

Going from $n = 4$ to $n = 5$ machines, a key stays put only if $k \bmod 4 = k \bmod 5$. That happens for 4 of every 20 consecutive keys, so **80% of the keys move**.

### Consistent hashing

Place both machines and keys on a **ring** of hash values (say 0 to 99). Each key belongs to the first machine found going **clockwise** from the key's position.

### Example 11.2: adding a node to the ring

Machines at positions 10, 40 and 75.

- Key at 5 → machine 10. Key at 33 → machine 40. Key at 60 → machine 75. Key at 90 → wraps around to machine 10.

Add a machine at 55. Only the keys in $(40, 55]$ move, from machine 75 to machine 55. Everything else stays. In general, adding or removing one of $n$ machines moves about $1/n$ of the keys.

![A ring of hash values with three machines, four keys and a new machine at 55](figures/hash-ring.svg)

*Before the new machine, the keys in (40, 55] belonged to the machine at 75. Nothing else moves.*

With only a few machines, the arcs can be very uneven. **Virtual nodes** fix this: each physical machine takes many positions on the ring, which evens out the load and spreads a failed machine's keys over many others.

## 11.4 Replication

**Replication** keeps copies of each partition on several machines, for fault tolerance, read throughput and lower latency for distant users.

- **Single-leader:** one replica, the leader, accepts writes and streams changes to followers. Reads can go to followers, but they may be slightly stale.
- **Multi-leader:** several replicas accept writes (for example one per data centre) and exchange changes. Concurrent writes to the same item produce conflicts that must be resolved.
- **Leaderless:** clients send writes and reads to several replicas directly (the Dynamo style, used by Cassandra and Riak).

Replication can be **synchronous** (wait for the replicas to confirm before reporting success: safer, slower) or **asynchronous** (report success right away: faster, but a crash can lose recent writes).

## 11.5 CAP and PACELC

In a distributed system, network links fail. When they do, the machines are split into groups that cannot talk to each other: a **network partition**.

The **CAP theorem** says that during a partition, a system must choose between:

- **Consistency (C):** every read sees the most recent write, as if there were a single copy (formally, linearizability).
- **Availability (A):** every request to a non-failed machine gets a response.

The choice is forced: a machine cut off from the latest writes must either answer with possibly stale data (giving up C) or refuse to answer (giving up A). "Partition tolerance" is not really optional, since partitions happen whether you like it or not, so CAP is a statement about what happens *during* one. Systems are labelled **CP** (refuse when in doubt) or **AP** (answer anyway, reconcile later).

**PACELC** adds the normal case: **if** there is a **P**artition, choose **A** or **C**; **E**lse (no partition), choose **L**atency or **C**onsistency. Even without failures, strong consistency costs waiting for replicas to agree. For example, Dynamo-style stores are PA/EL, and systems built on consensus are typically PC/EC.

## 11.6 The consistency spectrum

From strongest to weakest:

1. **Linearizability (strong consistency):** operations appear to take effect instantly at some moment between their start and end, in one global order. Once a write completes, every later read sees it.
2. **Causal consistency:** operations that are causally related (a reply after the message it answers) are seen in the same order by everyone. Unrelated operations may be seen in different orders.
3. **Eventual consistency:** if writes stop, all replicas eventually converge to the same value. Before that, reads may return stale or out-of-order data.

In practice, eventual consistency produces anomalies such as reading your own post and not seeing it, or a value that seems to go back in time. Weaker guarantees such as **read-your-writes** and **monotonic reads** patch the most visible ones.

## 11.7 Quorums

In a leaderless system with $N$ replicas per item, a write is sent to all replicas and succeeds once $W$ of them acknowledge it. A read asks the replicas and waits for $R$ responses, then returns the newest version among them.

If

$$
R + W > N
$$

then every read set overlaps every write set in at least one replica, so a read always contacts at least one replica that has the latest write.

### Example 11.3: choosing R and W for N = 3

| W | R | R + W > 3? | Behaviour |
|--:|--:|:---:|-----------|
| 2 | 2 | yes | balanced. Tolerates one slow or failed replica for both reads and writes |
| 3 | 1 | yes | fast reads, but a write fails if any replica is down |
| 1 | 3 | yes | fast writes, slow reads |
| 1 | 1 | no | fastest, but a read may miss the latest write |

Quorums let the **same system** be tuned per request, from strong to eventual. (Overlapping quorums alone don't give full linearizability in every failure case. Sloppy quorums and concurrent writes need extra care.)

## 11.8 Detecting conflicts: vector clocks

With multi-leader or leaderless replication, two clients can update the same item concurrently on different replicas. The system needs to tell "this version replaced that one" apart from "these two happened concurrently".

A **vector clock** is a list of counters, one per replica. When a replica updates an item, it increments its own counter in the item's clock. Version $X$ **happened before** version $Y$ if every counter in $X$ is $\le$ the matching counter in $Y$ and at least one is strictly smaller. If neither happened before the other, they are **concurrent**: a conflict.

### Example 11.4: a conflict

1. Replica A writes the cart: clock $[A{:}1]$.
2. Replica B reads it and adds an item: $[A{:}1, B{:}1]$.
3. Replica C, which also read version $[A{:}1]$, removes an item: $[A{:}1, C{:}1]$.

Compare $[A{:}1, B{:}1]$ and $[A{:}1, C{:}1]$: B's counter is larger in the first and C's in the second. Neither dominates, so they are concurrent. The system keeps both versions (**siblings**), and the application or a rule merges them, for example by taking the union of the cart items. A simpler rule, **last-writer-wins** by timestamp, silently discards one of the updates.

## 11.9 Consensus and Raft

Some decisions must be made **once and agreed by all**: who the leader is, whether a transaction committed, the order of log entries. **Consensus** protocols let a group of machines agree on a value even when some of them crash, as long as a **majority** keeps working. A group of $n$ machines tolerates

$$
f = \left\lfloor \frac{n - 1}{2} \right\rfloor
$$

failures. 3 machines tolerate 1 and 5 tolerate 2. That's why clusters usually have an odd number of members.

**Raft** is a consensus protocol designed to be understandable. It has two parts.

**Leader election.** Time is divided into numbered **terms**. If a follower hears nothing from a leader within a randomized timeout, it becomes a candidate, increments the term, and asks for votes. A machine votes for at most one candidate per term. A candidate with votes from a majority becomes leader. Randomized timeouts make split votes rare.

**Log replication.** Clients send commands to the leader, which appends them to its log and sends them to followers. An entry is **committed** once it is stored on a majority, and then every machine applies it in log order. Because any two majorities overlap, a new leader always holds every committed entry. (Raft only lets a candidate win if its log is at least as up to date as a majority's.)

Raft underlies the coordination service etcd and distributed SQL databases such as CockroachDB and TiDB. Its close cousins do the same job elsewhere: ZooKeeper uses its own protocol, Zab, and Google's Spanner uses Paxos, the older protocol that Raft was designed to be easier to understand than.

## 11.10 Cloud-native databases

Cloud systems often **separate compute from storage**: data lives in a shared, replicated storage service, and stateless compute nodes are added or removed as load changes.

- **Amazon Aurora:** a relational database whose storage layer receives only the **redo log**. Storage nodes apply log records to build pages themselves, so the database sends far less data over the network. "The log is the database." Every piece of data is kept in six copies across three availability zones, two per zone. A write needs 4 of the 6 copies to acknowledge it and a read needs 3, so $R + W = 7 > 6$ (Section 11.7). Losing a whole zone still leaves a write quorum.
- **Snowflake:** a data warehouse with storage in cloud object storage (columnar files) and independent "virtual warehouses" of compute that can be resized or started per workload.

These designs win back much of SQL and ACID while keeping elastic scale. That has blurred the old split between "SQL" and "NoSQL".

## 11.11 Choosing a system

- Need complex queries, joins and transactions over moderate data? A relational database, possibly replicated.
- Huge volume of simple lookups by key, always available? A key-value or wide-column store.
- Nested, evolving records read as a whole? A document store.
- Analytics over huge data? A columnar warehouse (Chapters 4 and 10).
- Highly connected data? A graph system (Chapter 12).

## Key ideas

- NoSQL traded joins, schemas and strong consistency for **scale-out** and **availability**.
- **Consistent hashing** moves about $1/n$ of the keys when a node joins, versus about 80% for mod $n$ going from 4 to 5.
- **CAP**: during a partition, choose consistency or availability. **PACELC**: otherwise, choose latency or consistency.
- $R + W > N$ makes read and write quorums overlap.
- **Vector clocks** tell concurrent updates from ordered ones.
- **Raft** reaches agreement with a majority: $2f + 1$ nodes tolerate $f$ failures.
