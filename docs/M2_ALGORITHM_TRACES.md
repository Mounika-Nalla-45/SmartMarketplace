# M2 Algorithm Evidence and Guided Traces

Project: **Smart Marketplace Search and Real Time Analytics System**

This note records the small reproducible fixtures used by the M2 test suite. The dashboard uses the first catalogue records and the seeded event fixture; tests use smaller deterministic inputs for hand checking.

## S7 — Range structures

Input: stock values `[2, 4, 6, 8]` and half-open ranges. Expected initial total `[0,4)` = `20`. A lazy addition of `+3` to `[1,3)` changes the array to `[2,7,9,8]`; expected `[1,4)` = `24`. Randomized tests compare Fenwick point updates and lazy range additions with a Python-list oracle, including empty and boundary ranges. The SQLite integration test verifies that a range stock change writes history and increments versions.

## S8 — Persistent snapshots

Input: `[2,4,6,8]`. V0 total = `20`. Updating index 1 to 10 creates V1 total = `26`. Updating index 3 to 1 creates V2 total = `19`. Querying V0 after both updates must still return `20`. The path-copying tree retains old roots and allocates only a root-to-leaf path for each update.

## S9 — Suffix array and LCP

Input: `banana`. Expected suffix order by starting position: `[5,3,1,0,4,2]`; maximum adjacent LCP = `3`. Product descriptions are indexed independently, so a pattern cannot match across the end of one description and the start of another. The DC3 tab presents sample positions, triple sorting/rank naming, mod-0 sorting and merge as a guided trace.

## S10 — Suffix automaton

Input: `mississippi`. Queries `issi`, `miss`, `sip` and `ppi` are present; `xyz` is absent. The automaton trace exposes state length, suffix link and transitions; clones are created where an existing transition target must be split. Product descriptions use separate automata so matches map back to product IDs.

## S11 — Category tree

Fixture edges: `root→a`, `root→b`, `a→c`, with node values `root=1`, `a=2`, `b=3`, `c=4`. Path `c→b` has expected sum `4+2+1+3=10`; HLD is checked against naive parent traversal. A legal move changes `c` under `b`; moving `root` under `c` is rejected because it creates a cycle. Link-Cut Tree access/cut/link operations are a guided trace, as allowed by the session brief.

## S12 — Offline range queries

Input event product IDs: `[1,2,1,3,2,4,1,5]`; intervals are half-open. Mo answers are compared with `len(set(values[left:right]))` for every interval, and pointer movement count is recorded. The sorted-block implementation is checked against the same oracle.

## Individual explanation prompts

- S7: Why does a Fenwick tree fit point updates while a lazy segment tree supports deferred range additions?
- S8: Why does path copying preserve V0 while a full-copy approach duplicates all values?
- S9: Why must description boundaries be respected, and what does LCP reveal?
- S10: What is a clone and why is it needed when extending a suffix automaton?
- S11: When is HLD appropriate, and why does a dynamic forest need cycle checks?
- S12: Why can Mo's ordering reduce repeated work across a batch of offline queries?

These prompts support the required individual explanation; students should write their own responses using their observed output and machine details.
