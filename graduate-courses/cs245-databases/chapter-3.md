---
status: "published"
---

# Chapter 3: SQL

## Table of Contents

- [Objectives](#objectives)
- [3.1 The running example](#31-the-running-example)
- [3.2 The basic query and its evaluation order](#32-the-basic-query-and-its-evaluation-order)
  - [From SQL to algebra](#from-sql-to-algebra)
- [3.3 Bags, not sets](#33-bags-not-sets)
  - [Example 3.1: bag difference](#example-31-bag-difference)
- [3.4 NULL and three-valued logic](#34-null-and-three-valued-logic)
  - [Example 3.2: rows that vanish](#example-32-rows-that-vanish)
- [3.5 Aggregation](#35-aggregation)
  - [Example 3.3: aggregates and NULL](#example-33-aggregates-and-null)
- [3.6 Grouping](#36-grouping)
  - [Example 3.4: grouping with NULLs](#example-34-grouping-with-nulls)
  - [WHERE versus HAVING](#where-versus-having)
- [3.7 Joins](#37-joins)
  - [Example 3.5: a WHERE that undoes an outer join](#example-35-a-where-that-undoes-an-outer-join)
- [3.8 Subqueries](#38-subqueries)
  - [The NOT IN trap](#the-not-in-trap)
  - [The ALL trap](#the-all-trap)
- [3.9 Division in SQL](#39-division-in-sql)
- [3.10 Views](#310-views)
- [3.11 Recursion](#311-recursion)
  - [Example 3.6: reachable cities](#example-36-reachable-cities)
- [3.12 SQL versus Python and pandas](#312-sql-versus-python-and-pandas)
- [Key ideas](#key-ideas)

## Objectives

- Read a `SELECT` query in the order the DBMS evaluates it
- Translate SQL queries to relational algebra and back
- Explain bag semantics and the difference between `UNION` and `UNION ALL`
- Use three-valued logic to predict what NULL does to `WHERE`, aggregates and subqueries
- Write grouping queries and know when to use `WHERE` versus `HAVING`
- Use subqueries with `IN`, `EXISTS`, `ANY` and `ALL`, and recognize the NULL traps
- Write recursive queries and views
- Know where SQL's model differs from Python or pandas

## 3.1 The running example

Throughout this chapter we use two small tables.

`Emp(name, dept, salary)`:

| name | dept | salary |
|------|------|-------:|
| Ali  | CS   | 100 |
| Mona | CS   | 120 |
| Omar | EE   | NULL |
| Sara | NULL | 90 |

`Dept(dept, building)`:

| dept | building |
|------|----------|
| CS   | B1 |
| EE   | B2 |
| ME   | B3 |

## 3.2 The basic query and its evaluation order

```sql
SELECT   dept, AVG(salary) AS avg_sal
FROM     Emp
WHERE    salary > 50
GROUP BY dept
HAVING   COUNT(*) >= 2
ORDER BY avg_sal DESC;
```

The clauses are written in one order and **evaluated** in another:

1. `FROM`: form the input table (a product or join of the listed tables)
2. `WHERE`: keep rows that satisfy the condition
3. `GROUP BY`: split the remaining rows into groups
4. `HAVING`: keep groups that satisfy the condition
5. `SELECT`: compute the output columns
6. `DISTINCT`: remove duplicates, if requested
7. `ORDER BY`: sort the result

This order explains many rules. `WHERE` cannot mention `AVG(salary)`, because groups don't exist yet when `WHERE` runs. An alias defined in `SELECT` (like `avg_sal`) can usually be used in `ORDER BY` but not in `WHERE`.

### From SQL to algebra

A basic `SELECT L FROM R1, R2 WHERE c` is the algebra expression

$$
\pi_L\big(\sigma_c(R_1 \times R_2)\big)
$$

except that SQL's projection keeps duplicates (see the next section) unless you write `DISTINCT`.

## 3.3 Bags, not sets

SQL tables and query results are **bags** (multisets): the same row may appear several times. This is a deliberate choice, because removing duplicates costs a sort or a hash.

- `SELECT dept FROM Emp` returns CS, CS, EE, NULL: four rows.
- `SELECT DISTINCT dept FROM Emp` returns CS, EE, NULL: three rows.

The set operators come in two versions:

| Operator | Set version (default) | Bag version |
|----------|----------------------|-------------|
| union | `UNION` removes duplicates | `UNION ALL`: counts add, $m + n$ |
| intersection | `INTERSECT` | `INTERSECT ALL`: count is $\min(m, n)$ |
| difference | `EXCEPT` | `EXCEPT ALL`: count is $\max(0, m - n)$ |

Here $m$ and $n$ are the number of copies of a given row on each side.

### Example 3.1: bag difference

Left = {a, a, a, b}, right = {a, b, b}.

- `EXCEPT ALL`: a appears $\max(0, 3-1) = 2$ times and b appears $\max(0, 1-2) = 0$ times. Result {a, a}.
- `EXCEPT`: first make both sides sets, giving {a, b} minus {a, b} = {}.

Some laws that hold for sets fail for bags. For example, $R \cup R = R$ is true for sets, but `R UNION ALL R` doubles every count.

## 3.4 NULL and three-valued logic

Any comparison involving NULL, such as `salary > 50` when salary is NULL, evaluates to **UNKNOWN**, not TRUE or FALSE. SQL therefore uses **three-valued logic**.

| p | q | p AND q | p OR q |
|---|---|---------|--------|
| T | U | U | T |
| F | U | F | U |
| U | U | U | U |

and NOT U = U.

A helpful way to remember it: treat T = 1, U = ½, F = 0. Then AND is the minimum, OR is the maximum, and NOT x is $1 - x$.

**The rule that matters most:** `WHERE` and `HAVING` keep a row only if the condition is **TRUE**. UNKNOWN rows are dropped, just like FALSE rows.

### Example 3.2: rows that vanish

```sql
SELECT name FROM Emp WHERE salary > 95 OR salary <= 95;
```

This looks like it should return everyone, since every number is either above or at most 95. It returns Ali, Mona and Sara, but **not Omar**: for Omar both comparisons are UNKNOWN, and U OR U = U.

To test for NULL you must write `salary IS NULL`. `salary = NULL` is always UNKNOWN, even when salary is NULL.

## 3.5 Aggregation

Aggregate functions summarize a column: `COUNT`, `SUM`, `AVG`, `MIN`, `MAX`.

**All aggregates except `COUNT(*)` ignore NULLs.**

### Example 3.3: aggregates and NULL

On `Emp`:

| Expression | Result | Why |
|------------|-------:|-----|
| `COUNT(*)` | 4 | counts rows |
| `COUNT(salary)` | 3 | skips Omar's NULL |
| `COUNT(DISTINCT dept)` | 2 | CS, EE; NULL is skipped |
| `SUM(salary)` | 310 | $100 + 120 + 90$ |
| `AVG(salary)` | 103.33 | $310 / 3$, not $310 / 4$ |

So `AVG(salary)` and `SUM(salary) / COUNT(*)` ($310/4 = 77.5$) give different answers whenever the column has NULLs.

On an **empty** input, `COUNT` returns 0 and every other aggregate returns NULL.

## 3.6 Grouping

`GROUP BY` splits rows into groups that agree on the grouping columns. Each group produces one output row. **All NULLs in a grouping column form one group**, even though NULL = NULL is UNKNOWN elsewhere.

### Example 3.4: grouping with NULLs

```sql
SELECT dept, COUNT(*) AS n, AVG(salary) AS avg_sal
FROM Emp
GROUP BY dept;
```

| dept | n | avg_sal |
|------|--:|--------:|
| CS   | 2 | 110 |
| EE   | 1 | NULL |
| NULL | 1 | 90 |

EE's average is NULL because its only salary is NULL.

**The rule of grouping:** in the `SELECT` list, every column must either be a grouping column or be inside an aggregate. Otherwise the query asks for "the" name of a group that has several names.

### WHERE versus HAVING

- `WHERE` filters **rows**, before grouping.
- `HAVING` filters **groups**, after grouping, and can use aggregates.

A condition that does not use an aggregate can go in either, but putting it in `WHERE` is usually cheaper, because fewer rows reach the grouping step.

## 3.7 Joins

```sql
SELECT e.name, d.building
FROM Emp e JOIN Dept d ON e.dept = d.dept;
```

returns Ali/B1, Mona/B1 and Omar/B2. Sara disappears because her dept is NULL, and NULL = 'CS' is UNKNOWN. Department ME disappears because no employee matches it.

**Outer joins** keep unmatched rows and pad them with NULLs:

- `LEFT JOIN` keeps every row of the left table: Sara appears with building NULL.
- `RIGHT JOIN` keeps every row of the right table: ME appears with name NULL.
- `FULL JOIN` keeps both.

### Example 3.5: a WHERE that undoes an outer join

```sql
SELECT d.dept, e.name
FROM Dept d LEFT JOIN Emp e ON d.dept = e.dept
WHERE e.salary > 50;
```

The left join produces ME with `e.salary` NULL. Then `WHERE` drops that row, because NULL > 50 is UNKNOWN. (It drops EE's row too, since Omar's salary is NULL.) The outer join has quietly become an inner join. To keep ME, move the condition into the `ON` clause.

## 3.8 Subqueries

A subquery is a query inside another query.

- `x IN (subquery)`: x equals some value in the result.
- `EXISTS (subquery)`: the result is non-empty.
- `x > ANY (subquery)`: x is greater than at least one value.
- `x > ALL (subquery)`: x is greater than every value.

A **correlated** subquery refers to the outer query's row:

```sql
SELECT e.name
FROM Emp e
WHERE e.salary > (SELECT AVG(salary) FROM Emp x WHERE x.dept = e.dept);
```

Conceptually it is evaluated once per outer row. In practice the optimizer usually rewrites it into a join with a grouped subquery, so **a correlated subquery is not a loop**. It is a declarative description that the DBMS is free to run any way it likes.

### The NOT IN trap

```sql
SELECT name FROM Emp WHERE dept NOT IN (SELECT dept FROM Closed);
```

If `Closed` contains `('EE')` and `(NULL)`, this returns **no rows at all**. For Ali, `'CS' NOT IN ('EE', NULL)` means `'CS' <> 'EE' AND 'CS' <> NULL`, which is TRUE AND UNKNOWN = UNKNOWN. Omar's row is FALSE, because `'EE'` really is in the list, and every other row ends up UNKNOWN. `WHERE` keeps neither.

`NOT EXISTS` doesn't have this problem, because `EXISTS` is always TRUE or FALSE:

```sql
SELECT name FROM Emp e
WHERE NOT EXISTS (SELECT * FROM Closed c WHERE c.dept = e.dept);
```

This returns Ali, Mona and Sara.

### The ALL trap

"Highest-paid employee":

```sql
SELECT name FROM Emp WHERE salary >= ALL (SELECT salary FROM Emp);
```

On our table this returns **nothing**. Mona's 120 >= NULL is UNKNOWN, so `>= ALL` is not TRUE for anyone. Filtering the subquery with `WHERE salary IS NOT NULL`, or using `MAX`, fixes it.

## 3.9 Division in SQL

"Students who took every core course" (Chapter 2, Example 2.3) is written with a double `NOT EXISTS`: there is no core course that the student did not take.

```sql
SELECT DISTINCT t.student
FROM Took t
WHERE NOT EXISTS (
    SELECT * FROM Core c
    WHERE NOT EXISTS (
        SELECT * FROM Took t2
        WHERE t2.student = t.student AND t2.course = c.course));
```

An alternative uses counting: group `Took` (restricted to core courses) by student and keep groups whose count equals the number of core courses.

## 3.10 Views

A **view** is a named query that can be used like a table.

```sql
CREATE VIEW CS_Emp AS
SELECT name, salary FROM Emp WHERE dept = 'CS';
```

A normal view stores no data. Queries against it are expanded into queries against the base tables. Views provide logical data independence (Chapter 1) and access control, since you can grant access to the view but not to the table. A **materialized view** stores its result and must be refreshed when the base data changes (Chapter 4).

## 3.11 Recursion

`WITH RECURSIVE` adds what relational algebra lacks: transitive closure.

### Example 3.6: reachable cities

`Flight(src, dst)` = {(RUH, JED), (JED, CAI), (CAI, IST), (DXB, RUH)}.

```sql
WITH RECURSIVE Reach(city) AS (
    SELECT dst FROM Flight WHERE src = 'RUH'
    UNION
    SELECT f.dst FROM Reach r JOIN Flight f ON f.src = r.city
)
SELECT city FROM Reach;
```

Iteration 1 gives {JED}, iteration 2 adds CAI, iteration 3 adds IST, and iteration 4 adds nothing, so evaluation stops. Result: {JED, CAI, IST}. Using `UNION` rather than `UNION ALL` matters when the graph has cycles, because it stops the same city being added forever.

## 3.12 SQL versus Python and pandas

If you think in Python loops or pandas, watch for these differences:

1. **Three-valued logic.** NaN in pandas compares False. NULL in SQL makes conditions UNKNOWN, and rows disappear from `WHERE`.
2. **No guaranteed order.** Without `ORDER BY`, row order is whatever the plan produced, and it can change between runs.
3. **Bags.** Duplicates survive unless you remove them. `UNION` removes them, `UNION ALL` doesn't.
4. **WHERE versus HAVING.** pandas filters before or after `groupby` at your choice. SQL fixes the two places.
5. **Correlated subqueries are not loops.** Write what you want and let the optimizer choose how.

## Key ideas

- Evaluation order: FROM, WHERE, GROUP BY, HAVING, SELECT, DISTINCT, ORDER BY.
- SQL works on **bags**. `ALL` versions of set operators keep counts.
- NULL makes comparisons **UNKNOWN**, and `WHERE` keeps only TRUE.
- Aggregates other than `COUNT(*)` **skip NULLs**. `GROUP BY` puts all NULLs in **one group**.
- `NOT IN` and `ALL` with a NULL in the subquery return surprising empty results. `NOT EXISTS` is safe.
- `WITH RECURSIVE` gives transitive closure.
