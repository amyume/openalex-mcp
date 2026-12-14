
import httpx

from openalex_mcp.exceptions import (
    OpenAlexConnectionError,
    OpenAlexRateLimitError,
    OpenAlexServerError,
    OpenAlexTimeoutError,
)


class OpenAlexClient:
    """Cliente responsável pela comunicação com a API OpenAlex."""

    BASE_URL = "https://api.openalex.org"

    
    def __init__(self, http_client: httpx.Client | None = None):
        self._owns_http_client = http_client is None

        self._http = (
            http_client
            if http_client is not None
            else httpx.Client(
                base_url=self.BASE_URL,
                timeout=30.0,
            )
        )


    def search_works(self, query: str, per_page: int = 10) -> dict:
        """Pesquisa publicações científicas na API OpenAlex."""

        if not isinstance(query, str):
            raise TypeError("A consulta deve ser uma string")

        if not query.strip():
            raise ValueError("A consulta não pode estar vazia")

        if type(per_page) is not int:
            raise TypeError("per_page deve ser um número inteiro")

        if not 1 <= per_page <= 200:
            raise ValueError("per_page deve estar entre 1 e 200")

        try:
            response = self._http.get(
                "/works",
                params={
                    "search": query,
                    "per_page": per_page,
                },
            )

            response.raise_for_status()

        except httpx.TimeoutException as exc:
            raise OpenAlexTimeoutError(
                "Tempo limite excedido ao consultar o OpenAlex"
            ) from exc

        except httpx.ConnectError as exc:
            raise OpenAlexConnectionError(
                "Falha de conexão com o OpenAlex"
            ) from exc

        except httpx.HTTPStatusError as exc:
            status_code = exc.response.status_code

            if status_code == 429:
                raise OpenAlexRateLimitError(
                    "Limite de requisições do OpenAlex excedido"
                ) from exc

            if status_code in (500, 503):
                raise OpenAlexServerError(
                    f"Erro {status_code} no servidor OpenAlex"
                ) from exc

            raise

        return response.json()


    
    
    def get_work(self, work_id: str) -> dict:
        """Consulta uma publicação pelo identificador OpenAlex."""

        if not isinstance(work_id, str):
            raise TypeError(
                "O identificador da publicação deve ser uma string"
            )

        if not work_id.strip():
            raise ValueError(
                "O identificador da publicação não pode estar vazio"
            )

        response = self._http.get(
            f"/works/{work_id}"
        )

        response.raise_for_status()

        return response.json()



    def close(self) -> None:
        """Encerra o cliente HTTP quando pertence a esta instância."""
        if self._owns_http_client:
            self._http.close()


    def __enter__(self) -> "OpenAlexClient":
        """Retorna o cliente ao entrar no bloco de contexto."""
        return self

    def __exit__(self, exc_type, exc_value, traceback) -> None:
        """Encerra a conexão ao sair do bloco de contexto."""
        self.close()
