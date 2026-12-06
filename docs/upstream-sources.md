# Choosing upstream sources

| Source | What it offers | Decision |
| --- | --- | --- |
| [mathlib](https://github.com/leanprover-community/mathlib4) (Apache-2.0) | Broad mathematical coverage, conventions familiar to Lean users, and generated API docs. | Use as the pinned proof dependency. Index finite-set filtering, cardinality (including images and bijections), and natural-number distance lemmas. Reuse proofs through imports; don't vendor them. |
| [Batteries](https://github.com/leanprover-community/batteries) (Apache-2.0) | Reusable data-structure and programming lemmas beyond Lean core. | Index selected list subpermutation, element-count, and difference theorems from `Batteries.Data.List.Perm`. The existing mathlib manifest already pins a compatible revision, so this requires no additional dependency or toolchain change. |
| [Lean core](https://github.com/leanprover/lean4) (Apache-2.0) | Logic and common structures shipped with the toolchain, with no extra package dependency. | Index selected primitives so users can discover built-in results before asking for new lemmas. |
| [Analysis I in Lean](https://github.com/teorth/analysis) (Apache-2.0) | A companion to Terence Tao's textbook, useful for foundational and pedagogical examples. | Defer. Its teaching-oriented developments aren't necessarily drop-in mathlib lemmas; identify an interoperable declaration and a motivating user query before adding it. |
| [FLT](https://github.com/ImperialCollegeLondon/FLT) (Apache-2.0) | A specialized formalization whose reusable number theory is relevant to future searches. | Defer until there is demand for results not already discoverable in mathlib. Don't add its proof dependencies solely to broaden the catalog. |

Example queries for this selection: `Finset.card_filter`, `card bijection`, `Nat.dist`, and `List.subperm`. For each upstream file, [the third-party notices](../THIRD_PARTY_NOTICES.txt) record the revision and attribution.

A source can be useful to search without becoming a proof dependency of the library. Each new index adapter should derive declaration metadata from a pinned, verifiable source, link to the original code and identify the license. Prefer indexing precise reusable declarations over importing an entire source's content. Do not imply that contributors to an upstream project endorse LemmaBuffet.
