"""Load the local catalog and rank declarations by lexical relevance."""

import os
import re
from dataclasses import dataclass
from importlib.resources import files
from pathlib import Path

from pydantic import BaseModel, TypeAdapter, ValidationError

CATALOG_ENV = "LEMMABUFFET_CATALOG"
CATALOG_RESOURCE = "declarations.json"
TOKEN = re.compile(r"[^\W_]+|[=<>≤≥≠→↔∀∃∈∉⊆∪∩∧∨¬+*/^%]")
CAMEL_BOUNDARY = re.compile(r"(?<=[a-z0-9])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])")


class Declaration(BaseModel):
    name: str
    signature: str
    documentation: str | None
    source_url: str


class CatalogError(ValueError):
    """Fatal catalog configuration or data error."""


def load_catalog() -> list[Declaration]:
    override = os.environ.get(CATALOG_ENV)
    if override is not None:
        source = Path(override)
        if not source.is_absolute():
            raise CatalogError(f"{CATALOG_ENV} must be an absolute path to declarations.json")
    else:
        source = files(__package__).joinpath(CATALOG_RESOURCE)
        if not source.is_file():
            # Editable installs import directly from src/, not from the wheel.
            source = Path(__file__).resolve().parents[2] / "catalog" / CATALOG_RESOURCE
            if not source.is_file():
                raise CatalogError(
                    f"Catalog not found at {source} or in the installed package; "
                    f"set {CATALOG_ENV} to the absolute path of a catalog file"
                )
    try:
        return TypeAdapter(list[Declaration]).validate_json(source.read_bytes())
    except (OSError, ValidationError) as exc:
        raise CatalogError(f"Unable to load declaration catalog {source}: {exc}") from exc


def tokens(text: str) -> set[str]:
    return set(TOKEN.findall(text.casefold()))


def index_tokens(text: str) -> set[str]:
    return tokens(text) | tokens(CAMEL_BOUNDARY.sub(" ", text))


@dataclass(frozen=True)
class IndexedDeclaration:
    declaration: Declaration
    name: str
    name_tokens: set[str]
    signature_tokens: set[str]
    doc_tokens: set[str]

    def rank(self, query: str, folded: str, terms: set[str]) -> tuple[int, int, int]:
        # Exact identifier matches should beat any number of prose matches.
        local_name = self.name.rsplit(".", 1)[-1]
        if self.declaration.name == query:
            name_rank = 4
        elif self.name == folded:
            name_rank = 3
        elif self.name.endswith("." + folded):
            name_rank = 2
        elif self.name.startswith(folded) or local_name.startswith(folded):
            name_rank = 1
        else:
            name_rank = 0

        weights = []
        for term in terms:
            if term in self.name_tokens:
                weights.append(8)
            elif term in self.signature_tokens:
                weights.append(4)
            elif term in self.doc_tokens:
                weights.append(1)
        return name_rank, len(weights), sum(weights)


class SearchIndex:
    def __init__(self, declarations: list[Declaration]):
        # Presort so relevance ties are stable even if catalog order changes.
        self.entries = [
            IndexedDeclaration(
                declaration=row,
                name=row.name.casefold(),
                name_tokens=index_tokens(row.name),
                signature_tokens=index_tokens(row.signature),
                doc_tokens=index_tokens(row.documentation or ""),
            )
            for row in sorted(
                declarations,
                key=lambda row: (
                    row.name.casefold(), row.name, row.signature, row.source_url,
                    row.documentation is not None, row.documentation or "",
                ),
            )
        ]

    def search(self, query: str, limit: int) -> list[Declaration]:
        query = query.strip()
        folded = query.casefold()
        terms = tokens(folded)
        if not terms:
            return []
        matches = []
        for entry in self.entries:
            rank = entry.rank(query, folded, terms)
            if rank != (0, 0, 0):
                matches.append((rank, entry.declaration))
        matches.sort(key=lambda match: match[0], reverse=True)
        return [declaration for _, declaration in matches[:limit]]
