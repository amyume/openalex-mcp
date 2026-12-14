
from unittest.mock import Mock, patch

import httpx
import pytest

from openalex_mcp.clients.openalex import OpenAlexClient
from openalex_mcp.exceptions import (
    OpenAlexConnectionError,
    OpenAlexRateLimitError,
    OpenAlexServerError,
    OpenAlexTimeoutError,
)


def test_search_works_returns_articles():
    """Verifica o retorno das publicações da API OpenAlex."""

    mock_response = Mock()
    mock_response.json.return_value = {
        "meta": {
            "count": 1
        },
        "results": [
            {
                "id": "https://openalex.org/W123456",
                "title": "Public Health Research",
                "publication_year": 2025
            }
        ]
    }
    mock_response.raise_for_status.return_value = None

    mock_http = Mock()
    mock_http.get.return_value = mock_response

    client = OpenAlexClient(http_client=mock_http)

    result = client.search_works(
        query="public health",
        per_page=10
    )

    assert result["meta"]["count"] == 1
    assert len(result["results"]) == 1
    assert result["results"][0]["title"] == "Public Health Research"

    mock_http.get.assert_called_once_with(
        "/works",
        params={
            "search": "public health",
            "per_page": 10
        }
    )


def test_close_http_client():
    """Verifica o encerramento de um cliente HTTP próprio."""

    with patch(
        "openalex_mcp.clients.openalex.httpx.Client"
    ) as mock_client_class:
        mock_http = mock_client_class.return_value

        client = OpenAlexClient()
        client.close()

        mock_http.close.assert_called_once()


def test_http_client_context_manager():
    """Verifica o encerramento automático do cliente HTTP próprio."""

    with patch(
        "openalex_mcp.clients.openalex.httpx.Client"
    ) as mock_client_class:
        mock_http = mock_client_class.return_value

        with OpenAlexClient() as client:
            assert isinstance(client, OpenAlexClient)
            mock_http.close.assert_not_called()

        mock_http.close.assert_called_once()


def test_http_client_closes_on_exception():
    """Verifica o encerramento do cliente próprio após uma exceção."""

    with patch(
        "openalex_mcp.clients.openalex.httpx.Client"
    ) as mock_client_class:
        mock_http = mock_client_class.return_value

        with pytest.raises(RuntimeError, match="Erro simulado"):
            with OpenAlexClient():
                raise RuntimeError("Erro simulado")

        mock_http.close.assert_called_once()


@pytest.mark.parametrize(
    "query",
    [
        "",
        " ",
        "   ",
        "\t",
        "\n",
    ]
)
def test_search_works_rejects_empty_query(query):
    """Verifica se consultas vazias ou em branco são rejeitadas."""

    mock_http = Mock()
    client = OpenAlexClient(http_client=mock_http)

    with pytest.raises(
        ValueError,
        match="A consulta não pode estar vazia"
    ):
        client.search_works(query=query)

    mock_http.get.assert_not_called()


@pytest.mark.parametrize(
    "per_page",
    [
        -10,
        -1,
        0,
        201,
        500,
    ]
)
def test_search_works_rejects_invalid_per_page(per_page):
    """Verifica se valores inválidos de paginação são rejeitados."""

    mock_http = Mock()
    client = OpenAlexClient(http_client=mock_http)

    with pytest.raises(
        ValueError,
        match="per_page deve estar entre 1 e 200"
    ):
        client.search_works(
            query="public health",
            per_page=per_page
        )

    mock_http.get.assert_not_called()


@pytest.mark.parametrize(
    "per_page",
    [
        1,
        10,
        200,
    ]
)
def test_search_works_accepts_valid_per_page(per_page):
    """Verifica se valores válidos de paginação são aceitos."""

    mock_response = Mock()
    mock_response.json.return_value = {
        "meta": {"count": 0},
        "results": []
    }

    mock_http = Mock()
    mock_http.get.return_value = mock_response

    client = OpenAlexClient(http_client=mock_http)

    client.search_works(
        query="public health",
        per_page=per_page
    )

    mock_http.get.assert_called_once_with(
        "/works",
        params={
            "search": "public health",
            "per_page": per_page
        }
    )


@pytest.mark.parametrize(
    "per_page",
    [
        1.5,
        True,
        False,
        "10",
        None,
    ]
)
def test_search_works_rejects_invalid_per_page_type(per_page):
    """Verifica se a paginação aceita apenas números inteiros."""

    mock_http = Mock()
    client = OpenAlexClient(http_client=mock_http)

    with pytest.raises(
        TypeError,
        match="per_page deve ser um número inteiro"
    ):
        client.search_works(
            query="public health",
            per_page=per_page
        )

    mock_http.get.assert_not_called()


@pytest.mark.parametrize(
    "query",
    [
        None,
        123,
        True,
        [],
        {},
    ]
)
def test_search_works_rejects_invalid_query_type(query):
    """Verifica se a consulta aceita apenas strings."""

    mock_http = Mock()
    client = OpenAlexClient(http_client=mock_http)

    with pytest.raises(
        TypeError,
        match="A consulta deve ser uma string"
    ):
        client.search_works(query=query)

    mock_http.get.assert_not_called()


def test_search_works_handles_timeout():
    """Verifica o tratamento de timeout na API OpenAlex."""

    mock_http = Mock()

    mock_http.get.side_effect = httpx.TimeoutException(
        "Tempo limite excedido"
    )

    client = OpenAlexClient(http_client=mock_http)

    with pytest.raises(
        OpenAlexTimeoutError,
        match="Tempo limite excedido ao consultar o OpenAlex"
    ):
        client.search_works(
            query="public health",
            per_page=10
        )

    mock_http.get.assert_called_once()


def test_search_works_handles_connection_error():
    """Verifica o tratamento de falhas de conexão com o OpenAlex."""

    mock_http = Mock()

    mock_http.get.side_effect = httpx.ConnectError(
        "Não foi possível estabelecer conexão"
    )

    client = OpenAlexClient(http_client=mock_http)

    with pytest.raises(
        OpenAlexConnectionError,
        match="Falha de conexão com o OpenAlex"
    ):
        client.search_works(
            query="public health",
            per_page=10
        )

    mock_http.get.assert_called_once()


def test_search_works_handles_rate_limit():
    """Verifica o tratamento do limite de requisições da API."""

    request = httpx.Request(
        "GET",
        "https://api.openalex.org/works"
    )

    response = httpx.Response(
        status_code=429,
        request=request
    )

    mock_http = Mock()
    mock_http.get.return_value = response

    client = OpenAlexClient(http_client=mock_http)

    with pytest.raises(
        OpenAlexRateLimitError,
        match="Limite de requisições do OpenAlex excedido"
    ):
        client.search_works(
            query="public health",
            per_page=10
        )

    mock_http.get.assert_called_once()


@pytest.mark.parametrize("status_code", [500, 503])
def test_search_works_handles_server_error(status_code):
    """Verifica o tratamento de erros internos da API OpenAlex."""

    request = httpx.Request(
        "GET",
        "https://api.openalex.org/works"
    )

    response = httpx.Response(
        status_code=status_code,
        request=request
    )

    mock_http = Mock()
    mock_http.get.return_value = response

    client = OpenAlexClient(http_client=mock_http)

    with pytest.raises(
        OpenAlexServerError,
        match=f"Erro {status_code} no servidor OpenAlex"
    ):
        client.search_works(
            query="public health",
            per_page=10
        )

    mock_http.get.assert_called_once()


def test_close_does_not_close_injected_http_client():
    """Verifica que um cliente HTTP injetado não é encerrado."""

    mock_http = Mock()

    client = OpenAlexClient(http_client=mock_http)

    client.close()

    mock_http.close.assert_not_called()


def test_context_manager_does_not_close_injected_http_client():
    """Verifica que o contexto não encerra um cliente HTTP injetado."""

    mock_http = Mock()

    with OpenAlexClient(http_client=mock_http) as client:
        assert isinstance(client, OpenAlexClient)

    mock_http.close.assert_not_called()


def test_get_work_returns_publication():
    """Verifica a consulta de uma publicação pelo identificador."""

    mock_response = Mock()
    mock_response.json.return_value = {
        "id": "https://openalex.org/W123456",
        "title": "Public Health Research",
        "publication_year": 2025,
        "doi": "https://doi.org/10.1234/example"
    }
    mock_response.raise_for_status.return_value = None

    mock_http = Mock()
    mock_http.get.return_value = mock_response

    client = OpenAlexClient(http_client=mock_http)

    result = client.get_work(work_id="W123456")

    assert result["id"] == "https://openalex.org/W123456"
    assert result["title"] == "Public Health Research"
    assert result["publication_year"] == 2025

    mock_http.get.assert_called_once_with(
        "/works/W123456"
    )


@pytest.mark.parametrize(
    "work_id",
    [
        "",
        " ",
        "   ",
        "\t",
        "\n",
    ]
)

def test_get_work_rejects_empty_work_id(work_id):
    """Verifica se identificadores vazios são rejeitados."""

    mock_http = Mock()

    client = OpenAlexClient(http_client=mock_http)

    with pytest.raises(
        ValueError,
        match="O identificador da publicação não pode estar vazio"
    ):
        client.get_work(work_id=work_id)

    mock_http.get.assert_not_called()



@pytest.mark.parametrize(
    "work_id",
    [
        None,
        123,
        True,
        [],
        {},
    ]
)
def test_get_work_rejects_invalid_work_id_type(work_id):
    """Verifica se o identificador aceita apenas strings."""

    mock_http = Mock()
    client = OpenAlexClient(http_client=mock_http)

    with pytest.raises(
        TypeError,
        match="O identificador da publicação deve ser uma string"
    ):
        client.get_work(work_id=work_id)

    mock_http.get.assert_not_called()
