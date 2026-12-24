# langchain-filingdelta

Cited JSON cards on what changed in a company's latest SEC filing and
in central-bank decisions, as LangChain tools. 50 companies, 22 central
banks. Cards cost $0.05 in USDC on Base. Every card type has a free
sample. Not investment advice.

## Quick start

```python
import asyncio
from langchain.agents import create_agent
from langchain_filingdelta import filingdelta_tools

async def main():
    tools = await filingdelta_tools()
    agent = create_agent("openai:gpt-4.1", tools)
    result = await agent.ainvoke(
        {"messages": "What changed in Nvidia's latest 10-Q?"}
    )
    print(result["messages"][-1].content)

asyncio.run(main())
```

Ask it: what changed in Nvidia's latest 10-Q? The agent calls
`sample_delta` for a free sample, or `get_filing_delta` for the full
paid card.

Requires `langchain[mcp]>=1.4.0`. The `langchain.mcp` namespace is
still beta, so pin your LangChain version.

## Free tools (no key, no payment)

`list_filers`, `search_coverage`, `whats_new`, `sample_delta`,
`sample_policy`, `sample_macro`, `sample_cpi`, `request_data`.
These are the default. An agent works with no setup.

## Paid tools ($0.05 per card)

`get_filing_delta`, `get_policy`, `get_macro`, `get_cpi`,
`get_bundle`, `get_guidance`, `get_insider`, `get_window`,
`get_saydo`. Bundles: SEMIS $0.30, CENTRALBANKS $0.20, BRICS $0.20,
AI $0.25, SPORTS $0.20.

Two ways to pay. Buy a credit key at https://filingdelta.xyz/buy
($5 for 100 cards, $20 for 450 cards) and set it as
`FILINGDELTA_API_KEY`, or pass it to `filingdelta_tools` as
`api_key`. Or pay per card with x402: an unpaid call returns a
PaymentRequired object, and the caller retries with a PaymentPayload.
Without a key and without payment, a paid tool returns an error
carrying the PaymentRequired object. It does not charge anything.
This package ships no auto-paying HTTP client.

Expose paid tools by passing them in `tool_filter`:

```python
from langchain_filingdelta import FREE_TOOLS, PAID_TOOLS, filingdelta_tools

tools = await filingdelta_tools(tool_filter=FREE_TOOLS + PAID_TOOLS)
```

## How it differs from Toolstem

Toolstem, also listed in LangChain's Finance tools, sells SEC EDGAR
signals and market data at a headline $0.01 per call. FilingDelta
sells cited change cards: what changed between filings, with a source
link per change and a grade, plus central-bank decisions and US macro
and CPI cards, which Toolstem does not offer. Every card type has a
free sample. FilingDelta is $0.05 per card, flat.

## Links

- Catalog: https://filingdelta.xyz/catalog
- Docs and llms.txt: https://filingdelta.xyz/docs and https://filingdelta.xyz/llms.txt
- Buy credits: https://filingdelta.xyz/buy
- MCP server: https://filingdelta.xyz/mcp (Official MCP Registry: xyz.filingdelta/filingdelta)
- x402 manifest: https://filingdelta.xyz/.well-known/x402
- Guide: https://filingdelta.xyz/best/sec-filing-api-for-ai-agents
- Explainer: https://filingdelta.xyz/explain/what-is-a-filing-delta
