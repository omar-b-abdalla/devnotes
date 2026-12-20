---
status: "published"
---

# Chapter 5: Storage: Disks, Pages, Files and Buffers

## Table of Contents

- [Objectives](#objectives)
- [5.1 The storage hierarchy](#51-the-storage-hierarchy)
- [5.2 Anatomy of a magnetic disk](#52-anatomy-of-a-magnetic-disk)
  - [Example 5.1: random versus sequential reads](#example-51-random-versus-sequential-reads)
- [5.3 Why not let the operating system do it?](#53-why-not-let-the-operating-system-do-it)
- [5.4 The buffer manager](#54-the-buffer-manager)
- [5.5 Replacement policies](#55-replacement-policies)
  - [Example 5.2: sequential flooding](#example-52-sequential-flooding)
- [5.6 Record formats](#56-record-formats)
- [5.7 Page formats](#57-page-formats)
  - [Fixed-length records](#fixed-length-records)
  - [Variable-length records: slotted pages](#variable-length-records-slotted-pages)
  - [Record IDs](#record-ids)
- [5.8 Files of records](#58-files-of-records)
- [5.9 Index classification](#59-index-classification)
  - [Example 5.3: clustered versus unclustered range search](#example-53-clustered-versus-unclustered-range-search)
- [Key ideas](#key-ideas)

## Objectives

- Explain the storage hierarchy and why the DBMS counts page I/Os
- Compute the time to read a page from a magnetic disk, and compare random with sequential access
- Describe how the buffer manager works: frames, pin counts, dirty bits and replacement policies
- Show how LRU fails under sequential flooding
- Lay out fixed- and variable-length records and pages, including slotted pages
- Describe heap files, record IDs and the system catalog
- Classify indexes: clustered or unclustered, dense or sparse, and the three kinds of data entry

## 5.1 The storage hierarchy

| Level | Typical access time | Survives power loss? |
|-------|--------------------:|:--------------------:|
| CPU registers / cache | ~1 ns | no |
| main memory (DRAM) | ~100 ns | no |
| NVMe SSD | ~10–100 µs | yes |
| magnetic disk (HDD) | ~10 ms | yes |
| tape / cloud archive | seconds to hours | yes |

These are rough orders of magnitude. The exact numbers change with every device generation, but the gaps between the levels stay.

Memory is roughly $10^5$ times faster than a disk seek. Data that doesn't fit in memory, or must survive a crash, lives on disk or SSD. Storage is read and written in fixed-size units called **pages** (or blocks), typically 4–16 KB. The rule that drives the whole design of a DBMS is:

> The cost of an operation is approximately the number of pages it reads from and writes to disk, its **I/O count**.

CPU work is usually ignored in these estimates because it is so much cheaper.

## 5.2 Anatomy of a magnetic disk

![A disk seen from the side, with platters, spindle and arms, and from above, with tracks and a sector](figures/disk-anatomy.svg)

*Left: the arm moves all heads together, so the same track on every surface (a cylinder) is reachable without a seek. Right: one surface.*

- **Platters** spin at a constant speed (for example 7,200 revolutions per minute).
- Each surface is divided into concentric **tracks**, and each track into **sectors**.
- The tracks at the same radius on all surfaces form a **cylinder**.
- A **disk arm** moves all the heads together. Only one head reads at a time.

The time to read a page has three parts:

$$
t_{\text{access}} = t_{\text{seek}} + t_{\text{rotation}} + t_{\text{transfer}}
$$

- **Seek time:** moving the arm to the right track.
- **Rotational delay:** waiting for the sector to spin under the head. On average this is half a revolution.
- **Transfer time:** reading the bytes as they pass under the head.

### Example 5.1: random versus sequential reads

A disk at 7,200 RPM with 8 ms average seek, 150 MB/s transfer rate and 8 KB pages.

One revolution takes $60{,}000 / 7{,}200 = 8.33$ ms, so the average rotational delay is

$$
t_{\text{rotation}} = \tfrac{1}{2} \times 8.33 = 4.17 \text{ ms}
$$

Transferring one page takes

$$
t_{\text{transfer}} = \frac{8{,}192 \text{ B}}{150 \times 10^6 \text{ B/s}} = 0.0546 \text{ ms} \approx 0.055 \text{ ms}
$$

So one **random** page read costs $8 + 4.17 + 0.055 \approx 12.2$ ms, and 1,000 random pages take about **12.2 s**.

If the 1,000 pages are stored **sequentially**, we pay one seek and one rotational delay, then just transfer:

$$
8 + 4.17 + 1{,}000 \times 0.0546 \approx 66.8 \text{ ms}
$$

That is about **183 times faster**. Seek and rotation dominate random reads, and transfer time is almost nothing.

This is why the DBMS tries to keep pages that are read together physically close, in the order: same track, then same cylinder, then a neighbouring cylinder. It is also why later chapters prefer algorithms that read data in large sequential chunks.

SSDs have no moving parts, so random reads are much cheaper, but sequential access is still faster, and writes have their own costs (Chapter 10).

## 5.3 Why not let the operating system do it?

The OS already has a file system and a page cache. A DBMS usually manages its own buffer anyway, because it needs to:

- **force** specific pages (log records) to disk at specific moments for write-ahead logging (Chapter 1),
- **pin** pages in memory while they are being used,
- choose a **replacement policy** suited to its access pattern, which it knows in advance (a scan, a join),
- **prefetch** pages it knows it will need.

## 5.4 The buffer manager

The **buffer pool** is an area of memory divided into **frames**, each the size of one page. The buffer manager keeps, for each frame:

- which page is in it,
- a **pin count**: how many current users the page has,
- a **dirty bit**: whether the page was modified since it was read.

When a page is requested:

1. If it is already in a frame, increment its pin count and return it.
2. Otherwise choose a frame with pin count 0 (a **victim**), using the replacement policy.
3. If the victim is dirty, write it back to disk first.
4. Read the requested page into the frame, set its pin count to 1, and return it.

The requester must **unpin** the page when done, and set the dirty bit if it changed the page. A page with pin count above 0 is never evicted.

## 5.5 Replacement policies

- **LRU (least recently used):** evict the unpinned page that was used longest ago.
- **MRU (most recently used):** evict the page used most recently.
- **Clock:** an approximation of LRU. Frames sit in a circle, each with a reference bit. A "hand" sweeps around: if a frame's bit is 1 it is cleared and skipped, and if it is 0 the frame is the victim. Pages get a second chance without keeping exact timestamps.

LRU is a good general choice, but it fails badly on one common pattern.

### Example 5.2: sequential flooding

A buffer of **3 frames**, and a query that scans a file of **4 pages** (A, B, C, D) **three times**.

**LRU.** By the time the scan returns to a page, that page has always just been evicted. When D is requested, A is the least recent and goes. Then A is requested and B goes, and so on. Every one of the 12 requests misses: **12 I/Os**.

**MRU.**

- Scan 1: A, B, C miss and fill the buffer. D misses and evicts C (the most recent). Buffer {A, B, D}. 4 misses.
- Scan 2: A hit, B hit, C misses and evicts B, D hit. 1 miss.
- Scan 3: A hit, B misses and evicts A, C hit, D hit. 1 miss.

Total: **6 I/Os**, half of LRU's. When a file is scanned repeatedly and is just slightly bigger than the buffer, MRU wins. This pattern appears in nested-loop joins (Chapter 7), which is why a DBMS benefits from choosing the policy per query.

![The twelve page requests under LRU and under MRU, with misses shaded](figures/lru-vs-mru.svg)

*Under LRU every request misses. Under MRU the buffer keeps A, B and D, and only one page per scan is missing.*

## 5.6 Record formats

A **record** (one tuple) is stored as a sequence of bytes.

**Fixed-length records:** every field has a fixed size, and the system catalog stores the field types. The address of field $i$ is the start of the record plus the sizes of fields $1$ to $i-1$, so any field is found by arithmetic without scanning.

**Variable-length records** (for example `VARCHAR`) have two common layouts:

1. Fields separated by special delimiter characters. Finding field $i$ requires a scan.
2. A **header with an array of offsets** pointing to the start of each field. Field $i$ is found directly, and NULL can be stored cheaply as two equal offsets (an empty field). This is the preferred layout.

## 5.7 Page formats

### Fixed-length records

- **Packed:** records are stored contiguously, followed by a count. Deleting a record means moving the last one into the hole, which changes that record's position.
- **Unpacked:** each page has a bitmap with one bit per slot saying whether the slot is in use. Deleting just clears a bit, and no record moves.

### Variable-length records: slotted pages

![A page with three records at the top, free space in the middle and a slot directory at the bottom](figures/slotted-page.svg)

*Each slot stores (offset, length). Moving a record inside the page only changes its slot, so its slot number stays valid.*

A **slotted page** keeps a **slot directory** at the end of the page. Each slot holds the offset and length of one record. Records can be moved within the page (to compact free space) by updating their slot, without changing the slot number.

### Record IDs

A **record ID (rid)** is the pair

$$
\text{rid} = (\text{page id},\ \text{slot number})
$$

Indexes and other structures refer to a record by its rid. Thanks to the slot directory, a record can move inside its page and its rid stays the same.

## 5.8 Files of records

A **heap file** stores records in no particular order. It needs to keep track of which pages have free space. Two designs:

- **Linked lists:** a header page points to a list of full pages and a list of pages with free space.
- **Page directory:** a few directory pages hold an entry for each data page, with its address and amount of free space. Finding a page with room to insert a record means scanning the small directory instead of the data.

A **sorted file** keeps records ordered on some field, which makes range searches fast but inserts expensive.

The **system catalog** is itself a set of tables, storing metadata about every table, column, index, view, user and statistic. The DBMS reads it to understand everything else.

## 5.9 Index classification

An **index** speeds up searches on a **search key** (one or more fields, not necessarily a key of the table). It stores **data entries**, written $k^*$ for search key value $k$, in one of three forms:

1. **Alternative 1:** the data record itself is stored in the index.
2. **Alternative 2:** $\langle k, \text{rid} \rangle$, one entry per matching record.
3. **Alternative 3:** $\langle k, \text{list of rids} \rangle$, one entry per distinct key value.

Some terms:

- **Clustered index:** the order of the data records on disk matches (or nearly matches) the order of the data entries. A file can be clustered on at most one search key. Alternative 1 is clustered by construction.
- **Unclustered index:** data records are in some other order.
- **Primary index:** an index on a set of fields that includes the primary key. Any other index is **secondary**. (This is the course's definition. Some books use "primary index" for an index that stores the records themselves, Alternative 1, so check which meaning a text uses.)
- **Dense index:** at least one data entry per search key value present in the data.
- **Sparse index:** one entry per page of data. It only works if the data is sorted on the search key, so a sparse index must be clustered.

### Example 5.3: clustered versus unclustered range search

A table of 1,000,000 records, 100 records per page (10,000 pages). A range query matches 10,000 records.

- **Clustered index:** the matches sit on consecutive pages, so about $10{,}000 / 100 = 100$ data pages are read.
- **Unclustered index:** each match may be on a different page, so in the worst case 10,000 page reads, one per record, which is as many as scanning the whole table.

For range queries, clustering can be the difference between 100 I/Os and 10,000. For a lookup of one record by key it hardly matters.

## Key ideas

- The DBMS's cost model is **page I/Os**.
- Disk access is seek + rotation + transfer. Seek and rotation dominate, so **sequential** access is much faster than random.
- The **buffer manager** caches pages in frames, tracks pins and dirty bits, and evicts with a policy. **LRU** suffers from **sequential flooding**.
- **Slotted pages** let records move without changing their **rid**.
- **Clustered** indexes make range queries cheap. **Sparse** indexes require clustering.
