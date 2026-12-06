import asyncio
import json
import subprocess
import sys

import pytest

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from lemmabuffet_mcp.search import CATALOG_ENV
from lemmabuffet_mcp.server import SOURCE_REF_ENV


@pytest.mark.parametrize("source_ref", [None, "test/branch"])
def test_stdio_search(tmp_path, source_ref):
    local_source = "LemmaBuffet/Finset/Filter.lean#L7-L10"
    ref = source_ref or "main"
    upstream = {
        "name": "Mathlib.someTheorem",
        "signature": "True",
        "documentation": "about List.map_append",
        "source_url": "https://github.com/leanprover-community/mathlib4/blob/abcdef123/Mathlib/Test.lean#L1",
    }
    expected = {
        "name": "List.map_append",
        "signature": "List.map f (xs ++ ys) = List.map f xs ++ List.map f ys",
        "documentation": None,
        "source_url": f"https://github.com/daeken/LemmaBuffet/blob/{ref}/{local_source}",
    }
    catalog = tmp_path / "fixture.json"
    catalog.write_text(json.dumps([
        upstream,
        {**expected, "source_url": local_source},
    ]), encoding="utf-8")
    cwd = tmp_path / "cwd"
    cwd.mkdir()
    env = {CATALOG_ENV: str(catalog)}
    if source_ref is not None:
        env[SOURCE_REF_ENV] = source_ref
    params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "lemmabuffet_mcp.server"],
        cwd=cwd,
        env=env,
    )

    async def run():
        async with asyncio.timeout(15), stdio_client(params) as (read, write):
            async with ClientSession(read, write) as client:
                assert (await client.initialize()).serverInfo.name == "LemmaBuffet"
                (tool,) = (await client.list_tools()).tools
                assert tool.name == "search"
                assert tool.annotations is not None and tool.annotations.readOnlyHint
                assert tool.outputSchema is not None
                assert tool.inputSchema["properties"]["limit"]["default"] == 10

                result = await client.call_tool("search", {"query": "list.map_append", "limit": 1})
                assert not result.isError
                assert result.structuredContent == {"results": [expected]}
                all_matches = await client.call_tool("search", {"query": "list.map_append"})
                assert not all_matches.isError
                assert all_matches.structuredContent == {"results": [expected, upstream]}
                missing = await client.call_tool("search", {"query": "xyzzy"})
                assert not missing.isError
                assert missing.structuredContent == {"results": []}
                invalid = await client.call_tool("search", {"query": "map", "limit": 0})
                assert invalid.isError

    asyncio.run(run())


def test_invalid_catalog_reports_on_stderr_only(tmp_path, monkeypatch):
    missing = tmp_path / "missing.json"
    monkeypatch.setenv(CATALOG_ENV, str(missing))
    proc = subprocess.run(
        [sys.executable, "-m", "lemmabuffet_mcp.server"],
        cwd=tmp_path,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        timeout=15,
        check=False,
    )
    assert proc.returncode != 0
    assert proc.stdout == ""
    assert f"Unable to load declaration catalog {missing}" in proc.stderr
