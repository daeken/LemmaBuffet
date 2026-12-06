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
MATHLIB_REPO = "https://github.com/leanprover-community/mathlib4"
CORE_REPO = "https://github.com/leanprover/lean4"


def run(*command):
    result = subprocess.run(command, cwd=ROOT, stdout=subprocess.PIPE, check=True)
    return result.stdout.decode("utf-8").strip()


def pinned_commit(commit):
    if not re.fullmatch(r"[0-9a-f]{40}", commit):
        raise ValueError(f"Expected an immutable source commit, got {commit!r}")
    return commit


def source_url(module, start, end, lean_rev, mathlib_rev):
    module_path = module.replace(".", "/") + ".lean"
    root_module = module.split(".", 1)[0]
    if root_module in {"Init", "Lean", "Std"}:
        base = f"{CORE_REPO}/blob/{lean_rev}/src/{module_path}"
    elif root_module == "Mathlib":
        base = f"{MATHLIB_REPO}/blob/{mathlib_rev}/{module_path}"
    elif root_module == "LemmaBuffet":
        if not (ROOT / module_path).is_file():
            raise ValueError(f"Local declaration source not found: {module_path}")
        base = module_path
    else:
        raise ValueError(f"No catalog source mapping for module {module}")

    if start is not None and end is not None:
        if not 1 <= start <= end:
            raise ValueError(f"Invalid declaration range for {module}: {start}–{end}")
        base += f"#L{start}" + (f"-L{end}" if end != start else "")
    return base


def generate():
    # Ensure the selected imports are built even in a fresh Lake checkout.
    subprocess.run(["lake", "build", "LemmaBuffet", "+Mathlib.Data.Finset.Filter"],
                   cwd=ROOT, check=True)
    lean_rev = pinned_commit(run("lake", "env", "lean", "--githash"))
    manifest = json.loads((ROOT / "lake-manifest.json").read_text(encoding="utf-8"))
    mathlib = next(pkg for pkg in manifest["packages"] if pkg["name"] == "mathlib")
    mathlib_rev = pinned_commit(mathlib["rev"])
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
                                     lean_rev, mathlib_rev),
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
