# M2 Session Alignment (Sessions 7–12)

Project: **Smart Marketplace Search and Real Time Analytics System**

| Session | Project requirement | Implementation | Evidence / limitation |
|---|---|---|---|
| 7 | Range analytics and stock range adjustments | Fenwick Tree and lazy segment tree; transactional SQLite range stock update | Randomized oracle, boundary tests, timing comparison; stock edits create per-product history/version rows |
| 8 | Persistent catalogue snapshots | Immutable path-copying segment tree | V0/V1/V2 historical queries; node-growth comparison; partial persistence |
| 9 | Description substring lookup | Per-description suffix arrays and Kasai LCP | Exact substring lookup, absent-pattern and cross-document-boundary tests; DC3 shown as a guided trace, not claimed as implemented |
| 10 | Repeated substring membership | Per-document suffix automata | Transitions, suffix links, clone states, multi-document product mapping; compared against direct substring membership |
| 11 | Category hierarchy paths and moves | Heavy-light decomposition and cycle-safe dynamic forest reference | HLD path sums use a Fenwick index and are verified against naive traversal; legal move and cycle rejection; Link-Cut operations are a guided trace, not a full splay-based LCT |
| 12 | Offline historical range analytics | Mo's algorithm and sorted square-root blocks | Distinct product IDs in fixed view-event intervals; naive oracle and pointer-movement count |

## Important data integrity behaviour

The Session 7 dashboard's **Save range stock adjustment to database** action updates actual SQLite product stock. It rejects negative resulting stock, writes each previous product state to `product_history`, increments the product version, and commits the selected range as one transaction. The tree-only experiments do not mutate the catalogue.

## Complexity summary

- Fenwick: O(n) build, O(log n) point update and range sum.
- Lazy segment tree: O(n) build, O(log n) range addition and range sum.
- Persistent segment tree: O(n) build, O(log n) point update/query; O(log n) new nodes per update.
- Suffix array: this implementation uses prefix doubling, O(n log² n) sorting-based construction; LCP O(n); exact per-document membership uses binary search over the suffix array; LCP is retained for repeated-prefix evidence.
- Suffix automaton: O(n) states/transitions asymptotically; query O(m) for pattern length m.
- HLD: O(log n) chain segments per path; each segment is queried through a Fenwick index, giving O(log² n) path aggregation.
- Mo: pointer movement is workload/order dependent; sorted-block range distinct uses edge scans and full-block value unions.

The official PDF asks for code or guided traces where appropriate. DC3 and Link-Cut Tree are explicitly identified as guided traces rather than falsely presented as complete implementations.
