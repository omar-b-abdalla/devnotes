---
status: "published"
---

# Chapter 12: Graph Data: RDF, SPARQL and Property Graphs

## Table of Contents

- [Objectives](#objectives)
- [12.1 When the connections are the data](#121-when-the-connections-are-the-data)
- [12.2 RDF: knowledge as triples](#122-rdf-knowledge-as-triples)
  - [Schemas and reasoning](#schemas-and-reasoning)
- [12.3 SPARQL: querying by pattern](#123-sparql-querying-by-pattern)
  - [Example 12.1: a basic graph pattern](#example-121-a-basic-graph-pattern)
  - [OPTIONAL and FILTER](#optional-and-filter)
  - [Aggregation](#aggregation)
  - [Property paths](#property-paths)
- [12.4 Patterns are joins](#124-patterns-are-joins)
- [12.5 Storing triples](#125-storing-triples)
- [12.6 Property graphs](#126-property-graphs)
- [12.7 Whole-graph analytics](#127-whole-graph-analytics)
  - [Vertex-centric computation (Pregel)](#vertex-centric-computation-pregel)
  - [Example 12.2: finding the maximum value](#example-122-finding-the-maximum-value)
  - [Graph queries as matrix operations](#graph-queries-as-matrix-operations)
- [12.8 Learning on graphs](#128-learning-on-graphs)
- [Key ideas](#key-ideas)

## Objectives

- Explain when data is better modelled as a graph than as tables
- Describe RDF triples, IRIs and literals, and what RDFS/OWL add
- Write SPARQL queries with graph patterns, OPTIONAL, FILTER, aggregation and property paths
- See SPARQL patterns as joins, and explain why join ordering on graphs is hard
- Compare ways of storing triples, including exhaustive indexing
- Contrast RDF with the property graph model, Cypher-style queries and SQL/PGQ
- Describe vertex-centric (Pregel) computation and graph queries as matrix operations
- Name where graph embeddings and graph neural networks fit

## 12.1 When the connections are the data

Some questions are about relationships more than about entities: friends of friends, which proteins a drug affects and which diseases those proteins are involved in, whether money flows in a loop between accounts.

In a relational schema each hop is a join, and the number of hops may be unknown in advance. **Graph data models** make nodes and edges first-class and offer query languages built around **paths** and **patterns**.

There are two main graph models: **RDF** and **property graphs**.

## 12.2 RDF: knowledge as triples

The **Resource Description Framework (RDF)** represents everything as **triples**:

$$
\langle \text{subject},\ \text{predicate},\ \text{object} \rangle
$$

Each triple is one labelled edge: subject —predicate→ object. A set of triples is a directed, labelled graph.

- **IRIs** (web-style identifiers such as `http://example.org/Aspirin`) name resources. Because IRIs are global, two datasets that use the same IRI are talking about the same thing, and can be merged just by taking the union of their triples.
- **Literals** are values such as strings, numbers and dates. They can only appear as objects.
- **Blank nodes** are resources without a global name.

A common text syntax, **Turtle**, abbreviates IRIs with prefixes. Here is the running example for this chapter:

```turtle
@prefix ex: <http://example.org/> .
ex:Aspirin   ex:treats ex:Headache ;  ex:targets ex:COX1 ;  ex:name "Aspirin" .
ex:Ibuprofen ex:treats ex:Headache ;  ex:targets ex:COX1 , ex:COX2 ;  ex:name "Ibuprofen" .
ex:Celecoxib ex:targets ex:COX2 .
ex:COX2      ex:involvedIn ex:Inflammation .
```

`;` repeats the subject and `,` repeats the subject and predicate. This is 9 triples.

![Drugs, proteins and conditions as nodes, with treats, targets and involvedIn edges](figures/rdf-graph.svg)

*Every arrow is one triple. A SPARQL pattern is a small graph like this with variables in it.*

### Schemas and reasoning

**RDFS** adds simple vocabulary: classes (`rdf:type`), subclass and subproperty relations, and the domain and range of properties. **OWL** adds richer logic, such as inverse properties, cardinality and equivalent classes. A **reasoner** derives new triples from these. If `ex:Ibuprofen rdf:type ex:NSAID` and `ex:NSAID rdfs:subClassOf ex:Drug`, it derives `ex:Ibuprofen rdf:type ex:Drug`.

## 12.3 SPARQL: querying by pattern

**SPARQL** queries RDF by matching **graph patterns**: triples that may contain variables (written `?x`). A set of triple patterns is a **basic graph pattern**, and the answers are all the ways to bind the variables so that every pattern matches a triple in the data.

### Example 12.1: a basic graph pattern

"Drugs that treat headache and target COX2":

```sparql
PREFIX ex: <http://example.org/>
SELECT ?d WHERE {
  ?d ex:treats  ex:Headache .
  ?d ex:targets ex:COX2 .
}
```

Result: `Ibuprofen`. Aspirin treats headache but doesn't target COX2. Celecoxib targets COX2 but isn't listed as treating headache.

### OPTIONAL and FILTER

`OPTIONAL` is SPARQL's **left outer join**: keep the solution even if the optional part doesn't match, leaving its variables unbound. (From here on, the `PREFIX` line is left out of the queries.)

```sparql
SELECT ?d ?n WHERE {
  ?d ex:targets ?t .
  ?t ex:involvedIn ex:Inflammation .
  OPTIONAL { ?d ex:name ?n }
}
```

Result: (Ibuprofen, "Ibuprofen") and (Celecoxib, *unbound*). Without `OPTIONAL`, Celecoxib would disappear because it has no name triple.

`FILTER` keeps solutions that satisfy a condition, such as `FILTER(?price < 50)` or `FILTER(regex(?n, "^I"))`.

### Aggregation

```sparql
SELECT ?t (COUNT(?d) AS ?c) WHERE { ?d ex:targets ?t } GROUP BY ?t
```

Result: COX1 → 2 and COX2 → 2.

### Property paths

**Property paths** describe paths of predicates, much like regular expressions:

- `ex:targets/ex:involvedIn`: a targets edge followed by an involvedIn edge
- `ex:partOf+`: one or more partOf edges, so **reachability**, which plain relational algebra can't express (Chapter 2)
- `ex:a|ex:b`: either predicate, and `^ex:a`: the edge reversed

```sparql
SELECT ?x WHERE { ex:Ibuprofen ex:targets/ex:involvedIn ?x }
```

Result: `Inflammation`. This two-hop path is exactly the kind of link used in **drug repositioning**: finding existing drugs that may act on a disease through shared targets.

## 12.4 Patterns are joins

Store all triples in one table `T(s, p, o)`. Then each triple pattern is a selection on `T`, and patterns that share a variable are joined on it. Example 12.1 is

$$
\pi_{T_1.s}\Big(\sigma_{p = \text{treats},\, o = \text{Headache}}(T_1) \bowtie_{T_1.s = T_2.s} \sigma_{p = \text{targets},\, o = \text{COX2}}(T_2)\Big)
$$

So a SPARQL query with $k$ patterns is a $k$-way **self-join** of one huge table.

**Join ordering on graphs is hard.** With many patterns there are many possible join orders, and the size of intermediate results varies enormously. Statistics that assume independence fail on graphs, because predicates are strongly correlated (anything with a `treats` edge is almost certainly a drug). A bad order can produce intermediate results millions of times larger than the final answer.

## 12.5 Storing triples

- **Triple table:** one `(s, p, o)` table. Simple, but every query is a large self-join.
- **Property tables:** group subjects that share predicates into wide tables (a `Drug(s, treats, name)` table). Fewer joins, but many NULLs, and multi-valued predicates need extra tables.
- **Vertical partitioning:** one two-column table $(s, o)$ per predicate, sorted by subject. Pattern queries become merge joins on sorted columns, and it works well with column stores.
- **Exhaustive indexing:** store the triples in all **six** orders, SPO, SOP, PSO, POS, OSP and OPS, as compressed clustered B+-trees, plus aggregated indexes on pairs and single columns. Any pattern, whichever positions are constant, can be answered by a range scan on the right order, and many joins become **merge joins**. The compression keeps the total size reasonable. RDF-3X is the classic system built this way.

Dictionary-encoding IRIs into integers (Chapter 10) is used almost everywhere, so joins compare integers rather than long strings.

## 12.6 Property graphs

In the **property graph** model:

- **Nodes** have labels (for example `:Drug`) and **properties** (key-value pairs such as `name: "Ibuprofen"`).
- **Edges** have a type, a direction, and properties of their own (`:TARGETS {affinity: 0.8}`).

The main difference from RDF is that edges can carry properties directly. In RDF, saying something about an edge requires extra machinery: reification, or RDF-star. Property graphs, on the other hand, have no global identifiers or standard reasoning.

| | RDF | Property graph |
|-|-----|----------------|
| unit | triple | node and edge with properties |
| identity | global IRIs | local IDs |
| edge properties | indirect | built in |
| schema and reasoning | RDFS, OWL | mostly none |
| query language | SPARQL | Cypher, GQL, SQL/PGQ |
| typical use | linked data, knowledge integration | application graphs, fraud, recommendations |

Queries in **Cypher** (Neo4j) are written as ASCII-art patterns:

```cypher
MATCH (d:Drug)-[:TARGETS]->(t)-[:INVOLVED_IN]->(:Disease {name: "Inflammation"})
RETURN d.name
```

**SQL/PGQ**, part of SQL:2023, lets you define a property graph *view* over ordinary relational tables and query it with the same kind of patterns inside SQL. **GQL** is a separate ISO standard graph query language, published in 2024. Support for both is still arriving and differs from system to system, so check the documentation of the one you use.

## 12.7 Whole-graph analytics

Pattern queries touch a small part of the graph. Analytics like PageRank, connected components and shortest paths touch all of it, often on graphs with billions of edges spread over many machines.

### Vertex-centric computation (Pregel)

"**Think like a vertex.**" The computation proceeds in **supersteps**. In each superstep, every active vertex:

1. reads the messages sent to it in the previous superstep,
2. updates its own value,
3. sends messages along its edges,
4. may **vote to halt**. A halted vertex wakes up again if it receives a message.

The computation ends when every vertex has halted and no messages are in flight.

### Example 12.2: finding the maximum value

A path of four vertices A — B — C — D with values 3, 6, 2, 1. Each vertex sends its value to its neighbours, keeps the maximum it has seen, and sends again only if its value changed.

| superstep | A | B | C | D |
|----------:|--:|--:|--:|--:|
| 0 (initial, all send) | 3 | 6 | 2 | 1 |
| 1 | 6 | 6 | 6 | 2 |
| 2 | 6 | 6 | 6 | 6 |
| 3 | no changes, all halt | | | |

The number of supersteps grows with the graph's diameter, because a value spreads one hop per superstep. Systems built on this model include Pregel, Apache Giraph and Spark GraphX.

![Animation: four vertices in a row pass the largest value along until all hold 6](figures/pregel-max.gif)

*The table above, step by step. A vertex is shaded amber in the superstep where its value changes.*

### Graph queries as matrix operations

A graph with $n$ nodes can be written as an $n \times n$ **adjacency matrix** $A$, where $A_{ij} = 1$ if there is an edge from $i$ to $j$. Then

$$
(A^2)_{ij} = \sum_{k} A_{ik} A_{kj} = \text{number of 2-hop paths from } i \text{ to } j
$$

More generally, following one predicate from a set of nodes is a sparse matrix-vector multiplication, and a pattern of several hops is a chain of multiplications. This lets graph queries run on highly optimized sparse linear-algebra libraries and GPUs (the GraphBLAS idea).

## 12.8 Learning on graphs

- **Knowledge graph embeddings** map each entity and predicate to a vector so that true triples score well. For example, TransE models a triple as $\mathbf{s} + \mathbf{p} \approx \mathbf{o}$. They are used to predict missing links, such as new drug-target pairs.
- **Graph neural networks (GNNs)** compute node representations by repeatedly aggregating information from neighbours, which is essentially message passing, as in Pregel. Training them on huge graphs relies on **sampling** neighbourhoods, because a few hops from one node can reach most of the graph.

## Key ideas

- Use a graph model when the **relationships** are the main subject of the questions.
- **RDF** is a set of **triples** with **global IRIs**, so datasets merge by union. RDFS and OWL add reasoning.
- **SPARQL** matches graph patterns. Underneath, each pattern is a **self-join** of the triple table, and join ordering is hard.
- **Exhaustive indexing** over all six orders turns patterns into range scans and merge joins.
- **Property graphs** put properties on edges directly and are queried with Cypher, GQL or SQL/PGQ.
- **Pregel** computes vertex by vertex in supersteps. Matrix powers count paths.
