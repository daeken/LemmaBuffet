#!/usr/bin/env python3
"""Render the declaration catalog as a standalone static website."""

import argparse
from html import escape
import json
import os
from pathlib import Path
import re
from urllib.parse import quote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
REPO = "https://github.com/daeken/LemmaBuffet"


def resolve_entries(entries, source_ref):
    if not re.fullmatch(r"main|[0-9a-f]{40}", source_ref):
        raise ValueError("Source ref must be main or a full lowercase Git commit SHA")
    resolved = []
    for entry in sorted(entries, key=lambda item: item["name"].casefold()):
        source_url = entry["source_url"]
        if re.fullmatch(r"LemmaBuffet(?:/[A-Za-z0-9_]+)*\.lean(?:#L\d+(?:-L\d+)?)?", source_url):
            source_url = f"{REPO}/blob/{source_ref}/{source_url}"
        source = urlsplit(source_url)
        if source.scheme != "https" or source.netloc != "github.com":
            raise ValueError(f"Expected a GitHub HTTPS source URL for {entry['name']}")
        resolved.append(dict(entry, source_url=source_url))
    return resolved


def render_page(entries, source_ref="main"):
    return _render_page(resolve_entries(entries, source_ref))


def _render_page(entries):
    nav = []
    cards = []
    for entry in entries:
        name = escape(entry["name"])
        anchor = "decl-" + entry["name"]
        signature = escape(entry["signature"])
        documentation = entry["documentation"]
        doc = (
            f'<p class="docstring">{escape(documentation)}</p>'
            if documentation else '<p>No docstring available.</p>'
        )
        source = urlsplit(entry["source_url"])
        source_url = escape(entry["source_url"])
        repository = escape("/".join(source.path.strip("/").split("/")[:2]))
        nav.append(f'<li><a href="#{quote(anchor)}"><code>{name}</code></a></li>')
        cards.append(f'''<article id="{escape(anchor)}">
<h2><code>{name}</code></h2>
<pre><code>{signature}</code></pre>
{doc}
<p><a href="{source_url}">Source in {repository}<span class="visually-hidden"> for {name}</span></a></p>
</article>''')
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>LemmaBuffet declaration index</title>
<script defer src="catalog-search.js"></script>
<style>
:root {{ color-scheme: light dark; }}
body {{ font: 1rem/1.55 system-ui, sans-serif; max-width: 52rem; margin: 2rem auto; padding: 0 1rem; }}
article {{ border-top: 1px solid GrayText; margin-top: 2rem; }}
h2 {{ overflow-wrap: anywhere; }}
pre {{ border: 1px solid GrayText; border-radius: .25em; overflow: auto; padding: .75em; }}
.docstring {{ white-space: pre-wrap; overflow-wrap: anywhere; }}
#declaration-query, #clear-search {{ font: inherit; }}
#declaration-query {{ width: min(100%, 24rem); box-sizing: border-box; }}
#search-help {{ margin-top: .25rem; }}
.visually-hidden {{ position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); }}
</style>
</head>
<body>
<header>
<h1>LemmaBuffet declaration index</h1>
<p>A curated catalog of reusable Lean declarations, including links to upstream proofs.</p>
<p><a href="{REPO}">GitHub repository</a> · <a href="declarations.json" download>Download catalog (JSON)</a> · <a href="THIRD_PARTY_NOTICES.txt">Third-party notices</a></p>
</header>
<div id="catalog-search" role="search" aria-label="Declaration catalog" hidden>
<label for="declaration-query">Search declarations</label><br>
<input id="declaration-query" type="search" aria-describedby="search-help">
<button id="clear-search" type="button">Clear search</button>
<p id="search-help">Search names, signatures, and docstrings. All search terms must match.</p>
</div>
<p id="search-status" role="status"></p>
<nav id="declaration-list" aria-label="Declarations"><ul>{''.join(nav)}</ul></nav>
<main>
{chr(10).join(cards)}
</main>
</body>
</html>
'''


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog", type=Path, default=ROOT / "catalog/declarations.json")
    parser.add_argument("--output", type=Path, default=ROOT / "site")
    args = parser.parse_args()
    entries = json.loads(args.catalog.read_text(encoding="utf-8"))
    resolved = resolve_entries(entries, os.environ.get("LEMMABUFFET_SOURCE_REF", "main"))
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "index.html").write_text(_render_page(resolved), encoding="utf-8")
    (args.output / "declarations.json").write_text(
        json.dumps(resolved, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (args.output / "catalog-search.js").write_bytes(
        (ROOT / "scripts/catalog-search.js").read_bytes()
    )
    notices = (ROOT / "THIRD_PARTY_NOTICES.txt").read_text(encoding="utf-8")
    license_text = (ROOT / "LICENSES/Apache-2.0.txt").read_text(encoding="utf-8")
    (args.output / "THIRD_PARTY_NOTICES.txt").write_text(
        notices + "\n\n" + license_text, encoding="utf-8"
    )


if __name__ == "__main__":
    main()
