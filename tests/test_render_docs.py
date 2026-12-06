import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from scripts.render_docs import ROOT, render_page


COMMIT = "a" * 40
ENTRIES = [
    {
        "name": "Finset.filter_α",
        "signature": "α → Prop",
        "documentation": "A count of intersections & unions.",
        "source_url": "LemmaBuffet.lean#L7",
    },
    {
        "name": "List.filter",
        "signature": "α → Bool",
        "documentation": None,
        "source_url": "https://github.com/example/library/blob/main/List.lean?a=1&b=2",
    },
]


def build_site(root):
    catalog = root / "catalog.json"
    catalog.write_text(json.dumps(ENTRIES), encoding="utf-8")
    site = root / "project" / "LemmaBuffet"
    subprocess.run(
        [sys.executable, str(ROOT / "scripts/render_docs.py"),
         "--catalog", str(catalog), "--output", str(site)],
        env={**os.environ, "LEMMABUFFET_SOURCE_REF": COMMIT},
        check=True,
    )
    return site


def find_chromium():
    if binary := os.environ.get("CHROME_BIN"):
        return binary
    for command in ("chromium", "chromium-browser", "google-chrome", "google-chrome-stable"):
        if binary := shutil.which(command):
            return binary
    mac_chrome = Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
    return str(mac_chrome) if mac_chrome.is_file() else None


class RenderDocsTest(unittest.TestCase):
    def test_escapes_markup_and_preserves_source_link(self):
        page = render_page([
            {
                "name": "Demo.α",
                "signature": "∀ a, a < a & False",
                "documentation": "<script>bad()</script>",
                "source_url": "https://github.com/example/library/blob/revision/Foo.lean#L7",
            }
        ])
        self.assertIn('href="#decl-Demo.%CE%B1"', page)
        self.assertIn('id="decl-Demo.α"', page)
        self.assertIn("∀ a, a &lt; a &amp; False", page)
        self.assertIn("&lt;script&gt;bad()&lt;/script&gt;", page)
        self.assertNotIn("<script>", page)
        self.assertIn('href="https://github.com/example/library/blob/revision/Foo.lean#L7"', page)

    def test_browse_markup_does_not_depend_on_script(self):
        page = render_page([
            {
                "name": "Demo.browse",
                "signature": "True",
                "documentation": None,
                "source_url": "LemmaBuffet.lean",
            }
        ])
        self.assertIn('<script defer src="catalog-search.js"></script>', page)
        self.assertIn('<div id="catalog-search" role="search" aria-label="Declaration catalog" hidden>', page)
        self.assertIn('<li><a href="#decl-Demo.browse"><code>Demo.browse</code></a></li>', page)
        self.assertIn('<article id="decl-Demo.browse">', page)

    def test_resolves_local_source_against_build_commit(self):
        commit = "a" * 40
        page = render_page([
            {
                "name": "LemmaBuffet.Finset.demo",
                "signature": "True",
                "documentation": None,
                "source_url": "LemmaBuffet/Finset/Filter.lean#L7-L8",
            }
        ], commit)
        self.assertIn(
            f'href="https://github.com/daeken/LemmaBuffet/blob/{commit}/'
            'LemmaBuffet/Finset/Filter.lean#L7-L8"',
            page,
        )

    def test_rejects_non_github_source(self):
        with self.assertRaisesRegex(ValueError, "GitHub HTTPS"):
            render_page([
                {
                    "name": "Demo.alpha",
                    "signature": "True",
                    "documentation": None,
                    "source_url": "javascript:alert(1)",
                }
            ])

    def test_publishes_catalog_with_the_same_public_source_links_as_html(self):
        with tempfile.TemporaryDirectory() as directory:
            site = build_site(Path(directory))
            page = (site / "index.html").read_text(encoding="utf-8")
            catalog = json.loads((site / "declarations.json").read_text(encoding="utf-8"))
        local_source = f"https://github.com/daeken/LemmaBuffet/blob/{COMMIT}/LemmaBuffet.lean#L7"
        self.assertEqual(catalog, [dict(ENTRIES[0], source_url=local_source), ENTRIES[1]])
        self.assertIn(f'href="{local_source}"', page)
        self.assertIn('List.lean?a=1&amp;b=2"', page)
        self.assertIn('<a href="declarations.json" download>', page)

    def test_search_in_headless_chromium(self):
        chrome = find_chromium()
        if not chrome:
            self.skipTest("Chromium not installed (set CHROME_BIN to run this test)")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            site = build_site(root)
            # Run the actual generated artifact from a nested path, offline.
            # The fixture runs after the deferred application script.
            fixture = Path(__file__).with_name("catalog-search.browser.js")
            shutil.copyfile(fixture, site / fixture.name)
            index = site / "index.html"
            page = index.read_text(encoding="utf-8")
            index.write_text(page.replace(
                "</head>", f'<script defer src="{fixture.name}"></script>\n</head>',
            ), encoding="utf-8")
            result = subprocess.run(
                [chrome, "--headless", "--disable-background-networking", "--no-first-run",
                 f"--user-data-dir={root / 'chrome-profile'}", "--dump-dom", index.as_uri()],
                capture_output=True, text=True, encoding="utf-8", timeout=30, check=True,
            )
            self.assertIn('data-browser-test="passed"', result.stdout, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
