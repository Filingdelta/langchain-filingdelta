"""FilingDelta tools for LangChain agents.

Gives a LangChain agent FilingDelta's MCP tools through langchain.mcp's
MCPAdapter (built on FastMCP). FilingDelta sells cited JSON cards on
what changed in a company's latest SEC filing (36 companies) and
central-bank decisions (22 banks). Cards cost $0.05 in USDC on Base.
Every card type has a free sample.

Free tools need no sign-in and no payment. Paid tools need either a
credit key bought at https://filingdelta.xyz/buy, sent as the
X-API-Key header on the MCP connection, or an x402 payment: an unpaid
paid-tool call returns a PaymentRequired object (the MCP tool reports
isError, which LangChain surfaces as a ToolMessage with
status="error"), and the caller retries with a PaymentPayload in
params._meta["x402/payment"] or the PAYMENT-SIGNATURE header. A key
placed in tool arguments is not used. This package ships no
auto-paying HTTP client.

Not investment advice.
"""

import os

from fastmcp import Client
from fastmcp.client.transports import StreamableHttpTransport
from langchain.mcp import MCPAdapter

MCP_URL = "https://filingdelta.xyz/mcp"

FREE_TOOLS = [
    "list_filers",
    "search_coverage",
    "whats_new",
    "sample_delta",
    "sample_policy",
    "sample_macro",
    "sample_cpi",
    "request_data",
]

PAID_TOOLS = [
    "get_filing_delta",
    "get_policy",
    "get_macro",
    "get_cpi",
    "get_bundle",
    "get_guidance",
    "get_insider",
    "get_window",
    "get_saydo",
]


def _headers(api_key=None):
    """Headers for the MCP connection, with the credit key if given."""
    key = api_key or os.getenv("FILINGDELTA_API_KEY") or os.getenv(
        "FILINGDELTA_KEY"
    )
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
    }
    if key:
        headers["X-API-Key"] = key
    return headers


def _base_name(name):
    """Strip a server-name prefix MCPAdapter adds for multi-server configs."""
    prefix = "filingdelta_"
    return name[len(prefix):] if name.startswith(prefix) else name


async def filingdelta_tools(api_key=None, tool_filter=None):
    """Return FilingDelta's MCP tools as LangChain tools.

    api_key: a FilingDelta credit key. Read from the FILINGDELTA_API_KEY
    environment variable when not passed. FILINGDELTA_KEY is accepted as
    a fallback name. Without a key, only the free tools work. Paid tools
    return a PaymentRequired object until the caller pays with x402 or
    supplies a key.
    tool_filter: the tool names to expose to the agent. Defaults to the
    eight free tools, so an agent works with no key and no payment.
    Pass PAID_TOOLS names to expose paid tools as well.
    """
    wanted = list(
        dict.fromkeys(tool_filter if tool_filter is not None else FREE_TOOLS)
    )
    transport = StreamableHttpTransport(url=MCP_URL, headers=_headers(api_key))
    client = Client(transport)
    async with MCPAdapter(client) as adapter:
        tools = await adapter.list_tools()
    by_name = {_base_name(tool.name): tool for tool in tools}
    return [by_name[name] for name in wanted if name in by_name]
