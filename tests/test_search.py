import pytest

from lemmabuffet_mcp.search import (
    CATALOG_ENV,
    CatalogError,
    Declaration,
    SearchIndex,
    load_catalog,
)


def declaration(name, signature="True", documentation=None):
    return Declaration(
        name=name,
        signature=signature,
        documentation=documentation,
        source_url=f"https://example.org/source#{name}",
    )


def test_relevance_and_identifier_matching():
    index = SearchIndex([
        declaration("A.prose", documentation="MonoidHom map and append; WordBoundary"),
        declaration("A.projection", "MonoidHom α β"),
        declaration("Algebra.MonoidHom"),
        declaration("MonoidHom"),
        declaration("List.map_append"),
        declaration("List.mapAppend"),
        declaration("Nat.someBound", "a ≤ b"),
    ])

    def names(query, limit=10):
        return [row.name for row in index.search(query, limit)]

    assert names("MonoidHom")[:4] == [
        "MonoidHom", "Algebra.MonoidHom", "A.projection", "A.prose"
    ]
    assert names("  ALGEBRA.monoidHOM  ", 1) == ["Algebra.MonoidHom"]
    assert names("Algebra.Mono", 1) == ["Algebra.MonoidHom"]
    assert names("map append") == ["List.map_append", "List.mapAppend", "A.prose"]
    assert names("word boundary") == ["A.prose"]
    assert names("≤") == ["Nat.someBound"]
    assert names("no-such-symbol") == []
    assert names("  ") == []


def test_case_sensitive_exact_name_beats_case_folded_match():
    exact = declaration("A.foo")
    index = SearchIndex([declaration("A.Foo"), exact])
    assert index.search("A.foo", 1) == [exact]


def test_stable_ties_without_relying_on_catalog_order():
    a, b = declaration("A", documentation="transitive"), declaration("B", "transitive")
    c = declaration("C", "transitive")
    for entries in ([a, b, c], [c, b, a]):
        assert SearchIndex(entries).search("transitive", 2) == [b, c]


def test_default_catalog_from_another_directory(monkeypatch, tmp_path):
    monkeypatch.delenv(CATALOG_ENV, raising=False)
    monkeypatch.chdir(tmp_path)
    rows = load_catalog()
    assert rows
    assert all(row.name and row.signature and row.source_url for row in rows)


@pytest.mark.parametrize("value, message", [
    ("", "must be an absolute path"),
    ("relative.json", "must be an absolute path"),
    ("missing.json", "Unable to load declaration catalog"),
    ("invalid.json", "Unable to load declaration catalog"),
])
def test_catalog_configuration_errors(monkeypatch, tmp_path, value, message):
    (tmp_path / "invalid.json").write_text("{not-json}", encoding="utf-8")
    override = str(tmp_path / value) if value in {"missing.json", "invalid.json"} else value
    monkeypatch.setenv(CATALOG_ENV, override)
    with pytest.raises(CatalogError, match=message):
        load_catalog()
