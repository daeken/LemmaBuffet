#!/usr/bin/env python3
"""Extract the curated declaration catalog from the pinned Lean environment."""

import argparse
import json
from pathlib import Path
import re
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]
ARTIFACT = ROOT / "catalog/declarations.json"
CORE_REPO = "https://github.com/leanprover/lean4"
LAKE_SOURCES = {
    "Mathlib": ("mathlib", "https://github.com/leanprover-community/mathlib4"),
    "Batteries": ("batteries", "https://github.com/leanprover-community/batteries"),
}


def run(*command):
    result = subprocess.run(command, cwd=ROOT, stdout=subprocess.PIPE, check=True)
    return result.stdout.decode("utf-8").strip()


def pinned_commit(commit):
    if not isinstance(commit, str) or not re.fullmatch(r"[0-9a-f]{40}", commit):
        raise ValueError(f"Expected an immutable source commit, got {commit!r}")
    return commit


def lake_source_revisions(manifest):
    packages = {pkg["name"]: pkg for pkg in manifest["packages"]}
    revisions = {}
    for package_name, repo in LAKE_SOURCES.values():
        package = packages.get(package_name)
        if (
            package is None
            or package.get("type") != "git"
            or package.get("url") not in {repo, f"{repo}.git"}
            or package.get("subDir") is not None
        ):
            raise ValueError(f"Expected {package_name} pinned from {repo} in lake-manifest.json")
        revisions[package_name] = pinned_commit(package.get("rev"))
    return revisions


def source_url(module, start, end, lean_rev, lake_revs):
    module_path = module.replace(".", "/") + ".lean"
    root_module = module.split(".", 1)[0]
    if root_module in {"Init", "Lean", "Std"}:
        base = f"{CORE_REPO}/blob/{lean_rev}/src/{module_path}"
    elif root_module in LAKE_SOURCES:
        package_name, repo = LAKE_SOURCES[root_module]
        base = f"{repo}/blob/{lake_revs[package_name]}/{module_path}"
    elif root_module == "LemmaBuffet":
        if not (ROOT / module_path).is_file():
            raise ValueError(f"Local declaration source not found: {module_path}")
        base = module_path
    else:
        raise ValueError(f"No catalog source mapping for module {module}")

    if type(start) is not int or type(end) is not int or not 1 <= start <= end:
        raise ValueError(f"Invalid declaration range for {module}: {start}–{end}")
    return f"{base}#L{start}" + (f"-L{end}" if end != start else "")


def generate():
    manifest = json.loads((ROOT / "lake-manifest.json").read_text(encoding="utf-8"))
    lake_revs = lake_source_revisions(manifest)
    # LemmaBuffet covers the selected mathlib imports as dependencies; the
    # Batteries module is an extraction-only target from mathlib's manifest.
    subprocess.run(["lake", "build", "LemmaBuffet", "+Batteries.Data.List.Perm"],
                   cwd=ROOT, check=True)
    lean_rev = pinned_commit(run("lake", "env", "lean", "--githash"))
    entries = json.loads(run("lake", "env", "lean", "scripts/ExtractDeclarations.lean"))

    catalog = []
    seen = set()
    for entry in sorted(entries, key=lambda item: item["name"]):
        name = entry["name"]
        if name in seen:
            raise ValueError(f"Duplicate declaration in catalog selection: {name}")
        seen.add(name)
        catalog.append({
            "name": name,
            "signature": entry["signature"],
            "documentation": entry["documentation"],
            "source_url": source_url(entry["module"], entry["start_line"], entry["end_line"],
                                     lean_rev, lake_revs),
        })
    return (json.dumps(catalog, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="verify the artifact without writing it")
    args = parser.parse_args()
    try:
        generated = generate()
    except subprocess.CalledProcessError as exc:
        if exc.stdout:
            print(exc.stdout.decode("utf-8", errors="replace"), file=sys.stderr, end="")
        raise SystemExit(f"Catalog generation failed: {exc}") from None
    except (OSError, ValueError) as exc:
        raise SystemExit(f"Catalog generation failed: {exc}") from None
    if args.check:
        if not ARTIFACT.is_file() or ARTIFACT.read_bytes() != generated:
            raise SystemExit("catalog/declarations.json is stale; run python3 scripts/generate_catalog.py")
    else:
        ARTIFACT.write_bytes(generated)


if __name__ == "__main__":
    main()
