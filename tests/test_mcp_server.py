
import pytest

from openalex_mcp.server import mcp

from unittest.mock import Mock, patch
from openalex_mcp.tools.search import register_search_tools


@pytest.mark.anyio
async def test_search_works_tool_is_registered():
    """Verifica se a ferramenta de pesquisa está registrada no MCP."""

    tools = await mcp.list_tools()
    tool_names = [tool.name for tool in tools]

    assert "search_works" in tool_names

def test_register_search_tools():
    """Verifica o registro da ferramenta de pesquisa no servidor MCP."""

    mock_mcp = Mock()

    register_search_tools(mock_mcp)

    assert mock_mcp.tool.call_count == 2


def test_registered_search_tool_calls_service():
    """Verifica se a ferramenta registrada utiliza o serviço."""

    registered_tools = {}

    mock_mcp = Mock()

    def capture_tool():
        def decorator(func):
            registered_tools[func.__name__] = func
            return func

        return decorator

    mock_mcp.tool.side_effect = capture_tool

    with (
        patch(
            "openalex_mcp.tools.search.OpenAlexClient"
        ) as mock_client_class,
        patch(
            "openalex_mcp.tools.search.WorksService"
        ) as mock_service_class,
    ):
        mock_service = mock_service_class.return_value

        mock_service.search_works.return_value = {
            "total_results": 1,
            "articles": []
        }

        register_search_tools(mock_mcp)

        result = registered_tools["search_works"](
            query="public health",
            per_page=10
        )

        assert result == {
            "total_results": 1,
            "articles": []
        }

        mock_service.search_works.assert_called_once_with(
            query="public health",
            per_page=10
        )

        mock_client_class.return_value.__exit__.assert_called_once()

def test_registered_get_work_tool_calls_service():
    """Verifica se a ferramenta de consulta utiliza o serviço."""

    registered_tools = {}

    mock_mcp = Mock()

    def capture_tool():
        def decorator(func):
            registered_tools[func.__name__] = func
            return func

        return decorator

    mock_mcp.tool.side_effect = capture_tool

    with (
        patch(
            "openalex_mcp.tools.search.OpenAlexClient"
        ) as mock_client_class,
        patch(
            "openalex_mcp.tools.search.WorksService"
        ) as mock_service_class,
    ):
        mock_service = mock_service_class.return_value

        mock_service.get_work.return_value = {
            "id": "W123456",
            "title": "Public Health Research",
            "publication_year": 2025,
            "doi": None
        }

        register_search_tools(mock_mcp)

        result = registered_tools["get_work"](
            work_id="W123456"
        )

        assert result["id"] == "W123456"
        assert result["title"] == "Public Health Research"

        mock_service.get_work.assert_called_once_with(
            work_id="W123456"
        )

        mock_client_class.return_value.__exit__.assert_called_once()
