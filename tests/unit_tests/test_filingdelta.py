"""Unit tests for the FilingDelta LangChain tools. No network calls."""

from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from langchain_filingdelta.filingdelta import (
    FREE_TOOLS,
    MCP_URL,
    PAID_TOOLS,
    filingdelta_tools,
)

MODULE = "langchain_filingdelta.filingdelta"


def _fake_tool(name):
    tool = MagicMock()
    tool.name = name
    return tool


@pytest.fixture
def mocked(monkeypatch):
    monkeypatch.delenv("FILINGDELTA_API_KEY", raising=False)
    monkeypatch.delenv("FILINGDELTA_KEY", raising=False)
    fake_tools = [_fake_tool(name) for name in FREE_TOOLS + PAID_TOOLS]
    adapter = MagicMock()
    adapter.__aenter__ = AsyncMock(return_value=adapter)
    adapter.__aexit__ = AsyncMock(return_value=False)
    adapter.list_tools = AsyncMock(return_value=fake_tools)
    with (
        patch(f"{MODULE}.MCPAdapter", return_value=adapter) as mock_adapter,
        patch(f"{MODULE}.Client") as mock_client,
        patch(f"{MODULE}.StreamableHttpTransport") as mock_transport,
    ):
        yield mock_adapter, mock_client, mock_transport


async def test_default_uses_free_tools_and_no_key(mocked):
    mock_adapter, mock_client, mock_transport = mocked
    tools = await filingdelta_tools()
    assert [tool.name for tool in tools] == FREE_TOOLS
    transport = mock_transport.call_args.kwargs
    assert transport["url"] == MCP_URL
    assert "X-API-Key" not in transport["headers"]
    mock_client.assert_called_once_with(mock_transport.return_value)
    mock_adapter.assert_called_once_with(mock_client.return_value)


async def test_api_key_argument_sets_header(mocked):
    _, _, mock_transport = mocked
    await filingdelta_tools(api_key="fdk_test")
    assert mock_transport.call_args.kwargs["headers"]["X-API-Key"] == "fdk_test"


async def test_api_key_from_environment(mocked, monkeypatch):
    _, _, mock_transport = mocked
    monkeypatch.setenv("FILINGDELTA_API_KEY", "fdk_env")
    await filingdelta_tools()
    assert mock_transport.call_args.kwargs["headers"]["X-API-Key"] == "fdk_env"


async def test_legacy_key_env_fallback(mocked, monkeypatch):
    _, _, mock_transport = mocked
    monkeypatch.setenv("FILINGDELTA_KEY", "fdk_legacy")
    await filingdelta_tools()
    assert mock_transport.call_args.kwargs["headers"]["X-API-Key"] == "fdk_legacy"


async def test_custom_tool_filter_passes_through(mocked):
    _, _, _ = mocked
    tools = await filingdelta_tools(tool_filter=["get_filing_delta"])
    assert [tool.name for tool in tools] == ["get_filing_delta"]


def test_free_and_paid_lists_do_not_overlap():
    assert not set(FREE_TOOLS) & set(PAID_TOOLS)
    assert len(FREE_TOOLS) == 8
    assert len(PAID_TOOLS) == 9
