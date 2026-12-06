"""Expose local declaration search over MCP stdio."""

import os
from typing import Annotated
from urllib.parse import quote

from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations
from pydantic import BaseModel, Field

from .search import CatalogError, Declaration, SearchIndex, load_catalog

SOURCE_REF_ENV = "LEMMABUFFET_SOURCE_REF"
REPOSITORY_URL = "https://github.com/daeken/LemmaBuffet"


class SearchResult(BaseModel):
    results: list[Declaration]


def create_server(index: SearchIndex) -> FastMCP:
    source_ref = os.environ.get(SOURCE_REF_ENV, "main").strip() or "main"
    source_base = f"{REPOSITORY_URL}/blob/{quote(source_ref)}/"
    server = FastMCP("LemmaBuffet")

    def with_source_link(row: Declaration) -> Declaration:
        if row.source_url.startswith(("https://", "http://")):
            return row
        return row.model_copy(update={"source_url": source_base + row.source_url})

    @server.tool(
        annotations=ToolAnnotations(
            readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=False
        ),
    )
    def search(
        query: Annotated[str, Field(max_length=512, description="Lean name or search terms")],
        limit: Annotated[int, Field(ge=1, le=50, description="Maximum results to return")] = 10,
    ) -> SearchResult:
        """Search the local Lean declaration catalog by names, signatures, or docs.

        Exact names rank first. For other queries, use keywords, a namespace,
        or fragments of a Lean signature. Blank queries return no results.
        """
        return SearchResult(results=[with_source_link(row) for row in index.search(query, limit)])

    return server


def main() -> None:
    try:
        index = SearchIndex(load_catalog())
    except CatalogError as exc:
        raise SystemExit(f"lemmabuffet-mcp: {exc}") from exc
    create_server(index).run(transport="stdio")


if __name__ == "__main__":
    main()
