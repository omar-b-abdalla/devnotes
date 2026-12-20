---
status: "published"
---

# Chapter 8: Spatial and Similarity Search

## Table of Contents

- [Objectives](#objectives)
- [8.1 What makes spatial data special](#81-what-makes-spatial-data-special)
- [8.2 Filter and refine](#82-filter-and-refine)
- [8.3 The R-tree](#83-the-r-tree)
  - [Range search](#range-search)
  - [Insertion](#insertion)
  - [Node splitting](#node-splitting)
- [8.4 The R*-tree](#84-the-r-tree)
- [8.5 Spatial joins](#85-spatial-joins)
- [8.6 Nearest-neighbour search on an R-tree](#86-nearest-neighbour-search-on-an-r-tree)
  - [Example 8.1: computing mindist](#example-81-computing-mindist)
  - [Algorithm 1: branch-and-bound (depth-first)](#algorithm-1-branch-and-bound-depth-first)
  - [Algorithm 2: best-first search](#algorithm-2-best-first-search)
- [8.7 The curse of dimensionality](#87-the-curse-of-dimensionality)
  - [Example 8.2: watching distances concentrate](#example-82-watching-distances-concentrate)
- [8.8 Approximate nearest neighbours and LSH](#88-approximate-nearest-neighbours-and-lsh)
  - [A family for Euclidean distance](#a-family-for-euclidean-distance)
  - [Amplification: AND then OR](#amplification-and-then-or)
  - [Example 8.3: the S-curve](#example-83-the-s-curve)
  - [Querying and tuning](#querying-and-tuning)
- [8.9 In real systems](#89-in-real-systems)
- [Key ideas](#key-ideas)

## Objectives

- Explain why one-dimensional indexes fail for spatial data
- Describe the filter-and-refine strategy with minimum bounding rectangles
- Search, insert into and split nodes of an R-tree, and say what the R*-tree improves
- Process spatial joins with synchronized tree traversal and plane sweep
- Compute mindist and run branch-and-bound and best-first nearest-neighbour search
- Explain why distances concentrate in high dimensions
- Build and tune a locality-sensitive hashing index using AND/OR amplification

## 8.1 What makes spatial data special

**Spatial data** describes objects with location and extent: points (a café), lines (a road), polygons (a district). Typical queries are:

- **Range query:** all objects inside or overlapping a query region ("cafés in this map window").
- **Nearest-neighbour (NN) query:** the object closest to a query point ("the nearest pharmacy"), or the $k$ closest (kNN).
- **Spatial join:** all pairs of objects from two sets that satisfy a spatial relationship ("parks that intersect rivers").

Spatial relationships come in three kinds: **topological** (overlaps, contains, touches), **directional** (north of), and **distance-based** (within 500 m).

Why not a B+-tree? A B+-tree sorts keys along one line. Sort cafés by $x$ and those with nearby $x$ sit together, but they may be far apart in $y$. No single ordering of the plane keeps every pair of neighbours close. Space-filling curves (like the Z-order curve) help, but there are always neighbours that the ordering separates.

## 8.2 Filter and refine

Exact geometry (a polygon with thousands of vertices) is expensive to test. So spatial queries run in two steps:

1. **Filter:** approximate each object by its **minimum bounding rectangle (MBR)**, the smallest axis-aligned rectangle that contains it. Find all objects whose MBR satisfies the query. Rectangle tests are cheap.
2. **Refine:** test the exact geometry of the candidates that survive.

The filter step may produce **false positives**: an MBR overlaps the query region but the object doesn't. It never produces **false negatives**, because if the object overlaps the region, so does its MBR.

![An L-shaped object, its bounding rectangle, and a query window in the empty corner of the rectangle](figures/mbr-false-positive.svg)

*The rectangle test is cheap and never misses a true answer. It only lets some wrong ones through.*

## 8.3 The R-tree

An **R-tree** is a balanced tree of pages, like a B+-tree, but its keys are rectangles.

- A **leaf entry** is (MBR of an object, pointer to the object).
- An **internal entry** is (MBR covering every rectangle in the child, pointer to the child).
- Every node except the root holds between $m$ and $M$ entries, with $m \le M/2$.
- All leaves are at the same depth.

Unlike a B+-tree, **sibling rectangles may overlap**. That is the price of indexing two dimensions with one tree, and it is the main thing R-tree variants try to reduce.

![Twelve small rectangles grouped into three dashed rectangles, and the R-tree that stores them](figures/rtree.svg)

*R1 and R2 overlap a little, so a query in the overlap has to look in both leaves.*

### Range search

Starting at the root, descend into **every** child whose MBR overlaps the query region. At the leaves, report objects whose MBR overlaps it, then refine. Because of overlap, a search may follow several paths, unlike a B+-tree search, which follows exactly one.

### Insertion

1. **Choose a leaf:** at each level, go into the child whose MBR needs the **least enlargement** to include the new rectangle. Break ties by smallest area.
2. Insert the entry. Enlarge MBRs along the path as needed.
3. If the leaf overflows (more than $M$ entries), **split** it into two nodes and add the new node to the parent. Splits may propagate up, exactly as in a B+-tree.

### Node splitting

A good split makes the two new MBRs **small** and **non-overlapping**, so later searches visit fewer nodes. Trying every partition of $M + 1$ entries is exponential, so heuristics are used. The classic **quadratic split** picks as seeds the two entries that would waste the most area if placed together, then assigns each remaining entry to the group whose MBR grows less.

## 8.4 The R*-tree

The **R*-tree** keeps the same structure but uses better heuristics:

- **Insertion** minimizes **overlap** enlargement at the level just above the leaves, not just area.
- **Splitting** happens in two steps. First choose the **split axis** as the one where the sum of the **margins** (perimeters) of candidate splits is smallest. Square-ish rectangles have small margins, and they pack better. Then, along that axis, choose the distribution with the least overlap between the two groups.
- **Forced reinsertion:** on the first overflow at a level, remove about 30% of the node's entries (the ones farthest from its centre) and reinsert them from the top. This often avoids a split and lets the tree reorganize itself as data arrives.

R*-trees typically answer queries noticeably faster than basic R-trees, which is why most systems use them or something similar.

## 8.5 Spatial joins

To find all pairs $(r, s)$ with overlapping MBRs from two R-trees, traverse them **together**: start with the two roots, and for each pair of entries whose rectangles overlap, descend into both children. Pairs that don't overlap are pruned, along with everything below them.

Two optimizations reduce CPU work at each pair of nodes:

1. **Space restriction:** only entries of node $A$ that overlap $B$'s MBR can possibly join with anything in $B$. Filter both sides to the intersection of the two node MBRs before comparing pairs.
2. **Plane sweep:** sort both sides' entries by their left edge $x_{\min}$. Sweep a vertical line from left to right. When the line reaches a rectangle, compare it only with rectangles from the other side whose $x$-range is still "open", meaning they overlap it in $x$. This replaces the $|A| \times |B|$ comparisons with roughly $|A| + |B|$ plus the number of $x$-overlaps.

## 8.6 Nearest-neighbour search on an R-tree

To prune subtrees we need a lower bound on how close anything inside a rectangle can be to the query point $q$.

The **mindist** between a point $q = (q_1, \dots, q_d)$ and a rectangle $R = [l_1, u_1] \times \dots \times [l_d, u_d]$ is the distance from $q$ to the nearest point of $R$:

$$
\text{mindist}(q, R) = \sqrt{\sum_{i=1}^{d} \delta_i^2}, \qquad
\delta_i = \begin{cases} l_i - q_i & \text{if } q_i < l_i \\ q_i - u_i & \text{if } q_i > u_i \\ 0 & \text{otherwise} \end{cases}
$$

In each dimension we measure how far $q$ is outside the rectangle's interval, and zero if it's inside. If $q$ is inside $R$, mindist is 0.

### Example 8.1: computing mindist

$R = [3, 5] \times [0, 2]$.

- $q = (1, 1)$: $\delta_x = 3 - 1 = 2$, $\delta_y = 0$ (1 is inside $[0, 2]$). mindist $= 2$.
- $q = (6, 4)$: $\delta_x = 6 - 5 = 1$, $\delta_y = 4 - 2 = 2$. mindist $= \sqrt{1 + 4} = \sqrt{5} \approx 2.24$.

**Key property:** every object inside $R$ is at distance at least mindist$(q, R)$ from $q$. So if we already have a candidate at distance $D$ and mindist$(q, R) > D$, the whole subtree under $R$ can be skipped.

### Algorithm 1: branch-and-bound (depth-first)

Descend the tree depth-first, visiting children in increasing order of mindist. Keep the best distance $D$ found so far. Skip any child with mindist $\ge D$. This is simple and uses little memory, but it can wander deep into a subtree before finding a good candidate, and so visit nodes it didn't need.

### Algorithm 2: best-first search

Keep a **priority queue** of entries (nodes and objects) ordered by mindist (for an object, its actual distance).

1. Put the root in the queue.
2. Repeatedly pop the entry with the smallest key.
   - If it is an **object**, it is the nearest neighbour. Stop (for kNN, report it and continue until $k$ objects have been popped).
   - If it is a **node**, read it and push all its children with their mindist.

When an object comes off the queue, everything left in the queue has a key at least as large, so nothing closer can exist. Best-first is **I/O optimal**: it reads only the nodes whose mindist is smaller than the true NN distance, and any correct algorithm must read those.

It also gives **distance browsing** for free: keep popping and you get the 2nd, 3rd, … nearest neighbours incrementally, without knowing $k$ in advance.

## 8.7 The curse of dimensionality

Modern similarity search works on **embeddings**: vectors with hundreds of dimensions representing images, text or users. There, R-trees stop working.

The reason is that **distances concentrate**. As the dimension $d$ grows, the distance from a query to its nearest point and to its farthest point become almost equal. The ratio

$$
\frac{\text{dist}_{\max}}{\text{dist}_{\min}} \to 1 \quad \text{as } d \to \infty
$$

for many natural data distributions.

### Example 8.2: watching distances concentrate

10,000 points drawn uniformly at random in the unit cube $[0,1]^d$, and one random query point. A simulation (seed 0) gives:

| $d$ | farthest distance / nearest distance |
|----:|----:|
| 2 | about 256 |
| 10 | about 5.1 |
| 100 | about 1.6 |
| 1,000 | about 1.15 |

In 1,000 dimensions, the farthest point is only about 15% farther away than the nearest one. Every MBR then has a mindist close to the NN distance, nothing gets pruned, and an R-tree search visits almost every node. A linear scan is just as good, and simpler.

![Four histograms of the distance from a query to 10,000 random points, in 2, 10, 100 and 1,000 dimensions](figures/distance-concentration.svg)

*The same simulation as the table. Each distance is divided by the average distance, so 1 means average. In two dimensions the distances spread from near 0 to about 2. In 1,000 dimensions they are all almost exactly 1.*

Real embeddings have lower **intrinsic dimension** than their length suggests, which is why approximate methods work well on them in practice.

## 8.8 Approximate nearest neighbours and LSH

If we accept an answer that is *probably* among the nearest, or within a factor $c$ of the nearest distance, search can be much faster. This is **approximate nearest-neighbour (ANN)** search.

**Locality-sensitive hashing (LSH)** uses hash functions that tend to collide for close points and not for far points. A family $\mathcal{H}$ of hash functions is **$(r, cr, p_1, p_2)$-sensitive** if, for a function $h$ picked at random from $\mathcal{H}$:

- if $\text{dist}(p, q) \le r$, then $\Pr[h(p) = h(q)] \ge p_1$,
- if $\text{dist}(p, q) \ge cr$, then $\Pr[h(p) = h(q)] \le p_2$,

with $p_1 > p_2$.

### A family for Euclidean distance

Pick a random direction $\mathbf{a}$ (each coordinate drawn from a standard normal distribution), a random offset $b$ uniform in $[0, w)$, and a **bucket width** $w$:

$$
h(\mathbf{v}) = \left\lfloor \frac{\mathbf{a} \cdot \mathbf{v} + b}{w} \right\rfloor
$$

This projects every point onto a random line and chops the line into segments of length $w$. Close points tend to project close together and land in the same segment. A larger $w$ raises both $p_1$ and $p_2$, giving more candidates and more recall.

![Points projected onto a random line that is cut into four buckets](figures/lsh-projection.svg)

*Points that are close in the plane usually share a bucket. Sometimes two close points fall on either side of a cut, which is why several functions are combined.*

### Amplification: AND then OR

One hash function separates near from far only weakly. Two steps sharpen it:

1. **AND:** concatenate $k$ functions into one key $g = (h_1, \dots, h_k)$. Two points collide only if all $k$ agree, with probability $p^k$. This cuts false candidates.
2. **OR:** build $L$ independent hash tables, each with its own $g$. A point is a candidate if it collides with the query in *any* table:

$$
P(\text{candidate}) = 1 - \left(1 - p^{k}\right)^{L}
$$

where $p$ is the single-function collision probability for that pair of points.

### Example 8.3: the S-curve

With $k = 4$ and $L = 8$:

- A close pair with $p = 0.8$: $p^4 = 0.41$, and $1 - (1 - 0.41)^8 \approx 0.985$. Found 98.5% of the time.
- A far pair with $p = 0.4$: $p^4 = 0.026$, and $1 - (1 - 0.026)^8 \approx 0.187$. A candidate only 18.7% of the time.

Plotted against $p$, the function $1 - (1 - p^k)^L$ is an **S-shaped curve**: near 0 for small $p$ and near 1 for large $p$. Raising $k$ moves the steep part right, giving fewer false candidates. Raising $L$ moves it left, giving fewer misses but costing more memory and more lookups.

![The curve 1 minus (1 minus p to the k) to the L for k = 4 and L = 8, with the two example pairs marked](figures/lsh-s-curve.svg)

*The dashed line is what a single hash function gives. The S-curve pushes far pairs down and close pairs up.*

### Querying and tuning

To query, hash $q$ into each of the $L$ tables, collect the points in the matching buckets, compute their real distances, and return the best. The usual tuning recipe:

1. Choose $w$ to match the typical distance to a true neighbour.
2. Choose $k$ to keep candidate lists short.
3. Increase $L$ until recall is high enough.
4. Measure recall against exact answers on a sample of queries.

## 8.9 In real systems

- **Spatial:** PostGIS (PostgreSQL) uses R-tree-like indexes through GiST, and SQLite has an R*-tree module. Map and ride-hailing services also use grid and hierarchical cell systems.
- **Vectors:** libraries like FAISS and vector databases offer LSH, inverted-file (IVF) indexes with product quantization, and graph-based indexes such as HNSW. Graph-based indexes are a common default today, because they reach high recall in little query time. This area moves fast, so look at current benchmarks before choosing.
- PostgreSQL's `pgvector` extension adds vector columns and ANN indexes to an ordinary relational database.

## Key ideas

- No one-dimensional order keeps all spatial neighbours together, so spatial data needs its own index.
- **Filter** on MBRs (no false negatives), then **refine** on exact geometry.
- An **R-tree** is a balanced tree of possibly overlapping rectangles. The **R*-tree** reduces overlap and margin and uses forced reinsertion.
- **mindist** lower-bounds the distance to anything in a rectangle. **Best-first** search with a priority queue is I/O optimal.
- In high dimensions, distances **concentrate** and trees degrade to scans.
- **LSH** amplifies a weak hash with $k$ ANDs and $L$ ORs: $1 - (1 - p^k)^L$.
