import json
import re
from pathlib import Path

import pytest

from scripts.generate_catalog import lake_source_revisions, source_url


ROOT = Path(__file__).resolve().parents[1]


def read_json(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def test_catalog_selection_and_upstream_source_links():
    rows = read_json("catalog/declarations.json")
    names = [row["name"] for row in rows]
    assert names == sorted(set(read_json("catalog/selection.json")))
    pins = {pkg["name"]: pkg["rev"] for pkg in read_json("lake-manifest.json")["packages"]}
    notices = (ROOT / "THIRD_PARTY_NOTICES.txt").read_text(encoding="utf-8")
    expected_sources = {
        "Finset.card_nbij": ("mathlib4", pins["mathlib"], "Mathlib/Data/Finset/Card.lean"),
        "Nat.dist.triangle_inequality": ("mathlib4", pins["mathlib"], "Mathlib/Data/Nat/Dist.lean"),
        "List.subperm_ext_iff": ("batteries", pins["batteries"], "Batteries/Data/List/Perm.lean"),
    }
    by_name = {row["name"]: row for row in rows}
    for name, (repo, rev, path) in expected_sources.items():
        url = f"https://github.com/leanprover-community/{repo}/blob/{rev}/{path}"
        assert by_name[name]["source_url"].split("#", 1)[0] == url
        assert f"Revision: {rev}" in notices
        assert path in notices

    for row in rows:
        anchor = row["source_url"].partition("#")[2]
        match = re.fullmatch(r"L([1-9][0-9]*)(?:-L([1-9][0-9]*))?", anchor)
        assert match, row["source_url"]
        if match[2] is not None:
            assert int(match[1]) < int(match[2])


@pytest.mark.parametrize("start,end", [(None, None), (1, None), (0, 1), (5, 4)])
def test_source_links_require_valid_declaration_ranges(start, end):
    with pytest.raises(ValueError, match="Invalid declaration range"):
        source_url("Batteries.Data.List.Perm", start, end, "a" * 40, {"batteries": "b" * 40})


@pytest.mark.parametrize("field,value", [("rev", "main"), ("url", "https://example.org/batteries")])
def test_batteries_source_needs_immutable_pin_from_the_expected_repo(field, value):
    manifest = read_json("lake-manifest.json")
    next(pkg for pkg in manifest["packages"] if pkg["name"] == "batteries")[field] = value
    with pytest.raises(ValueError, match="immutable source commit|Expected batteries pinned"):
        lake_source_revisions(manifest)
