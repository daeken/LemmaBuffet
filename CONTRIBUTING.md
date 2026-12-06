# Contributing to LemmaBuffet

Start with a pull request for a small change. Open an issue first for a new subject area, a new dependency, or a broader indexing proposal. Include the intended use, a representative declaration or search query, and any relevant upstream work.

## Add a reusable result

1. Check whether Lean core or [mathlib](https://leanprover-community.github.io/mathlib4_docs/) already has the result. If an upstream theorem fits, propose indexing it instead of copying its proof. If your theorem is a good fit for mathlib itself, consider contributing it there.
2. Put new code under `LemmaBuffet/<Subject>/`, in the `LemmaBuffet` namespace unless there is a reason to extend another one. Use narrow imports where practical. Add a docstring that explains when to use the result, and include a small checked example when it clarifies the API. Export public modules through `LemmaBuffet.lean`.
3. Run `lake build`. Don't submit `sorry` or new axioms as proofs. In the PR, explain what this adds beyond existing declarations and link any work it builds on.

## Add an upstream declaration to search

Propose the exact qualified name and show a query it should answer. Prefer broadly reusable, documented declarations. Don't vendor the proof; add the declaration to the curated catalog inputs and regenerate the index. When adding a new source library, explain its reuse value, toolchain compatibility, license, and how to produce stable source links and retain attribution. Update `THIRD_PARTY_NOTICES.txt` for new upstream material.

## Review checklist

- The proof builds and the statement and documentation are useful outside the original application.
- Catalog changes are generated from the pinned Lean environment, not hand-edited. The declaration resolves, its link points to the right source, and the HTML and MCP views agree.
- The docs build and the MCP tests pass (see [README](README.md) for commands).
- New contributions are offered under the repository's [MIT license](LICENSE); clearly identify any third-party material and its license.
