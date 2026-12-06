# Declaration catalog

`selection.json` is the allowlist of qualified Lean declaration names. The extractor reads the compiled Lean environment, including imported declaration types, docstrings, and source positions. It does not scrape source text or copy proof terms.

With Python 3 and Lake for the toolchain in `lean-toolchain` on `PATH`, run from the repository root:

```sh
python3 scripts/generate_catalog.py           # rebuild the catalog
python3 scripts/generate_catalog.py --check   # check for byte-for-byte drift
```

The generator builds the selected imports with Lake. On a fresh checkout, `lake exe cache get` uses the pinned mathlib cache. For just the modules needed here, use `lake exe cache get Mathlib.Data.Finset.Card Mathlib.Data.Nat.Dist Batteries.Data.List.Perm`.

`declarations.json` is a UTF-8 JSON array sorted by `name`. Each entry has `name`, `signature` (Lean's pretty-printed type, without the name or proof), `documentation` (a Lean docstring or `null`), and `source_url`. Core URLs use the Lean compiler's Git commit; mathlib and Batteries URLs use their Git commits from `lake-manifest.json`. Each link uses the defining module, not the declaration's namespace: a `List` theorem may come from Batteries even though `List` also exists in core. Project source references are root-relative paths resolved against the same repository revision as the catalog; the artifact therefore does not need to contain its own commit SHA. Every source link has a one-based line anchor from Lean's declaration range. Extraction fails if Lean cannot supply a range.

To extend the catalog, add a name to the selection, add its import to `scripts/ExtractDeclarations.lean` if not already available, and regenerate. If a new external module needs to be built separately, add its Lake target to the generator. Commit the updated selection and generated artifact together.
