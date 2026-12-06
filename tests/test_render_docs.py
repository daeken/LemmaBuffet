import unittest

from scripts.render_docs import render_page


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


if __name__ == "__main__":
    unittest.main()
