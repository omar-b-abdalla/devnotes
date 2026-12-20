---
status: "published"
---

# Chapter 4: OLAP and Data Warehouses

## Table of Contents

- [Objectives](#objectives)
- [4.1 Two kinds of workload](#41-two-kinds-of-workload)
- [4.2 Warehouses, marts, lakes and lakehouses](#42-warehouses-marts-lakes-and-lakehouses)
- [4.3 The multidimensional model](#43-the-multidimensional-model)
  - [Star and snowflake schemas](#star-and-snowflake-schemas)
- [4.4 OLAP operations](#44-olap-operations)
- [4.5 Grouping sets, ROLLUP and CUBE](#45-grouping-sets-rollup-and-cube)
  - [Example 4.1: counting groupings](#example-41-counting-groupings)
- [4.6 Window functions](#46-window-functions)
  - [Example 4.2: a running total](#example-42-a-running-total)
- [4.7 ROLAP versus MOLAP](#47-rolap-versus-molap)
- [4.8 Materialized views](#48-materialized-views)
  - [The greedy algorithm](#the-greedy-algorithm)
  - [Example 4.3: greedy selection](#example-43-greedy-selection)
  - [Keeping views up to date](#keeping-views-up-to-date)
- [4.9 Indexes for warehouses](#49-indexes-for-warehouses)
  - [Bitmap indexes](#bitmap-indexes)
  - [Example 4.4: bitmap index](#example-44-bitmap-index)
  - [Join indexes](#join-indexes)
- [4.10 Where this lives today](#410-where-this-lives-today)
- [Key ideas](#key-ideas)

## Objectives

- Contrast OLTP and OLAP workloads and explain why they are separated
- Describe a data warehouse, ETL versus ELT, data marts, data lakes and lakehouses
- Model data as facts, measures, dimensions and hierarchies, in star and snowflake schemas
- Use roll-up, drill-down, slice, dice and pivot
- Count and write `GROUPING SETS`, `ROLLUP` and `CUBE` queries
- Use window functions for rankings, running totals and comparisons with neighbouring rows
- Compare ROLAP and MOLAP
- Choose materialized views with the greedy algorithm
- Explain bitmap indexes and join indexes

## 4.1 Two kinds of workload

**OLTP (online transaction processing)** is the day-to-day work of an application: insert an order, update a balance, look up a customer. Each transaction touches a few rows, there are very many of them, and they must be fast and ACID.

**OLAP (online analytical processing)** is asking questions about the business: total sales per region per quarter, the trend of returns over five years. Each query reads millions of rows but only a few columns, and there are few of them.

| | OLTP | OLAP |
|-|------|------|
| typical operation | read/write a few rows | read and aggregate many rows |
| data | current | historical |
| users | many clerks and apps | few analysts |
| design goal | throughput, no anomalies | query speed |
| schema | normalized | denormalized, star schema |

Running a five-year aggregate on the live order system would slow down every customer. So analytical data is copied into a separate system.

## 4.2 Warehouses, marts, lakes and lakehouses

A **data warehouse** is a database built for analysis that integrates data from many operational sources, keeps history, and is mostly read-only.

Data reaches it by **ETL**: **extract** from the sources, **transform** (clean, deduplicate, convert units, match identifiers), **load** into the warehouse. In **ELT** the raw data is loaded first and transformed inside the warehouse using its own compute, which became the norm once cloud warehouses made compute cheap.

A **data mart** is a smaller warehouse for one department, such as marketing.

A **data lake** stores raw files of any format (logs, JSON, images, Parquet) cheaply, with the schema applied only when the data is read ("schema on read"). Lakes are flexible but easily turn into swamps.

A **lakehouse** puts a table layer on top of lake files: open columnar files (Chapter 10) plus a metadata layer that adds schemas, transactions and versioning. Delta Lake, Apache Iceberg and Apache Hudi are examples.

![Operational sources feed an ETL step, which loads a warehouse that serves data marts and dashboards](figures/warehouse-pipeline.svg)

*The warehouse sits between the systems that record the business and the people who analyse it.*

## 4.3 The multidimensional model

Analysts think of data as a **cube**.

- A **fact** is one event being measured, such as one ticket sale.
- A **measure** is a numeric value of the fact that can be aggregated, such as price or number of seats.
- A **dimension** is a way of slicing the facts, such as date, route or customer.
- A **hierarchy** orders levels within a dimension, such as day → month → quarter → year, or airport → city → country.

![A three by three by three cube with axes date, fare class and route, one cell highlighted](figures/data-cube.svg)

*One highlighted cell: the revenue for one date, one route and one fare class.*

### Star and snowflake schemas

In a **star schema**, one central **fact table** holds the measures plus a foreign key to each dimension, and each dimension is one denormalized table.

```
Sales(date_id, route_id, fare_id, customer_id, seats, revenue)   -- fact
Date(date_id, day, month, quarter, year)                         -- dimension
Route(route_id, origin, dest, origin_country, dest_country)      -- dimension
```

In a **snowflake schema**, dimensions are normalized into several tables (for example `Route → City → Country`). That saves space but adds joins. Star schemas are more common because dimension tables are small compared with the fact table.

## 4.4 OLAP operations

- **Roll-up:** aggregate to a coarser level of a hierarchy (month → year), or drop a dimension.
- **Drill-down:** the reverse, going to a finer level (year → month).
- **Slice:** fix one dimension to one value (only 2026).
- **Dice:** restrict several dimensions to ranges (2025–2026, Gulf routes, economy).
- **Pivot:** rotate the view, turning row headers into column headers.

## 4.5 Grouping sets, ROLLUP and CUBE

A plain `GROUP BY` computes one grouping. Reports often need several at once: per route and year, per route, per year, and the grand total.

**`GROUPING SETS`** lists the groupings explicitly:

```sql
SELECT route, year, SUM(revenue)
FROM Sales
GROUP BY GROUPING SETS ((route, year), (route), (year), ());
```

Columns not in a row's grouping come out as NULL. The function `GROUPING(col)` returns 1 when the NULL means "all values" rather than a real NULL in the data.

**`ROLLUP(a, b, c)`** is shorthand for the prefixes of the list:

$$
\lbrace (a,b,c),\ (a,b),\ (a),\ () \rbrace
$$

That is $d + 1$ groupings for $d$ columns. ROLLUP suits hierarchies: `ROLLUP(year, quarter, month)`.

**`CUBE(a, b, c)`** is every subset of the columns:

$$
2^d \text{ groupings for } d \text{ columns}
$$

### Example 4.1: counting groupings

For dimensions route, year and fare class:

- `ROLLUP(route, year, fare)` gives $3 + 1 = 4$ groupings.
- `CUBE(route, year, fare)` gives $2^3 = 8$ groupings: all three, the three pairs, the three singles, and the grand total.

If each dimension has a hierarchy with $h_i$ levels (not counting "all"), the full cube over all levels has

$$
\prod_{i=1}^{d} (h_i + 1)
$$

groupings. With date (day, month, year: $h=3$) and route (airport, country: $h=2$), that is $4 \times 3 = 12$.

The order of columns matters in ROLLUP but not in CUBE: `ROLLUP(a, b)` includes $(a)$ but not $(b)$.

## 4.6 Window functions

`GROUP BY` collapses each group into one row. A **window function** computes an aggregate over a set of related rows but **keeps every row**.

```sql
SELECT month, revenue,
       SUM(revenue) OVER (ORDER BY month
                          ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS running,
       LAG(revenue) OVER (ORDER BY month) AS prev,
       RANK() OVER (ORDER BY revenue DESC) AS rnk
FROM Monthly;
```

- `PARTITION BY` splits rows into independent windows, like a group that is not collapsed.
- `ORDER BY` inside `OVER` orders rows within the window.
- The **frame** (`ROWS BETWEEN ...`) chooses which neighbouring rows to aggregate.
- `LAG` and `LEAD` read the previous or next row's value.
- `RANK` leaves gaps after ties (1, 2, 2, 4). `DENSE_RANK` doesn't (1, 2, 2, 3). `ROW_NUMBER` numbers rows uniquely and breaks ties arbitrarily.

### Example 4.2: a running total

`Monthly(month, revenue)` = (1, 50), (2, 70), (3, 70), (4, 40).

| month | revenue | running | prev | rnk |
|------:|--------:|--------:|-----:|----:|
| 1 | 50 | 50  | NULL | 3 |
| 2 | 70 | 120 | 50   | 1 |
| 3 | 70 | 190 | 70   | 1 |
| 4 | 40 | 230 | 70   | 4 |

Months 2 and 3 tie for rank 1, so the next rank is 3, and month 4 gets 4.

Without an explicit frame, `ORDER BY` in a window defaults to `RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`, which treats rows with equal sort keys as peers that share one running value. Write the frame explicitly when that matters.

## 4.7 ROLAP versus MOLAP

**ROLAP (relational OLAP)** stores the cube as relational tables (a star schema) and answers OLAP operations with SQL. It scales to large, sparse data and uses existing database technology.

**MOLAP (multidimensional OLAP)** stores the cube as a multidimensional array, with one cell per combination of dimension values. Lookups are direct array indexing and very fast. But a sparse cube wastes space on empty cells: 10,000 customers × 1,000 products × 365 days is $3.65 \times 10^9$ cells, and most of them are empty.

**HOLAP** combines the two: detailed data in relational tables, aggregates in arrays.

## 4.8 Materialized views

Cube queries are expensive, so warehouses **precompute** some aggregates and store them as **materialized views**. A query that asks for sales per year can be answered from a stored "sales per month" view by rolling up, instead of scanning the fact table.

The groupings form a **lattice**: a view $v$ can answer a query $w$ if $w$'s grouping columns are a subset of $v$'s. The full grouping is at the top and the grand total is at the bottom.

![The lattice of the eight groupings of route, day and fare class, with their sizes](figures/view-lattice.svg)

*The sizes are the ones used in Example 4.3 below, and the blue boxes are the views the greedy algorithm ends up storing.*

Materializing every view takes too much space and update time, so we choose $k$ of them.

### The greedy algorithm

Cost model: answering query $w$ costs the size (number of rows) of the smallest materialized view that can answer it. The top view is always materialized.

The **benefit** of adding view $v$ to the selected set $S$ is the total saving over all queries $v$ can answer:

$$
B(v, S) = \sum_{w \preceq v} \max\big(0,\ C_S(w) - |v|\big)
$$

where $C_S(w)$ is the current cost of $w$ and $w \preceq v$ means $v$ can answer $w$. The greedy algorithm adds the view with the largest benefit, $k$ times.

### Example 4.3: greedy selection

Dimensions route (r), day (d) and fare class (f), with view sizes in rows:

| view | rdf | rd | rf | df | r | d | f | ∅ |
|------|----:|---:|---:|---:|--:|--:|--:|--:|
| size | 1,000,000 | 500,000 | 20,000 | 300,000 | 5,000 | 3,650 | 5 | 1 |

Start with $S = \lbrace \text{rdf} \rbrace$, so every query costs 1,000,000 and the total is 8,000,000.

**Round 1.** The benefit of `rf`: it can answer rf, r, f and ∅, and each saves $1{,}000{,}000 - 20{,}000 = 980{,}000$, so

$$
B(rf) = 4 \times 980{,}000 = 3{,}920{,}000
$$

For comparison, $B(rd) = 4 \times 500{,}000 = 2{,}000{,}000$, $B(df) = 4 \times 700{,}000 = 2{,}800{,}000$, and each one-dimension view saves less than 2,000,000 (for example $B(f) = 2 \times 999{,}995 = 1{,}999{,}990$). Pick **rf**.

**Round 2.** Now r, f and ∅ cost 20,000. The benefit of `df`: df and d each save $1{,}000{,}000 - 300{,}000 = 700{,}000$, while f and ∅ already cost less than 300,000 and save nothing:

$$
B(df) = 2 \times 700{,}000 = 1{,}400{,}000
$$

$B(rd) = 1{,}000{,}000$ (only rd and d save 500,000 each), and $B(d) = 1{,}000{,}000 - 3{,}650 + 20{,}000 - 3{,}650 = 1{,}012{,}700$. Pick **df**.

After two picks the total cost is $1{,}000{,}000 + 1{,}000{,}000 + 20{,}000 + 300{,}000 + 20{,}000 + 300{,}000 + 20{,}000 + 20{,}000 = 2{,}680{,}000$, down from 8,000,000.

Greedy is not always optimal, but its benefit is guaranteed to be at least $1 - 1/e \approx 63\%$ of the best possible choice of $k$ views.

### Keeping views up to date

A materialized view goes stale when base data changes. It can be recomputed from scratch, or maintained **incrementally** by applying only the changes. `SUM` and `COUNT` are easy to maintain incrementally. `MAX` is not, when the current maximum is deleted. The total update cost is **not monotonic** in the set of views: adding a view always costs space, but it can *lower* the update cost, because other views can then be refreshed from it instead of from the fact table. Say two views are each refreshed from the fact table at a cost of 500, so 1,000 in total. Add a third view that costs 500 to refresh and from which the other two can be refreshed for 40 each. The total is now $500 + 2 \times 40 = 580$. This is also why a greedy algorithm that watches update cost can do badly: it has no natural point at which to stop.

## 4.9 Indexes for warehouses

### Bitmap indexes

For a column with few distinct values, keep one **bitmap** per value: bit $i$ is 1 if row $i$ has that value.

### Example 4.4: bitmap index

`fare` column for 6 rows: E, B, E, F, E, B.

| value | bitmap |
|-------|--------|
| E | 101010 |
| B | 010001 |
| F | 000100 |

"fare = E OR fare = F" is the bitwise OR $101010 \lor 000100 = 101110$: rows 1, 3, 4 and 5. Combining conditions on several columns is a bitwise AND, which CPUs do 64 bits at a time.

Size: with $n$ rows and $v$ distinct values, the index takes $n \cdot v$ bits before compression. For a million rows and 5 fare classes that is 5 million bits, about 625 KB. Bitmaps compress very well (run-length encoding), which makes them practical even for moderate $v$. They are expensive to update, which is acceptable in a mostly read-only warehouse.

### Join indexes

A **join index** precomputes a join. For a star schema, it stores for each dimension value the list of fact-table rows that join with it, so "sales where route.country = 'Egypt'" can find the matching fact rows without performing the join. A **bitmapped join index** stores that list as a bitmap over the fact rows.

## 4.10 Where this lives today

- Cloud warehouses (Snowflake, BigQuery, Redshift) and embedded analytics (DuckDB) all support `ROLLUP`, `CUBE` and window functions.
- Materialized views exist in most systems, and some rewrite queries to use them automatically.
- **Semantic layers** in BI tools define measures and dimensions once ("revenue = sum of price × seats") and generate SQL from them. They are the modern form of the cube.

## Key ideas

- OLTP and OLAP have opposite needs, so analytics runs on a separate **warehouse**.
- Model analytics as **facts, measures, dimensions and hierarchies**, usually in a **star schema**.
- `ROLLUP` over $d$ columns gives $d+1$ groupings, `CUBE` gives $2^d$, and hierarchies give $\prod (h_i + 1)$.
- **Window functions** aggregate without collapsing rows.
- **Greedy** view selection adds the view with the largest benefit, one at a time.
- **Bitmap indexes** turn multi-condition filters into fast bitwise operations.
