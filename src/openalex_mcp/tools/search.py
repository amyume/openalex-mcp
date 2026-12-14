
from openalex_mcp.clients.openalex import OpenAlexClient
from openalex_mcp.services.works import WorksService


def register_search_tools(mcp):
    """Registra as ferramentas de pesquisa no servidor MCP."""

    @mcp.tool()
    def search_works(query: str, per_page: int = 10) -> dict:
        """Pesquisa publicações científicas na API OpenAlex."""

        with OpenAlexClient() as client:
            service = WorksService(client)

            return service.search_works(
                query=query,
                per_page=per_page
            )

    @mcp.tool()
    def get_work(work_id: str) -> dict:
        """Consulta uma publicação científica pelo identificador OpenAlex."""

        with OpenAlexClient() as client:
            service = WorksService(client)

            return service.get_work(work_id=work_id)