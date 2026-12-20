---
status: "published"
---

# Chapter 6: Indexes: B+-Trees and Hashing

## Table of Contents

- [Objectives](#objectives)
- [6.1 Why an index is a tree of pages](#61-why-an-index-is-a-tree-of-pages)
- [6.2 The B+-tree](#62-the-b-tree)
  - [Searching](#searching)
- [6.3 Capacity and height](#63-capacity-and-height)
  - [Example 6.1: how many rows fit in a few levels?](#example-61-how-many-rows-fit-in-a-few-levels)
  - [Minimum and maximum size](#minimum-and-maximum-size)
- [6.4 Insertion](#64-insertion)
  - [Example 6.2: a leaf split](#example-62-a-leaf-split)
- [6.5 Deletion](#65-deletion)
- [6.6 Bulk loading](#66-bulk-loading)
- [6.7 Practical details](#67-practical-details)
- [6.8 Static hashing](#68-static-hashing)
- [6.9 Extendible hashing](#69-extendible-hashing)
  - [Example 6.3: two splits, two doublings](#example-63-two-splits-two-doublings)
- [6.10 Linear hashing](#610-linear-hashing)
  - [Example 6.4: one split](#example-64-one-split)
- [6.11 Trees versus hashes](#611-trees-versus-hashes)
- [Key ideas](#key-ideas)

## Objectives

- Explain why tree indexes are shallow and compute their height and capacity
- Search, insert into and delete from a B+-tree, including splits and merges
- State the minimum and maximum number of entries in a B+-tree of given order and height
- Bulk-load a B+-tree
- Describe static hashing and its overflow problem
- Trace inserts in extendible hashing (directory doubling) and linear hashing (round-robin splits)
- Choose between a tree index and a hash index

## 6.1 Why an index is a tree of pages

Chapter 5 established that the cost of a search is the number of pages read. Binary search on a sorted file of $N$ pages reads about $\log_2 N$ pages. For $N = 10^6$ that is 20 random reads.

A tree whose nodes are **pages** can do much better. A page holds hundreds of keys, so each node can have hundreds of children. If each node has $F$ children, a tree of height $h$ reaches $F^h$ leaves, and a search reads only $h$ pages. $F$ is called the **fan-out**.

$$
\text{search cost} \approx \log_F N \quad \text{instead of} \quad \log_2 N
$$

With $F = 300$ and $N = 10^6$, $\log_{300} 10^6 \approx 2.4$, so 3 page reads instead of 20.

## 6.2 The B+-tree

A **B+-tree** is a balanced tree of pages where:

- **Leaf nodes** hold the data entries (Chapter 5: the records themselves, or $\langle k, \text{rid} \rangle$ pairs) in sorted order, and each leaf points to its neighbours, so leaves form a doubly linked list.
- **Internal nodes** hold only keys and child pointers, used to guide the search.
- **All leaves are at the same depth.** The tree is always balanced.
- Every node except the root is **at least half full**. With **order** $d$, a node holds between $d$ and $2d$ entries. The root holds between 1 and $2d$.

An internal node with keys $k_1 < k_2 < \dots < k_m$ has $m + 1$ children. Child $i$ covers the keys in the range $[k_i, k_{i+1})$.

![A B+-tree with root keys 20 and 40 and three linked leaves](figures/bplus-tree.svg)

*A search for 30 reads the root, takes the middle pointer, and finds 30 in the middle leaf.*

### Searching

Start at the root. In each internal node, follow the child whose range contains the key. At the leaf, look for the key.

A **range search** ($20 \le k \le 50$) finds the leaf for 20 and then walks right along the leaf links until passing 50. This is what hash indexes cannot do.

## 6.3 Capacity and height

### Example 6.1: how many rows fit in a few levels?

Pages of 8 KB, and each entry (key plus pointer) takes 16 bytes. A full node holds $8{,}192 / 16 = 512$ entries. Real trees are typically around 70% full, so the effective fan-out is $\lfloor 0.7 \times 512 \rfloor = 358$.

| Levels of internal nodes | Leaves reachable | Entries (358 per leaf) |
|---:|---:|---:|
| 1 (root only) | 358 | 128,164 |
| 2 | 128,164 | about 45.9 million |
| 3 | about 45.9 million | about 16.4 billion |

So a table of tens of millions of rows needs a root, one internal level and the leaves: **3 page reads** to reach any entry, plus one more to fetch the record if the leaf holds rids. The top levels are small and usually stay in the buffer pool, so in practice a lookup often costs one or two real I/Os.

### Minimum and maximum size

Let the tree have order $d$ and height $h$, counted as the number of edges from the root to a leaf. The root has at least 2 children (if $h \ge 1$), other internal nodes have between $d + 1$ and $2d + 1$ children, and leaves hold between $d$ and $2d$ entries.

$$
\text{min entries} = 2 (d+1)^{h-1} \cdot d, \qquad \text{max entries} = (2d+1)^{h} \cdot 2d
$$

For $d = 3$ and $h = 2$: the minimum is $2 \times 4 \times 3 = 24$ entries and the maximum is $7^2 \times 6 = 294$.

## 6.4 Insertion

1. Search for the leaf $L$ where the new entry belongs.
2. If $L$ has room, insert the entry in sorted position. Done.
3. Otherwise **split** $L$: keep the first $d$ entries in $L$, move the other $d + 1$ to a new leaf $L'$, and **copy up** the smallest key of $L'$ into the parent.
4. If the parent overflows, split it too. For an internal node, the middle key is **pushed up** to the next level (it moves rather than being copied, because internal keys are only guides).
5. If the root splits, create a new root with one key. The tree grows by one level, and this is the only way its height increases.

### Example 6.2: a leaf split

Order $d = 2$ (at most 4 entries per node). A leaf holds [2, 5, 7, 9]. Insert 6.

The leaf would hold [2, 5, 6, 7, 9], five entries, so it splits:

- left leaf: [2, 5]
- right leaf: [6, 7, 9]
- **6 is copied up** into the parent. It still appears in the right leaf, because leaves must hold every data entry.

If the parent had been full, it would split in turn, and its middle key would be pushed up, leaving it in neither half.

**Copy up versus push up** is the detail that trips people up: leaves copy (the key must stay in a leaf), internal nodes push (the key is only a signpost).

Some implementations first try **redistribution**: if a sibling has room, shift one entry across and update the parent's key, avoiding a split. This keeps nodes fuller but costs extra I/O to look at the sibling.

## 6.5 Deletion

1. Find the leaf and remove the entry.
2. If the leaf still has at least $d$ entries, done.
3. Otherwise try to **redistribute**: borrow an entry from a sibling that has more than $d$, and update the key in the parent.
4. If no sibling can spare one, **merge** the leaf with a sibling and delete the separating key from the parent. That deletion may cause the parent to underflow in turn.
5. If the root ends up with no keys, its only child becomes the new root, and the tree shrinks by one level.

Many real systems skip merging. They allow nodes to become less than half full and rely on periodic rebuilds, because deletions are rarer than inserts and merging adds work and locking.

## 6.6 Bulk loading

Inserting $n$ sorted keys one at a time costs a root-to-leaf search for each and leaves nodes only half full. **Bulk loading** is better:

1. Sort the data entries (Chapter 7).
2. Fill leaf pages left to right, to whatever fill factor you want.
3. Build the internal levels bottom-up: each new internal entry points to the next leaf, and when an internal node fills, start a new one and send a key to the level above.

Every page is written once and sequentially, and the fill factor is under your control.

## 6.7 Practical details

- **Duplicates:** for non-unique search keys, store each duplicate as its own entry, or make the key unique by appending the rid.
- **Prefix key compression:** internal keys are only signposts, so "Dannon Yogurt" and "David Smith" can be separated by the shortest prefix that tells them apart ("Dav"). Shorter keys mean higher fan-out.
- **Variable-length keys:** nodes are then filled by bytes rather than by number of entries, and the "order" becomes approximate.

## 6.8 Static hashing

A **hash index** stores data entries in **buckets**. A hash function $h$ maps each search key to one of $N$ buckets:

$$
\text{bucket}(k) = h(k) \bmod N
$$

Each bucket is a primary page plus, if it fills up, a chain of **overflow pages**. An equality lookup reads the primary page, about **one I/O**, plus any overflow pages.

The problem is that $N$ is fixed. As the data grows, overflow chains get long and lookups slow down. Rehashing everything into a larger table fixes it, but blocks the table while it happens. To leave room for growth, the pages are often filled to only about 80% when the file is created. That is a rule of thumb, not a hard number.

The next two schemes grow the table gradually.

## 6.9 Extendible hashing

Extendible hashing adds a **directory**: an array of $2^{g}$ pointers to buckets, where $g$ is the **global depth**. A key goes to the bucket pointed to by the last $g$ bits of $h(k)$.

Each bucket has a **local depth** $\ell \le g$: the number of last bits that all of its keys share. Several directory entries may point to the same bucket when $\ell < g$.

**Insert** key $k$ into bucket $B$:

1. If $B$ has room, insert. Done.
2. Otherwise split $B$:
   - If $\ell = g$, first **double the directory** (copy it, so each new entry points to the same bucket as its twin) and set $g \leftarrow g + 1$.
   - Create a new bucket. Set both buckets' local depth to $\ell + 1$, and redistribute $B$'s keys using bit $\ell + 1$.
   - Update the directory entries that now point to the new bucket.
3. Retry the insert. If every key landed in the same half, split again.

### Example 6.3: two splits, two doublings

Buckets hold 2 entries, and $h(k) = k$ (we look at the binary digits). Start with global depth 1:

- directory `0` → bucket A = {4, 10}, local depth 1 ($4 = 100_2$ and $10 = 1010_2$ both end in 0)
- directory `1` → bucket B = {1}, local depth 1

**Insert 6** ($110_2$, ends in 0): bucket A is full and its local depth equals the global depth, so the directory doubles to global depth 2. A splits on the last two bits:

| directory | bucket | keys | local depth |
|-----------|--------|------|------------:|
| 00 | A  | {4}     | 2 |
| 01 | B  | {1}     | 1 |
| 10 | $A'$ | {10, 6} | 2 |
| 11 | B  | {1}     | 1 |

B was not split, so entries 01 and 11 both point to it.

**Insert 14** ($1110_2$, ends in 10): $A'$ is full with local depth 2 = global depth, so the directory doubles again to 8 entries. $A'$ splits on the last three bits: $10 = 1010_2$ ends in 010, while $6 = 110_2$ and $14 = 1110_2$ end in 110.

- `010` → $A'$ = {10}, local depth 3
- `110` → $A''$ = {6, 14}, local depth 3
- A (local depth 2) is shared by `000` and `100`, and B (local depth 1) by the four entries ending in 1.

A lookup is always: one directory access (usually in memory) plus one bucket page.

**Things to watch:**

- The directory doubles only when a bucket with $\ell = g$ splits.
- If many keys have the same hash value, splitting can't separate them, and overflow pages are still needed.
- The number of directory entries pointing to a bucket is $2^{g - \ell}$.

## 6.10 Linear hashing

Linear hashing has **no directory**. It splits buckets in a fixed round-robin order, regardless of which bucket overflowed.

It uses a family of hash functions

$$
h_i(k) = h(k) \bmod (2^i N)
$$

where $N$ is the initial number of buckets. Each $h_{i+1}$ doubles the range of $h_i$. Two variables describe the state: the **level** $i$ and **Next**, the next bucket to split.

**Lookup** of key $k$: compute $b = h_i(k)$. If $b < \text{Next}$, bucket $b$ has already been split this round, so use $h_{i+1}(k)$ instead.

**Insert:** find the bucket and add the entry, using an overflow page if it's full. When an insert causes an overflow (the most common trigger), **split bucket Next**: rehash its entries with $h_{i+1}$ into bucket Next and a new bucket $\text{Next} + 2^i N$, then increment Next. When Next reaches $2^i N$, the round is over: reset Next to 0 and increment the level.

### Example 6.4: one split

$N = 4$, buckets hold 2 entries, $h(k) = k$, level 0, Next = 0. So $h_0(k) = k \bmod 4$ and $h_1(k) = k \bmod 8$.

| bucket | 0 | 1 | 2 | 3 |
|--------|---|---|---|---|
| keys | {4, 8} | {5} | {6} | {7, 11} |

**Insert 15:** $h_0(15) = 3$. Bucket 3 is full, so 15 goes on an overflow page of bucket 3. The overflow triggers a split of bucket **Next = 0**, not bucket 3. Rehash {4, 8} with $h_1$: $4 \bmod 8 = 4$ and $8 \bmod 8 = 0$.

| bucket | 0 | 1 | 2 | 3 | 4 |
|--------|---|---|---|---|---|
| keys | {8} | {5} | {6} | {7, 11} + overflow {15} | {4} |

Next becomes 1.

**Lookup 12:** $h_0(12) = 0$, and $0 < \text{Next} = 1$, so use $h_1(12) = 4$: look in bucket 4.

Bucket 3's overflow chain stays until bucket 3's turn comes. Linear hashing accepts temporary overflow chains in exchange for having no directory and growing one bucket at a time.

## 6.11 Trees versus hashes

| | B+-tree | Hash index |
|-|---------|-----------|
| equality search | $\log_F N$ I/Os, often 2–4 | about 1–2 I/Os |
| range search | yes, walk the leaves | no, must scan |
| sorted output | yes | no |
| growth | splits and the tree stays balanced | extendible or linear hashing |

Because range queries, `ORDER BY` and prefix matches are so common, B+-trees are the default index in almost every relational system. Hashing shines inside query processing, in hash joins and hash aggregation (Chapter 7), and in in-memory key-value stores.

## Key ideas

- High **fan-out** makes B+-trees shallow: three or four levels index billions of entries.
- B+-trees stay **balanced** and **at least half full**. Leaves **copy up** on a split and internal nodes **push up**.
- **Bulk loading** builds a tree bottom-up from sorted data.
- **Extendible hashing** doubles a directory only when a bucket with local depth equal to global depth splits.
- **Linear hashing** splits buckets in round-robin order with no directory, using $h_{i+1}$ for buckets already split.
- Trees support ranges. Hashes only support equality.
