from openalex_mcp.clients.openalex import OpenAlexClient


class WorksService:
    """Serviço responsável pelo processamento de publicações."""

    def __init__(self, client: OpenAlexClient):
        """Recebe o cliente responsável pela comunicação com a API."""
        self._client = client

    @staticmethod
    def normalize_work(work: dict) -> dict:
        """Normaliza os dados de uma publicação do OpenAlex."""

        work_id = work.get("id")

        if work_id:
            work_id = work_id.rsplit("/", 1)[-1]

        return {
            "id": work_id,
            "title": work.get("title"),
            "publication_year": work.get("publication_year"),
            "doi": work.get("doi"),
        }

    def search_works(
        self,
        query: str,
        per_page: int = 10
    ) -> dict:
        """Pesquisa publicações e normaliza os resultados."""

        response = self._client.search_works(
            query=query,
            per_page=per_page
        )

        articles = [
            self.normalize_work(work)
            for work in response["results"]
        ]

        return {
            "total_results": response["meta"]["count"],
            "articles": articles
        }

    def get_work(self, work_id: str) -> dict:
        """Consulta uma publicação e normaliza os dados."""

        response = self._client.get_work(work_id=work_id)

        return self.normalize_work(response)