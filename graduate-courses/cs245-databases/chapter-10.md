---
status: "published"
---

# Chapter 10: Modern Storage Engines: LSM Trees and Column Stores

## Table of Contents

- [Objectives](#objectives)
- [10.1 Hardware moved on](#101-hardware-moved-on)
- [10.2 Update in place versus log-structured](#102-update-in-place-versus-log-structured)
- [10.3 The LSM tree](#103-the-lsm-tree)
  - [Write path](#write-path)
  - [Read path](#read-path)
  - [How many levels?](#how-many-levels)
  - [Example 10.1: sizing the levels](#example-101-sizing-the-levels)
- [10.4 Compaction policies and amplification](#104-compaction-policies-and-amplification)
- [10.5 Bloom filters](#105-bloom-filters)
  - [Example 10.2: 10 bits per key](#example-102-10-bits-per-key)
- [10.6 Indexes that adapt or learn](#106-indexes-that-adapt-or-learn)
  - [Database cracking](#database-cracking)
  - [Learned indexes](#learned-indexes)
- [10.7 Row stores versus column stores](#107-row-stores-versus-column-stores)
  - [Example 10.3: bytes read by an analytic query](#example-103-bytes-read-by-an-analytic-query)
- [10.8 Compressing columns](#108-compressing-columns)
- [10.9 Executing queries on columns](#109-executing-queries-on-columns)
- [10.10 Columnar file formats](#1010-columnar-file-formats)
- [10.11 Handling writes in a column store](#1011-handling-writes-in-a-column-store)
- [Key ideas](#key-ideas)

## Objectives

- Explain how SSDs and new memory tiers change the assumptions behind classic storage
- Describe the write and read paths of a log-structured merge (LSM) tree
- Compare leveling and tiering compaction in terms of write, read and space amplification
- Size a Bloom filter and compute its false-positive rate
- Describe database cracking and learned indexes
- Compare the row (NSM), column (DSM) and hybrid (PAX) storage models
- Apply dictionary, run-length, bit-packing and delta encoding to columns
- Explain vectorized execution, columnar file formats, and how column stores handle writes

## 10.1 Hardware moved on

Chapter 5 assumed a spinning disk where a random read costs about 10 ms. Modern hardware changes the picture:

- **NVMe SSDs** read a random page in tens of microseconds, and have enough internal parallelism to serve many requests at once.
- **Flash memory** cannot overwrite in place. Data is written in pages but erased only in much larger **erase blocks**. A **flash translation layer (FTL)** inside the SSD remaps writes to fresh pages and garbage-collects old blocks. A small logical update can therefore cause much more physical writing, which is **write amplification**, and flash cells wear out after a limited number of erase cycles.
- **Memory is huge and getting tiered.** Servers with terabytes of DRAM can hold whole databases in memory, and interconnects such as **CXL** add a slower, larger memory tier between DRAM and SSD, which can also be pooled and shared between servers.

Two consequences shape this chapter. **Sequential writes** are still much better than random ones, now because of flash's erase behaviour. And for analytics, the bottleneck shifts from seek time to **bytes moved and CPU efficiency**.

## 10.2 Update in place versus log-structured

A B+-tree on slotted pages (Chapters 5 and 6) is an **update-in-place** design: to change a record, find its page and rewrite it. Every insert costs a random page write, plus extra ones when nodes split.

A **log-structured** design never overwrites. Every change is appended to the end of a log, and old versions are cleaned up later in the background. Writes become sequential, and reads have to work out which version is the latest.

## 10.3 The LSM tree

A **log-structured merge tree (LSM tree)** has these parts:

- **Memtable:** an in-memory sorted structure (for example a skip list) that receives all writes.
- **Write-ahead log:** each write is also appended to a log on disk, so the memtable can be rebuilt after a crash.
- **SSTables (sorted string tables):** immutable files of sorted key-value pairs on disk, each with an index of its blocks and a Bloom filter.
- **Levels:** SSTables are organized into levels $L_0, L_1, \dots$, and each level is larger than the one before.

### Write path

1. Append the write to the log and insert it into the memtable.
2. When the memtable is full, write it out sequentially as a new SSTable in $L_0$, and start a fresh memtable.
3. In the background, **compaction** merges SSTables into the next level, keeping only the newest version of each key and dropping deleted keys.

A **delete** writes a special marker, a **tombstone**, that hides older versions until compaction removes them all.

### Read path

1. Check the memtable.
2. Check SSTables from newest to oldest: $L_0$ first, then $L_1$, and so on. Stop at the first version found.
3. In each SSTable, consult the **Bloom filter** first. If it says "not here", skip the file without any disk I/O.

![Writes go to the memtable and the log, then are flushed to L0 and compacted into larger levels](figures/lsm-tree.svg)

*Nothing on disk is ever changed in place. Files are only written whole and later merged.*

### How many levels?

With size ratio $T$ between levels, memtable size $M$ and total data size $N$, the number of levels is about

$$
L = \left\lceil \log_T \frac{N}{M} \right\rceil
$$

### Example 10.1: sizing the levels

1 TB of data, a 64 MB memtable, and $T = 10$.

$$
\frac{N}{M} = \frac{2^{40}}{2^{26}} = 16{,}384, \qquad \log_{10} 16{,}384 \approx 4.2, \qquad L = 5
$$

The levels hold roughly 640 MB, 6.4 GB, 64 GB, 640 GB and up to 6.4 TB. A point lookup that misses every Bloom filter except the right one reads about one data block.

## 10.4 Compaction policies and amplification

Three costs compete:

- **Write amplification:** bytes written to storage per byte the user wrote.
- **Read amplification:** files or blocks examined per lookup.
- **Space amplification:** storage used divided by live data, which is inflated by old versions waiting for compaction.

The two main policies trade them off:

| | Leveling | Tiering |
|-|----------|---------|
| shape | one sorted run per level | up to $T$ runs per level |
| compaction | merge into the next level's run whenever a level overflows | merge all $T$ runs of a level together when it fills |
| write amplification | high: data may be rewritten up to about $T$ times per level | low: about once per level |
| read amplification | low: one run per level | higher: up to $T$ runs per level |
| space amplification | low | higher |

Leveling suits read-heavy workloads, and tiering suits write-heavy ones. Many systems mix them, for example tiering at small levels and leveling at the largest. RocksDB's default is leveled compaction with a tiered first level. Cassandra's default is size-tiered, with leveled as an option, and from version 5.0 its documentation recommends a unified strategy that can behave like either.

Write amplification also compounds with the SSD's own FTL amplification underneath ("write amplification all the way down").

## 10.5 Bloom filters

A **Bloom filter** answers "is $x$ in the set?" with **no false negatives** and a small, tunable rate of **false positives**, using very little memory.

It is a bit array of $m$ bits and $k$ hash functions.

- **Insert** $x$: set the bits at positions $h_1(x), \dots, h_k(x)$.
- **Query** $x$: if any of those $k$ bits is 0, $x$ is definitely not in the set. If all are 1, $x$ is *probably* in the set.

After inserting $n$ elements, the false-positive probability is approximately

$$
\text{FPR} \approx \left(1 - e^{-kn/m}\right)^{k}
$$

which is smallest when

$$
k = \frac{m}{n} \ln 2
$$

### Example 10.2: 10 bits per key

With $m/n = 10$, the best $k$ is $10 \ln 2 \approx 6.9$, so use $k = 7$:

$$
\text{FPR} \approx \left(1 - e^{-0.7}\right)^{7} \approx 0.0082
$$

So 10 bits per key give a false-positive rate under 1%. In an LSM tree with 5 levels, a lookup for a missing key does an unnecessary disk read only about 4% of the time ($5 \times 0.82\%$).

![False-positive rate against the number of hash functions, with the minimum at 7](figures/bloom-fpr.svg)

*Too few hash functions and too many of the bits a lookup checks are set by chance. Too many and the filter fills up with ones. With 10 bits per key the best is 7.*

Bloom filters cannot delete elements, because clearing a bit might erase another element's mark. That suits immutable SSTables well: each file gets its filter once, when it is written.

## 10.6 Indexes that adapt or learn

### Database cracking

Building a full index upfront costs time that pays off only if queries use it. **Cracking** builds the index as a side effect of queries. The first range query on a column copies it and partitions the copy around the query's bounds, like one step of quicksort. Each later query partitions further, only in the regions it touches. Frequently queried ranges become finely sorted, and untouched ranges cost nothing. It is "pay-as-you-go" indexing.

### Learned indexes

A B+-tree maps a key to a position in sorted data. That mapping is the data's **cumulative distribution function (CDF)** scaled by $N$:

$$
\text{position}(k) \approx N \cdot F(k)
$$

A **learned index** fits a model (for example a few linear pieces) to approximate $F$, predicts a position, then searches a small window of $\pm \varepsilon$ around it, where $\varepsilon$ is the model's maximum error. If keys are evenly spread from 0 to $10^9$ and $N = 10^6$, the model is simply position $\approx k / 1{,}000$, and the "index" is two numbers.

Learned indexes can be much smaller and faster than B+-trees on smooth, mostly static data. They struggle with frequent inserts and irregular distributions, where the model needs constant retraining or has a large error.

## 10.7 Row stores versus column stores

The layout of records on a page matters as much as the index.

- **N-ary storage model (NSM)** or **row store:** all attributes of a tuple are stored together. This is ideal for OLTP: inserting or reading one whole row touches one page.
- **Decomposition storage model (DSM)** or **column store:** each attribute is stored separately, in its own file or segment. Tuples are reconstructed by **position**: the $i$-th value of every column belongs to tuple $i$. This is ideal for OLAP: a query reads only the columns it needs.
- **PAX (partition attributes across):** a hybrid. Each page holds a group of complete rows, but inside the page the values are grouped by column into "minipages". A row is still on one page, but scans of one column read contiguous memory.

![A four-row table stored row by row, column by column, and as one page with a minipage per column](figures/nsm-dsm-pax.svg)

*The same twelve values in all three. Only their order on disk changes.*

### Example 10.3: bytes read by an analytic query

A table with 10 million rows and 100 columns of 8 bytes each. A query sums 3 of the columns.

- Row store: it must read every page, so $100 \times 8 \times 10^7 = 8$ GB.
- Column store: only 3 columns, so $3 \times 8 \times 10^7 = 240$ MB.

That's about **33 times less I/O** before any compression, and column data compresses far better than row data (next section).

The cost is on the other side: inserting one row into a column store means touching 100 separate column files.

## 10.8 Compressing columns

Values in one column share a type and often repeat, so they compress very well. Common encodings:

- **Dictionary encoding:** replace each value with a small integer code, and store the dictionary once. 1 million country names with 200 distinct values need $\lceil \log_2 200 \rceil = 8$ bits per code: about 1 MB instead of about 10 MB of 10-byte strings.
- **Run-length encoding (RLE):** store (value, run length) pairs. Very effective on sorted or clustered columns. `A A A B B C C C C` becomes `(A,3) (B,2) (C,4)`.
- **Bit-packing:** if values fit in fewer bits than their type, pack them tightly. Integers below 1,000 fit in 10 bits instead of 32.
- **Delta and frame-of-reference:** store differences from the previous value, or from a base value, which are small numbers that bit-pack well. Timestamps 1700000000, 1700000003, 1700000007 become a base plus deltas 0, 3, 4.

A big advantage is that many operations can run **directly on compressed data**. With a dictionary, `WHERE country = 'Egypt'` becomes a comparison of small integers, and with RLE, `SUM` of a run is value × length.

The **sort order** of the table matters a lot. Sorting by a low-cardinality column first creates long runs. Since all columns follow the same row order, sorting reorders whole tuples consistently across every column file.

## 10.9 Executing queries on columns

**Late materialization.** Keep working with columns and lists of positions as long as possible, and stitch values into full tuples only at the end. For example, filter column A to get a list of positions, use it to fetch only those values from column B, then aggregate. Rows that fail the filter never have their other columns read.

**Execution models.**

- **Iterator (Volcano) model:** each operator has a `next()` method that returns one tuple at a time. It is simple and general, but makes one function call per tuple per operator, which is costly when there are billions of tuples.
- **Vectorized model:** `next()` returns a batch (a **vector**) of about 1,000 values from one column. The per-call overhead is spread over the batch, the loops are tight and cache-friendly, and the CPU can use **SIMD** instructions that apply one operation to several values at once.
- **Compiled model:** generate machine code for the whole query pipeline, so tuples stay in CPU registers between operators.

DuckDB, for example, is an in-process, vectorized column engine. MonetDB/X100 (later Vectorwise) introduced the vectorized model.

## 10.10 Columnar file formats

Open file formats bring columnar storage to data lakes (Chapter 4). In **Parquet** (ORC is similar):

- A file is split into **row groups** (a horizontal slice of rows).
- Within a row group, each column is a **column chunk**, which is split into **pages** with their own encoding and compression.
- A **footer** stores the schema and per-chunk **statistics** such as min, max and null count.

Readers use the statistics to **skip** whole row groups: if a chunk's max order date is before 2025, a query for 2026 orders doesn't read it. These per-block min/max summaries are often called **zone maps**. Files may also carry Bloom filters for point lookups. The program that writes the file chooses how large a row group is, so the size differs from tool to tool.

## 10.11 Handling writes in a column store

Updating sorted, compressed columns in place is expensive. The common solution is the **delta-store pattern**, which looks a lot like an LSM tree:

- New and updated rows go into a small, **write-optimized** store, often row-oriented and in memory.
- The large, **read-optimized** column store is immutable.
- Queries read both and combine the results.
- A background **merge** periodically folds the delta into a new version of the main store.

Systems that serve OLTP and OLAP from one engine this way are called **HTAP** (hybrid transactional/analytical processing).

## Key ideas

- Flash punishes in-place updates, and analytics is limited by bytes moved and CPU efficiency.
- **LSM trees** turn random writes into sequential ones: memtable, then SSTables, then compaction.
- **Leveling** favours reads and **tiering** favours writes. The trade-off is between write, read and space amplification.
- A **Bloom filter** with 10 bits per key has under 1% false positives and no false negatives.
- **Cracking** indexes adaptively, and **learned indexes** model the CDF.
- **Column stores** read only the needed columns, compress well, and run vectorized.
- Column stores absorb writes with a **delta store** merged in the background.
