---
status: "published"
---

# Chapter 7: Query Processing: Sorting and Joins

## Table of Contents

- [Objectives](#objectives)
- [7.1 Why sorting and joining need their own algorithms](#71-why-sorting-and-joining-need-their-own-algorithms)
- [7.2 External merge sort](#72-external-merge-sort)
  - [Example 7.1: sorting 200 pages with 6 buffers](#example-71-sorting-200-pages-with-6-buffers)
  - [How much can two passes sort?](#how-much-can-two-passes-sort)
- [7.3 Making external sort faster](#73-making-external-sort-faster)
- [7.4 Sorting with a B+-tree](#74-sorting-with-a-b-tree)
- [7.5 Projection, set operations and aggregation](#75-projection-set-operations-and-aggregation)
- [7.6 The join running example](#76-the-join-running-example)
- [7.7 Nested-loop joins](#77-nested-loop-joins)
  - [Simple (tuple-at-a-time) nested loops](#simple-tuple-at-a-time-nested-loops)
  - [Page-at-a-time nested loops](#page-at-a-time-nested-loops)
  - [Block nested loops](#block-nested-loops)
- [7.8 Index nested-loop join](#78-index-nested-loop-join)
  - [Example 7.2: index nested loops](#example-72-index-nested-loops)
- [7.9 Sort-merge join](#79-sort-merge-join)
  - [Example 7.3: sort-merge join](#example-73-sort-merge-join)
- [7.10 Hash join](#710-hash-join)
- [7.11 Choosing a join algorithm](#711-choosing-a-join-algorithm)
- [Key ideas](#key-ideas)

## Objectives

- Sort a file much larger than memory with external merge sort, and count its passes and I/Os
- Improve external sort with replacement selection, blocked I/O and double buffering
- Decide when a B+-tree can replace sorting
- Implement projection, set operations and aggregation by sorting or hashing
- Compute the I/O cost of nested-loop, block nested-loop, index nested-loop, sort-merge and hash joins
- Know the memory each join needs and which join conditions each one supports

## 7.1 Why sorting and joining need their own algorithms

Sorting appears everywhere: `ORDER BY`, `DISTINCT`, `GROUP BY`, bulk-loading a B+-tree (Chapter 6), and sort-merge join. Joins appear in almost every query.

The tables are usually far larger than memory. An in-memory algorithm like quicksort would page in and out of the buffer at random and take forever. So the algorithms here are designed around one question: **how many page I/Os?**

Notation used throughout:

- $N$: number of pages in the file being sorted
- $B$: number of buffer pages available to the operator
- for joins, $M$ = pages of $R$, $N$ = pages of $S$, and $p_R$ = tuples per page of $R$

The cost of writing the final result is usually left out, because it is the same for every algorithm.

## 7.2 External merge sort

**Pass 0 (create runs).** Read $B$ pages at a time, sort them in memory, and write them out as a sorted **run**. This produces

$$
\left\lceil N / B \right\rceil \text{ runs}
$$

**Passes 1, 2, …** (merge). Use $B - 1$ buffer pages for input, one per run, and 1 page for output. Merge $B - 1$ runs at a time into one longer run. Repeat until a single run remains.

Each pass reads and writes every page once, costing $2N$ I/Os. The number of passes is

$$
\text{passes} = 1 + \left\lceil \log_{B-1} \left\lceil N / B \right\rceil \right\rceil
$$

$$
\text{cost} = 2N \times \text{passes}
$$

### Example 7.1: sorting 200 pages with 6 buffers

$N = 200$, $B = 6$.

- Pass 0: $\lceil 200 / 6 \rceil = 34$ runs (33 runs of 6 pages and one of 2).
- Merging is 5-way: $34 \to 7 \to 2 \to 1$, so 3 merge passes.
- Total passes: $1 + 3 = 4$. Check with the formula: $1 + \lceil \log_5 34 \rceil = 1 + 3 = 4$, since $5^2 = 25 < 34 \le 125 = 5^3$.
- Cost: $2 \times 200 \times 4 = 1{,}600$ I/Os.

![34 runs merged five at a time into 7 runs, then 2, then 1](figures/merge-passes.svg)

*Each grey line shows which run a smaller run is merged into.*

### How much can two passes sort?

With two passes (pass 0 plus one merge), we can merge up to $B - 1$ runs of $B$ pages each, so

$$
N \le B(B - 1) \approx B^2
$$

With $B = 1{,}000$ buffer pages of 8 KB (about 8 MB of memory), two passes sort up to about $10^6$ pages, roughly 8 GB. That's why, in practice, almost every sort finishes in two or three passes.

## 7.3 Making external sort faster

**Replacement selection.** Instead of sorting $B$ pages and writing them out, keep a heap in memory. Repeatedly output the smallest key that is at least as large as the last key written, and read in a new record to replace it. Records too small for the current run wait for the next run. On random input, the average run length is $2B$, so there are half as many runs.

**Blocked I/O.** Reading one page at a time means a seek per page. Reading and writing in **blocks** of $b$ consecutive pages makes each seek pay for $b$ pages. The catch is that each run now needs $b$ buffer pages, so the merge fan-in drops to about $\lfloor (B - b) / b \rfloor$. That means more passes, but each pass is much cheaper in real time.

**Double buffering.** Give each input run two blocks. While the CPU merges from one, the disk fills the other. The CPU never waits for I/O, at the price of halving the fan-in again.

The general lesson: minimizing the I/O *count* is not the same as minimizing *time*. A few more passes made of sequential block reads can beat fewer passes of random page reads.

## 7.4 Sorting with a B+-tree

If the file already has a B+-tree on the sort key, we can walk the leaves left to right instead of sorting.

- **Clustered index:** the data is already in order. Cost is one pass over the data, plus the few pages from root to the first leaf. This beats external sort.
- **Unclustered index:** each data entry points to a record on some random page, which in the worst case means **one I/O per record**. With 100 records per page that is up to 100 times the cost of scanning the file. External sort is almost always better.

## 7.5 Projection, set operations and aggregation

**Projection with duplicate elimination** (`SELECT DISTINCT`) can be done in two ways:

- **By sorting:** sort on all output columns and drop adjacent duplicates. Unneeded columns can be thrown away in pass 0, so later passes work on smaller records, and duplicates can be dropped during every merge.
- **By hashing:** partition the input into $B - 1$ partitions with a hash function, so duplicates always land in the same partition. Then read each partition into memory and remove duplicates with an in-memory hash table.

Hashing usually wins if the partitions fit in memory. Sorting wins if the output must be sorted anyway, or if there are many duplicates.

**Set operations** (`INTERSECT`, `EXCEPT`, `UNION`) work the same way: sort or hash both inputs on all columns, then combine matching groups.

**Aggregation** (`GROUP BY`) also works by sorting or hashing on the grouping columns. Each group keeps a small running state: a sum and a count for `AVG`, the current best for `MAX`. Without `GROUP BY`, aggregation is one scan with one running state.

## 7.6 The join running example

Join $R \bowtie_{R.a = S.b} S$ with:

- $R$: $M = 1{,}000$ pages, $p_R = 100$ tuples per page (100,000 tuples)
- $S$: $N = 500$ pages
- $B = 52$ buffer pages

Joins on a single equality condition, like this one, are the most common case.

## 7.7 Nested-loop joins

### Simple (tuple-at-a-time) nested loops

For each tuple of $R$, scan all of $S$.

$$
\text{cost} = M + p_R \cdot M \cdot N = 1{,}000 + 100 \times 1{,}000 \times 500 = 50{,}001{,}000
$$

That is around 6 days at 10 ms per I/O. Never do this.

### Page-at-a-time nested loops

For each **page** of $R$, scan $S$ once and join every pair of tuples between the two pages.

$$
\text{cost} = M + M \cdot N = 1{,}000 + 1{,}000 \times 500 = 501{,}000
$$

Putting the smaller relation on the outside helps a little: $500 + 500 \times 1{,}000 = 500{,}500$.

### Block nested loops

Use $B - 2$ pages to hold a **block** of the outer relation, 1 page to read the inner, and 1 page for output. For each block, scan the inner once. An in-memory hash table on the block makes matching fast.

$$
\text{cost} = \text{outer} + \left\lceil \frac{\text{outer}}{B - 2} \right\rceil \times \text{inner}
$$

With $S$ as outer: $500 + \lceil 500 / 50 \rceil \times 1{,}000 = 500 + 10 \times 1{,}000 = 10{,}500$.

With $R$ as outer: $1{,}000 + \lceil 1{,}000 / 50 \rceil \times 500 = 1{,}000 + 20 \times 500 = 11{,}000$.

Going from tuple to block nested loops cut the cost by a factor of about 5,000, using nothing but buffer memory. Block nested loops works for **any** join condition, including inequalities, which is why it's always available as a fallback.

## 7.8 Index nested-loop join

If $S$ has an index on the join column $b$, then for each tuple of $R$, probe the index to find the matching $S$ tuples.

$$
\text{cost} = M + (p_R \cdot M) \times (\text{cost to find matches in } S)
$$

The cost to find matches is the index lookup (about 1–2 I/Os for a hash index, 2–4 for a B+-tree) plus fetching the matching records: about one I/O per match if the index is unclustered, or one per page of matches if it is clustered.

### Example 7.2: index nested loops

Suppose a hash index on $S.b$ costs 1.2 I/Os to reach the data entry, the index is unclustered, and each $R$ tuple matches exactly one $S$ tuple:

$$
1{,}000 + 100{,}000 \times (1.2 + 1) = 221{,}000
$$

That's worse than block nested loops here, because there are 100,000 probes. Index nested loops wins when the outer relation is **small** (after a selective filter, say), because then only a few probes are needed.

## 7.9 Sort-merge join

1. Sort $R$ on $a$ and $S$ on $b$ (if they aren't already sorted).
2. Scan both sorted files together, like merging two sorted lists. When the current keys are equal, output all combinations of the $R$ group and the $S$ group with that key.

$$
\text{cost} = \text{sort}(R) + \text{sort}(S) + (M + N)
$$

The merge step costs $M + N$, unless one key value has so many duplicates on both sides that its groups don't fit in memory.

### Example 7.3: sort-merge join

With $B = 52$, both relations sort in 2 passes: $R$ makes $\lceil 1{,}000/52 \rceil = 20$ runs and $S$ makes 10, and both fit in one 51-way merge.

$$
2 \cdot 2 \cdot 1{,}000 + 2 \cdot 2 \cdot 500 + (1{,}000 + 500) = 4{,}000 + 2{,}000 + 1{,}500 = 7{,}500
$$

**Refinement.** Skip the last merge pass of the sorts and merge the runs of both relations directly while joining. That needs one buffer page per run, so it works when the total number of runs is at most $B - 1$. Here $20 + 10 = 30 \le 51$. Then each relation is read in pass 0, written as runs, and read once more during the join:

$$
3(M + N) = 3 \times 1{,}500 = 4{,}500
$$

The condition holds roughly when $B > \sqrt{L}$, where $L$ is the size of the larger relation (with replacement selection, runs are $2B$ long, which makes the condition easier to meet).

Sort-merge join also produces **sorted output**, which helps if the query has a later `ORDER BY` or merge join on the same key.

## 7.10 Hash join

**Partitioning phase.** Hash both $R$ and $S$ on the join column with the same function $h$ into $B - 1$ partitions each, writing the partitions to disk. Tuples that can join always land in partitions with the same number.

**Probing phase.** For each partition $i$, load $S_i$ (the smaller side) into memory and build a hash table on it with a *different* hash function $h_2$. Then scan $R_i$ and probe the table for matches.

$$
\text{cost} = \underbrace{2(M + N)}_{\text{partition: read and write}} + \underbrace{(M + N)}_{\text{probe: read}} = 3(M + N)
$$

For our example that is again $3 \times 1{,}500 = 4{,}500$.

**Memory needed.** Each partition of the smaller relation must fit in memory: with $B - 1$ partitions, each has about $N / (B - 1)$ pages, which must be at most $B - 2$. That holds roughly when

$$
B > \sqrt{N_{\text{smaller}}}
$$

Here $500 / 51 \approx 9.8$ pages per partition, which easily fits in 50 pages. If the hash function is skewed and a partition is too big, that partition is partitioned again, recursively.

**Hash join versus sort-merge join.** Both cost $3(M + N)$ with enough memory. Hash join only needs memory proportional to the *smaller* relation and is easy to parallelize. Sort-merge is less sensitive to skew and gives sorted output. Hash join is the default in most modern analytical engines.

## 7.11 Choosing a join algorithm

| Algorithm | I/O cost | Needs | Join conditions |
|-----------|----------|-------|-----------------|
| block nested loops | $M + \lceil M/(B-2) \rceil N$ | nothing | any |
| index nested loops | $M + p_R M \times$ (probe cost) | index on inner | equality (and ranges with a B+-tree) |
| sort-merge | sort costs $+ (M+N)$, or $3(M+N)$ | memory about $\sqrt{L}$ | equality |
| hash join | $3(M+N)$ | memory about $\sqrt{N_{\text{smaller}}}$ | equality only |

The **query optimizer** estimates these costs from statistics in the catalog (table sizes, number of distinct values) and picks the cheapest combination of algorithms and join order. That is how declarative SQL becomes an efficient plan.

![Bar chart of the I/O cost of six join algorithms on the running example](figures/join-costs.svg)

*All six numbers are from this chapter's running example: 1,000 pages joined with 500 pages using 52 buffer pages. The scale is logarithmic, so each step to the right is ten times more.*

## Key ideas

- External merge sort costs $2N$ I/Os per pass and needs $1 + \lceil \log_{B-1} \lceil N/B \rceil \rceil$ passes. Two passes sort about $B^2$ pages.
- Fewer I/Os isn't always less time: **blocked I/O** and **double buffering** trade fan-in for sequential access.
- A **clustered** B+-tree can replace sorting. An unclustered one usually can't.
- Block nested loops turns buffer memory into huge savings and handles any join condition.
- With enough memory, **sort-merge** and **hash join** both cost about $3(M+N)$.
