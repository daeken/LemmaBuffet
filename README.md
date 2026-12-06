# LemmaBuffet

A community library of reusable Lean 4 theorems, with a generated declaration index and a local MCP search tool. The starter focuses on how counts change when you filter the same finite set by two different predicates.

| Path | Purpose |
| --- | --- |
| `LemmaBuffet.lean`, `LemmaBuffet/Finset/` | Public Lean entry point and original results, organized by subject. Import `LemmaBuffet` for everything or `LemmaBuffet.Finset.Filter` for only the starter results. |
| `LemmaBuffetTest.lean` | Checked proof examples (`lake test`). |
| `catalog/selection.json`, `catalog/declarations.json` | Curated declaration names and their generated metadata. Both the docs and MCP use this catalog. |
| `scripts/` | Extract metadata from the pinned Lean environment and render the static docs. |
| `src/lemmabuffet_mcp/`, `tests/` | Read-only MCP stdio server and tests. |

## Build and browse

Install [Elan](https://github.com/leanprover/elan#installation) to use the toolchain pinned in `lean-toolchain`, and install [uv](https://docs.astral.sh/uv/getting-started/installation/) and Python 3.11+ for the MCP server.

```sh
lake exe cache get    # download mathlib build artifacts instead of compiling mathlib
lake build
lake test
python3 scripts/generate_catalog.py
python3 scripts/render_docs.py
```

Browse and search the [live declaration index](https://lemmabuffet.com/) or open `site/index.html` locally. Search filters the catalog in your browser by name, signature, or documentation; you can also download the [machine-readable catalog](https://lemmabuffet.com/declarations.json). If you're only browsing or running MCP, skip the Lean steps and use the committed catalog. CI checks the catalog, attaches a downloadable `lemmabuffet-docs` artifact, and publishes the site after checks pass on `main`.

## Search with MCP

For a client that accepts an `mcpServers` config (replace the checkout path):

```json
{
  "mcpServers": {
    "lemmabuffet": {
      "command": "uv",
      "args": ["--directory", "/absolute/path/to/LemmaBuffet", "run", "--locked", "lemmabuffet-mcp"]
    }
  }
}
```

Call `search` with `{"query":"pointwise disagreement budget","limit":3}` or search by qualified name, e.g. `List.filter`. Results include `name`, `signature`, `documentation` (a docstring or `null`), and `source_url`. This is lexical discovery over a small curated index, not proof search or an index of all mathlib. Search runs locally; it does not contact upstreams or execute Lean.

Upstream source links are commit-pinned. Links to LemmaBuffet declarations default to `main`; if you're previewing a pushed branch, set `LEMMABUFFET_SOURCE_REF` to its full commit SHA when rendering the docs or launching MCP.

Run the MCP and docs tests with `uv run --locked python -m pytest`.

## Contribute

Start with [the contribution guide](CONTRIBUTING.md). We prefer indexing an existing upstream theorem over copying a proof. See [upstream source choices](docs/upstream-sources.md) for what we use now and what we deferred. LemmaBuffet's original work is [MIT-licensed](LICENSE); see [third-party notices](THIRD_PARTY_NOTICES.txt) for upstream documentation and attribution.
