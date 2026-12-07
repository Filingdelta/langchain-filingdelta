"""Live test against the FilingDelta MCP server. Free tools only, no key.

Run with FILINGDELTA_LIVE=1. Skipped otherwise. Makes real network
calls to https://filingdelta.xyz/mcp and spends nothing.
"""

import os

import pytest

from langchain_filingdelta import FREE_TOOLS, filingdelta_tools

pytestmark = pytest.mark.skipif(
    os.getenv("FILINGDELTA_LIVE") != "1",
    reason="live test: set FILINGDELTA_LIVE=1 to run",
)


async def test_live_free_tools_list_and_sample():
    tools = await filingdelta_tools()
    assert [tool.name for tool in tools] == FREE_TOOLS
    by_name = {tool.name: tool for tool in tools}
    result = await by_name["sample_delta"].ainvoke({"ticker": "NVDA"})
    assert "NVDA" in str(result)
