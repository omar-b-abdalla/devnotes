---
status: "published"
---

# Chapter 9: Semi-Structured Data and XML

## Table of Contents

- [Objectives](#objectives)
- [9.1 Semi-structured data](#91-semi-structured-data)
- [9.2 XML basics](#92-xml-basics)
- [9.3 DTDs](#93-dtds)
- [9.4 XML Schema](#94-xml-schema)
- [9.5 XPath](#95-xpath)
  - [Example 9.1: XPath on the library](#example-91-xpath-on-the-library)
  - [Things to notice](#things-to-notice)
- [9.6 XQuery](#96-xquery)
  - [Example 9.2: FLWOR queries](#example-92-flwor-queries)
- [9.7 SQL/XML and XSLT](#97-sqlxml-and-xslt)
- [9.8 Storing XML](#98-storing-xml)
  - [Example 9.3: pre/post numbers](#example-93-prepost-numbers)
- [9.9 XML and JSON](#99-xml-and-json)
- [Key ideas](#key-ideas)

## Objectives

- Explain what semi-structured data is and when it fits better than tables
- Tell well-formed XML from valid XML
- Write a DTD and describe what XML Schema adds
- Navigate documents with XPath: steps, axes, predicates and position
- Build new documents with XQuery's FLWOR expressions
- Describe how XML is stored in relational systems (shredding and interval encoding)
- Compare XML with JSON

## 9.1 Semi-structured data

Relational data is **structured**: the schema comes first, and every row has the same columns. Some data doesn't fit that mould:

- A book has one author or five, and some books have no price.
- Different sources describe the same thing with different fields.
- The data is naturally nested: an order contains lines, and each line contains a product.

**Semi-structured data** is **self-describing**: each value carries its own label, so the structure travels with the data and may vary from item to item. It is naturally a **tree** of labelled nodes.

## 9.2 XML basics

**XML (Extensible Markup Language)** writes such trees as text. Throughout this chapter we use this document:

```xml
<library>
  <book id="b1" year="2019">
    <title>Data at Scale</title>
    <author>Hana</author>
    <author>Yusuf</author>
    <price>40</price>
  </book>
  <book id="b2" year="2023">
    <title>Query Engines</title>
    <author>Hana</author>
    <price>55</price>
  </book>
  <journal id="j1" year="2023">
    <title>Systems Review</title>
  </journal>
</library>
```

- An **element** is delimited by a start tag and an end tag: `<title>…</title>`. Elements nest.
- An **attribute** is a name-value pair inside a start tag: `id="b1"`. An element's attributes are unordered, and each name appears at most once.
- **Text** content sits between tags.
- There is exactly one **root element** (`library`).
- **Element order matters** in XML, unlike rows in a relation: the first author is different from the second.

![The library document drawn as a tree of elements, with text and attributes](figures/xml-tree.svg)

*The order of the children matters: Hana is the first author of the first book, Yusuf the second.*

A document is **well-formed** if it follows the syntax rules: tags properly nested and closed, one root, quoted attribute values. It is **valid** if it is well-formed *and* conforms to a schema (a DTD or an XML Schema). Every valid document is well-formed. The reverse isn't true.

## 9.3 DTDs

A **Document Type Definition (DTD)** is a grammar for element nesting:

```
<!ELEMENT library (book | journal)*>
<!ELEMENT book    (title, author+, price?)>
<!ELEMENT journal (title)>
<!ELEMENT title   (#PCDATA)>
<!ELEMENT author  (#PCDATA)>
<!ELEMENT price   (#PCDATA)>
<!ATTLIST book    id ID #REQUIRED  year CDATA #IMPLIED>
<!ATTLIST journal id ID #REQUIRED  year CDATA #IMPLIED>
```

Content models are regular expressions over child elements: `,` for sequence, `|` for choice, `*` for zero or more, `+` for one or more, `?` for optional. `#PCDATA` means text.

Attribute types include `CDATA` (any text), `ID` (unique within the document) and `IDREF` (must equal some `ID`). `#REQUIRED` and `#IMPLIED` mean mandatory and optional.

**Limits of DTDs:** everything is text, so there's no way to say "price is a decimal" or "year is between 1900 and 2100". `ID`s are global across the whole document rather than per element type. And a DTD is not itself written in XML.

## 9.4 XML Schema

**XML Schema (XSD)** is a schema language written in XML that fixes those limits:

- **Data types:** `xs:integer`, `xs:decimal`, `xs:date`, and user-defined types with restrictions such as ranges, patterns and enumerations.
- **Occurrence constraints:** `minOccurs` and `maxOccurs` on each child element, for example "between 1 and 5 authors".
- **Keys and references:** `xs:key` and `xs:keyref`, scoped to part of the document, much like primary and foreign keys.

```xml
<xs:element name="price" type="xs:decimal" minOccurs="0"/>
```

## 9.5 XPath

**XPath** selects nodes in a tree. A path is a sequence of **steps** separated by `/`. Each step starts from the nodes selected so far.

- `/library/book/title`: from the root, `library`, then its `book` children, then their `title` children.
- `//title`: `title` elements at **any depth**. `//` is short for "this node or any descendant".
- `*` matches any element. `@id` selects an attribute.
- `text()` selects text nodes.
- `[...]` is a **predicate** that filters nodes.

### Example 9.1: XPath on the library

| Expression | Result |
|------------|--------|
| `/library/book/title/text()` | Data at Scale, Query Engines |
| `//title/text()` | Data at Scale, Query Engines, Systems Review |
| `//book[price > 45]/title/text()` | Query Engines |
| `//book[author = "Yusuf"]/@id` | b1 |
| `//*[@year = 2023]/title/text()` | Query Engines, Systems Review |
| `//book[count(author) > 1]/title/text()` | Data at Scale |
| `count(//author)` | 3 |

### Things to notice

**Comparisons are existential.** `book[author = "Yusuf"]` is true if *some* author child equals "Yusuf". It does not mean that all authors do. Likewise `[price > 45]` is false for an element with no price at all, because there is nothing to compare.

**Positions depend on the step.** `//author[2]` means "author elements that are the 2nd author child of their parent", and returns Yusuf. `(//author)[2]` means "the 2nd author in the whole document", which is also Yusuf here, but the two differ in general. Positions start at 1.

**Axes.** Each step really has the form `axis::test[predicate]`. `child::` is the default. Others include `descendant::`, `parent::` (written `..`), `ancestor::`, `following-sibling::`, `preceding-sibling::` and `attribute::` (written `@`).

## 9.6 XQuery

XPath selects existing nodes. **XQuery** builds new results, much as SQL builds new tables. Its core is the **FLWOR** expression:

- **for:** iterate over a sequence, binding a variable
- **let:** bind a variable to a whole sequence
- **where:** filter
- **order by:** sort
- **return:** construct the output for each binding

### Example 9.2: FLWOR queries

Cheap books, wrapped in a new element:

```xquery
for $b in //book
where $b/price < 50
return <cheap>{ $b/title/text() }</cheap>
```

Result: `<cheap>Data at Scale</cheap>`

Books per author, with each author name appearing once:

```xquery
for $a in distinct-values(//author)
order by $a
return <author name="{$a}" books="{count(//book[author = $a])}"/>
```

Result: `<author name="Hana" books="2"/>` and `<author name="Yusuf" books="1"/>`

**for versus let.** `for $x in (1, 2, 3)` runs the rest of the expression three times, once per item. `let $x := (1, 2, 3)` runs it once, with `$x` bound to the whole sequence. Mixing them up produces one result where you expected many, or the reverse.

Sorting needs care with types: `order by $b/price` compares untyped values as **strings**, so "100" sorts before "55". Cast first, with `xs:decimal($b/price)`.

## 9.7 SQL/XML and XSLT

**SQL/XML** extends SQL with an XML column type and functions to publish relational data as XML (`XMLELEMENT`, `XMLAGG`) or query XML stored in columns (`XMLQUERY`, `XMLTABLE`). It lets relational systems produce and consume XML without a separate database.

**XSLT** is a language for transforming XML documents with template rules: "when you see a `book`, output this HTML". It is widely used to render XML as web pages or reports.

## 9.8 Storing XML

**Native XML databases** (such as BaseX or eXist) store the tree directly, with indexes for paths and values.

Relational systems instead **shred** the tree into tables. One simple scheme is an **edge table**:

```
Node(id, parent_id, tag, text, position)
```

Every element becomes a row. A path query becomes a chain of self-joins, one per step, and `//` would need recursion.

**Interval (region) encoding** avoids that recursion. Number the nodes in a depth-first traversal, recording a **pre** number when a node is entered and a **post** number when it is left. Then

$$
a \text{ is an ancestor of } b \iff \text{pre}(a) < \text{pre}(b) \ \text{and}\ \text{post}(b) < \text{post}(a)
$$

### Example 9.3: pre/post numbers

For the library document, counting elements only:

| node | pre | post |
|------|----:|-----:|
| library | 1 | 12 |
| book b1 | 2 | 5 |
| book b2 | 7 | 9 |
| author (Hana, in b2) | 9 | 7 |

Is that author a descendant of book b2? $7 < 9$ and $7 < 9$: yes. Of book b1? $2 < 9$, but $7 < 5$ is false: no. Every "descendant" test becomes two integer comparisons, which a B+-tree on (pre, post) can answer as a range query.

![The document tree with pre and post numbers, and the same nodes plotted with pre against post](figures/pre-post-plane.svg)

*Book b2 is at (7, 9). Its three descendants are the only points with a larger pre and a smaller post.*

## 9.9 XML and JSON

**JSON** fills the same role on the web: self-describing, nested, schema-optional data. Differences:

- JSON has arrays and typed scalars (numbers, booleans, null) built in. XML has only text unless a schema adds types.
- JSON has no attributes and no mixed content (text interleaved with elements), so it is simpler but less suited to marked-up documents.
- JSON objects are unordered key-value maps. XML child elements are ordered.

Relational systems now store JSON too, with path queries (PostgreSQL's `jsonb`, SQL/JSON in the standard), and document databases are built around it (Chapter 11).

## Key ideas

- Semi-structured data is **self-describing** and naturally a **tree**.
- **Well-formed** is about syntax. **Valid** means it also conforms to a schema.
- **DTDs** give nesting grammars. **XML Schema** adds types, occurrence counts and scoped keys.
- XPath comparisons are **existential**, and **positions** are relative to each step.
- **FLWOR** is XQuery's SELECT-FROM-WHERE. `for` iterates, `let` binds once.
- **Interval encoding** turns ancestor tests into two integer comparisons.
