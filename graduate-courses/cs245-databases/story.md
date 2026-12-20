---
status: "published"
---

# Databases as One Story

## Table of Contents

- [The problem: many people, one pile of facts](#the-problem-many-people-one-pile-of-facts)
- [Step 1: separate what the data means from how it is stored](#step-1-separate-what-the-data-means-from-how-it-is-stored)
- [Step 2: a simple shape for the data, the table](#step-2-a-simple-shape-for-the-data-the-table)
- [Step 3: a small language of table operations](#step-3-a-small-language-of-table-operations)
- [Step 4: a language people can write, SQL](#step-4-a-language-people-can-write-sql)
- [Step 5: many users at once, and crashes, handled by transactions](#step-5-many-users-at-once-and-crashes-handled-by-transactions)
- [Step 6: two kinds of work, OLTP and OLAP](#step-6-two-kinds-of-work-oltp-and-olap)
- [Step 7: where the data actually lives, disks, pages and buffers](#step-7-where-the-data-actually-lives-disks-pages-and-buffers)
- [Step 8: finding things fast, indexes](#step-8-finding-things-fast-indexes)
- [Step 9: doing big operations with little memory, sorting and joins](#step-9-doing-big-operations-with-little-memory-sorting-and-joins)
- [Step 10: data that isn't a list of rows, space and similarity](#step-10-data-that-isnt-a-list-of-rows-space-and-similarity)
- [Step 11: data with a loose shape, XML](#step-11-data-with-a-loose-shape-xml)
- [Step 12: new hardware, new storage engines](#step-12-new-hardware-new-storage-engines)
- [Step 13: more than one machine, distribution and NoSQL](#step-13-more-than-one-machine-distribution-and-nosql)
- [Step 14: data that is mostly connections, graphs](#step-14-data-that-is-mostly-connections-graphs)
- [The thread through it all](#the-thread-through-it-all)

## The problem: many people, one pile of facts

Picture a small airline that keeps its bookings in a spreadsheet. On day one this works. By month three there are four copies of the file, two clerks have sold the same seat, a crash lost an afternoon of changes, and the finance team wants a report that takes an hour to compute by hand.

Every database idea in this story is an answer to one of those four pains:

1. **Sharing.** Many people read and change the same facts at once.
2. **Safety.** Facts must survive crashes and must never be half-updated.
3. **Asking questions.** People want answers, not files, and they want them fast.
4. **Scale.** The pile of facts grows past what one disk, one machine, or one data shape can hold.

A **database management system (DBMS)** is software that takes over these four jobs so that applications don't each solve them badly on their own. The rest of the story is about how it does that, one idea at a time, in the order the ideas become necessary.

## Step 1: separate what the data means from how it is stored

The first mistake of the spreadsheet airline is that every program knows exactly how the file is laid out. Move a column and every program breaks.

So the first idea is **data independence**: programs describe the data they want in terms of its meaning, and the DBMS decides how to store it. If the DBMS later changes the storage (adds an index, splits a file, moves to a new disk), the programs keep working.

![Three stacked levels: views on top, the conceptual level in the middle, the physical level below](figures/three-levels.svg)

*Programs talk to the top. The DBMS is free to change the bottom.*

*Example.* A program asks for "all bookings for flight 210". Today the DBMS answers by scanning a file. Tomorrow an administrator adds an index on flight number and the same request runs a thousand times faster. Nobody touched the program.

*In practice:* this separation is why you can upgrade PostgreSQL, add indexes, or move to faster storage without rewriting your application.

## Step 2: a simple shape for the data, the table

To separate meaning from storage we need a way to describe meaning. The answer that won, back in 1970, is the **relational model**: all data is stored as **relations**, which are tables whose rows (**tuples**) are facts and whose columns (**attributes**) have names and types.

A relation is a *set* of rows. There is no "first" row and no row number. That sounds like a small detail, but it is what frees the DBMS to store rows in whatever order is fastest.

To keep the facts trustworthy, the model adds **constraints**. A **key** is a set of columns whose values identify one row, so no two bookings can share a booking ID. A **foreign key** says that a value in one table must exist in another, so a booking cannot point to a flight that doesn't exist. The DBMS checks these on every change, so bad data is rejected at the door.

*Example.* `Flight(flight_no, origin, dest)` with key `flight_no`, and `Booking(booking_id, flight_no, seat)` with key `booking_id` and a foreign key from `Booking.flight_no` to `Flight`. Inserting a booking on flight 999, which doesn't exist, fails.

*In practice:* almost every business system, from banks to hospitals, still keeps its core records in tables with keys and foreign keys.

## Step 3: a small language of table operations

Once data is in tables, we want to combine tables to answer questions. **Relational algebra** is a set of operators that each take tables in and give one table out:

- **selection** keeps rows that satisfy a condition,
- **projection** keeps some columns,
- **union** and **difference** combine two tables with the same columns,
- **product** pairs every row of one table with every row of another,
- **join** is a product followed by a selection that matches rows up.

Because every operator returns a table, operators can be stacked like Lego bricks. That property, **closure**, is the whole trick. It also means the DBMS can rewrite a stack of operators into an equivalent, cheaper stack before running it.

*Example.* "Which flights have no bookings?" is all flight numbers minus the flight numbers that appear in `Booking`. That is one difference of two projections. No loops, no counters.

The algebra also has limits. It cannot follow a chain of unknown length, such as "every airport reachable from Riyadh by any number of flights". That needs recursion, which plain algebra doesn't have.

*In practice:* every SQL query you write is translated into an algebra-like plan inside the DBMS, and the optimizer reorders that plan before it runs.

## Step 4: a language people can write, SQL

Nobody wants to write algebra by hand, so the field settled on **SQL**, a declarative language: you say *what* you want, and the DBMS figures out *how* to get it.

```sql
SELECT f.dest, COUNT(*) AS bookings
FROM Flight f JOIN Booking b ON f.flight_no = b.flight_no
GROUP BY f.dest
HAVING COUNT(*) > 100;
```

SQL adds things the algebra lacks: grouping and aggregation (`COUNT`, `SUM`), sorting, and recursion. It also brings some surprises. A missing value is written **NULL**, and comparisons with NULL are neither true nor false but *unknown*. SQL tables are really **bags** (duplicates allowed) rather than sets, unless you ask for `DISTINCT`. These two facts explain most "why did my query return that?" moments.

*In practice:* SQL is the lingua franca of data. Analysts, backend developers, and data scientists all use it, and even many "NoSQL" systems now accept SQL-like queries.

## Step 5: many users at once, and crashes, handled by transactions

Back to the double-sold seat. Two clerks read "seat 12A is free" at the same moment and both sell it. The fix is the **transaction**: a group of reads and writes that the DBMS treats as one indivisible unit. Transactions promise four things, abbreviated **ACID**:

- **Atomicity:** all of it happens or none of it does.
- **Consistency:** constraints hold before and after.
- **Isolation:** concurrent transactions behave as if they ran one at a time.
- **Durability:** once committed, the change survives a crash.

Isolation is usually provided by **locking** (a transaction must lock a seat before changing it) and durability by **write-ahead logging** (describe the change in a log on disk *before* changing the data, so a crash can be repaired by replaying the log).

*In practice:* every bank transfer, ticket purchase, and online order rides on transactions.

## Step 6: two kinds of work, OLTP and OLAP

The airline now has two very different users. Clerks run many tiny transactions: "book seat 12A". Managers run a few huge questions: "average revenue per route per month over five years". The first kind is **OLTP** (online transaction processing), the second **OLAP** (online analytical processing).

Running both on the same system makes both slow, so companies copy the data into a separate **data warehouse** built for analysis. Data is extracted, cleaned, and loaded (**ETL**), often arranged in a **star schema**: one big table of facts (each ticket sold) surrounded by small dimension tables (date, route, customer).

Analysts think of this data as a **cube**: revenue indexed by date, route, and customer type. They **roll up** (from month to year), **drill down** (from year to month), and **slice** (only Riyadh flights). SQL supports this with `GROUP BY ROLLUP` and `GROUP BY CUBE`, and with **window functions** that compute running totals and rankings. Because cube queries are expensive, warehouses precompute some answers as **materialized views**. Choosing which ones is an optimization problem in its own right.

![A three by three by three cube with axes date, fare class and route, one cell highlighted](figures/data-cube.svg)

*A small cube. Here the third side is the fare class; any way of slicing the facts can be a side.*

*Example.* A cube over three dimensions has $2^3 = 8$ possible groupings, from "group by everything" down to "one grand total".

*In practice:* business-intelligence dashboards, and cloud warehouses such as Snowflake, BigQuery and Redshift, are built on these ideas.

## Step 7: where the data actually lives, disks, pages and buffers

So far we have talked about meaning. Now we open the box. Data lives on disks or SSDs, which are slow compared to memory, and the DBMS reads and writes them in fixed-size chunks called **pages**. The central fact of database performance is:

> The cost of a query is roughly the number of pages it reads and writes.

A file of records is stored across pages. Inside a page, a **slotted page** layout keeps a small directory of where each record starts, so records can move inside the page without breaking references to them. Each record gets a **record ID**: its page number plus its slot number.

![A page with three records at the top, free space in the middle and a slot directory at the bottom](figures/slotted-page.svg)

*A slotted page.*

Memory holds a cache of pages called the **buffer pool**. When it is full and a new page is needed, a **replacement policy** (such as LRU, least recently used) chooses which page to evict. Policies matter: LRU behaves badly when a query scans a file slightly bigger than memory over and over, because each page is evicted just before it is needed again.

*In practice:* database tuning often starts with "how big is the buffer pool, and how many pages does this query read?"

## Step 8: finding things fast, indexes

Scanning every page to find one booking is wasteful. An **index** is an extra structure that maps a search key to the records holding it.

The workhorse is the **B+-tree**, a balanced tree whose nodes are pages. Because each node holds hundreds of keys, the tree is very shallow. Three or four levels index hundreds of millions of rows, so a lookup costs three or four page reads. B+-trees also keep keys sorted, so range queries ("bookings between June and August") are cheap.

![A B+-tree with root keys 20 and 40 and three linked leaves](figures/bplus-tree.svg)

*A very small B+-tree. A real node holds hundreds of keys, not two.*

The other option is a **hash index**, which sends each key to a bucket by a hash function. Lookups by exact value take about one page read, but ranges are not supported. **Extendible** and **linear hashing** let the table grow smoothly without rehashing everything at once.

*Example.* A B+-tree with 300 keys per node indexes $300^3 = 27$ million rows in three levels.

*In practice:* every primary key in PostgreSQL, MySQL and SQLite is backed by a B-tree, and hash indexes appear in in-memory systems and hash joins.

## Step 9: doing big operations with little memory, sorting and joins

Some operations touch whole tables: sorting for `ORDER BY`, removing duplicates, and above all **joins**. Tables are usually far bigger than memory, so the DBMS uses algorithms designed around page counts.

**External merge sort** sorts chunks that fit in memory, writes them out as sorted runs, then merges many runs at a time. With a decent amount of memory, even huge files are sorted in two or three passes over the data.

For joins, the DBMS chooses among several algorithms:

- **nested loops:** for each page of one table, scan the other (simple, and good when one side is tiny),
- **index nested loops:** use an index on the inner table to jump to matches,
- **sort-merge join:** sort both tables on the join key and walk through them together,
- **hash join:** split both tables into matching partitions by hashing, then join each pair in memory.

![Bar chart of the I/O cost of six join algorithms on one example](figures/join-costs.svg)

*One join of a 1,000-page table with a 500-page table, with 52 pages of memory. The choice of algorithm changes the cost by a factor of more than ten thousand.*

The **query optimizer** estimates the cost of each plan in page reads and picks the cheapest. That is why the declarative promise of Step 4 works: you wrote *what*, and the optimizer chose *how*.

*In practice:* when a query is slow, `EXPLAIN` shows which of these algorithms the optimizer picked and why.

## Step 10: data that isn't a list of rows, space and similarity

Some questions don't fit a B+-tree. "Which gates are within 200 metres of me?" is about two-dimensional space. A one-dimensional sorted order cannot keep nearby points together in both directions at once.

The **R-tree** solves this by grouping nearby objects into rectangles, and rectangles into bigger rectangles. A search only descends into rectangles that overlap the query region. For "nearest gate", the search visits rectangles in order of their **minimum possible distance** to you and stops as soon as no unvisited rectangle could beat the best answer so far.

![Twelve small rectangles grouped into three dashed rectangles, and the R-tree that stores them](figures/rtree.svg)

*Objects on the left, the tree that indexes them on the right.*

When the data has hundreds of dimensions, such as image or text embeddings, these trees fail: in high dimensions almost all points are about equally far apart. The escape is **approximate nearest-neighbour search**. **Locality-sensitive hashing (LSH)** uses hash functions that tend to put close points in the same bucket, trading a little accuracy for a huge speedup.

*In practice:* map apps use spatial indexes, and vector databases behind search and AI assistants use approximate nearest-neighbour indexes.

## Step 11: data with a loose shape, XML

Not all data has a fixed schema. Documents, configuration files and data exchanged between companies are often trees with optional parts. **XML** represents such **semi-structured data** as nested, labelled elements. **XPath** navigates the tree ("every `title` under any `book`"), and **XQuery** builds new documents from old ones, the way SQL builds tables from tables. XML can be stored inside a relational database by shredding the tree into tables, or kept in a native tree store.

*In practice:* XML still powers office file formats, many enterprise and government data exchanges, and configuration systems. Its younger cousin JSON fills the same role on the web.

## Step 12: new hardware, new storage engines

The B+-tree was designed for spinning disks where reads and writes cost about the same. Two modern pressures changed that.

First, many systems are write-heavy: logs, sensor readings, social feeds. Updating a B+-tree in place means random writes. The **log-structured merge tree (LSM tree)** instead collects writes in memory, flushes them as sorted immutable files, and merges files in the background. Writes become sequential and fast. Reads may have to check several files, so each file carries a **Bloom filter**, a tiny structure that answers "this key is definitely not here" without reading the file.

![Writes go to the memtable and the log, then are flushed to L0 and compacted into larger levels](figures/lsm-tree.svg)

*An LSM tree.*

Second, analytics reads a few columns of very many rows. Storing rows together wastes I/O on columns nobody asked for. **Column stores** keep each column in its own file. A query reads only the columns it needs, similar values sit next to each other and compress extremely well, and the CPU can process a column in tight vectorized loops.

*Example.* A query that sums one column of a 50-column table reads about one fiftieth of the data in a column store, before compression shrinks it further.

*In practice:* RocksDB and Cassandra use LSM trees, and DuckDB, Snowflake and Parquet files use columnar layouts.

## Step 13: more than one machine, distribution and NoSQL

Eventually one machine is not enough. Data is **partitioned** (sharded) across many machines so each holds a slice, and **replicated** so that losing a machine loses nothing. **Consistent hashing** assigns keys to machines in a way that moves only a small fraction of the keys when a machine joins or leaves.

![A ring of hash values with three machines, four keys and a new machine at 55](figures/hash-ring.svg)

*Consistent hashing: machines and keys sit on one ring.*

Distribution forces a hard choice. If the network splits the machines into two groups, each group must either keep answering, possibly with stale data, or refuse until the split heals. The **CAP theorem** states this trade-off: under a network partition you cannot have both consistency and availability. Systems pick a point on the spectrum, from **strong consistency**, kept by consensus protocols such as Raft, to **eventual consistency**, where replicas agree sooner or later. Many let you tune this per request with **quorums**: with three replicas, writing to two and reading from two guarantees that every read sees the latest write.

The **NoSQL** family (key-value stores, document stores, wide-column stores) relaxed the relational model and full ACID in exchange for this kind of scale and flexibility. Newer cloud-native systems try to win back SQL and transactions while keeping the scale.

*In practice:* Amazon's shopping cart, Netflix's viewing history and many mobile app backends run on these designs.

## Step 14: data that is mostly connections, graphs

Finally, some data is mostly about relationships: who knows whom, which drug targets which protein, which page links to which. Tables can store this, but questions like "friends of friends of friends" become long chains of joins.

**RDF** stores knowledge as **triples**: subject, predicate, object, as in *(Aspirin, treats, Headache)*. **SPARQL** queries them by matching graph patterns with variables, which under the hood is still a set of joins. **Property graphs**, used by Neo4j and the newer SQL/PGQ standard, attach key-value properties to nodes and edges. For whole-graph analytics such as PageRank, systems like Pregel run computations "vertex by vertex" across many machines.

![Drugs, proteins and conditions as nodes, with treats, targets and involvedIn edges](figures/rdf-graph.svg)

*A handful of triples drawn as a graph.*

*In practice:* knowledge graphs at search engines, fraud detection, and biomedical research all run on graph data.

## The thread through it all

Look back and the same two ideas keep returning.

The first is **separating what from how**. Data independence in Step 1, declarative SQL in Step 4, and the optimizer in Step 9 all let people ask questions without caring about storage, which leaves the system free to improve the storage underneath.

The second is **counting the expensive thing**. On spinning disks that was page reads. In column stores it is bytes scanned, in LSM trees it is write amplification, and in distributed systems it is network round trips. Every structure in this story, from B+-trees to Bloom filters to quorums, is a clever way to do less of whatever is most expensive at the time.

The rest of these notes takes each step in turn, with definitions, formulas and worked examples.
