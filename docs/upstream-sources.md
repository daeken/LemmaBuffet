# Choosing upstream sources

| Source | What it offers | Initial decision |
| --- | --- | --- |
| [mathlib](https://github.com/leanprover-community/mathlib4) (Apache-2.0) | Broad mathematical coverage, conventions familiar to Lean users, and generated API docs. | Pin as the proof dependency and index a few documented results. Reuse its proofs through imports; don't vendor them. |
| [Lean core](https://github.com/leanprover/lean4) (Apache-2.0) | Logic and common structures shipped with the toolchain, with no extra package dependency. | Index selected primitives so users can discover built-in results before asking for new lemmas. |
| [Analysis I in Lean](https://github.com/teorth/analysis) (Apache-2.0) | A companion to Terence Tao's textbook, useful for foundational and pedagogical examples. | Defer. Its teaching-oriented developments aren't necessarily drop-in mathlib lemmas; identify an interoperable declaration and a motivating user query before adding it. |
| [FLT](https://github.com/ImperialCollegeLondon/FLT) (Apache-2.0) | A specialized formalization whose reusable number theory is relevant to future searches. | Defer until there is demand for results not already discoverable in mathlib. Don't add its proof dependencies solely to broaden the catalog. |

A source can be useful to search without becoming a proof dependency of the library. Each new index adapter should derive declaration metadata from a pinned, verifiable source, link to the original code and identify the license. Prefer indexing precise reusable declarations over importing an entire source's content. Do not imply that contributors to an upstream project endorse LemmaBuffet.
