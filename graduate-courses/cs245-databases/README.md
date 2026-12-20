---
subject: "Databases"
topic: "Systems and data"
course: "KAUST CS 245, Fall 2026"
order: 1
summary: "From the relational model and SQL to storage, indexes, column stores, vector search and graph data."
---

# CS 245: Databases

Notes from my graduate databases course at KAUST (Fall 2026). They contain no course slides, instructor figures, assignment solutions or exam material.

Start with **[the story](story.md)** if you are new to the subject: it tells the whole field as one story, from the problem databases solve to graph data, in about 20 minutes of reading. Then read the chapters in order, or jump to the one you need.

| # | Chapter | What it covers |
|--:|---------|----------------|
| 0 | [The story](story.md) | the whole subject, problem first |
| 1 | [Why Database Systems Exist](chapter-1.md) | schemas, data independence, ACID, locking, logging |
| 2 | [The Relational Model and Relational Algebra](chapter-2.md) | keys, constraints, operators, size bounds, idioms, identities |
| 3 | [SQL](chapter-3.md) | evaluation order, bags, NULL and three-valued logic, grouping, subqueries, recursion |
| 4 | [OLAP and Data Warehouses](chapter-4.md) | star schemas, ROLLUP and CUBE, window functions, view selection, bitmap indexes |
| 5 | [Storage: Disks, Pages, Files and Buffers](chapter-5.md) | disk timing, buffer replacement, slotted pages, index classification |
| 6 | [Indexes: B+-Trees and Hashing](chapter-6.md) | B+-trees, extendible and linear hashing |
| 7 | [Query Processing: Sorting and Joins](chapter-7.md) | external sort, join algorithms and their costs |
| 8 | [Spatial and Similarity Search](chapter-8.md) | R-trees, nearest neighbours, LSH |
| 9 | [Semi-Structured Data and XML](chapter-9.md) | DTD, XML Schema, XPath, XQuery, storage |
| 10 | [Modern Storage Engines: LSM Trees and Column Stores](chapter-10.md) | LSM trees, Bloom filters, learned indexes, columnar formats |
| 11 | [Distributed and NoSQL Databases](chapter-11.md) | partitioning, replication, CAP, quorums, Raft |
| 12 | [Graph Data: RDF, SPARQL and Property Graphs](chapter-12.md) | triples, SPARQL, property graphs, Pregel |

## Conventions

- **Bold** marks a term at the point where it is defined.
- Every figure is drawn by code. The script is [figures/make_figures.py](figures/make_figures.py): run it to redraw them all.
- Every number in a worked example was recomputed in code (SQL examples were run in DuckDB).
